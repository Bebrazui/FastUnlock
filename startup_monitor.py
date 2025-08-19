#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Модуль для мониторинга автозапуска
"""

import os
import winreg
import subprocess
import json
import time
from pathlib import Path

class StartupMonitor:
    def __init__(self):
        self.suspicious_names = [
            'svhost', 'svchost', 'lsass', 'csrss', 'smss',
            'winlogon', 'services', 'spoolsv', 'explorer',
            'calc', 'notepad', 'cmd', 'powershell'
        ]
        
    def get_all_startup_items(self):
        """Получение всех элементов автозапуска"""
        startup_items = []
        
        # Реестр автозапуска
        registry_items = self._get_registry_startup()
        startup_items.extend(registry_items)
        
        # Планировщик задач
        task_scheduler_items = self._get_task_scheduler_startup()
        startup_items.extend(task_scheduler_items)
        
        # Папка автозапуска
        folder_items = self._get_startup_folder_items()
        startup_items.extend(folder_items)
        
        return startup_items
        
    def _get_registry_startup(self):
        """Получение автозапуска из реестра"""
        items = []
        
        # Ключи реестра для автозапуска
        registry_keys = [
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run"),
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\RunOnce"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\RunOnce"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\RunServices"),
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved\Run"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved\Run"),
        ]
        
        for hkey, subkey in registry_keys:
            try:
                with winreg.OpenKey(hkey, subkey, 0, winreg.KEY_READ) as key:
                    i = 0
                    while True:
                        try:
                            name, value, type_ = winreg.EnumValue(key, i)
                            
                            # Анализируем значение
                            analysis = self._analyze_startup_value(name, value, "Registry")
                            
                            items.append({
                                'name': name if isinstance(name, str) else name.decode('utf-8', errors='ignore'),
                                'value': value if isinstance(value, str) else value.decode('utf-8', errors='ignore'),
                                'type': 'Registry',
                                'location': f"{hkey}\\{subkey}",
                                'enabled': True,
                                'suspicious': analysis['suspicious'],
                                'indicators': analysis['indicators'],
                                'file_path': analysis['file_path'],
                                'description': analysis['description']
                            })
                            
                            i += 1
                        except WindowsError:
                            break
            except WindowsError:
                continue
                
        return items
        
    def _get_task_scheduler_startup(self):
        """Получение автозапуска из планировщика задач"""
        items = []
        
        try:
            # Используем PowerShell для получения задач автозапуска
            cmd = [
                'powershell', '-Command',
                'Get-ScheduledTask | Where-Object {$_.Triggers.TriggerType -eq "AtStartup" -or $_.Triggers.TriggerType -eq "AtLogOn"} | Select-Object TaskName, TaskPath, State, @{Name="Action";Expression={$_.Actions.Execute}} | ConvertTo-Json'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0 and result.stdout.strip():
                try:
                    tasks = json.loads(result.stdout)
                    if isinstance(tasks, list):
                        for task in tasks:
                            analysis = self._analyze_startup_value(
                                task.get('TaskName', ''),
                                task.get('Action', ''),
                                "Task Scheduler"
                            )
                            
                            items.append({
                                'name': task.get('TaskName', ''),
                                'value': task.get('Action', ''),
                                'type': 'Task Scheduler',
                                'location': task.get('TaskPath', ''),
                                'enabled': task.get('State', '') == 'Ready',
                                'suspicious': analysis['suspicious'],
                                'indicators': analysis['indicators'],
                                'file_path': analysis['file_path'],
                                'description': analysis['description']
                            })
                except json.JSONDecodeError:
                    pass
                    
        except Exception as e:
            print(f"Ошибка при получении задач планировщика: {e}")
            
        return items
        
    def _get_startup_folder_items(self):
        """Получение элементов из папки автозапуска"""
        items = []
        
        # Пути к папкам автозапуска
        startup_folders = [
            os.path.join(os.environ.get('APPDATA', ''), r'Microsoft\Windows\Start Menu\Programs\Startup'),
            os.path.join(os.environ.get('PROGRAMDATA', ''), r'Microsoft\Windows\Start Menu\Programs\Startup'),
        ]
        
        for folder in startup_folders:
            if os.path.exists(folder):
                try:
                    for item in os.listdir(folder):
                        item_path = os.path.join(folder, item)
                        
                        if os.path.isfile(item_path):
                            analysis = self._analyze_startup_value(
                                item,
                                item_path,
                                "Startup Folder"
                            )
                            
                            items.append({
                                'name': item,
                                'value': item_path,
                                'type': 'Startup Folder',
                                'location': folder,
                                'enabled': True,
                                'suspicious': analysis['suspicious'],
                                'indicators': analysis['indicators'],
                                'file_path': analysis['file_path'],
                                'description': analysis['description']
                            })
                except Exception as e:
                    print(f"Ошибка при чтении папки {folder}: {e}")
                    
        return items
        
    def _analyze_startup_value(self, name, value, source_type):
        """Анализ значения автозапуска"""
        indicators = []
        file_path = ""
        description = ""
        
        # Извлекаем путь к файлу из значения
        if source_type == "Registry":
            # Реестр может содержать команды с параметрами
            if isinstance(value, bytes):
                value = value.decode('utf-8', errors='ignore')
            parts = value.split()
            if parts:
                file_path = parts[0].strip('"')
        else:
            file_path = value
            
        # Проверяем подозрительность
        if file_path:
            # Проверяем путь
            file_path_lower = file_path.lower()
            suspicious_paths = ['temp', 'appdata', 'downloads', 'desktop']
            for path in suspicious_paths:
                if path in file_path_lower:
                    indicators.append(f"Запускается из {path}")
                    break
                    
            # Проверяем имя файла
            file_name = os.path.basename(file_path).lower()
            for suspicious in self.suspicious_names:
                if suspicious in file_name and file_name != suspicious:
                    indicators.append(f"Похоже на {suspicious}")
                    break
                    
            # Проверяем существование файла
            if not os.path.exists(file_path):
                indicators.append("Файл не найден")
                
            # Проверяем расширение
            if not file_name.endswith(('.exe', '.bat', '.cmd', '.vbs', '.ps1')):
                indicators.append("Необычное расширение")
                
        # Проверяем имя в реестре
        name_lower = name.lower()
        for suspicious in self.suspicious_names:
            if suspicious in name_lower and name_lower != suspicious:
                indicators.append(f"Подозрительное имя: {name}")
                break
                
        # Формируем описание
        if source_type == "Registry":
            description = f"Реестр: {name}"
        elif source_type == "Task Scheduler":
            description = f"Планировщик: {name}"
        else:
            description = f"Папка: {name}"
            
        return {
            'suspicious': len(indicators) > 0,
            'indicators': indicators,
            'file_path': file_path,
            'description': description
        }
        
    def disable_startup_item(self, item):
        """Отключение элемента автозапуска"""
        try:
            if item['type'] == 'Registry':
                return self._disable_registry_startup(item)
            elif item['type'] == 'Task Scheduler':
                return self._disable_task_scheduler_startup(item)
            elif item['type'] == 'Startup Folder':
                return self._disable_startup_folder_item(item)
            else:
                return False, "Неизвестный тип автозапуска"
                
        except Exception as e:
            return False, f"Ошибка при отключении: {str(e)}"
            
    def _disable_registry_startup(self, item):
        """Отключение автозапуска в реестре"""
        try:
            # Определяем ключ реестра
            if "HKEY_CURRENT_USER" in item['location']:
                hkey = winreg.HKEY_CURRENT_USER
            else:
                hkey = winreg.HKEY_LOCAL_MACHINE
                
            # Извлекаем подключ
            subkey = item['location'].split('\\', 1)[1]
            
            # Удаляем значение
            with winreg.OpenKey(hkey, subkey, 0, winreg.KEY_WRITE) as key:
                winreg.DeleteValue(key, item['name'])
                
            return True, "Элемент автозапуска отключен"
            
        except Exception as e:
            return False, f"Ошибка при отключении в реестре: {str(e)}"
            
    def _disable_task_scheduler_startup(self, item):
        """Отключение задачи в планировщике"""
        try:
            cmd = [
                'powershell', '-Command',
                f'Disable-ScheduledTask -TaskName "{item["name"]}" -Confirm:$false'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                return True, "Задача планировщика отключена"
            else:
                return False, f"Ошибка при отключении задачи: {result.stderr}"
                
        except Exception as e:
            return False, f"Ошибка при отключении задачи: {str(e)}"
            
    def _disable_startup_folder_item(self, item):
        """Отключение элемента из папки автозапуска"""
        try:
            # Переименовываем файл, добавляя .disabled
            old_path = item['value']
            new_path = old_path + '.disabled'
            
            if os.path.exists(old_path):
                os.rename(old_path, new_path)
                return True, "Файл переименован и отключен"
            else:
                return False, "Файл не найден"
                
        except Exception as e:
            return False, f"Ошибка при отключении файла: {str(e)}"
            
    def delete_startup_item(self, item):
        """Удаление элемента автозапуска"""
        try:
            if item['type'] == 'Registry':
                return self._delete_registry_startup(item)
            elif item['type'] == 'Task Scheduler':
                return self._delete_task_scheduler_startup(item)
            elif item['type'] == 'Startup Folder':
                return self._delete_startup_folder_item(item)
            else:
                return False, "Неизвестный тип автозапуска"
                
        except Exception as e:
            return False, f"Ошибка при удалении: {str(e)}"
            
    def _delete_registry_startup(self, item):
        """Удаление автозапуска из реестра"""
        try:
            # Определяем ключ реестра
            if "HKEY_CURRENT_USER" in item['location']:
                hkey = winreg.HKEY_CURRENT_USER
            else:
                hkey = winreg.HKEY_LOCAL_MACHINE
                
            # Извлекаем подключ
            subkey = item['location'].split('\\', 1)[1]
            
            # Удаляем значение
            with winreg.OpenKey(hkey, subkey, 0, winreg.KEY_WRITE) as key:
                winreg.DeleteValue(key, item['name'])
                
            return True, "Элемент автозапуска удален из реестра"
            
        except Exception as e:
            return False, f"Ошибка при удалении из реестра: {str(e)}"
            
    def _delete_task_scheduler_startup(self, item):
        """Удаление задачи из планировщика"""
        try:
            cmd = [
                'powershell', '-Command',
                f'Unregister-ScheduledTask -TaskName "{item["name"]}" -Confirm:$false'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                return True, "Задача планировщика удалена"
            else:
                return False, f"Ошибка при удалении задачи: {result.stderr}"
                
        except Exception as e:
            return False, f"Ошибка при удалении задачи: {str(e)}"
            
    def _delete_startup_folder_item(self, item):
        """Удаление файла из папки автозапуска"""
        try:
            file_path = item['value']
            
            if os.path.exists(file_path):
                os.remove(file_path)
                return True, "Файл удален из папки автозапуска"
            else:
                return False, "Файл не найден"
                
        except Exception as e:
            return False, f"Ошибка при удалении файла: {str(e)}"
            
    def get_suspicious_startup_items(self):
        """Получение подозрительных элементов автозапуска"""
        all_items = self.get_all_startup_items()
        suspicious_items = [item for item in all_items if item['suspicious']]
        return suspicious_items

# Пример использования
if __name__ == "__main__":
    monitor = StartupMonitor()
    
    print("🔍 Поиск элементов автозапуска...")
    startup_items = monitor.get_all_startup_items()
    
    print(f"Найдено элементов автозапуска: {len(startup_items)}")
    
    suspicious_items = monitor.get_suspicious_startup_items()
    print(f"Подозрительных элементов: {len(suspicious_items)}")
    
    for item in suspicious_items:
        print(f"\n📋 {item['name']}")
        print(f"   Тип: {item['type']}")
        print(f"   Путь: {item['file_path']}")
        print(f"   Подозрительность: {', '.join(item['indicators'])}")
