import os
import psutil
import win32api
import win32con
import win32process
import win32file
import win32service
import win32serviceutil
import subprocess
import threading
import time
import json
import hashlib
import shutil
from pathlib import Path
import ctypes
from ctypes import wintypes
import wmi

class EmergencyTools:
    """Экстренные инструменты для борьбы с вирусами"""
    
    def __init__(self):
        self.wmi = wmi.WMI()
        self.quarantine_dir = "quarantine"
        self.ensure_quarantine_dir()
        
    def ensure_quarantine_dir(self):
        """Создание карантинной папки"""
        if not os.path.exists(self.quarantine_dir):
            os.makedirs(self.quarantine_dir)
    
    def emergency_kill_suspicious_processes(self):
        """Экстренное завершение подозрительных процессов"""
        killed_processes = []
        
        # Список подозрительных процессов
        suspicious_processes = [
            'svchost.exe', 'lsass.exe', 'csrss.exe', 'winlogon.exe',
            'explorer.exe', 'rundll32.exe', 'regsvr32.exe', 'wscript.exe',
            'cscript.exe', 'powershell.exe', 'cmd.exe', 'conhost.exe'
        ]
        
        for proc in psutil.process_iter(['pid', 'name', 'exe']):
            try:
                proc_info = proc.as_dict(attrs=['pid', 'name', 'exe'])
                proc_name = proc_info['name'].lower()
                exe_path = proc_info['exe']
                
                # Проверка подозрительных процессов
                if proc_name in suspicious_processes:
                    # Дополнительная проверка пути
                    if exe_path and self.is_suspicious_path(exe_path):
                        try:
                            proc.kill()
                            killed_processes.append({
                                'pid': proc_info['pid'],
                                'name': proc_info['name'],
                                'exe': exe_path,
                                'reason': 'Подозрительный путь'
                            })
                        except:
                            pass
                
                # Проверка процессов в подозрительных папках
                elif exe_path and self.is_suspicious_path(exe_path):
                    try:
                        proc.kill()
                        killed_processes.append({
                            'pid': proc_info['pid'],
                            'name': proc_info['name'],
                            'exe': exe_path,
                            'reason': 'Подозрительная папка'
                        })
                    except:
                        pass
                        
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        
        return killed_processes
    
    def is_suspicious_path(self, path):
        """Проверка подозрительности пути"""
        if not path:
            return False
            
        path_lower = path.lower()
        suspicious_patterns = [
            'temp', 'appdata', 'users', 'downloads', 'desktop',
            'recycler', 'prefetch', 'windows.old', 'programdata',
            'local settings', 'application data'
        ]
        
        for pattern in suspicious_patterns:
            if pattern in path_lower:
                return True
        
        return False
    
    def quarantine_suspicious_file(self, file_path):
        """Помещение подозрительного файла в карантин"""
        if not os.path.exists(file_path):
            return False
        
        try:
            # Создание уникального имени в карантине
            file_name = os.path.basename(file_path)
            file_hash = self.calculate_file_hash(file_path)
            quarantine_name = f"{file_hash}_{file_name}"
            quarantine_path = os.path.join(self.quarantine_dir, quarantine_name)
            
            # Перемещение файла в карантин
            shutil.move(file_path, quarantine_path)
            
            # Создание метаданных карантина
            quarantine_info = {
                'original_path': file_path,
                'quarantine_path': quarantine_path,
                'file_hash': file_hash,
                'quarantine_date': time.strftime("%Y-%m-%d %H:%M:%S"),
                'file_size': os.path.getsize(quarantine_path)
            }
            
            # Сохранение метаданных
            metadata_file = quarantine_path + ".meta"
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(quarantine_info, f, ensure_ascii=False, indent=2)
            
            return True
        except:
            return False
    
    def restore_from_quarantine(self, quarantine_path):
        """Восстановление файла из карантина"""
        try:
            metadata_file = quarantine_path + ".meta"
            if not os.path.exists(metadata_file):
                return False
            
            # Чтение метаданных
            with open(metadata_file, 'r', encoding='utf-8') as f:
                metadata = json.load(f)
            
            original_path = metadata['original_path']
            
            # Восстановление файла
            shutil.move(quarantine_path, original_path)
            
            # Удаление метаданных
            os.remove(metadata_file)
            
            return True
        except:
            return False
    
    def calculate_file_hash(self, file_path):
        """Вычисление хеша файла"""
        try:
            with open(file_path, 'rb') as f:
                return hashlib.sha256(f.read()).hexdigest()
        except:
            return None
    
    def emergency_cleanup_temp_files(self):
        """Экстренная очистка временных файлов"""
        cleaned_files = []
        temp_dirs = [
            os.environ.get('TEMP'),
            os.environ.get('TMP'),
            os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Temp'),
            os.path.join(os.environ.get('APPDATA', ''), 'Temp')
        ]
        
        for temp_dir in temp_dirs:
            if temp_dir and os.path.exists(temp_dir):
                try:
                    for root, dirs, files in os.walk(temp_dir):
                        for file in files:
                            file_path = os.path.join(root, file)
                            try:
                                # Проверка подозрительных расширений
                                if self.is_suspicious_extension(file):
                                    os.remove(file_path)
                                    cleaned_files.append(file_path)
                            except:
                                pass
                except:
                    pass
        
        return cleaned_files
    
    def is_suspicious_extension(self, filename):
        """Проверка подозрительного расширения"""
        suspicious_extensions = [
            '.exe', '.dll', '.bat', '.cmd', '.scr', '.pif',
            '.com', '.vbs', '.js', '.jar', '.msi', '.reg'
        ]
        
        file_ext = os.path.splitext(filename)[1].lower()
        return file_ext in suspicious_extensions
    
    def disable_suspicious_services(self):
        """Отключение подозрительных служб"""
        disabled_services = []
        
        try:
            for service in self.wmi.Win32_Service():
                service_name = service.Name
                service_path = service.PathName
                
                # Проверка подозрительных служб
                if service_path and self.is_suspicious_path(service_path):
                    try:
                        win32serviceutil.StopService(service_name)
                        win32serviceutil.ChangeServiceConfig(
                            service_name, win32service.SERVICE_NO_CHANGE,
                            win32service.SERVICE_DISABLED
                        )
                        disabled_services.append({
                            'name': service_name,
                            'path': service_path,
                            'reason': 'Подозрительный путь'
                        })
                    except:
                        pass
        except:
            pass
        
        return disabled_services
    
    def emergency_network_isolation(self):
        """Экстренная изоляция сети"""
        try:
            # Отключение сетевых адаптеров через PowerShell
            cmd = 'powershell -Command "Get-NetAdapter | Disable-NetAdapter -Confirm:$false"'
            subprocess.run(cmd, shell=True, capture_output=True)
            return True
        except:
            return False
    
    def restore_network_connections(self):
        """Восстановление сетевых соединений"""
        try:
            # Включение сетевых адаптеров через PowerShell
            cmd = 'powershell -Command "Get-NetAdapter | Enable-NetAdapter -Confirm:$false"'
            subprocess.run(cmd, shell=True, capture_output=True)
            return True
        except:
            return False
    
    def emergency_system_restore(self):
        """Экстренное восстановление системы"""
        try:
            # Создание точки восстановления
            cmd = 'powershell -Command "Checkpoint-Computer -Description \'Emergency Restore Point - FastUnlocker\' -RestorePointType \'MODIFY_SETTINGS\'"'
            subprocess.run(cmd, shell=True, capture_output=True)
            return True
        except:
            return False
    
    def force_delete_file(self, file_path):
        """Принудительное удаление файла"""
        try:
            # Попытка удаления через cmd с правами администратора
            cmd = f'cmd /c del /f /q "{file_path}"'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            return result.returncode == 0
        except:
            return False
    
    def force_delete_directory(self, dir_path):
        """Принудительное удаление папки"""
        try:
            # Попытка удаления через cmd с правами администратора
            cmd = f'cmd /c rmdir /s /q "{dir_path}"'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            return result.returncode == 0
        except:
            return False
    
    def take_ownership_and_delete(self, file_path):
        """Получение владения и удаление файла"""
        try:
            # Получение владения
            cmd1 = f'takeown /f "{file_path}" /r /d y'
            subprocess.run(cmd1, shell=True, capture_output=True)
            
            # Предоставление полных прав
            cmd2 = f'icacls "{file_path}" /grant Everyone:F /t'
            subprocess.run(cmd2, shell=True, capture_output=True)
            
            # Удаление файла
            return self.force_delete_file(file_path)
        except:
            return False
    
    def emergency_process_monitoring(self, duration=300):
        """Экстренный мониторинг процессов"""
        monitoring_data = []
        start_time = time.time()
        
        def monitor_processes():
            while time.time() - start_time < duration:
                try:
                    for proc in psutil.process_iter(['pid', 'name', 'exe', 'cpu_percent', 'memory_percent']):
                        try:
                            proc_info = proc.as_dict(attrs=['pid', 'name', 'exe', 'cpu_percent', 'memory_percent'])
                            
                            # Проверка подозрительной активности
                            if (proc_info['cpu_percent'] > 80 or 
                                proc_info['memory_percent'] > 80 or
                                self.is_suspicious_path(proc_info.get('exe', ''))):
                                
                                monitoring_data.append({
                                    'timestamp': time.strftime("%Y-%m-%d %H:%M:%S"),
                                    'pid': proc_info['pid'],
                                    'name': proc_info['name'],
                                    'exe': proc_info['exe'],
                                    'cpu_percent': proc_info['cpu_percent'],
                                    'memory_percent': proc_info['memory_percent'],
                                    'suspicious': True
                                })
                        except:
                            continue
                    
                    time.sleep(5)  # Проверка каждые 5 секунд
                except:
                    break
        
        # Запуск мониторинга в отдельном потоке
        monitor_thread = threading.Thread(target=monitor_processes)
        monitor_thread.daemon = True
        monitor_thread.start()
        
        return monitoring_data
    
    def emergency_system_scan(self):
        """Экстренное сканирование системы"""
        scan_results = {
            'suspicious_processes': [],
            'suspicious_files': [],
            'suspicious_services': [],
            'network_connections': [],
            'startup_items': []
        }
        
        # Сканирование процессов
        for proc in psutil.process_iter(['pid', 'name', 'exe']):
            try:
                proc_info = proc.as_dict(attrs=['pid', 'name', 'exe'])
                if self.is_suspicious_path(proc_info.get('exe', '')):
                    scan_results['suspicious_processes'].append(proc_info)
            except:
                continue
        
        # Сканирование файлов в подозрительных папках
        suspicious_dirs = [
            os.environ.get('TEMP'),
            os.environ.get('TMP'),
            os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Temp'),
            os.path.join(os.environ.get('APPDATA', ''), 'Temp')
        ]
        
        for dir_path in suspicious_dirs:
            if dir_path and os.path.exists(dir_path):
                try:
                    for root, dirs, files in os.walk(dir_path):
                        for file in files:
                            if self.is_suspicious_extension(file):
                                file_path = os.path.join(root, file)
                                scan_results['suspicious_files'].append({
                                    'path': file_path,
                                    'size': os.path.getsize(file_path),
                                    'modified': time.ctime(os.path.getmtime(file_path))
                                })
                except:
                    pass
        
        # Сканирование служб
        try:
            for service in self.wmi.Win32_Service():
                if service.PathName and self.is_suspicious_path(service.PathName):
                    scan_results['suspicious_services'].append({
                        'name': service.Name,
                        'display_name': service.DisplayName,
                        'path': service.PathName,
                        'state': service.State
                    })
        except:
            pass
        
        # Сканирование сетевых соединений
        for proc in psutil.process_iter(['pid', 'name', 'connections']):
            try:
                proc_info = proc.as_dict(attrs=['pid', 'name', 'connections'])
                connections = proc_info.get('connections', [])
                for conn in connections:
                    if conn.raddr:
                        scan_results['network_connections'].append({
                            'pid': proc_info['pid'],
                            'name': proc_info['name'],
                            'remote_address': f"{conn.raddr.ip}:{conn.raddr.port}",
                            'status': conn.status
                        })
            except:
                continue
        
        return scan_results
    
    def emergency_response_plan(self):
        """План экстренного реагирования"""
        response_actions = []
        
        # 1. Завершение подозрительных процессов
        killed = self.emergency_kill_suspicious_processes()
        if killed:
            response_actions.append({
                'action': 'kill_suspicious_processes',
                'result': f"Завершено {len(killed)} подозрительных процессов",
                'details': killed
            })
        
        # 2. Очистка временных файлов
        cleaned = self.emergency_cleanup_temp_files()
        if cleaned:
            response_actions.append({
                'action': 'cleanup_temp_files',
                'result': f"Очищено {len(cleaned)} временных файлов",
                'details': cleaned
            })
        
        # 3. Отключение подозрительных служб
        disabled = self.disable_suspicious_services()
        if disabled:
            response_actions.append({
                'action': 'disable_suspicious_services',
                'result': f"Отключено {len(disabled)} подозрительных служб",
                'details': disabled
            })
        
        # 4. Сканирование системы
        scan_results = self.emergency_system_scan()
        response_actions.append({
            'action': 'system_scan',
            'result': 'Сканирование системы завершено',
            'details': scan_results
        })
        
        return response_actions
