import os
import psutil
import win32file
import win32api
import win32con
import win32process
import ctypes
import subprocess
import threading
import time
from pathlib import Path

class AdvancedFileOperations:
    """Класс для расширенных операций с файлами"""
    
    @staticmethod
    def force_delete_file(file_path):
        """Принудительное удаление файла"""
        try:
            # Попытка удаления через cmd с правами администратора
            cmd = f'cmd /c del /f /q "{file_path}"'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            return result.returncode == 0
        except:
            return False
    
    @staticmethod
    def force_delete_directory(dir_path):
        """Принудительное удаление папки"""
        try:
            # Попытка удаления через cmd с правами администратора
            cmd = f'cmd /c rmdir /s /q "{dir_path}"'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            return result.returncode == 0
        except:
            return False
    
    @staticmethod
    def take_ownership(file_path):
        """Получение владения файлом"""
        try:
            # Использование takeown для получения владения
            cmd = f'takeown /f "{file_path}" /r /d y'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            return result.returncode == 0
        except:
            return False
    
    @staticmethod
    def grant_full_permissions(file_path):
        """Предоставление полных прав на файл"""
        try:
            # Использование icacls для предоставления полных прав
            cmd = f'icacls "{file_path}" /grant Everyone:F /t'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            return result.returncode == 0
        except:
            return False
    
    @staticmethod
    def unlock_file_handle(file_path):
        """Разблокировка файла через handle.exe (если доступен)"""
        try:
            # Поиск handle.exe в системных папках
            handle_paths = [
                r"C:\Windows\System32\handle.exe",
                r"C:\Sysinternals\handle.exe",
                "handle.exe"
            ]
            
            handle_exe = None
            for path in handle_paths:
                if os.path.exists(path):
                    handle_exe = path
                    break
            
            if handle_exe:
                # Получение списка процессов, использующих файл
                cmd = f'"{handle_exe}" "{file_path}"'
                result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
                
                if result.returncode == 0:
                    # Анализ вывода и завершение процессов
                    lines = result.stdout.split('\n')
                    for line in lines:
                        if 'pid:' in line.lower():
                            try:
                                pid = int(line.split('pid:')[1].split()[0])
                                proc = psutil.Process(pid)
                                proc.terminate()
                                time.sleep(0.1)
                            except:
                                continue
                    return True
            return False
        except:
            return False

class ProcessManager:
    """Класс для управления процессами"""
    
    @staticmethod
    def get_processes_using_file(file_path):
        """Получение списка процессов, использующих файл"""
        processes = []
        abs_path = os.path.abspath(file_path)
        
        for proc in psutil.process_iter(['pid', 'name', 'exe', 'open_files', 'cmdline']):
            try:
                # Проверка открытых файлов
                if proc.info['open_files']:
                    for file_info in proc.info['open_files']:
                        if abs_path.lower() in file_info.path.lower():
                            processes.append(proc.info)
                            break
                
                # Проверка командной строки
                if proc.info['cmdline']:
                    cmdline = ' '.join(proc.info['cmdline']).lower()
                    if abs_path.lower() in cmdline:
                        processes.append(proc.info)
                        
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        
        return processes
    
    @staticmethod
    def kill_process_tree_safe(pid):
        """Безопасное завершение дерева процессов"""
        try:
            proc = psutil.Process(pid)
            
            # Получение всех дочерних процессов
            children = proc.children(recursive=True)
            
            # Завершение дочерних процессов
            for child in children:
                try:
                    child.terminate()
                except:
                    pass
            
            # Ожидание завершения дочерних процессов
            gone, alive = psutil.wait_procs(children, timeout=3)
            
            # Принудительное завершение оставшихся процессов
            for p in alive:
                try:
                    p.kill()
                except:
                    pass
            
            # Завершение основного процесса
            proc.terminate()
            proc.wait(timeout=3)
            
            return True
        except:
            return False
    
    @staticmethod
    def suspend_process(pid):
        """Приостановка процесса"""
        try:
            proc = psutil.Process(pid)
            proc.suspend()
            return True
        except:
            return False
    
    @staticmethod
    def resume_process(pid):
        """Возобновление процесса"""
        try:
            proc = psutil.Process(pid)
            proc.resume()
            return True
        except:
            return False

class FileAttributes:
    """Класс для работы с атрибутами файлов"""
    
    @staticmethod
    def get_file_attributes(file_path):
        """Получение атрибутов файла"""
        try:
            attrs = win32file.GetFileAttributes(file_path)
            return attrs
        except:
            return None
    
    @staticmethod
    def set_file_attributes(file_path, attributes):
        """Установка атрибутов файла"""
        try:
            win32file.SetFileAttributes(file_path, attributes)
            return True
        except:
            return False
    
    @staticmethod
    def clear_all_attributes(file_path):
        """Очистка всех атрибутов файла"""
        try:
            win32file.SetFileAttributes(file_path, win32file.FILE_ATTRIBUTE_NORMAL)
            return True
        except:
            return False
    
    @staticmethod
    def set_readonly(file_path, readonly=True):
        """Установка атрибута только для чтения"""
        try:
            current_attrs = win32file.GetFileAttributes(file_path)
            if readonly:
                new_attrs = current_attrs | win32file.FILE_ATTRIBUTE_READONLY
            else:
                new_attrs = current_attrs & ~win32file.FILE_ATTRIBUTE_READONLY
            win32file.SetFileAttributes(file_path, new_attrs)
            return True
        except:
            return False
    
    @staticmethod
    def set_hidden(file_path, hidden=True):
        """Установка атрибута скрытый"""
        try:
            current_attrs = win32file.GetFileAttributes(file_path)
            if hidden:
                new_attrs = current_attrs | win32file.FILE_ATTRIBUTE_HIDDEN
            else:
                new_attrs = current_attrs & ~win32file.FILE_ATTRIBUTE_HIDDEN
            win32file.SetFileAttributes(file_path, new_attrs)
            return True
        except:
            return False

class SystemUtils:
    """Класс системных утилит"""
    
    @staticmethod
    def is_admin():
        """Проверка прав администратора"""
        try:
            return ctypes.windll.shell32.IsUserAnAdmin()
        except:
            return False
    
    @staticmethod
    def restart_as_admin():
        """Перезапуск с правами администратора"""
        try:
            if not SystemUtils.is_admin():
                ctypes.windll.shell32.ShellExecuteW(
                    None, "runas", sys.executable, " ".join(sys.argv), None, 1
                )
                return True
            return False
        except:
            return False
    
    @staticmethod
    def get_file_size(file_path):
        """Получение размера файла"""
        try:
            return os.path.getsize(file_path)
        except:
            return 0
    
    @staticmethod
    def get_file_info(file_path):
        """Получение информации о файле"""
        try:
            stat = os.stat(file_path)
            return {
                'size': stat.st_size,
                'created': stat.st_ctime,
                'modified': stat.st_mtime,
                'accessed': stat.st_atime,
                'attributes': stat.st_file_attributes
            }
        except:
            return None
    
    @staticmethod
    def is_file_locked(file_path):
        """Проверка, заблокирован ли файл"""
        try:
            with open(file_path, 'r+b') as f:
                return False
        except:
            return True

# Импорт sys для функции restart_as_admin
import sys
