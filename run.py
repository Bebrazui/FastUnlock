#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FastUnlocker - Скрипт запуска
Выберите версию приложения для запуска
"""

import sys
import os
import subprocess

def check_dependencies():
    """Проверка зависимостей"""
    try:
        import tkinter
        import psutil
        import win32file
        return True
    except ImportError as e:
        print(f"❌ Ошибка: {e}")
        print("📦 Установите зависимости командой:")
        print("   pip install -r requirements.txt")
        return False

def main():
    """Главная функция"""
    print("=" * 50)
    print("🚀 FastUnlocker - Улучшенный разблокировщик файлов")
    print("=" * 50)
    
    # Проверка зависимостей
    if not check_dependencies():
        input("\nНажмите Enter для выхода...")
        return
    
    print("\n📋 Выберите версию для запуска:")
    print("1. 🟢 Базовая версия (fast_unlocker.py)")
    print("2. 🔵 Расширенная версия (fast_unlocker_advanced.py)")
    print("3. ❌ Выход")
    
    while True:
        try:
            choice = input("\nВведите номер (1-3): ").strip()
            
            if choice == "1":
                print("\n🚀 Запуск базовой версии...")
                if os.path.exists("fast_unlocker.py"):
                    subprocess.run([sys.executable, "fast_unlocker.py"])
                else:
                    print("❌ Файл fast_unlocker.py не найден!")
                break
                
            elif choice == "2":
                print("\n🚀 Запуск расширенной версии...")
                if os.path.exists("fast_unlocker_advanced.py"):
                    subprocess.run([sys.executable, "fast_unlocker_advanced.py"])
                else:
                    print("❌ Файл fast_unlocker_advanced.py не найден!")
                break
                
            elif choice == "3":
                print("\n👋 До свидания!")
                break
                
            else:
                print("❌ Неверный выбор. Введите 1, 2 или 3.")
                
        except KeyboardInterrupt:
            print("\n\n👋 До свидания!")
            break
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            break

if __name__ == "__main__":
    main()
