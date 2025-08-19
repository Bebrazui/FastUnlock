#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Расширенный анализатор процессов
"""

import os
import psutil
import subprocess
import time
import hashlib
import json
import win32api
import win32con
import win32process
import win32security
from pathlib import Path

class ProcessAnalyzer:
    def __init__(self):
        self.process_cache = {}
        
    def get_detailed_process_info(self, pid):
        """Получение детальной информации о процессе"""
        try:
            process = psutil.Process(pid)
            
            # Основная информация
            basic_info = {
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
                'nice': process.nice(),
                'ionice': process.ionice(),
                'cpu_affinity': process.cpu_affinity(),
                'memory_maps': self._get_memory_maps(process),
                'connections': self._get_connections(process),
                'open_files': self._get_open_files(process),
                'environment': self._get_environment(process),
                'file_signature': self._check_file_signature(process.exe()),
                'file_hash': self._get_file_hash(process.exe()),
                'parent_process': self._get_parent_process(process),
                'child_processes': self._get_child_processes(process),
                'security_info': self._get_security_info(process),
                'performance_info': self._get_performance_info(process)
            }
            
            return basic_info
            
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return None
            
    def _get_memory_maps(self, process):
        """Получение карты памяти процесса"""
        try:
            return process.memory_maps()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return []
            
    def _get_connections(self, process):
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
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return []
            
    def _get_open_files(self, process):
        """Получение открытых файлов процесса"""
        try:
            files = process.open_files()
            return [{
                'path': file.path,
                'fd': file.fd
            } for file in files]
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return []
            
    def _get_environment(self, process):
        """Получение переменных окружения процесса"""
        try:
            return process.environ()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return {}
            
    def _check_file_signature(self, file_path):
        """Проверка цифровой подписи файла"""
        if not file_path or not os.path.exists(file_path):
            return {'signed': False, 'publisher': 'Unknown', 'trusted': False}
            
        try:
            cmd = [
                'powershell', '-Command',
                f'Get-AuthenticodeSignature "{file_path}" | ConvertTo-Json'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0 and result.stdout.strip():
                signature_info = json.loads(result.stdout)
                status = signature_info.get('Status', 0)
                
                if status == 0:  # Valid
                    publisher = signature_info.get('SignerCertificate', {}).get('Subject', 'Unknown Publisher')
                    return {
                        'signed': True,
                        'publisher': publisher,
                        'trusted': True
                    }
                else:
                    return {
                        'signed': False,
                        'publisher': 'Not signed',
                        'trusted': False
                    }
            else:
                return {
                    'signed': False,
                    'publisher': 'Unknown',
                    'trusted': False
                }
                
        except Exception as e:
            return {
                'signed': False,
                'publisher': 'Error',
                'trusted': False,
                'error': str(e)
            }
            
    def _get_file_hash(self, file_path):
        """Получение хеша файла"""
        if not file_path or not os.path.exists(file_path):
            return None
            
        try:
            with open(file_path, 'rb') as f:
                return hashlib.sha256(f.read()).hexdigest()
        except:
            return None
            
    def _get_parent_process(self, process):
        """Получение родительского процесса"""
        try:
            parent = process.parent()
            if parent:
                return {
                    'pid': parent.pid,
                    'name': parent.name(),
                    'exe': parent.exe()
                }
            return None
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return None
            
    def _get_child_processes(self, process):
        """Получение дочерних процессов"""
        try:
            children = process.children()
            return [{
                'pid': child.pid,
                'name': child.name(),
                'exe': child.exe()
            } for child in children]
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return []
            
    def _get_security_info(self, process):
        """Получение информации о безопасности процесса"""
        try:
            # Получаем токен процесса
            handle = win32api.OpenProcess(win32con.PROCESS_QUERY_INFORMATION, False, process.pid)
            token = win32security.OpenProcessToken(handle, win32con.TOKEN_QUERY)
            
            # Получаем информацию о токене
            token_info = win32security.GetTokenInformation(token, win32security.TokenUser)
            token_groups = win32security.GetTokenInformation(token, win32security.TokenGroups)
            token_privileges = win32security.GetTokenInformation(token, win32security.TokenPrivileges)
            
            win32api.CloseHandle(token)
            win32api.CloseHandle(handle)
            
            return {
                'user_sid': str(token_info['User']['Sid']),
                'groups': [str(group['Sid']) for group in token_groups['Groups']],
                'privileges': [priv['Luid'] for priv in token_privileges['Privileges']]
            }
            
        except Exception as e:
            return {
                'error': str(e)
            }
            
    def _get_performance_info(self, process):
        """Получение информации о производительности процесса"""
        try:
            # Получаем счетчики производительности
            cpu_times = process.cpu_times()
            io_counters = process.io_counters()
            
            return {
                'cpu_times': {
                    'user': cpu_times.user,
                    'system': cpu_times.system,
                    'children_user': cpu_times.children_user,
                    'children_system': cpu_times.children_system
                },
                'io_counters': {
                    'read_count': io_counters.read_count,
                    'write_count': io_counters.write_count,
                    'read_bytes': io_counters.read_bytes,
                    'write_bytes': io_counters.write_bytes
                }
            }
            
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return {}
            
    def analyze_process_tree(self, root_pid=None):
        """Анализ дерева процессов"""
        if root_pid is None:
            root_pid = 1  # System process
            
        tree = {}
        
        def build_tree(pid, level=0):
            if level > 10:  # Ограничиваем глубину
                return None
                
            try:
                process = psutil.Process(pid)
                children = process.children()
                
                node = {
                    'pid': pid,
                    'name': process.name(),
                    'exe': process.exe(),
                    'cpu_percent': process.cpu_percent(),
                    'memory_percent': process.memory_percent(),
                    'children': []
                }
                
                for child in children:
                    child_node = build_tree(child.pid, level + 1)
                    if child_node:
                        node['children'].append(child_node)
                        
                return node
                
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                return None
                
        tree = build_tree(root_pid)
        return tree
        
    def find_process_by_file(self, file_path):
        """Поиск процессов, использующих файл"""
        processes = []
        
        for proc in psutil.process_iter(['pid', 'name', 'exe', 'open_files']):
            try:
                proc_info = proc.info
                
                # Проверяем исполняемый файл
                if proc_info['exe'] and file_path.lower() in proc_info['exe'].lower():
                    processes.append({
                        'pid': proc_info['pid'],
                        'name': proc_info['name'],
                        'exe': proc_info['exe'],
                        'type': 'executable'
                    })
                    
                # Проверяем открытые файлы
                try:
                    open_files = proc.open_files()
                    for file in open_files:
                        if file_path.lower() in file.path.lower():
                            processes.append({
                                'pid': proc_info['pid'],
                                'name': proc_info['name'],
                                'exe': proc_info['exe'],
                                'type': 'open_file',
                                'file_path': file.path
                            })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
                    
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
                
        return processes
        
    def get_process_statistics(self):
        """Получение статистики процессов"""
        stats = {
            'total_processes': 0,
            'running_processes': 0,
            'sleeping_processes': 0,
            'stopped_processes': 0,
            'zombie_processes': 0,
            'dead_processes': 0,
            'unknown_processes': 0,
            'cpu_usage': 0,
            'memory_usage': 0,
            'processes_by_status': {},
            'top_cpu_processes': [],
            'top_memory_processes': []
        }
        
        cpu_processes = []
        memory_processes = []
        
        for proc in psutil.process_iter(['pid', 'name', 'status', 'cpu_percent', 'memory_percent']):
            try:
                proc_info = proc.info
                stats['total_processes'] += 1
                
                # Статус процесса
                status = proc_info['status']
                if status not in stats['processes_by_status']:
                    stats['processes_by_status'][status] = 0
                stats['processes_by_status'][status] += 1
                
                # Подсчет по статусам
                if status == psutil.STATUS_RUNNING:
                    stats['running_processes'] += 1
                elif status == psutil.STATUS_SLEEPING:
                    stats['sleeping_processes'] += 1
                elif status == psutil.STATUS_STOPPED:
                    stats['stopped_processes'] += 1
                elif status == psutil.STATUS_ZOMBIE:
                    stats['zombie_processes'] += 1
                elif status == psutil.STATUS_DEAD:
                    stats['dead_processes'] += 1
                else:
                    stats['unknown_processes'] += 1
                    
                # CPU и память
                cpu_percent = proc_info['cpu_percent']
                memory_percent = proc_info['memory_percent']
                
                stats['cpu_usage'] += cpu_percent
                stats['memory_usage'] += memory_percent
                
                cpu_processes.append({
                    'pid': proc_info['pid'],
                    'name': proc_info['name'],
                    'cpu_percent': cpu_percent
                })
                
                memory_processes.append({
                    'pid': proc_info['pid'],
                    'name': proc_info['name'],
                    'memory_percent': memory_percent
                })
                
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
                
        # Топ процессы по CPU и памяти
        cpu_processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
        memory_processes.sort(key=lambda x: x['memory_percent'], reverse=True)
        
        stats['top_cpu_processes'] = cpu_processes[:10]
        stats['top_memory_processes'] = memory_processes[:10]
        
        return stats
        
    def export_process_report(self, filename=None):
        """Экспорт отчета о процессах"""
        if filename is None:
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            filename = f"process_report_{timestamp}.json"
            
        report = {
            'timestamp': time.time(),
            'statistics': self.get_process_statistics(),
            'process_tree': self.analyze_process_tree(),
            'detailed_processes': {}
        }
        
        # Получаем детальную информацию о топ процессах
        stats = report['statistics']
        top_pids = set()
        
        for proc in stats['top_cpu_processes'][:5]:
            top_pids.add(proc['pid'])
            
        for proc in stats['top_memory_processes'][:5]:
            top_pids.add(proc['pid'])
            
        for pid in top_pids:
            detailed_info = self.get_detailed_process_info(pid)
            if detailed_info:
                report['detailed_processes'][pid] = detailed_info
                
        # Сохраняем отчет
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
            
        return filename

# Пример использования
if __name__ == "__main__":
    analyzer = ProcessAnalyzer()
    
    print("🔍 Анализ процессов...")
    
    # Статистика
    stats = analyzer.get_process_statistics()
    print(f"Всего процессов: {stats['total_processes']}")
    print(f"Запущенных: {stats['running_processes']}")
    print(f"Спящих: {stats['sleeping_processes']}")
    print(f"Использование CPU: {stats['cpu_usage']:.1f}%")
    print(f"Использование памяти: {stats['memory_usage']:.1f}%")
    
    # Топ процессы по CPU
    print("\n🔥 Топ процессов по CPU:")
    for i, proc in enumerate(stats['top_cpu_processes'][:5], 1):
        print(f"  {i}. {proc['name']} (PID: {proc['pid']}) - {proc['cpu_percent']:.1f}%")
        
    # Топ процессы по памяти
    print("\n💾 Топ процессов по памяти:")
    for i, proc in enumerate(stats['top_memory_processes'][:5], 1):
        print(f"  {i}. {proc['name']} (PID: {proc['pid']}) - {proc['memory_percent']:.1f}%")
        
    # Детальная информация о первом процессе
    if stats['top_cpu_processes']:
        first_pid = stats['top_cpu_processes'][0]['pid']
        detailed_info = analyzer.get_detailed_process_info(first_pid)
        
        if detailed_info:
            print(f"\n📋 Детальная информация о процессе {first_pid}:")
            print(f"  Имя: {detailed_info['name']}")
            print(f"  Путь: {detailed_info['exe']}")
            print(f"  Подпись: {'Да' if detailed_info['file_signature']['signed'] else 'Нет'}")
            print(f"  Издатель: {detailed_info['file_signature']['publisher']}")
            print(f"  Сетевых соединений: {len(detailed_info['connections'])}")
            print(f"  Открытых файлов: {len(detailed_info['open_files'])}")
            
    # Экспорт отчета
    report_file = analyzer.export_process_report()
    print(f"\n📄 Отчет сохранен: {report_file}")
