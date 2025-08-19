#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Скрипт для упаковки FastUnlocker в exe файл
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def install_pyinstaller():
    """Установка PyInstaller"""
    print("📦 Установка PyInstaller...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("✅ PyInstaller установлен успешно!")
        return True
    except subprocess.CalledProcessError:
        print("❌ Ошибка установки PyInstaller")
        return False

def create_spec_file():
    """Создание spec файла для PyInstaller"""
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['fast_unlocker_improved.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('virus_removal_tools.py', '.'),
        ('advanced_virus_removal.py', '.'),
        ('startup_monitor.py', '.'),
        ('network_monitor.py', '.'),
        ('digital_signature_checker.py', '.'),
        ('process_analyzer.py', '.'),
    ],
    hiddenimports=[
        'win32api',
        'win32con',
        'win32file',
        'win32process',
        'win32security',
        'win32service',
        'win32serviceutil',
        'winreg',
        'psutil',
        'tkinter',
        'tkinter.ttk',
        'tkinter.filedialog',
        'tkinter.messagebox',
        'tkinter.scrolledtext',
        'tkinter.simpledialog',
        'threading',
        'subprocess',
        'json',
        'hashlib',
        'time',
        'datetime',
        'random',
        'string',
        'os',
        'pathlib',
        'shutil',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='FastUnlocker_Professional',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico' if os.path.exists('icon.ico') else None,
)
'''
    
    with open('FastUnlocker.spec', 'w', encoding='utf-8') as f:
        f.write(spec_content)
    
    print("✅ Spec файл создан: FastUnlocker.spec")

def build_exe():
    """Сборка exe файла"""
    print("🔨 Начинаем сборку exe файла...")
    
    try:
        # Удаляем старые файлы
        if os.path.exists('dist'):
            shutil.rmtree('dist')
        if os.path.exists('build'):
            shutil.rmtree('build')
            
        # Запускаем PyInstaller
        cmd = [
            sys.executable, "-m", "PyInstaller",
            "--onefile",
            "--windowed",
            "--name=FastUnlocker_Professional",
            "--add-data=virus_removal_tools.py;.",
            "--add-data=advanced_virus_removal.py;.",
            "--add-data=startup_monitor.py;.",
            "--add-data=network_monitor.py;.",
            "--add-data=digital_signature_checker.py;.",
            "--add-data=process_analyzer.py;.",
            "--hidden-import=win32api",
            "--hidden-import=win32con",
            "--hidden-import=win32file",
            "--hidden-import=win32process",
            "--hidden-import=win32security",
            "--hidden-import=win32service",
            "--hidden-import=win32serviceutil",
            "--hidden-import=winreg",
            "--hidden-import=psutil",
            "--hidden-import=tkinter",
            "--hidden-import=tkinter.ttk",
            "--hidden-import=tkinter.filedialog",
            "--hidden-import=tkinter.messagebox",
            "--hidden-import=tkinter.scrolledtext",
            "--hidden-import=tkinter.simpledialog",
            "--hidden-import=threading",
            "--hidden-import=subprocess",
            "--hidden-import=json",
            "--hidden-import=hashlib",
            "--hidden-import=time",
            "--hidden-import=datetime",
            "--hidden-import=random",
            "--hidden-import=string",
            "--hidden-import=os",
            "--hidden-import=pathlib",
            "--hidden-import=shutil",
            "fast_unlocker_improved.py"
        ]
        
        # Добавляем иконку если есть
        if os.path.exists('icon.ico'):
            cmd.extend(['--icon=icon.ico'])
            
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Сборка завершена успешно!")
            
            # Проверяем созданный файл
            exe_path = os.path.join('dist', 'FastUnlocker_Professional.exe')
            if os.path.exists(exe_path):
                file_size = os.path.getsize(exe_path) / (1024 * 1024)  # MB
                print(f"📁 Exe файл создан: {exe_path}")
                print(f"📏 Размер: {file_size:.1f} MB")
                
                # Создаем папку с готовым продуктом
                release_dir = "FastUnlocker_Release"
                if os.path.exists(release_dir):
                    shutil.rmtree(release_dir)
                os.makedirs(release_dir)
                
                # Копируем exe файл
                shutil.copy2(exe_path, release_dir)
                
                # Копируем документацию
                docs = [
                    'БЫСТРЫЙ_ЗАПУСК.txt',
                    'ПРОДВИНУТЫЕ_ИНСТРУМЕНТЫ.txt',
                    'ПОЛНЫЙ_СПИСОК_АНТИВИРУСНЫХ_ФУНКЦИЙ.txt',
                    'УСТАНОВКА_АНТИВИРУСНЫХ_ФУНКЦИЙ.txt',
                    'ПРОФЕССИОНАЛЬНЫЕ_АНТИВИРУСНЫЕ_ФУНКЦИИ_FASTUNLOCKER.txt'
                ]
                
                for doc in docs:
                    if os.path.exists(doc):
                        shutil.copy2(doc, release_dir)
                        
                # Создаем README
                readme_content = '''🔥 FastUnlocker Professional - Профессиональные инструменты удаления вирусов
================================================================

✅ ВСЕ ФУНКЦИИ РЕАЛИЗОВАНЫ!

🎯 ОСНОВНЫЕ ВОЗМОЖНОСТИ:

1️⃣ ДИСПЕТЧЕР ЗАДАЧ:
   - Полный список всех процессов
   - Детальная информация о процессах
   - Завершение процессов
   - Снятие критичности

2️⃣ АНТИВИРУСНЫЕ ИНСТРУМЕНТЫ:
   - Сканирование подозрительных процессов
   - Сканирование реестра
   - Сканирование файловой системы
   - Анализ разрешений процессов
   - Мониторинг установки программ

3️⃣ ПРОДВИНУТЫЕ ИНСТРУМЕНТЫ:
   - Создание снимков процессов и файлов
   - Восстановление из снимков
   - Принудительное завершение деревьев процессов
   - Постоянное удаление файлов
   - Блокировка сетевого доступа
   - Карантин файлов

4️⃣ СЕТЕВОЙ МОНИТОРИНГ:
   - Просмотр сетевых соединений
   - Блокировка процессов в Firewall
   - Анализ сетевой активности

5️⃣ АВТОЗАПУСК:
   - Просмотр элементов автозапуска
   - Отключение подозрительных элементов
   - Удаление вредоносных записей

6️⃣ ВОССТАНОВЛЕНИЕ:
   - Создание точек восстановления
   - Восстановление MBR
   - Очистка временных файлов

🚀 ЗАПУСК:
1. Запустите FastUnlocker_Professional.exe от имени администратора
2. Используйте вкладки для доступа к различным функциям
3. Все действия логируются в реальном времени

⚠️ ВАЖНО:
- Запускайте от имени администратора для полного функционала
- Создавайте снимки перед критическими операциями
- Используйте карантин вместо удаления
- Анализируйте процессы перед завершением

🛡️ БЕЗОПАСНОСТЬ:
Все функции разработаны для безопасного удаления вирусов
и восстановления системы в случае проблем.

🎉 ГОТОВО К ПРОФЕССИОНАЛЬНОМУ ИСПОЛЬЗОВАНИЮ!
'''
                
                with open(os.path.join(release_dir, 'README.txt'), 'w', encoding='utf-8') as f:
                    f.write(readme_content)
                    
                print(f"📦 Готовый продукт создан в папке: {release_dir}")
                return True
            else:
                print("❌ Exe файл не найден после сборки")
                return False
        else:
            print("❌ Ошибка сборки:")
            print(result.stderr)
            return False
            
    except Exception as e:
        print(f"❌ Ошибка при сборке: {str(e)}")
        return False

def main():
    print("🚀 FastUnlocker Professional - Сборка exe файла")
    print("=" * 50)
    
    # Проверяем наличие основного файла
    if not os.path.exists('fast_unlocker_improved.py'):
        print("❌ Файл fast_unlocker_improved.py не найден!")
        return
        
    # Устанавливаем PyInstaller
    if not install_pyinstaller():
        return
        
    # Создаем spec файл
    create_spec_file()
    
    # Собираем exe
    if build_exe():
        print("\n🎉 СБОРКА ЗАВЕРШЕНА УСПЕШНО!")
        print("📁 Готовый exe файл находится в папке FastUnlocker_Release")
        print("🚀 Запустите FastUnlocker_Professional.exe от имени администратора")
    else:
        print("\n❌ СБОРКА ЗАВЕРШЕНА С ОШИБКАМИ!")

if __name__ == "__main__":
    main()
