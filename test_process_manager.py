#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Тестовый скрипт для проверки диспетчера задач
"""

import psutil
import os
import sys

def test_process_listing():
    """Тестирует получение списка процессов"""
    print("🔍 Тестирование диспетчера задач...")
    print("=" * 50)
    
    try:
        # Проверяем psutil
        print(f"✅ psutil версия: {psutil.__version__}")
        
        # Получаем все процессы
        processes = list(psutil.process_iter(['pid', 'name', 'exe', 'open_files']))
        print(f"✅ Найдено процессов: {len(processes)}")
        
        # Показываем первые 10 процессов
        print("\n📋 Первые 10 процессов:")
        print("-" * 80)
        print(f"{'PID':<8} {'Имя':<20} {'Путь':<50}")
        print("-" * 80)
        
        for i, proc in enumerate(processes[:10]):
            try:
                info = proc.info
                pid = info['pid']
                name = info['name'] or "Неизвестно"
                exe = info['exe'] or "Неизвестно"
                print(f"{pid:<8} {name:<20} {exe:<50}")
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
                
        # Тестируем поиск процессов по файлу
        print("\n🔍 Тестирование поиска процессов по файлу...")
        test_file = "test_file.txt"
        
        if os.path.exists(test_file):
            print(f"✅ Тестовый файл найден: {test_file}")
            
            # Получаем абсолютный путь
            abs_path = os.path.abspath(test_file)
            print(f"📁 Абсолютный путь: {abs_path}")
            
            # Ищем процессы, использующие этот файл
            found_processes = []
            for proc in processes:
                try:
                    # Проверка открытых файлов
                    if proc.info['open_files']:
                        for file_info in proc.info['open_files']:
                            if abs_path.lower() in file_info.path.lower():
                                found_processes.append(proc.info)
                                break
                                
                    # Проверка рабочей директории
                    if proc.info['exe'] and abs_path.lower() in proc.info['exe'].lower():
                        found_processes.append(proc.info)
                        
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue
                    
            print(f"✅ Найдено процессов, использующих файл: {len(found_processes)}")
            
            if found_processes:
                print("\n📋 Процессы, использующие файл:")
                for proc_info in found_processes:
                    print(f"  PID: {proc_info['pid']}, Имя: {proc_info['name']}")
            else:
                print("ℹ️  Процессы, использующие файл, не найдены")
        else:
            print(f"❌ Тестовый файл не найден: {test_file}")
            
        # Тестируем системные процессы
        print("\n🔍 Тестирование системных процессов...")
        system_processes = []
        for proc in processes:
            try:
                if proc.info['name'] in ['explorer.exe', 'svchost.exe', 'winlogon.exe']:
                    system_processes.append(proc.info)
            except:
                continue
                
        print(f"✅ Найдено системных процессов: {len(system_processes)}")
        
        if system_processes:
            print("\n📋 Системные процессы:")
            for proc_info in system_processes[:5]:  # Показываем только первые 5
                print(f"  PID: {proc_info['pid']}, Имя: {proc_info['name']}")
                
    except Exception as e:
        print(f"❌ Ошибка при тестировании: {str(e)}")
        import traceback
        traceback.print_exc()

def test_file_operations():
    """Тестирует операции с файлами"""
    print("\n🔍 Тестирование операций с файлами...")
    print("=" * 50)
    
    try:
        # Создаем тестовый файл
        test_file = "test_process_file.txt"
        with open(test_file, 'w') as f:
            f.write("Тестовый файл для проверки процессов")
            
        print(f"✅ Создан тестовый файл: {test_file}")
        
        # Открываем файл для чтения
        with open(test_file, 'r') as f:
            content = f.read()
            
        print(f"✅ Файл прочитан, размер: {len(content)} байт")
        
        # Ищем процессы, использующие этот файл
        abs_path = os.path.abspath(test_file)
        processes = list(psutil.process_iter(['pid', 'name', 'exe', 'open_files']))
        
        found_processes = []
        for proc in processes:
            try:
                if proc.info['open_files']:
                    for file_info in proc.info['open_files']:
                        if abs_path.lower() in file_info.path.lower():
                            found_processes.append(proc.info)
                            break
            except:
                continue
                
        print(f"✅ Найдено процессов с открытым файлом: {len(found_processes)}")
        
        # Удаляем тестовый файл
        os.remove(test_file)
        print(f"✅ Тестовый файл удален: {test_file}")
        
    except Exception as e:
        print(f"❌ Ошибка при тестировании файловых операций: {str(e)}")

if __name__ == "__main__":
    print("🚀 Тестирование диспетчера задач FastUnlocker")
    print("=" * 60)
    
    test_process_listing()
    test_file_operations()
    
    print("\n🎉 Тестирование завершено!")
    print("\n💡 Если все тесты прошли успешно, диспетчер задач должен работать корректно.")
    print("   Если есть ошибки, проверьте установку psutil и права доступа.")
