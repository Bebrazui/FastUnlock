#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Графический запуск FastUnlocker с выбором версии
"""

import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import sys
import os
import ctypes
import platform

class FastUnlockerLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("FastUnlocker - Выбор версии")
        self.root.geometry("600x500")
        self.root.resizable(False, False)
        
        # Центрирование окна
        self.center_window()
        
        # Проверка прав администратора
        self.is_admin = self.check_admin_rights()
        
        self.setup_ui()
        
    def center_window(self):
        """Центрирование окна на экране"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
        
    def check_admin_rights(self):
        """Проверка прав администратора"""
        try:
            return ctypes.windll.shell32.IsUserAnAdmin()
        except:
            return False
            
    def setup_ui(self):
        """Настройка пользовательского интерфейса"""
        # Главный фрейм
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Заголовок
        title_label = ttk.Label(main_frame, text="🚀 FastUnlocker", font=("Arial", 24, "bold"))
        title_label.pack(pady=(0, 10))
        
        subtitle_label = ttk.Label(main_frame, text="Выберите версию для запуска", font=("Arial", 12))
        subtitle_label.pack(pady=(0, 20))
        
        # Информация о системе
        info_frame = ttk.LabelFrame(main_frame, text="Информация о системе", padding="10")
        info_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Python версия
        python_version = f"Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        ttk.Label(info_frame, text=f"🐍 {python_version}").pack(anchor=tk.W)
        
        # Статус администратора
        admin_status = "✓ Запущено от имени администратора" if self.is_admin else "✗ Запущено от обычного пользователя"
        admin_color = "green" if self.is_admin else "red"
        admin_label = ttk.Label(info_frame, text=admin_status, foreground=admin_color)
        admin_label.pack(anchor=tk.W)
        
        # Операционная система
        os_info = f"💻 {platform.system()} {platform.release()}"
        ttk.Label(info_frame, text=os_info).pack(anchor=tk.W)
        
        # Версии приложения
        versions_frame = ttk.LabelFrame(main_frame, text="Доступные версии", padding="10")
        versions_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # Базовая версия
        basic_frame = ttk.Frame(versions_frame)
        basic_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(basic_frame, text="📱 Базовая версия", font=("Arial", 12, "bold")).pack(anchor=tk.W)
        ttk.Label(basic_frame, text="• Разблокировка файлов • Удаление файлов • Изменение атрибутов • Простой диспетчер задач").pack(anchor=tk.W)
        ttk.Button(basic_frame, text="🚀 Запустить базовую версию", 
                  command=lambda: self.launch_version("fast_unlocker.py")).pack(anchor=tk.W, pady=(5, 0))
        
        # Расширенная версия
        advanced_frame = ttk.Frame(versions_frame)
        advanced_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(advanced_frame, text="🚀 Расширенная версия", font=("Arial", 12, "bold")).pack(anchor=tk.W)
        ttk.Label(advanced_frame, text="• Все функции базовой версии • Расширенные операции с файлами • Улучшенный диспетчер задач • Системная информация").pack(anchor=tk.W)
        ttk.Button(advanced_frame, text="🚀 Запустить расширенную версию", 
                  command=lambda: self.launch_version("fast_unlocker_advanced.py")).pack(anchor=tk.W, pady=(5, 0))
        
        # Улучшенная версия
        improved_frame = ttk.Frame(versions_frame)
        improved_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(improved_frame, text="⚡ Улучшенная версия", font=("Arial", 12, "bold")).pack(anchor=tk.W)
        ttk.Label(improved_frame, text="• Полный диспетчер задач • Все процессы системы • Поиск и фильтрация • Завершение процессов • Подробные логи").pack(anchor=tk.W)
        ttk.Button(improved_frame, text="⚡ Запустить улучшенную версию", 
                  command=lambda: self.launch_version("fast_unlocker_improved.py")).pack(anchor=tk.W, pady=(5, 0))
        
        # Профессиональная версия
        pro_frame = ttk.Frame(versions_frame)
        pro_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(pro_frame, text="🔥 Профессиональная версия", font=("Arial", 12, "bold")).pack(anchor=tk.W)
        ttk.Label(pro_frame, text="• Все функции улучшенной версии • Древовидная структура процессов • Интеграция с VirusTotal • Анализ безопасности • Аварийные инструменты").pack(anchor=tk.W)
        ttk.Button(pro_frame, text="🔥 Запустить профессиональную версию", 
                  command=lambda: self.launch_version("fast_unlocker_pro.py")).pack(anchor=tk.W, pady=(5, 0))
        
        # Кнопки управления
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill=tk.X, pady=(20, 0))
        
        ttk.Button(buttons_frame, text="📋 Проверить зависимости", 
                  command=self.check_dependencies).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(buttons_frame, text="❌ Выход", 
                  command=self.root.quit).pack(side=tk.RIGHT)
        
        # Статус
        self.status_var = tk.StringVar(value="Готов к запуску")
        status_label = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_label.pack(fill=tk.X, pady=(10, 0))
        
    def launch_version(self, filename):
        """Запуск выбранной версии"""
        if not os.path.exists(filename):
            messagebox.showerror("Ошибка", f"Файл {filename} не найден!")
            return
            
        self.status_var.set(f"Запуск {filename}...")
        self.root.update()
        
        try:
            # Запуск процесса
            subprocess.Popen([sys.executable, filename])
            self.status_var.set(f"{filename} запущен успешно")
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось запустить {filename}: {str(e)}")
            self.status_var.set("Ошибка при запуске")
            
    def check_dependencies(self):
        """Проверка зависимостей"""
        self.status_var.set("Проверка зависимостей...")
        self.root.update()
        
        try:
            # Проверяем основные модули
            import tkinter
            import psutil
            import win32api
            import win32file
            
            messagebox.showinfo("Зависимости", "✅ Все основные зависимости установлены!")
            self.status_var.set("Зависимости в порядке")
            
        except ImportError as e:
            messagebox.showerror("Ошибка зависимостей", 
                               f"❌ Отсутствует модуль: {str(e)}\n\n"
                               "Установите зависимости командой:\n"
                               "pip install -r requirements_simple.txt")
            self.status_var.set("Ошибка зависимостей")

def main():
    root = tk.Tk()
    app = FastUnlockerLauncher(root)
    root.mainloop()

if __name__ == "__main__":
    main()
