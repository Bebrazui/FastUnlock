import os
import psutil
import win32api
import win32con
import win32process
import win32security
import win32file
import win32service
import win32serviceutil
import wmi
import time
import json
import hashlib
import requests
import pefile
import yara
from pathlib import Path
from collections import defaultdict
import threading
import subprocess
import ctypes
from ctypes import wintypes

class ProcessTreeManager:
    """Расширенный менеджер процессов с древовидной структурой"""
    
    def __init__(self):
        self.wmi = wmi.WMI()
        self.process_cache = {}
        self.service_cache = {}
        
    def get_process_tree(self):
        """Получение полного дерева процессов"""
        processes = {}
        parent_child_map = defaultdict(list)
        
        # Получение всех процессов
        for proc in psutil.process_iter(['pid', 'ppid', 'name', 'exe', 'cmdline', 'create_time', 'status']):
            try:
                proc_info = proc.as_dict(attrs=[
                    'pid', 'ppid', 'name', 'exe', 'cmdline', 'create_time', 'status',
                    'cpu_percent', 'memory_percent', 'memory_info', 'num_threads',
                    'connections', 'open_files', 'environ'
                ])
                
                # Добавление дополнительной информации
                proc_info['metadata'] = self.get_process_metadata(proc.pid)
                proc_info['services'] = self.get_process_services(proc.pid)
                proc_info['signature'] = self.get_file_signature(proc_info['exe'])
                proc_info['dependencies'] = self.get_process_dependencies(proc_info['exe'])
                proc_info['network_connections'] = self.get_network_connections(proc.pid)
                proc_info['file_handles'] = self.get_file_handles(proc.pid)
                
                processes[proc.pid] = proc_info
                parent_child_map[proc.ppid].append(proc.pid)
                
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        
        # Построение дерева
        tree = self.build_process_tree(processes, parent_child_map)
        return tree
    
    def build_process_tree(self, processes, parent_child_map):
        """Построение древовидной структуры процессов"""
        def build_node(pid):
            if pid not in processes:
                return None
                
            node = processes[pid].copy()
            children = []
            
            for child_pid in parent_child_map.get(pid, []):
                child_node = build_node(child_pid)
                if child_node:
                    children.append(child_node)
            
            node['children'] = children
            return node
        
        # Находим корневые процессы (без родителей или с родителем 0)
        root_processes = []
        for pid in processes:
            if pid not in parent_child_map or not parent_child_map[pid]:
                root_node = build_node(pid)
                if root_node:
                    root_processes.append(root_node)
        
        return root_processes
    
    def get_process_metadata(self, pid):
        """Получение метаданных процесса"""
        try:
            proc = psutil.Process(pid)
            metadata = {
                'username': proc.username(),
                'create_time': proc.create_time(),
                'cpu_times': proc.cpu_times()._asdict(),
                'memory_info': proc.memory_info()._asdict(),
                'num_threads': proc.num_threads(),
                'num_handles': proc.num_handles(),
                'io_counters': proc.io_counters()._asdict() if proc.io_counters() else None,
                'nice': proc.nice(),
                'ionice': proc.ionice() if hasattr(proc, 'ionice') else None,
                'cwd': proc.cwd(),
                'environ': dict(proc.environ()),
                'terminal': proc.terminal(),
                'uids': proc.uids() if hasattr(proc, 'uids') else None,
                'gids': proc.gids() if hasattr(proc, 'gids') else None,
                'status': proc.status(),
                'working_set': proc.memory_info().rss,
                'private_bytes': proc.memory_info().private,
                'shared_bytes': proc.memory_info().shared,
            }
            
            # Получение информации о приоритете
            try:
                handle = win32api.OpenProcess(win32con.PROCESS_QUERY_INFORMATION, False, pid)
                priority = win32process.GetPriorityClass(handle)
                metadata['priority'] = priority
                win32api.CloseHandle(handle)
            except:
                metadata['priority'] = None
            
            return metadata
        except:
            return {}
    
    def get_process_services(self, pid):
        """Получение служб, связанных с процессом"""
        services = []
        try:
            for service in self.wmi.Win32_Service():
                if service.ProcessId == pid:
                    services.append({
                        'name': service.Name,
                        'display_name': service.DisplayName,
                        'state': service.State,
                        'start_mode': service.StartMode,
                        'path': service.PathName,
                        'description': service.Description
                    })
        except:
            pass
        return services
    
    def get_file_signature(self, file_path):
        """Получение цифровой подписи файла"""
        if not file_path or not os.path.exists(file_path):
            return None
            
        try:
            # Проверка цифровой подписи через PowerShell
            cmd = f'powershell -Command "Get-AuthenticodeSignature \'{file_path}\' | ConvertTo-Json"'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            
            if result.returncode == 0:
                try:
                    signature_info = json.loads(result.stdout)
                    return {
                        'status': signature_info.get('Status'),
                        'status_message': signature_info.get('StatusMessage'),
                        'signer_certificate': signature_info.get('SignerCertificate', {}),
                        'time_stamper_certificate': signature_info.get('TimeStamperCertificate', {}),
                        'is_os_binary': signature_info.get('IsOSBinary', False)
                    }
                except:
                    pass
        except:
            pass
        
        return None
    
    def get_process_dependencies(self, file_path):
        """Получение зависимостей процесса"""
        if not file_path or not os.path.exists(file_path):
            return []
            
        dependencies = []
        try:
            pe = pefile.PE(file_path)
            
            # Получение импортов
            for entry in pe.DIRECTORY_ENTRY_IMPORT:
                dll_name = entry.dll.decode('utf-8', errors='ignore')
                imports = []
                for imp in entry.imports:
                    if imp.name:
                        imports.append(imp.name.decode('utf-8', errors='ignore'))
                dependencies.append({
                    'dll': dll_name,
                    'functions': imports
                })
            
            pe.close()
        except:
            pass
        
        return dependencies
    
    def get_network_connections(self, pid):
        """Получение сетевых соединений процесса"""
        connections = []
        try:
            proc = psutil.Process(pid)
            for conn in proc.connections():
                connections.append({
                    'family': conn.family,
                    'type': conn.type,
                    'local_address': f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else None,
                    'remote_address': f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else None,
                    'status': conn.status
                })
        except:
            pass
        return connections
    
    def get_file_handles(self, pid):
        """Получение открытых файлов процесса"""
        handles = []
        try:
            proc = psutil.Process(pid)
            for file in proc.open_files():
                handles.append({
                    'path': file.path,
                    'fd': file.fd
                })
        except:
            pass
        return handles
    
    def kill_process_tree_safe(self, pid, timeout=10):
        """Безопасное завершение дерева процессов с таймаутом"""
        try:
            proc = psutil.Process(pid)
            children = proc.children(recursive=True)
            
            # Завершение дочерних процессов
            for child in children:
                try:
                    child.terminate()
                except:
                    pass
            
            # Ожидание завершения
            gone, alive = psutil.wait_procs(children, timeout=timeout)
            
            # Принудительное завершение оставшихся
            for p in alive:
                try:
                    p.kill()
                except:
                    pass
            
            # Завершение основного процесса
            proc.terminate()
            proc.wait(timeout=timeout)
            
            return True
        except:
            return False
    
    def suspend_process_tree(self, pid):
        """Приостановка дерева процессов"""
        try:
            proc = psutil.Process(pid)
            children = proc.children(recursive=True)
            
            # Приостановка дочерних процессов
            for child in children:
                try:
                    child.suspend()
                except:
                    pass
            
            # Приостановка основного процесса
            proc.suspend()
            return True
        except:
            return False
    
    def resume_process_tree(self, pid):
        """Возобновление дерева процессов"""
        try:
            proc = psutil.Process(pid)
            children = proc.children(recursive=True)
            
            # Возобновление дочерних процессов
            for child in children:
                try:
                    child.resume()
                except:
                    pass
            
            # Возобновление основного процесса
            proc.resume()
            return True
        except:
            return False

class ServiceManager:
    """Менеджер служб Windows"""
    
    def __init__(self):
        self.wmi = wmi.WMI()
    
    def get_all_services(self):
        """Получение всех служб"""
        services = []
        try:
            for service in self.wmi.Win32_Service():
                services.append({
                    'name': service.Name,
                    'display_name': service.DisplayName,
                    'state': service.State,
                    'start_mode': service.StartMode,
                    'path': service.PathName,
                    'description': service.Description,
                    'process_id': service.ProcessId,
                    'start_name': service.StartName,
                    'service_type': service.ServiceType,
                    'error_control': service.ErrorControl
                })
        except:
            pass
        return services
    
    def start_service(self, service_name):
        """Запуск службы"""
        try:
            win32serviceutil.StartService(service_name)
            return True
        except:
            return False
    
    def stop_service(self, service_name):
        """Остановка службы"""
        try:
            win32serviceutil.StopService(service_name)
            return True
        except:
            return False
    
    def restart_service(self, service_name):
        """Перезапуск службы"""
        try:
            win32serviceutil.RestartService(service_name)
            return True
        except:
            return False

class SecurityAnalyzer:
    """Анализатор безопасности процессов"""
    
    def __init__(self):
        self.suspicious_patterns = [
            'temp', 'appdata', 'users', 'downloads', 'desktop',
            'system32', 'windows', 'program files'
        ]
        self.suspicious_names = [
            'svchost', 'lsass', 'csrss', 'winlogon', 'explorer',
            'chrome', 'firefox', 'edge', 'iexplore'
        ]
    
    def analyze_process_security(self, process_info):
        """Анализ безопасности процесса"""
        security_score = 100
        warnings = []
        
        # Проверка пути к исполняемому файлу
        exe_path = process_info.get('exe', '').lower()
        if exe_path:
            # Проверка подозрительных путей
            for pattern in self.suspicious_patterns:
                if pattern in exe_path:
                    security_score -= 10
                    warnings.append(f"Подозрительный путь: {pattern}")
            
            # Проверка отсутствия цифровой подписи
            signature = process_info.get('metadata', {}).get('signature')
            if not signature or signature.get('status') != 'Valid':
                security_score -= 20
                warnings.append("Отсутствует цифровая подпись")
        
        # Проверка сетевых соединений
        connections = process_info.get('network_connections', [])
        if connections:
            for conn in connections:
                if conn.get('remote_address'):
                    security_score -= 5
                    warnings.append(f"Сетевое соединение: {conn['remote_address']}")
        
        # Проверка приоритета процесса
        priority = process_info.get('metadata', {}).get('priority')
        if priority and priority > win32process.NORMAL_PRIORITY_CLASS:
            security_score -= 15
            warnings.append("Высокий приоритет процесса")
        
        return {
            'security_score': max(0, security_score),
            'warnings': warnings,
            'risk_level': 'High' if security_score < 50 else 'Medium' if security_score < 80 else 'Low'
        }
    
    def detect_suspicious_behavior(self, process_info):
        """Обнаружение подозрительного поведения"""
        behaviors = []
        
        # Проверка множественных экземпляров
        name = process_info.get('name', '')
        if name in self.suspicious_names:
            behaviors.append(f"Множественные экземпляры {name}")
        
        # Проверка высокого потребления ресурсов
        cpu_percent = process_info.get('cpu_percent', 0)
        memory_percent = process_info.get('memory_percent', 0)
        
        if cpu_percent > 80:
            behaviors.append(f"Высокое потребление CPU: {cpu_percent}%")
        
        if memory_percent > 80:
            behaviors.append(f"Высокое потребление памяти: {memory_percent}%")
        
        # Проверка открытых файлов
        open_files = process_info.get('file_handles', [])
        if len(open_files) > 100:
            behaviors.append(f"Много открытых файлов: {len(open_files)}")
        
        return behaviors

class ProcessLogger:
    """Расширенный логгер процессов"""
    
    def __init__(self, log_file="process_activity.log"):
        self.log_file = log_file
        self.log_lock = threading.Lock()
    
    def log_process_activity(self, action, process_info, details=None):
        """Логирование активности процессов"""
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        
        log_entry = {
            'timestamp': timestamp,
            'action': action,
            'pid': process_info.get('pid'),
            'name': process_info.get('name'),
            'exe': process_info.get('exe'),
            'details': details or {}
        }
        
        with self.log_lock:
            try:
                with open(self.log_file, 'a', encoding='utf-8') as f:
                    f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
            except:
                pass
    
    def get_recent_activity(self, hours=24):
        """Получение недавней активности"""
        activities = []
        cutoff_time = time.time() - (hours * 3600)
        
        try:
            with open(self.log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        activity = json.loads(line.strip())
                        if time.mktime(time.strptime(activity['timestamp'], "%Y-%m-%d %H:%M:%S")) > cutoff_time:
                            activities.append(activity)
                    except:
                        continue
        except:
            pass
        
        return activities
