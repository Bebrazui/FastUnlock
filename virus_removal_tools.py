#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Профессиональные инструменты для удаления вирусов
"""

import os
import subprocess
import winreg
import psutil
import time
import hashlib
import json
import win32api
import win32con
import win32security
import win32file
import win32process
from pathlib import Path

class VirusRemovalTools:
    def __init__(self):
        self.suspicious_patterns = [
            'svhost', 'svchostt', 'lsasss', 'csrsss', 'winlogonn',
            'explorerr', 'taskmgrr', 'cmd.exe', 'powershelll',
            'calc.exe', 'notepad.exe', 'mspaint.exe'
        ]
        
        self.suspicious_paths = [
            'temp', 'appdata', 'downloads', 'desktop', 'documents',
            'recent', 'startup', 'roaming'
        ]
        
        self.known_malware_hashes = {
            # Примеры известных хешей вредоносных программ
            'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855': 'Empty file',
            # Добавьте больше известных хешей
        }
        
    def scan_for_suspicious_processes(self):
        """Сканирование подозрительных процессов"""
        suspicious = []
        
        for proc in psutil.process_iter(['pid', 'name', 'exe', 'cmdline', 'cpu_percent']):
            try:
                proc_info = proc.info
                name = proc_info['name'].lower()
                exe = proc_info['exe'].lower() if proc_info['exe'] else ""
                cmdline = ' '.join(proc_info['cmdline']).lower() if proc_info['cmdline'] else ""
                
                # Проверяем подозрительные имена
                for pattern in self.suspicious_patterns:
                    if pattern in name:
                        suspicious.append({
                            'pid': proc_info['pid'],
                            'name': proc_info['name'],
                            'exe': proc_info['exe'],
                            'reason': f'Подозрительное имя: {pattern}',
                            'risk_level': 'High',
                            'cpu_percent': proc_info['cpu_percent']
                        })
                        break
                
                # Проверяем подозрительные пути
                for path in self.suspicious_paths:
                    if path in exe:
                        suspicious.append({
                            'pid': proc_info['pid'],
                            'name': proc_info['name'],
                            'exe': proc_info['exe'],
                            'reason': f'Подозрительный путь: {path}',
                            'risk_level': 'Medium',
                            'cpu_percent': proc_info['cpu_percent']
                        })
                        break
                
                # Проверяем высокое потребление CPU (только если очень высокое)
                if proc_info['cpu_percent'] > 80:
                    suspicious.append({
                        'pid': proc_info['pid'],
                        'name': proc_info['name'],
                        'exe': proc_info['exe'],
                        'reason': f'Очень высокое потребление CPU: {proc_info["cpu_percent"]}%',
                        'risk_level': 'Medium',
                        'cpu_percent': proc_info['cpu_percent']
                    })
                    
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
                
        return suspicious
        
    def scan_registry_for_malware(self):
        """Сканирование реестра на вредоносные записи"""
        malware_entries = []
        
        registry_locations = [
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run"),
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\RunOnce"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\RunOnce"),
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Policies\Explorer\Run"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Policies\Explorer\Run")
        ]
        
        for hkey, subkey in registry_locations:
            try:
                with winreg.OpenKey(hkey, subkey, 0, winreg.KEY_READ) as key:
                    i = 0
                    while True:
                        try:
                            name, value, type_ = winreg.EnumValue(key, i)
                            
                            # Декодируем значения
                            name = name if isinstance(name, str) else name.decode('utf-8', errors='ignore')
                            value = value if isinstance(value, str) else value.decode('utf-8', errors='ignore')
                            
                            # Анализируем значение
                            analysis = self._analyze_registry_value(name, value)
                            if analysis['suspicious']:
                                malware_entries.append({
                                    'location': f"{hkey}\\{subkey}",
                                    'name': name,
                                    'value': value,
                                    'reason': analysis['reason'],
                                    'risk_level': analysis['risk_level']
                                })
                                
                            i += 1
                        except WindowsError:
                            break
            except WindowsError:
                continue
                
        return malware_entries
        
    def _analyze_registry_value(self, name, value):
        """Анализ значения реестра"""
        suspicious = False
        reason = ""
        risk_level = "Low"
        
        # Проверяем подозрительные имена
        for pattern in self.suspicious_patterns:
            if pattern in name.lower():
                suspicious = True
                reason = f"Подозрительное имя: {pattern}"
                risk_level = "High"
                break
                
        # Проверяем подозрительные пути
        for path in self.suspicious_paths:
            if path in value.lower():
                suspicious = True
                reason = f"Подозрительный путь: {path}"
                risk_level = "Medium"
                break
                
        # Проверяем на закодированные строки
        if 'powershell' in value.lower() and ('-enc' in value.lower() or '-encodedcommand' in value.lower()):
            suspicious = True
            reason = "Закодированная PowerShell команда"
            risk_level = "High"
            
        return {
            'suspicious': suspicious,
            'reason': reason,
            'risk_level': risk_level
        }
        
    def scan_file_system_for_malware(self):
        """Сканирование файловой системы на вредоносные файлы"""
        malware_files = []
        
        suspicious_extensions = ['.exe', '.dll', '.bat', '.cmd', '.ps1', '.vbs', '.js']
        suspicious_dirs = [
            os.environ.get('TEMP', ''),
            os.environ.get('TMP', ''),
            os.path.join(os.environ.get('APPDATA', ''), 'Roaming'),
            os.path.join(os.environ.get('USERPROFILE', ''), 'Downloads'),
            os.path.join(os.environ.get('USERPROFILE', ''), 'Desktop')
        ]
        
        for directory in suspicious_dirs:
            if os.path.exists(directory):
                for root, dirs, files in os.walk(directory):
                    for file in files:
                        file_path = os.path.join(root, file)
                        
                        # Проверяем расширение
                        if any(file.lower().endswith(ext) for ext in suspicious_extensions):
                            try:
                                # Проверяем подозрительные имена
                                suspicious_name = any(pattern in file.lower() for pattern in self.suspicious_patterns)
                                
                                # Проверяем цифровую подпись
                                signature_info = self.check_digital_signature(file_path)
                                
                                if suspicious_name or not signature_info['signed']:
                                    malware_files.append({
                                        'path': file_path,
                                        'name': file,
                                        'size': os.path.getsize(file_path),
                                        'reason': 'Подозрительное имя' if suspicious_name else 'Нет цифровой подписи',
                                        'risk_level': 'High' if suspicious_name else 'Medium',
                                        'signature': signature_info
                                    })
                                    
                            except (OSError, PermissionError):
                                continue
                                
        return malware_files
        
    def check_digital_signature(self, file_path):
        """Проверка цифровой подписи файла"""
        try:
            cmd = ['powershell', '-Command', f'Get-AuthenticodeSignature "{file_path}" | ConvertTo-Json']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0 and result.stdout.strip():
                signature_info = json.loads(result.stdout)
                status = signature_info.get('Status', 0)
                
                if status == 0:
                    publisher = signature_info.get('SignerCertificate', {}).get('Subject', 'Unknown Publisher')
                    return {
                        'signed': True,
                        'publisher': publisher,
                        'trusted': True,
                        'status': status
                    }
                else:
                    return {
                        'signed': False,
                        'publisher': 'Not signed',
                        'trusted': False,
                        'status': status
                    }
            else:
                return {
                    'signed': False,
                    'publisher': 'Unknown',
                    'trusted': False,
                    'status': -1
                }
        except Exception as e:
            return {
                'signed': False,
                'publisher': 'Error',
                'trusted': False,
                'error': str(e)
            }
            
    def analyze_process_permissions(self, pid):
        """Анализ разрешений процесса"""
        try:
            process = psutil.Process(pid)
            exe_path = process.exe()
            
            if not exe_path or not os.path.exists(exe_path):
                return {'error': 'Файл процесса не найден'}
                
            # Получаем информацию о файле
            file_info = win32api.GetFileVersionInfo(exe_path, "\\")
            ms = file_info['FileVersionMS']
            ls = file_info['FileVersionLS']
            version = f"{win32api.HIWORD(ms)}.{win32api.LOWORD(ms)}.{win32api.HIWORD(ls)}.{win32api.LOWORD(ls)}"
            
            # Получаем информацию о безопасности
            security_info = win32security.GetFileSecurity(exe_path, win32security.OWNER_SECURITY_INFORMATION)
            owner_sid = security_info.GetSecurityDescriptorOwner()
            owner_name, domain, type_ = win32security.LookupAccountSid(None, owner_sid)
            
            # Анализируем разрешения
            permissions = self._get_file_permissions(exe_path)
            
            # Проверяем сетевые соединения
            connections = []
            try:
                for conn in process.connections():
                    connections.append({
                        'family': str(conn.family),
                        'type': str(conn.type),
                        'local': f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else None,
                        'remote': f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else None,
                        'status': conn.status
                    })
            except:
                pass
                
            # Проверяем открытые файлы
            open_files = []
            try:
                for file in process.open_files():
                    open_files.append({
                        'path': file.path,
                        'fd': file.fd
                    })
            except:
                pass
                
            return {
                'pid': pid,
                'name': process.name(),
                'exe': exe_path,
                'version': version,
                'owner': f"{domain}\\{owner_name}",
                'permissions': permissions,
                'connections': connections,
                'open_files': open_files,
                'cpu_percent': process.cpu_percent(),
                'memory_percent': process.memory_percent(),
                'create_time': process.create_time(),
                'num_threads': process.num_threads(),
                'num_handles': process.num_handles()
            }
            
        except Exception as e:
            return {'error': str(e)}
            
    def _get_file_permissions(self, file_path):
        """Получение разрешений файла"""
        try:
            security_info = win32security.GetFileSecurity(file_path, win32security.DACL_SECURITY_INFORMATION)
            dacl = security_info.GetSecurityDescriptorDacl()
            
            permissions = []
            for i in range(dacl.GetAceCount()):
                ace = dacl.GetAce(i)
                sid = ace[2]
                mask = ace[1]
                
                try:
                    name, domain, type_ = win32security.LookupAccountSid(None, sid)
                    permissions.append({
                        'user': f"{domain}\\{name}",
                        'permissions': self._decode_permissions(mask)
                    })
                except:
                    permissions.append({
                        'user': str(sid),
                        'permissions': self._decode_permissions(mask)
                    })
                    
            return permissions
        except:
            return []
            
    def _decode_permissions(self, mask):
        """Декодирование разрешений"""
        permissions = []
        
        if mask & win32file.FILE_READ_DATA:
            permissions.append("Чтение")
        if mask & win32file.FILE_WRITE_DATA:
            permissions.append("Запись")
        if mask & win32file.FILE_APPEND_DATA:
            permissions.append("Добавление")
        if mask & win32file.FILE_READ_EA:
            permissions.append("Чтение атрибутов")
        if mask & win32file.FILE_WRITE_EA:
            permissions.append("Запись атрибутов")
        if mask & win32file.FILE_EXECUTE:
            permissions.append("Выполнение")
        if mask & win32file.FILE_DELETE_CHILD:
            permissions.append("Удаление")
        if mask & win32file.FILE_READ_ATTRIBUTES:
            permissions.append("Чтение атрибутов файла")
        if mask & win32file.FILE_WRITE_ATTRIBUTES:
            permissions.append("Запись атрибутов файла")
        if mask & win32file.DELETE:
            permissions.append("Удаление")
        if mask & win32file.READ_CONTROL:
            permissions.append("Чтение контроля доступа")
        if mask & win32file.WRITE_DAC:
            permissions.append("Изменение контроля доступа")
        if mask & win32file.WRITE_OWNER:
            permissions.append("Изменение владельца")
        if mask & win32file.SYNCHRONIZE:
            permissions.append("Синхронизация")
            
        return permissions
        
    def monitor_installation(self, setup_path):
        """Мониторинг установки программы"""
        try:
            # Создаем временную папку для мониторинга
            monitor_dir = os.path.join(os.environ.get('TEMP', ''), 'FastUnlocker_Monitor')
            os.makedirs(monitor_dir, exist_ok=True)
            
            # Создаем отчет
            report = {
                'setup_path': setup_path,
                'start_time': time.time(),
                'files_created': [],
                'registry_changes': [],
                'processes_started': [],
                'network_connections': [],
                'permissions_requested': []
            }
            
            # Запускаем установку в отдельном процессе
            process = subprocess.Popen([setup_path], 
                                     stdout=subprocess.PIPE, 
                                     stderr=subprocess.PIPE,
                                     shell=True)
            
            # Мониторим процесс
            start_time = time.time()
            while process.poll() is None and (time.time() - start_time) < 300:  # 5 минут максимум
                try:
                    # Получаем информацию о процессе
                    proc_info = psutil.Process(process.pid)
                    
                    # Проверяем сетевые соединения
                    for conn in proc_info.connections():
                        report['network_connections'].append({
                            'time': time.time(),
                            'family': str(conn.family),
                            'type': str(conn.type),
                            'local': f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else None,
                            'remote': f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else None
                        })
                        
                    # Проверяем открытые файлы
                    for file in proc_info.open_files():
                        if file.path not in [f['path'] for f in report['files_created']]:
                            report['files_created'].append({
                                'time': time.time(),
                                'path': file.path,
                                'action': 'opened'
                            })
                            
                    time.sleep(0.1)
                    
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    break
                    
            # Ждем завершения
            process.wait()
            
            # Анализируем результат
            report['end_time'] = time.time()
            report['duration'] = report['end_time'] - report['start_time']
            report['exit_code'] = process.returncode
            
            # Сохраняем отчет
            report_file = os.path.join(monitor_dir, f"installation_report_{int(time.time())}.json")
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
                
            return True, f"Мониторинг завершен. Отчет: {report_file}"
            
        except Exception as e:
            return False, f"Ошибка мониторинга: {str(e)}"
            
    def quarantine_file(self, file_path):
        """Карантин файла"""
        try:
            if not os.path.exists(file_path):
                return False, "Файл не найден"
                
            # Создаем карантин
            quarantine_dir = os.path.join(os.environ.get('TEMP', ''), 'FastUnlocker_Quarantine')
            os.makedirs(quarantine_dir, exist_ok=True)
            
            # Перемещаем файл в карантин
            filename = os.path.basename(file_path)
            quarantine_path = os.path.join(quarantine_dir, f"quarantined_{int(time.time())}_{filename}")
            
            import shutil
            shutil.move(file_path, quarantine_path)
            
            # Создаем метаданные
            metadata = {
                'original_path': file_path,
                'quarantine_path': quarantine_path,
                'quarantine_time': time.time(),
                'file_size': os.path.getsize(quarantine_path),
                'file_hash': self._get_file_hash(quarantine_path)
            }
            
            metadata_file = quarantine_path + '.meta'
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
                
            return True, f"Файл помещен в карантин: {quarantine_path}"
            
        except Exception as e:
            return False, f"Ошибка карантина: {str(e)}"
            
    def restore_quarantined_file(self, quarantine_path):
        """Восстановление файла из карантина"""
        try:
            metadata_path = quarantine_path + '.meta'
            
            if os.path.exists(metadata_path):
                with open(metadata_path, 'r') as f:
                    metadata = json.load(f)
                    
                original_path = metadata['original_path']
                
                # Восстанавливаем файл
                os.rename(quarantine_path, original_path)
                
                # Удаляем метаданные
                os.remove(metadata_path)
                
                return True, f"Файл восстановлен: {original_path}"
            else:
                return False, "Метаданные карантина не найдены"
                
        except Exception as e:
            return False, f"Ошибка при восстановлении: {str(e)}"
            
    def clean_system_artifacts(self):
        """Очистка системных артефактов"""
        cleaned_items = []
        
        # Очистка временных файлов
        temp_dirs = [
            os.environ.get('TEMP', ''),
            os.environ.get('TMP', ''),
            os.path.join(os.environ.get('WINDIR', ''), 'Temp')
        ]
        
        for temp_dir in temp_dirs:
            if os.path.exists(temp_dir):
                for root, dirs, files in os.walk(temp_dir):
                    for file in files:
                        try:
                            file_path = os.path.join(root, file)
                            if os.path.exists(file_path):
                                os.remove(file_path)
                                cleaned_items.append(file_path)
                        except:
                            continue
                            
        # Очистка кэша браузеров
        browser_cache_dirs = [
            os.path.join(os.environ.get('APPDATA', ''), 'Google', 'Chrome', 'User Data', 'Default', 'Cache'),
            os.path.join(os.environ.get('APPDATA', ''), 'Mozilla', 'Firefox', 'Profiles'),
            os.path.join(os.environ.get('APPDATA', ''), 'Microsoft', 'Edge', 'User Data', 'Default', 'Cache')
        ]
        
        for cache_dir in browser_cache_dirs:
            if os.path.exists(cache_dir):
                try:
                    import shutil
                    shutil.rmtree(cache_dir)
                    cleaned_items.append(cache_dir)
                except:
                    continue
                    
        return cleaned_items
        
    def remove_malware_registry_entries(self, entries):
        """Удаление вредоносных записей реестра"""
        removed_entries = []
        
        for entry in entries:
            try:
                location_parts = entry['location'].split('\\')
                hkey_name = location_parts[0]
                subkey = '\\'.join(location_parts[1:])
                
                # Определяем HKEY
                if 'HKEY_CURRENT_USER' in hkey_name:
                    hkey = winreg.HKEY_CURRENT_USER
                elif 'HKEY_LOCAL_MACHINE' in hkey_name:
                    hkey = winreg.HKEY_LOCAL_MACHINE
                else:
                    continue
                    
                # Удаляем запись
                with winreg.OpenKey(hkey, subkey, 0, winreg.KEY_WRITE) as key:
                    winreg.DeleteValue(key, entry['name'])
                    removed_entries.append(entry)
                    
            except WindowsError:
                continue
                
        return removed_entries
        
    def get_system_health_report(self):
        """Получение отчета о состоянии системы"""
        try:
            report = {
                'timestamp': time.time(),
                'system_info': {
                    'platform': os.name,
                    'cpu_count': psutil.cpu_count(),
                    'memory_total': psutil.virtual_memory().total,
                    'memory_available': psutil.virtual_memory().available,
                    'disk_usage': psutil.disk_usage('/').percent if os.name == 'posix' else psutil.disk_usage('C:\\').percent
                },
                'processes': {
                    'total': len(psutil.pids()),
                    'suspicious': len(self.scan_for_suspicious_processes())
                },
                'registry': {
                    'malware_entries': len(self.scan_registry_for_malware())
                },
                'files': {
                    'malware_files': len(self.scan_file_system_for_malware())
                },
                'network': {
                    'connections': len(psutil.net_connections())
                }
            }
            
            return report
            
        except Exception as e:
            return {'error': str(e)}
            
    def _get_file_hash(self, file_path):
        """Получение хеша файла"""
        try:
            with open(file_path, 'rb') as f:
                return hashlib.sha256(f.read()).hexdigest()
        except:
            return None

# Пример использования
if __name__ == "__main__":
    tools = VirusRemovalTools()
    
    print("🔧 Профессиональные инструменты удаления вирусов")
    
    # Сканирование процессов
    suspicious = tools.scan_for_suspicious_processes()
    print(f"Найдено подозрительных процессов: {len(suspicious)}")
    
    # Анализ процесса
    if suspicious:
        analysis = tools.analyze_process_permissions(suspicious[0]['pid'])
        print(f"Анализ процесса: {analysis}")
