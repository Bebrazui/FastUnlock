#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Скрипт для проверки и установки tkinter
"""

import sys
import platform

def check_tkinter():
    """Проверяет наличие tkinter и предоставляет инструкции по установке"""
    print("🔍 Проверка tkinter...")
    
    try:
        import tkinter
        print("✅ tkinter найден и работает!")
        print(f"   Версия tkinter: {tkinter.TkVersion}")
        return True
    except ImportError:
        print("❌ tkinter не найден!")
        print("\n📋 Инструкции по установке tkinter:")
        
        system = platform.system().lower()
        
        if system == "windows":
            print("\n🪟 Windows:")
            print("1. Скачайте Python с официального сайта: https://www.python.org/downloads/")
            print("2. При установке обязательно поставьте галочку 'tcl/tk and IDLE'")
            print("3. Или используйте команду в PowerShell (если у вас есть chocolatey):")
            print("   choco install python --params '/InstallTclTk:true'")
            
        elif system == "linux":
            print("\n🐧 Linux:")
            if platform.linux_distribution()[0].lower() in ['ubuntu', 'debian']:
                print("sudo apt-get update")
                print("sudo apt-get install python3-tk")
            elif platform.linux_distribution()[0].lower() in ['fedora', 'rhel', 'centos']:
                print("sudo dnf install python3-tkinter")
                print("или")
                print("sudo yum install python3-tkinter")
            else:
                print("Установите пакет python3-tk или python3-tkinter для вашего дистрибутива")
                
        elif system == "darwin":
            print("\n🍎 macOS:")
            print("brew install python-tk")
            print("или")
            print("sudo port install py3x-tkinter (где x - версия Python)")
            
        print("\n💡 После установки перезапустите терминал и попробуйте снова!")
        return False

def install_dependencies():
    """Устанавливает остальные зависимости"""
    print("\n📦 Установка остальных зависимостей...")
    
    try:
        import subprocess
        import sys
        
        # Устанавливаем зависимости из requirements.txt
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Все зависимости установлены успешно!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Ошибка при установке зависимостей: {e}")
        return False

def main():
    """Основная функция"""
    print("🚀 FastUnlocker - Проверка зависимостей")
    print("=" * 50)
    
    # Проверяем tkinter
    tkinter_ok = check_tkinter()
    
    if tkinter_ok:
        # Если tkinter есть, устанавливаем остальные зависимости
        install_dependencies()
        print("\n🎉 Все готово! Можете запускать FastUnlocker:")
        print("python run.py")
        print("или")
        print("python run_pro.py")
    else:
        print("\n⚠️  Сначала установите tkinter, затем запустите этот скрипт снова!")

if __name__ == "__main__":
    main()
