#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Продвинутые инструменты для ручного удаления вирусов
"""

import os
import psutil
import subprocess
import time
import hashlib
import json
import shutil
import winreg
import win32api
import win32con
import win32process
import win32security
import win32file
import win32service
import win32serviceutil
from pathlib import Path
from datetime import datetime

class AdvancedVirusRemoval:
    def __init__(self):
        self.process_snapshots = {}
        self.file_snapshots = {}
        self.registry_snapshots = {}
        self.service_snapshots = {}
        self.snapshots_dir = os.path.join(os.environ.get('TEMP', ''), 'FastUnlocker_Snapshots')
        os.makedirs(self.snapshots_dir, exist_ok=True)
        
    def create_process_snapshot(self, pid, snapshot_name=None):
        """Создание снимка состояния процесса"""
        try:
            process = psutil.Process(pid)
            
            if snapshot_name is None:
                snapshot_name = f"process_{pid}_{int(time.time())}"
                
            snapshot_data = {
                'pid': pid,
                'name': process.name(),
                'exe': process.exe(),
                'cmdline': process.cmdline(),
                'create_time': process.create_time(),
                'status': process.status(),
                'cpu_percent': process.cpu_percent(),
                'memory_percent': process.memory_percent(),
                'memory_info': process.memory_info()._asdict(),
                'num_threads': process.num_threads(),
                'num_handles': process.num_handles(),
                'connections': self._get_process_connections(process),
                'open_files': self._get_process_files(process),
                'environment': process.environ(),
                'file_hash': self._get_file_hash(process.exe()),
                'file_signature': self._check_file_signature(process.exe()),
                'parent_process': self._get_parent_info(process),
                'child_processes': self._get_children_info(process),
                'snapshot_time': time.time(),
                'snapshot_name': snapshot_name
            }
            
            # Сохраняем снимок
            snapshot_file = os.path.join(self.snapshots_dir, f"{snapshot_name}.json")
            with open(snapshot_file, 'w', encoding='utf-8') as f:
                json.dump(snapshot_data, f, indent=2, ensure_ascii=False)
                
            self.process_snapshots[snapshot_name] = snapshot_data
            
            return True, f"Снимок процесса создан: {snapshot_name}"
            
        except Exception as e:
            return False, f"Ошибка при создании снимка: {str(e)}"
            
    def restore_process_snapshot(self, snapshot_name):
        """Восстановление процесса из снимка"""
        try:
            if snapshot_name not in self.process_snapshots:
                return False, "Снимок не найден"
                
            snapshot = self.process_snapshots[snapshot_name]
            exe_path = snapshot['exe']
            
            if not os.path.exists(exe_path):
                return False, f"Исполняемый файл не найден: {exe_path}"
                
            # Проверяем, не изменился ли файл
            current_hash = self._get_file_hash(exe_path)
            if current_hash != snapshot['file_hash']:
                return False, f"Файл изменился с момента создания снимка"
                
            # Завершаем текущий процесс если он запущен
            try:
                current_process = psutil.Process(snapshot['pid'])
                if current_process.is_running():
                    current_process.terminate()
                    time.sleep(2)
            except:
                pass
                
            # Запускаем процесс с теми же параметрами
            cmdline = snapshot['cmdline']
            if cmdline:
                subprocess.Popen(cmdline)
                return True, f"Процесс восстановлен из снимка: {snapshot_name}"
            else:
                return False, "Не удалось восстановить командную строку"
                
        except Exception as e:
            return False, f"Ошибка при восстановлении: {str(e)}"
            
    def create_file_snapshot(self, file_path, snapshot_name=None):
        """Создание снимка файла"""
        try:
            if not os.path.exists(file_path):
                return False, "Файл не найден"
                
            if snapshot_name is None:
                snapshot_name = f"file_{os.path.basename(file_path)}_{int(time.time())}"
                
            # Копируем файл в снимок
            snapshot_file = os.path.join(self.snapshots_dir, f"{snapshot_name}.backup")
            shutil.copy2(file_path, snapshot_file)
            
            # Создаем метаданные
            metadata = {
                'original_path': file_path,
                'backup_path': snapshot_file,
                'file_size': os.path.getsize(file_path),
                'file_hash': self._get_file_hash(file_path),
                'file_signature': self._check_file_signature(file_path),
                'creation_time': os.path.getctime(file_path),
                'modification_time': os.path.getmtime(file_path),
                'snapshot_time': time.time(),
                'snapshot_name': snapshot_name
            }
            
            metadata_file = os.path.join(self.snapshots_dir, f"{snapshot_name}.meta")
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
                
            self.file_snapshots[snapshot_name] = metadata
            
            return True, f"Снимок файла создан: {snapshot_name}"
            
        except Exception as e:
            return False, f"Ошибка при создании снимка файла: {str(e)}"
            
    def restore_file_snapshot(self, snapshot_name):
        """Восстановление файла из снимка"""
        try:
            if snapshot_name not in self.file_snapshots:
                return False, "Снимок файла не найден"
                
            snapshot = self.file_snapshots[snapshot_name]
            original_path = snapshot['original_path']
            backup_path = snapshot['backup_path']
            
            if not os.path.exists(backup_path):
                return False, "Резервная копия не найдена"
                
            # Восстанавливаем файл
            shutil.copy2(backup_path, original_path)
            
            return True, f"Файл восстановлен из снимка: {snapshot_name}"
            
        except Exception as e:
            return False, f"Ошибка при восстановлении файла: {str(e)}"
            
    def create_registry_snapshot(self, registry_path, snapshot_name=None):
        """Создание снимка реестра"""
        try:
            if snapshot_name is None:
                snapshot_name = f"registry_{registry_path.replace('\\', '_')}_{int(time.time())}"
                
            # Определяем HKEY
            if registry_path.startswith('HKEY_CURRENT_USER'):
                hkey = winreg.HKEY_CURRENT_USER
                subkey = registry_path.replace('HKEY_CURRENT_USER\\', '')
            elif registry_path.startswith('HKEY_LOCAL_MACHINE'):
                hkey = winreg.HKEY_LOCAL_MACHINE
                subkey = registry_path.replace('HKEY_LOCAL_MACHINE\\', '')
            else:
                return False, "Неподдерживаемый раздел реестра"
                
            # Читаем все значения
            registry_data = {}
            try:
                with winreg.OpenKey(hkey, subkey, 0, winreg.KEY_READ) as key:
                    i = 0
                    while True:
                        try:
                            name, value, type_ = winreg.EnumValue(key, i)
                            registry_data[name] = {
                                'value': value,
                                'type': type_
                            }
                            i += 1
                        except WindowsError:
                            break
            except WindowsError:
                return False, "Не удалось открыть раздел реестра"
                
            # Сохраняем снимок
            snapshot_data = {
                'registry_path': registry_path,
                'hkey': str(hkey),
                'subkey': subkey,
                'values': registry_data,
                'snapshot_time': time.time(),
                'snapshot_name': snapshot_name
            }
            
            snapshot_file = os.path.join(self.snapshots_dir, f"{snapshot_name}.json")
            with open(snapshot_file, 'w', encoding='utf-8') as f:
                json.dump(snapshot_data, f, indent=2, ensure_ascii=False)
                
            self.registry_snapshots[snapshot_name] = snapshot_data
            
            return True, f"Снимок реестра создан: {snapshot_name}"
            
        except Exception as e:
            return False, f"Ошибка при создании снимка реестра: {str(e)}"
            
    def restore_registry_snapshot(self, snapshot_name):
        """Восстановление реестра из снимка"""
        try:
            if snapshot_name not in self.registry_snapshots:
                return False, "Снимок реестра не найден"
                
            snapshot = self.registry_snapshots[snapshot_name]
            registry_path = snapshot['registry_path']
            values = snapshot['values']
            
            # Определяем HKEY
            if registry_path.startswith('HKEY_CURRENT_USER'):
                hkey = winreg.HKEY_CURRENT_USER
                subkey = snapshot['subkey']
            elif registry_path.startswith('HKEY_LOCAL_MACHINE'):
                hkey = winreg.HKEY_LOCAL_MACHINE
                subkey = snapshot['subkey']
            else:
                return False, "Неподдерживаемый раздел реестра"
                
            # Восстанавливаем значения
            with winreg.OpenKey(hkey, subkey, 0, winreg.KEY_WRITE) as key:
                for name, data in values.items():
                    winreg.SetValueEx(key, name, 0, data['type'], data['value'])
                    
            return True, f"Реестр восстановлен из снимка: {snapshot_name}"
            
        except Exception as e:
            return False, f"Ошибка при восстановлении реестра: {str(e)}"
            
    def create_service_snapshot(self, service_name, snapshot_name=None):
        """Создание снимка службы"""
        try:
            if snapshot_name is None:
                snapshot_name = f"service_{service_name}_{int(time.time())}"
                
            # Получаем информацию о службе
            service_info = win32serviceutil.QueryService(service_name)
            
            snapshot_data = {
                'service_name': service_name,
                'display_name': service_info['DisplayName'],
                'service_type': service_info['ServiceType'],
                'start_type': service_info['StartType'],
                'error_control': service_info['ErrorControl'],
                'binary_path_name': service_info['BinaryPathName'],
                'load_order_group': service_info['LoadOrderGroup'],
                'dependencies': service_info['Dependencies'],
                'account_name': service_info['AccountName'],
                'snapshot_time': time.time(),
                'snapshot_name': snapshot_name
            }
            
            # Сохраняем снимок
            snapshot_file = os.path.join(self.snapshots_dir, f"{snapshot_name}.json")
            with open(snapshot_file, 'w', encoding='utf-8') as f:
                json.dump(snapshot_data, f, indent=2, ensure_ascii=False)
                
            self.service_snapshots[snapshot_name] = snapshot_data
            
            return True, f"Снимок службы создан: {snapshot_name}"
            
        except Exception as e:
            return False, f"Ошибка при создании снимка службы: {str(e)}"
            
    def restore_service_snapshot(self, snapshot_name):
        """Восстановление службы из снимка"""
        try:
            if snapshot_name not in self.service_snapshots:
                return False, "Снимок службы не найден"
                
            snapshot = self.service_snapshots[snapshot_name]
            service_name = snapshot['service_name']
            
            # Останавливаем службу если запущена
            try:
                win32serviceutil.StopService(service_name)
            except:
                pass
                
            # Восстанавливаем конфигурацию
            win32serviceutil.ChangeServiceConfig(
                service_name,
                snapshot['service_type'],
                snapshot['start_type'],
                snapshot['error_control'],
                snapshot['binary_path_name'],
                snapshot['load_order_group'],
                snapshot['dependencies'],
                None,
                snapshot['account_name']
            )
            
            return True, f"Служба восстановлена из снимка: {snapshot_name}"
            
        except Exception as e:
            return False, f"Ошибка при восстановлении службы: {str(e)}"
            
    def force_kill_process_tree(self, pid):
        """Принудительное завершение дерева процессов"""
        try:
            process = psutil.Process(pid)
            
            # Получаем всех потомков
            children = process.children(recursive=True)
            
            # Завершаем потомков
            for child in children:
                try:
                    child.kill()
                except:
                    pass
                    
            # Завершаем основной процесс
            process.kill()
            
            return True, f"Дерево процессов завершено: {len(children) + 1} процессов"
            
        except Exception as e:
            return False, f"Ошибка при завершении дерева процессов: {str(e)}"
            
    def remove_file_permanently(self, file_path):
        """Постоянное удаление файла (перезапись)"""
        try:
            if not os.path.exists(file_path):
                return False, "Файл не найден"
                
            # Перезаписываем файл нулями
            file_size = os.path.getsize(file_path)
            with open(file_path, 'wb') as f:
                f.write(b'\x00' * file_size)
                f.flush()
                os.fsync(f.fileno())
                
            # Удаляем файл
            os.remove(file_path)
            
            return True, f"Файл удален навсегда: {file_path}"
            
        except Exception as e:
            return False, f"Ошибка при удалении файла: {str(e)}"
            
    def block_process_network(self, pid):
        """Блокировка сетевого доступа процесса"""
        try:
            process = psutil.Process(pid)
            exe_path = process.exe()
            
            # Создаем правило в Windows Firewall
            rule_name = f"Block_{os.path.basename(exe_path)}_{pid}"
            
            cmd = [
                'netsh', 'advfirewall', 'firewall', 'add', 'rule',
                f'name="{rule_name}"',
                'dir=out',
                'action=block',
                f'program="{exe_path}"',
                'enable=yes'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                return True, f"Сетевой доступ заблокирован для процесса {pid}"
            else:
                return False, f"Ошибка при блокировке: {result.stderr}"
                
        except Exception as e:
            return False, f"Ошибка при блокировке сети: {str(e)}"
            
    def unblock_process_network(self, pid):
        """Разблокировка сетевого доступа процесса"""
        try:
            process = psutil.Process(pid)
            exe_path = process.exe()
            
            rule_name = f"Block_{os.path.basename(exe_path)}_{pid}"
            
            cmd = [
                'netsh', 'advfirewall', 'firewall', 'delete', 'rule',
                f'name="{rule_name}"'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                return True, f"Сетевой доступ разблокирован для процесса {pid}"
            else:
                return False, f"Ошибка при разблокировке: {result.stderr}"
                
        except Exception as e:
            return False, f"Ошибка при разблокировке сети: {str(e)}"
            
    def quarantine_process_files(self, pid):
        """Карантин всех файлов процесса"""
        try:
            process = psutil.Process(pid)
            exe_path = process.exe()
            
            if not exe_path or not os.path.exists(exe_path):
                return False, "Исполняемый файл не найден"
                
            # Создаем карантин
            quarantine_dir = os.path.join(self.snapshots_dir, 'quarantine')
            os.makedirs(quarantine_dir, exist_ok=True)
            
            # Перемещаем файл в карантин
            filename = os.path.basename(exe_path)
            quarantine_path = os.path.join(quarantine_dir, f"quarantined_{int(time.time())}_{filename}")
            
            shutil.move(exe_path, quarantine_path)
            
            # Создаем метаданные
            metadata = {
                'original_path': exe_path,
                'quarantine_path': quarantine_path,
                'pid': pid,
                'process_name': process.name(),
                'quarantine_time': time.time()
            }
            
            metadata_file = quarantine_path + '.meta'
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
                
            return True, f"Файлы процесса помещены в карантин: {quarantine_path}"
            
        except Exception as e:
            return False, f"Ошибка при карантине: {str(e)}"
            
    def restore_quarantined_process(self, quarantine_path):
        """Восстановление процесса из карантина"""
        try:
            metadata_file = quarantine_path + '.meta'
            
            if not os.path.exists(metadata_file):
                return False, "Метаданные карантина не найдены"
                
            with open(metadata_file, 'r', encoding='utf-8') as f:
                metadata = json.load(f)
                
            original_path = metadata['original_path']
            
            # Восстанавливаем файл
            shutil.move(quarantine_path, original_path)
            
            # Удаляем метаданные
            os.remove(metadata_file)
            
            return True, f"Процесс восстановлен из карантина: {original_path}"
            
        except Exception as e:
            return False, f"Ошибка при восстановлении из карантина: {str(e)}"
            
    def get_all_snapshots(self):
        """Получение всех снимков"""
        return {
            'processes': self.process_snapshots,
            'files': self.file_snapshots,
            'registry': self.registry_snapshots,
            'services': self.service_snapshots
        }
        
    def delete_snapshot(self, snapshot_name, snapshot_type):
        """Удаление снимка"""
        try:
            if snapshot_type == 'process':
                if snapshot_name in self.process_snapshots:
                    del self.process_snapshots[snapshot_name]
            elif snapshot_type == 'file':
                if snapshot_name in self.file_snapshots:
                    snapshot = self.file_snapshots[snapshot_name]
                    if os.path.exists(snapshot['backup_path']):
                        os.remove(snapshot['backup_path'])
                    del self.file_snapshots[snapshot_name]
            elif snapshot_type == 'registry':
                if snapshot_name in self.registry_snapshots:
                    del self.registry_snapshots[snapshot_name]
            elif snapshot_type == 'service':
                if snapshot_name in self.service_snapshots:
                    del self.service_snapshots[snapshot_name]
                    
            # Удаляем файл снимка
            snapshot_file = os.path.join(self.snapshots_dir, f"{snapshot_name}.json")
            if os.path.exists(snapshot_file):
                os.remove(snapshot_file)
                
            return True, f"Снимок удален: {snapshot_name}"
            
        except Exception as e:
            return False, f"Ошибка при удалении снимка: {str(e)}"
            
    # Вспомогательные методы
    def _get_process_connections(self, process):
        """Получение сетевых соединений процесса"""
        try:
            connections = process.connections()
            return [{
                'family': conn.family,
                'type': conn.type,
                'laddr': f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else None,
                'raddr': f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else None,
                'status': conn.status
            } for conn in connections]
        except:
            return []
            
    def _get_process_files(self, process):
        """Получение открытых файлов процесса"""
        try:
            files = process.open_files()
            return [{'path': file.path, 'fd': file.fd} for file in files]
        except:
            return []
            
    def _get_file_hash(self, file_path):
        """Получение хеша файла"""
        if not file_path or not os.path.exists(file_path):
            return None
        try:
            with open(file_path, 'rb') as f:
                return hashlib.sha256(f.read()).hexdigest()
        except:
            return None
            
    def _check_file_signature(self, file_path):
        """Проверка цифровой подписи файла"""
        if not file_path or not os.path.exists(file_path):
            return {'signed': False, 'publisher': 'Unknown', 'trusted': False}
        try:
            cmd = ['powershell', '-Command', f'Get-AuthenticodeSignature "{file_path}" | ConvertTo-Json']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            if result.returncode == 0 and result.stdout.strip():
                signature_info = json.loads(result.stdout)
                status = signature_info.get('Status', 0)
                if status == 0:
                    publisher = signature_info.get('SignerCertificate', {}).get('Subject', 'Unknown Publisher')
                    return {'signed': True, 'publisher': publisher, 'trusted': True}
                else:
                    return {'signed': False, 'publisher': 'Not signed', 'trusted': False}
            else:
                return {'signed': False, 'publisher': 'Unknown', 'trusted': False}
        except Exception as e:
            return {'signed': False, 'publisher': 'Error', 'trusted': False, 'error': str(e)}
            
    def _get_parent_info(self, process):
        """Получение информации о родительском процессе"""
        try:
            parent = process.parent()
            if parent:
                return {'pid': parent.pid, 'name': parent.name(), 'exe': parent.exe()}
            return None
        except:
            return None
            
    def _get_children_info(self, process):
        """Получение информации о дочерних процессах"""
        try:
            children = process.children()
            return [{'pid': child.pid, 'name': child.name(), 'exe': child.exe()} for child in children]
        except:
            return []

# Пример использования
if __name__ == "__main__":
    tools = AdvancedVirusRemoval()
    
    print("🔧 Продвинутые инструменты удаления вирусов")
    
    # Создание снимка процесса
    success, message = tools.create_process_snapshot(1, "system_process_backup")
    print(f"Снимок процесса: {message}")
    
    # Создание снимка файла
    success, message = tools.create_file_snapshot("C:\\Windows\\System32\\notepad.exe", "notepad_backup")
    print(f"Снимок файла: {message}")
    
    # Получение всех снимков
    snapshots = tools.get_all_snapshots()
    print(f"Всего снимков: {len(snapshots['processes']) + len(snapshots['files']) + len(snapshots['registry']) + len(snapshots['services'])}")
