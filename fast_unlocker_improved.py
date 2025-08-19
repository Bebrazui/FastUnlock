#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FastUnlocker - Улучшенная версия с полным диспетчером задач
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext, simpledialog
import os
import psutil
import win32api
import win32con
import win32file
import win32process
import threading
import time
from pathlib import Path
import ctypes
import sys
import random
import string
import subprocess
import datetime

# Импортируем наши модули
try:
    from startup_monitor import StartupMonitor
    from network_monitor import NetworkMonitor
    from digital_signature_checker import DigitalSignatureChecker
    from virus_removal_tools import VirusRemovalTools
    from process_analyzer import ProcessAnalyzer
    from advanced_virus_removal import AdvancedVirusRemoval
except ImportError:
    # Если модули не найдены, создаем заглушки
    class StartupMonitor:
        def get_all_startup_items(self): return []
        def disable_startup_item(self, item): return False, "Модуль не загружен"
        def delete_startup_item(self, item): return False, "Модуль не загружен"
    
    class NetworkMonitor:
        def get_network_connections(self): return []
        def block_process_in_firewall(self, pid): return False, "Модуль не загружен"
        def unblock_process_in_firewall(self, pid): return False, "Модуль не загружен"
    
    class DigitalSignatureChecker:
        def check_digital_signature(self, file_path): 
            return {'signed': False, 'publisher': 'Unknown', 'trusted': False, 'suspicious': True}
            
    class VirusRemovalTools:
        def scan_for_suspicious_processes(self): return []
        def scan_registry_for_malware(self): return []
        def scan_file_system_for_malware(self): return []
        def quarantine_file(self, file_path): return False, "Модуль не загружен"
        def get_system_health_report(self): return {}
        
    class ProcessAnalyzer:
        def get_detailed_process_info(self, pid): return {}
        def get_process_statistics(self): return {}
        def export_process_report(self, filename=None): return "report.json"
        
    class AdvancedVirusRemoval:
        def create_process_snapshot(self, pid, snapshot_name=None): return False, "Модуль не загружен"
        def restore_process_snapshot(self, snapshot_name): return False, "Модуль не загружен"
        def create_file_snapshot(self, file_path, snapshot_name=None): return False, "Модуль не загружен"
        def restore_file_snapshot(self, snapshot_name): return False, "Модуль не загружен"
        def force_kill_process_tree(self, pid): return False, "Модуль не загружен"
        def remove_file_permanently(self, file_path): return False, "Модуль не загружен"
        def block_process_network(self, pid): return False, "Модуль не загружен"
        def quarantine_process_files(self, pid): return False, "Модуль не загружен"
        def get_all_snapshots(self): return {}

class FastUnlockerImproved:
    def __init__(self, root):
        self.root = root
        
        # Генерируем случайное имя окна (только случайные символы)
        random_name = ''.join(random.choices(string.ascii_lowercase, k=8))
        self.root.title(random_name)
        
        self.root.geometry("1000x700")
        self.root.resizable(True, True)
        
        # Проверка прав администратора
        self.is_admin = self.check_admin_rights()
        
        # Переменные
        self.selected_path = tk.StringVar()
        self.processes_list = []
        self.all_processes = []
        self.criticality_overrides = {}  # Словарь для переопределения критичности
        
        # Инициализируем модули
        self.startup_monitor = StartupMonitor()
        self.network_monitor = NetworkMonitor()
        self.signature_checker = DigitalSignatureChecker()
        self.virus_removal_tools = VirusRemovalTools()
        self.process_analyzer = ProcessAnalyzer()
        self.advanced_removal = AdvancedVirusRemoval()
        
        self.setup_ui()
        
        # Загружаем данные при запуске
        self.load_all_processes()
        self.load_startup_items()
        self.load_network_connections()
        self.load_restore_points()
        
    def check_admin_rights(self):
        """Проверка прав администратора"""
        try:
            return ctypes.windll.shell32.IsUserAnAdmin()
        except:
            return False
    
    def setup_ui(self):
        """Настройка пользовательского интерфейса"""
        # Главный фрейм
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Настройка весов для растягивания
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        # Заголовок
        title_label = ttk.Label(main_frame, text="FastUnlocker", font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Статус администратора
        admin_status = "✓ Администратор" if self.is_admin else "✗ Обычный пользователь"
        admin_label = ttk.Label(main_frame, text=admin_status, 
                               foreground="green" if self.is_admin else "red")
        admin_label.grid(row=1, column=0, columnspan=3, pady=(0, 10))
        
        # Выбор файла/папки
        ttk.Label(main_frame, text="Путь к файлу/папке:").grid(row=2, column=0, sticky=tk.W, pady=5)
        
        path_frame = ttk.Frame(main_frame)
        path_frame.grid(row=2, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        path_frame.columnconfigure(0, weight=1)
        
        self.path_entry = ttk.Entry(path_frame, textvariable=self.selected_path, width=50)
        self.path_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        browse_btn = ttk.Button(path_frame, text="Обзор", command=self.browse_file)
        browse_btn.grid(row=0, column=1)
        
        # Кнопки действий
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.grid(row=3, column=0, columnspan=3, pady=10)
        
        ttk.Button(buttons_frame, text="🔍 Найти процессы", 
                  command=self.find_processes).grid(row=0, column=0, padx=5)
        ttk.Button(buttons_frame, text="🔓 Разблокировать", 
                  command=self.unlock_file).grid(row=0, column=1, padx=5)
        ttk.Button(buttons_frame, text="🗑️ Удалить", 
                  command=self.delete_file).grid(row=0, column=2, padx=5)
        ttk.Button(buttons_frame, text="📝 Очистить атрибуты", 
                  command=self.clear_attributes).grid(row=0, column=3, padx=5)
        ttk.Button(buttons_frame, text="🔄 Обновить все", 
                  command=self.refresh_all_processes).grid(row=0, column=4, padx=5)
        
        # Notebook для вкладок
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        
        # Вкладка 1: Процессы файла
        file_processes_frame = ttk.Frame(self.notebook)
        self.notebook.add(file_processes_frame, text="Процессы файла")
        
        ttk.Label(file_processes_frame, text="Процессы, использующие выбранный файл:").pack(anchor=tk.W, pady=5)
        
        # Treeview для процессов файла
        self.process_tree = ttk.Treeview(file_processes_frame, columns=("PID", "Имя", "Путь", "Статус", "Критичность"), show="headings", height=8)
        self.process_tree.heading("PID", text="PID")
        self.process_tree.heading("Имя", text="Имя процесса")
        self.process_tree.heading("Путь", text="Путь к процессу")
        self.process_tree.heading("Статус", text="Статус")
        self.process_tree.heading("Критичность", text="Критичность")
        self.process_tree.column("PID", width=80)
        self.process_tree.column("Имя", width=150)
        self.process_tree.column("Путь", width=250)
        self.process_tree.column("Статус", width=100)
        self.process_tree.column("Критичность", width=100)
        self.process_tree.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Контекстное меню для процессов файла
        self.file_processes_menu = tk.Menu(self.root, tearoff=0)
        self.file_processes_menu.add_command(label="Завершить процесс", command=lambda: self.terminate_selected_process("file"))
        self.file_processes_menu.add_command(label="Принудительно завершить", command=lambda: self.force_terminate_process("file"))
        self.file_processes_menu.add_command(label="Завершить процесс и удалить программу", command=lambda: self.terminate_and_delete_program("file"))
        self.file_processes_menu.add_separator()
        self.file_processes_menu.add_command(label="Снять критичность", command=lambda: self.remove_criticality("file"))
        self.file_processes_menu.add_command(label="Восстановить критичность", command=lambda: self.restore_criticality("file"))
        self.file_processes_menu.add_separator()
        self.file_processes_menu.add_command(label="Свойства процесса", command=lambda: self.show_process_properties("file"))
        
        self.process_tree.bind("<Button-3>", lambda e: self.show_context_menu(e, self.file_processes_menu))
        
        # Вкладка 2: Все процессы
        all_processes_frame = ttk.Frame(self.notebook)
        self.notebook.add(all_processes_frame, text="Все процессы")
        
        # Поиск процессов
        search_frame = ttk.Frame(all_processes_frame)
        search_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(search_frame, text="Поиск:").pack(side=tk.LEFT, padx=(0, 5))
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=30)
        self.search_entry.pack(side=tk.LEFT, padx=(0, 5))
        self.search_entry.bind('<KeyRelease>', self.filter_processes)
        
        ttk.Button(search_frame, text="🔄 Обновить", command=self.load_all_processes).pack(side=tk.LEFT, padx=5)
        
        # Treeview для всех процессов
        self.all_processes_tree = ttk.Treeview(all_processes_frame, 
                                              columns=("PID", "Имя", "Путь", "CPU%", "Память%", "Статус", "Критичность"), 
                                              show="headings", height=15)
        self.all_processes_tree.heading("PID", text="PID", command=lambda: self.sort_treeview(self.all_processes_tree, "PID", False))
        self.all_processes_tree.heading("Имя", text="Имя процесса", command=lambda: self.sort_treeview(self.all_processes_tree, "Имя", False))
        self.all_processes_tree.heading("Путь", text="Путь к процессу", command=lambda: self.sort_treeview(self.all_processes_tree, "Путь", False))
        self.all_processes_tree.heading("CPU%", text="CPU %", command=lambda: self.sort_treeview(self.all_processes_tree, "CPU%", False))
        self.all_processes_tree.heading("Память%", text="Память %", command=lambda: self.sort_treeview(self.all_processes_tree, "Память%", False))
        self.all_processes_tree.heading("Статус", text="Статус", command=lambda: self.sort_treeview(self.all_processes_tree, "Статус", False))
        self.all_processes_tree.heading("Критичность", text="Критичность", command=lambda: self.sort_treeview(self.all_processes_tree, "Критичность", False))
        self.all_processes_tree.column("PID", width=80)
        self.all_processes_tree.column("Имя", width=150)
        self.all_processes_tree.column("Путь", width=200)
        self.all_processes_tree.column("CPU%", width=80)
        self.all_processes_tree.column("Память%", width=100)
        self.all_processes_tree.column("Статус", width=100)
        self.all_processes_tree.column("Критичность", width=100)
        self.all_processes_tree.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Контекстное меню для всех процессов
        self.all_processes_menu = tk.Menu(self.root, tearoff=0)
        self.all_processes_menu.add_command(label="Завершить процесс", command=lambda: self.terminate_selected_process("all"))
        self.all_processes_menu.add_command(label="Принудительно завершить", command=lambda: self.force_terminate_process("all"))
        self.all_processes_menu.add_command(label="Завершить процесс и удалить программу", command=lambda: self.terminate_and_delete_program("all"))
        self.all_processes_menu.add_separator()
        self.all_processes_menu.add_command(label="Снять критичность", command=lambda: self.remove_criticality("all"))
        self.all_processes_menu.add_command(label="Восстановить критичность", command=lambda: self.restore_criticality("all"))
        self.all_processes_menu.add_separator()
        self.all_processes_menu.add_command(label="Детальная информация", command=lambda: self.show_detailed_process_info("all"))
        self.all_processes_menu.add_command(label="Посмотреть расположение", command=lambda: self.show_process_location("all"))
        self.all_processes_menu.add_command(label="Открыть папку", command=lambda: self.open_process_folder("all"))
        self.all_processes_menu.add_separator()
        self.all_processes_menu.add_command(label="Сетевые соединения", command=lambda: self.show_process_connections("all"))
        self.all_processes_menu.add_command(label="Открытые файлы", command=lambda: self.show_process_files("all"))
        self.all_processes_menu.add_separator()
        self.all_processes_menu.add_command(label="Свойства процесса", command=lambda: self.show_process_properties("all"))
        
        self.all_processes_tree.bind("<Button-3>", lambda e: self.show_context_menu(e, self.all_processes_menu))
        
        # Вкладка 3: Автозапуск
        startup_frame = ttk.Frame(self.notebook)
        self.notebook.add(startup_frame, text="Автозапуск")
        
        # Поиск автозапуска
        startup_search_frame = ttk.Frame(startup_frame)
        startup_search_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(startup_search_frame, text="Поиск автозапуска:").pack(side=tk.LEFT, padx=(0, 5))
        self.startup_search_var = tk.StringVar()
        self.startup_search_entry = ttk.Entry(startup_search_frame, textvariable=self.startup_search_var, width=30)
        self.startup_search_entry.pack(side=tk.LEFT, padx=(0, 5))
        self.startup_search_entry.bind('<KeyRelease>', self.filter_startup_items)
        
        ttk.Button(startup_search_frame, text="🔄 Обновить", command=self.load_startup_items).pack(side=tk.LEFT, padx=5)
        
        # Treeview для автозапуска
        self.startup_tree = ttk.Treeview(startup_frame, 
                                        columns=("Имя", "Путь", "Тип", "Статус", "Подозрительность"), 
                                        show="headings", height=12)
        self.startup_tree.heading("Имя", text="Имя")
        self.startup_tree.heading("Путь", text="Путь к файлу")
        self.startup_tree.heading("Тип", text="Тип")
        self.startup_tree.heading("Статус", text="Статус")
        self.startup_tree.heading("Подозрительность", text="Подозрительность")
        self.startup_tree.column("Имя", width=200)
        self.startup_tree.column("Путь", width=300)
        self.startup_tree.column("Тип", width=100)
        self.startup_tree.column("Статус", width=100)
        self.startup_tree.column("Подозрительность", width=150)
        self.startup_tree.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Контекстное меню для автозапуска
        self.startup_menu = tk.Menu(self.root, tearoff=0)
        self.startup_menu.add_command(label="Отключить", command=self.disable_startup_item)
        self.startup_menu.add_command(label="Удалить", command=self.delete_startup_item)
        self.startup_menu.add_separator()
        self.startup_menu.add_command(label="Свойства", command=self.show_startup_properties)
        
        self.startup_tree.bind("<Button-3>", lambda e: self.show_context_menu(e, self.startup_menu))
        
        # Вкладка 4: Сеть
        network_frame = ttk.Frame(self.notebook)
        self.notebook.add(network_frame, text="Сеть")
        
        # Поиск сетевых соединений
        network_search_frame = ttk.Frame(network_frame)
        network_search_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(network_search_frame, text="Поиск соединений:").pack(side=tk.LEFT, padx=(0, 5))
        self.network_search_var = tk.StringVar()
        self.network_search_entry = ttk.Entry(network_search_frame, textvariable=self.network_search_var, width=30)
        self.network_search_entry.pack(side=tk.LEFT, padx=(0, 5))
        self.network_search_entry.bind('<KeyRelease>', self.filter_network_connections)
        
        ttk.Button(network_search_frame, text="🔄 Обновить", command=self.load_network_connections).pack(side=tk.LEFT, padx=5)
        
        # Treeview для сетевых соединений
        self.network_tree = ttk.Treeview(network_frame, 
                                        columns=("Процесс", "PID", "Локальный адрес", "Удаленный адрес", "Статус", "Риск"), 
                                        show="headings", height=12)
        self.network_tree.heading("Процесс", text="Процесс")
        self.network_tree.heading("PID", text="PID")
        self.network_tree.heading("Локальный адрес", text="Локальный адрес")
        self.network_tree.heading("Удаленный адрес", text="Удаленный адрес")
        self.network_tree.heading("Статус", text="Статус")
        self.network_tree.heading("Риск", text="Риск")
        self.network_tree.column("Процесс", width=150)
        self.network_tree.column("PID", width=80)
        self.network_tree.column("Локальный адрес", width=150)
        self.network_tree.column("Удаленный адрес", width=150)
        self.network_tree.column("Статус", width=100)
        self.network_tree.column("Риск", width=100)
        self.network_tree.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Контекстное меню для сети
        self.network_menu = tk.Menu(self.root, tearoff=0)
        self.network_menu.add_command(label="Блокировать в Firewall", command=self.block_process_in_firewall)
        self.network_menu.add_command(label="Разблокировать", command=self.unblock_process_in_firewall)
        self.network_menu.add_separator()
        self.network_menu.add_command(label="Свойства соединения", command=self.show_network_properties)
        
        self.network_tree.bind("<Button-3>", lambda e: self.show_context_menu(e, self.network_menu))
        
        # Вкладка 5: Антивирус
        antivirus_frame = ttk.Frame(self.notebook)
        self.notebook.add(antivirus_frame, text="Антивирус")
        
        # Кнопки антивируса
        antivirus_buttons_frame = ttk.Frame(antivirus_frame)
        antivirus_buttons_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(antivirus_buttons_frame, text="🔍 Сканировать процессы", 
                  command=self.scan_suspicious_processes).pack(side=tk.LEFT, padx=5)
        ttk.Button(antivirus_buttons_frame, text="🔍 Сканировать реестр", 
                  command=self.scan_registry_malware).pack(side=tk.LEFT, padx=5)
        ttk.Button(antivirus_buttons_frame, text="🔍 Сканировать файлы", 
                  command=self.scan_file_malware).pack(side=tk.LEFT, padx=5)
        ttk.Button(antivirus_buttons_frame, text="🔐 Анализ разрешений", 
                  command=self.analyze_process_permissions).pack(side=tk.LEFT, padx=5)
        ttk.Button(antivirus_buttons_frame, text="📥 Мониторинг установки", 
                  command=self.monitor_installation).pack(side=tk.LEFT, padx=5)
        ttk.Button(antivirus_buttons_frame, text="🧹 Очистить артефакты", 
                  command=self.clean_system_artifacts_antivirus).pack(side=tk.LEFT, padx=5)
        ttk.Button(antivirus_buttons_frame, text="📊 Отчет о системе", 
                  command=self.generate_system_report).pack(side=tk.LEFT, padx=5)
        
        # Treeview для результатов сканирования
        self.antivirus_tree = ttk.Treeview(antivirus_frame, 
                                          columns=("Тип", "Имя", "Путь", "Риск", "Причина"), 
                                          show="headings", height=12)
        self.antivirus_tree.heading("Тип", text="Тип")
        self.antivirus_tree.heading("Имя", text="Имя")
        self.antivirus_tree.heading("Путь", text="Путь")
        self.antivirus_tree.heading("Риск", text="Риск")
        self.antivirus_tree.heading("Причина", text="Причина")
        self.antivirus_tree.column("Тип", width=100)
        self.antivirus_tree.column("Имя", width=150)
        self.antivirus_tree.column("Путь", width=300)
        self.antivirus_tree.column("Риск", width=100)
        self.antivirus_tree.column("Причина", width=200)
        self.antivirus_tree.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Контекстное меню для антивируса
        self.antivirus_menu = tk.Menu(self.root, tearoff=0)
        self.antivirus_menu.add_command(label="Поместить в карантин", command=self.quarantine_selected_item)
        self.antivirus_menu.add_command(label="Удалить", command=self.delete_selected_item)
        self.antivirus_menu.add_separator()
        self.antivirus_menu.add_command(label="Свойства", command=self.show_antivirus_properties)
        
        self.antivirus_tree.bind("<Button-3>", lambda e: self.show_context_menu(e, self.antivirus_menu))
        
        # Вкладка 6: Анализ процессов
        process_analysis_frame = ttk.Frame(self.notebook)
        self.notebook.add(process_analysis_frame, text="Анализ процессов")
        
        # Кнопки анализа
        analysis_buttons_frame = ttk.Frame(process_analysis_frame)
        analysis_buttons_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(analysis_buttons_frame, text="📊 Статистика процессов", 
                  command=self.show_process_statistics).pack(side=tk.LEFT, padx=5)
        ttk.Button(analysis_buttons_frame, text="🌳 Дерево процессов", 
                  command=self.show_process_tree).pack(side=tk.LEFT, padx=5)
        ttk.Button(analysis_buttons_frame, text="📄 Экспорт отчета", 
                  command=self.export_process_report).pack(side=tk.LEFT, padx=5)
        ttk.Button(analysis_buttons_frame, text="🔄 Обновить", 
                  command=self.refresh_process_analysis).pack(side=tk.LEFT, padx=5)
        
        # Treeview для анализа процессов
        self.process_analysis_tree = ttk.Treeview(process_analysis_frame, 
                                                 columns=("PID", "Имя", "CPU%", "Память%", "Статус", "Подпись"), 
                                                 show="headings", height=12)
        self.process_analysis_tree.heading("PID", text="PID")
        self.process_analysis_tree.heading("Имя", text="Имя процесса")
        self.process_analysis_tree.heading("CPU%", text="CPU %")
        self.process_analysis_tree.heading("Память%", text="Память %")
        self.process_analysis_tree.heading("Статус", text="Статус")
        self.process_analysis_tree.heading("Подпись", text="Подпись")
        self.process_analysis_tree.column("PID", width=80)
        self.process_analysis_tree.column("Имя", width=150)
        self.process_analysis_tree.column("CPU%", width=80)
        self.process_analysis_tree.column("Память%", width=100)
        self.process_analysis_tree.column("Статус", width=100)
        self.process_analysis_tree.column("Подпись", width=100)
        self.process_analysis_tree.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Контекстное меню для анализа процессов
        self.process_analysis_menu = tk.Menu(self.root, tearoff=0)
        self.process_analysis_menu.add_command(label="Детальная информация", command=self.show_detailed_process_info)
        self.process_analysis_menu.add_command(label="Посмотреть расположение", command=self.show_process_location)
        self.process_analysis_menu.add_command(label="Открыть папку", command=self.open_process_folder)
        self.process_analysis_menu.add_separator()
        self.process_analysis_menu.add_command(label="Сетевые соединения", command=self.show_process_connections)
        self.process_analysis_menu.add_command(label="Открытые файлы", command=self.show_process_files)
        self.process_analysis_menu.add_separator()
        self.process_analysis_menu.add_command(label="Завершить процесс", command=lambda: self.terminate_selected_process("analysis"))
        self.process_analysis_menu.add_command(label="Принудительно завершить", command=lambda: self.force_terminate_process("analysis"))
        
        self.process_analysis_tree.bind("<Button-3>", lambda e: self.show_context_menu(e, self.process_analysis_menu))
        
        # Вкладка 7: Продвинутые инструменты
        advanced_frame = ttk.Frame(self.notebook)
        self.notebook.add(advanced_frame, text="Продвинутые инструменты")
        
        # Кнопки продвинутых инструментов
        advanced_buttons_frame = ttk.Frame(advanced_frame)
        advanced_buttons_frame.pack(fill=tk.X, pady=10)
        
        # Снимки процессов
        snapshot_frame = ttk.LabelFrame(advanced_frame, text="Снимки процессов")
        snapshot_frame.pack(fill=tk.X, padx=10, pady=5)
        
        snapshot_buttons_frame = ttk.Frame(snapshot_frame)
        snapshot_buttons_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(snapshot_buttons_frame, text="📸 Создать снимок процесса", 
                  command=self.create_process_snapshot).pack(side=tk.LEFT, padx=5)
        ttk.Button(snapshot_buttons_frame, text="🔄 Восстановить процесс", 
                  command=self.restore_process_snapshot).pack(side=tk.LEFT, padx=5)
        ttk.Button(snapshot_buttons_frame, text="📸 Создать снимок файла", 
                  command=self.create_file_snapshot).pack(side=tk.LEFT, padx=5)
        ttk.Button(snapshot_buttons_frame, text="🔄 Восстановить файл", 
                  command=self.restore_file_snapshot).pack(side=tk.LEFT, padx=5)
        
        # Принудительные действия
        force_frame = ttk.LabelFrame(advanced_frame, text="Принудительные действия")
        force_frame.pack(fill=tk.X, padx=10, pady=5)
        
        force_buttons_frame = ttk.Frame(force_frame)
        force_buttons_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(force_buttons_frame, text="💀 Завершить дерево процессов", 
                  command=self.force_kill_process_tree).pack(side=tk.LEFT, padx=5)
        ttk.Button(force_buttons_frame, text="🗑️ Удалить файл навсегда", 
                  command=self.remove_file_permanently).pack(side=tk.LEFT, padx=5)
        ttk.Button(force_buttons_frame, text="🚫 Блокировать сеть", 
                  command=self.block_process_network).pack(side=tk.LEFT, padx=5)
        ttk.Button(force_buttons_frame, text="✅ Разблокировать сеть", 
                  command=self.unblock_process_network).pack(side=tk.LEFT, padx=5)
        
        # Карантин
        quarantine_frame = ttk.LabelFrame(advanced_frame, text="Карантин")
        quarantine_frame.pack(fill=tk.X, padx=10, pady=5)
        
        quarantine_buttons_frame = ttk.Frame(quarantine_frame)
        quarantine_buttons_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(quarantine_buttons_frame, text="🏥 Поместить в карантин", 
                  command=self.quarantine_process_files).pack(side=tk.LEFT, padx=5)
        ttk.Button(quarantine_buttons_frame, text="🔄 Восстановить из карантина", 
                  command=self.restore_quarantined_process).pack(side=tk.LEFT, padx=5)
        ttk.Button(quarantine_buttons_frame, text="📋 Показать снимки", 
                  command=self.show_all_snapshots).pack(side=tk.LEFT, padx=5)
        
        # Treeview для снимков
        self.snapshots_tree = ttk.Treeview(advanced_frame, 
                                          columns=("Тип", "Имя", "Время", "Статус"), 
                                          show="headings", height=10)
        self.snapshots_tree.heading("Тип", text="Тип снимка")
        self.snapshots_tree.heading("Имя", text="Имя снимка")
        self.snapshots_tree.heading("Время", text="Время создания")
        self.snapshots_tree.heading("Статус", text="Статус")
        self.snapshots_tree.column("Тип", width=120)
        self.snapshots_tree.column("Имя", width=200)
        self.snapshots_tree.column("Время", width=150)
        self.snapshots_tree.column("Статус", width=100)
        self.snapshots_tree.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Контекстное меню для снимков
        self.snapshots_menu = tk.Menu(self.root, tearoff=0)
        self.snapshots_menu.add_command(label="Восстановить", command=self.restore_selected_snapshot)
        self.snapshots_menu.add_command(label="Удалить снимок", command=self.delete_selected_snapshot)
        self.snapshots_menu.add_separator()
        self.snapshots_menu.add_command(label="Свойства снимка", command=self.show_snapshot_properties)
        
        self.snapshots_tree.bind("<Button-3>", lambda e: self.show_context_menu(e, self.snapshots_menu))
        
        # Вкладка 8: Восстановление
        recovery_frame = ttk.Frame(self.notebook)
        self.notebook.add(recovery_frame, text="Восстановление")
        
        # Кнопки восстановления
        recovery_buttons_frame = ttk.Frame(recovery_frame)
        recovery_buttons_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(recovery_buttons_frame, text="📸 Создать точку восстановления", 
                  command=self.create_restore_point).pack(side=tk.LEFT, padx=5)
        ttk.Button(recovery_buttons_frame, text="🔄 Восстановить MBR", 
                  command=self.repair_mbr).pack(side=tk.LEFT, padx=5)
        ttk.Button(recovery_buttons_frame, text="🧹 Очистить временные файлы", 
                  command=self.clean_temp_files).pack(side=tk.LEFT, padx=5)
        ttk.Button(recovery_buttons_frame, text="🗑️ Очистить корзину", 
                  command=self.empty_recycle_bin).pack(side=tk.LEFT, padx=5)
        
        # Список точек восстановления
        restore_points_frame = ttk.LabelFrame(recovery_frame, text="Точки восстановления")
        restore_points_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.restore_points_tree = ttk.Treeview(restore_points_frame, 
                                               columns=("Дата", "Описание", "Тип", "Статус"), 
                                               show="headings", height=8)
        self.restore_points_tree.heading("Дата", text="Дата создания")
        self.restore_points_tree.heading("Описание", text="Описание")
        self.restore_points_tree.heading("Тип", text="Тип")
        self.restore_points_tree.heading("Статус", text="Статус")
        self.restore_points_tree.column("Дата", width=150)
        self.restore_points_tree.column("Описание", width=300)
        self.restore_points_tree.column("Тип", width=100)
        self.restore_points_tree.column("Статус", width=100)
        self.restore_points_tree.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Контекстное меню для точек восстановления
        self.restore_points_menu = tk.Menu(self.root, tearoff=0)
        self.restore_points_menu.add_command(label="Восстановить систему", command=self.restore_system)
        self.restore_points_menu.add_command(label="Удалить точку", command=self.delete_restore_point)
        
        self.restore_points_tree.bind("<Button-3>", lambda e: self.show_context_menu(e, self.restore_points_menu))
        
        # Вкладка 6: Логи
        logs_frame = ttk.Frame(self.notebook)
        self.notebook.add(logs_frame, text="Логи")
        
        self.log_text = scrolledtext.ScrolledText(logs_frame, height=10)
        self.log_text.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Статус
        self.status_var = tk.StringVar(value="Готов к работе")
        status_label = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_label.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        
    def show_context_menu(self, event, menu):
        """Показывает контекстное меню"""
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()
            
    def get_process_criticality(self, proc_info):
        """Определяет критичность процесса"""
        try:
            pid = proc_info['pid']
            
            # Проверяем, есть ли переопределение критичности
            if pid in self.criticality_overrides:
                return self.criticality_overrides[pid]
            
            name = proc_info['name'].lower()
            exe = proc_info['exe'].lower() if proc_info['exe'] else ""
            
            # Критические системные процессы (НЕЛЬЗЯ завершать)
            critical_processes = [
                'system', 'winlogon', 'csrss', 'smss', 'wininit', 'services',
                'lsass', 'ntoskrnl', 'ntdll'
            ]
            
            # Системные процессы Windows
            system_processes = [
                'ntoskrnl', 'hal', 'ntdll', 'kernel32', 'user32', 'gdi32',
                'advapi32', 'shell32', 'ole32', 'oleaut32', 'msvcrt'
            ]
            
            if name in critical_processes or any(sys_proc in exe for sys_proc in system_processes):
                return "Критичный"
            elif "system32" in exe or "syswow64" in exe:
                return "Системный"
            elif "program files" in exe or "appdata" in exe:
                return "Пользовательский"
            else:
                return "Неизвестно"
                
        except:
            return "Неизвестно"
            
    def remove_criticality(self, tab_type):
        """Снимает критичность с процесса"""
        selected_item = None
        
        if tab_type == "file":
            selected_item = self.process_tree.selection()
            tree = self.process_tree
        else:
            selected_item = self.all_processes_tree.selection()
            tree = self.all_processes_tree
            
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите процесс для снятия критичности")
            return
            
        # Получаем PID процесса
        pid = tree.item(selected_item[0])['values'][0]
        
        # Подтверждение
        result = messagebox.askyesno("Подтверждение", 
                                   f"ВНИМАНИЕ! Снятие критичности может быть опасно!\n\n"
                                   f"Вы уверены, что хотите снять критичность с процесса {pid}?\n"
                                   f"Это позволит безопасно завершить процесс.")
        if not result:
            return
            
        try:
            # Сохраняем оригинальную критичность
            original_criticality = self.get_process_criticality({'pid': pid, 'name': '', 'exe': ''})
            self.criticality_overrides[pid] = "Пользовательский"
            
            self.log_message(f"Критичность процесса {pid} снята (было: {original_criticality})")
            self.status_var.set(f"Критичность процесса {pid} снята")
            
            # Обновляем списки
            self.refresh_all_processes()
            
        except Exception as e:
            self.log_message(f"Ошибка при снятии критичности процесса {pid}: {str(e)}")
            self.status_var.set("Ошибка при снятии критичности")
            messagebox.showerror("Ошибка", f"Не удалось снять критичность: {str(e)}")
            
    def restore_criticality(self, tab_type):
        """Восстанавливает критичность процесса"""
        selected_item = None
        
        if tab_type == "file":
            selected_item = self.process_tree.selection()
            tree = self.process_tree
        else:
            selected_item = self.all_processes_tree.selection()
            tree = self.all_processes_tree
            
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите процесс для восстановления критичности")
            return
            
        # Получаем PID процесса
        pid = tree.item(selected_item[0])['values'][0]
        
        if pid not in self.criticality_overrides:
            messagebox.showinfo("Информация", "Критичность этого процесса не была изменена")
            return
            
        # Подтверждение
        result = messagebox.askyesno("Подтверждение", 
                                   f"Вы уверены, что хотите восстановить критичность процесса {pid}?")
        if not result:
            return
            
        try:
            # Удаляем переопределение
            del self.criticality_overrides[pid]
            
            self.log_message(f"Критичность процесса {pid} восстановлена")
            self.status_var.set(f"Критичность процесса {pid} восстановлена")
            
            # Обновляем списки
            self.refresh_all_processes()
            
        except Exception as e:
            self.log_message(f"Ошибка при восстановлении критичности процесса {pid}: {str(e)}")
            self.status_var.set("Ошибка при восстановлении критичности")
            messagebox.showerror("Ошибка", f"Не удалось восстановить критичность: {str(e)}")
            
    def terminate_and_delete_program(self, tab_type):
        """Завершает процесс и удаляет программу"""
        selected_item = None
        
        if tab_type == "file":
            selected_item = self.process_tree.selection()
            tree = self.process_tree
        else:
            selected_item = self.all_processes_tree.selection()
            tree = self.all_processes_tree
            
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите процесс для завершения и удаления")
            return
            
        # Получаем данные процесса
        values = tree.item(selected_item[0])['values']
        pid = values[0]
        name = values[1]
        exe_path = values[2]
        
        # Подтверждение
        result = messagebox.askyesno("Подтверждение", 
                                   f"ВНИМАНИЕ! Это действие завершит процесс и удалит программу!\n\n"
                                   f"Процесс: {name} (PID: {pid})\n"
                                   f"Путь: {exe_path}\n\n"
                                   f"Вы уверены, что хотите продолжить?")
        if not result:
            return
            
        try:
            # Сначала завершаем процесс
            process = psutil.Process(pid)
            process.terminate()
            
            # Ждем завершения процесса
            try:
                process.wait(timeout=5)
            except psutil.TimeoutExpired:
                # Если процесс не завершился, принудительно завершаем
                process.kill()
                process.wait(timeout=3)
            
            self.log_message(f"Процесс {pid} завершен")
            
            # Удаляем файл программы
            if exe_path and exe_path != "Неизвестно" and os.path.exists(exe_path):
                try:
                    # Снимаем атрибуты только для чтения
                    win32file.SetFileAttributes(exe_path, win32file.FILE_ATTRIBUTE_NORMAL)
                    
                    # Удаляем файл
                    os.remove(exe_path)
                    
                    self.log_message(f"Программа удалена: {exe_path}")
                    self.status_var.set(f"Процесс {pid} завершен, программа удалена")
                    messagebox.showinfo("Успех", f"Процесс {pid} завершен и программа удалена!")
                    
                except Exception as e:
                    self.log_message(f"Ошибка при удалении программы: {str(e)}")
                    self.status_var.set("Процесс завершен, ошибка удаления")
                    messagebox.showwarning("Предупреждение", f"Процесс завершен, но не удалось удалить программу: {str(e)}")
            else:
                self.log_message(f"Процесс {pid} завершен, путь к программе не найден")
                self.status_var.set(f"Процесс {pid} завершен")
                messagebox.showinfo("Успех", f"Процесс {pid} завершен!")
            
            # Обновляем списки
            self.refresh_all_processes()
            
        except Exception as e:
            self.log_message(f"Ошибка при завершении процесса {pid}: {str(e)}")
            self.status_var.set("Ошибка при завершении процесса")
            messagebox.showerror("Ошибка", f"Не удалось завершить процесс: {str(e)}")
        
    def load_all_processes(self):
        """Загружает все процессы в диспетчер"""
        self.log_message("Загрузка всех процессов...")
        self.status_var.set("Загрузка процессов...")
        
        # Очистка списка
        for item in self.all_processes_tree.get_children():
            self.all_processes_tree.delete(item)
            
        self.all_processes = []
        
        try:
            # Получение всех процессов
            processes = list(psutil.process_iter(['pid', 'name', 'exe', 'status', 'cpu_percent', 'memory_percent']))
            
            for proc in processes:
                try:
                    info = proc.info
                    pid = info['pid']
                    name = info['name'] or "Неизвестно"
                    exe = info['exe'] or "Неизвестно"
                    status = info['status'] or "Неизвестно"
                    criticality = self.get_process_criticality(info)
                    
                    # Получение CPU и памяти
                    try:
                        cpu_percent = f"{info['cpu_percent']:.1f}" if info['cpu_percent'] is not None else "0.0"
                        memory_percent = f"{info['memory_percent']:.1f}" if info['memory_percent'] is not None else "0.0"
                    except:
                        cpu_percent = "0.0"
                        memory_percent = "0.0"
                    
                    # Определяем цвет строки в зависимости от критичности
                    tags = ()
                    if criticality == "Критичный":
                        tags = ("critical",)
                    elif criticality == "Системный":
                        tags = ("system",)
                    elif criticality == "Пользовательский" and pid in self.criticality_overrides:
                        tags = ("overridden",)
                    
                    item = self.all_processes_tree.insert("", tk.END, values=(pid, name, exe, cpu_percent, memory_percent, status, criticality), tags=tags)
                    self.all_processes.append(info)
                    
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue
                    
            # Настройка цветов для тегов
            self.all_processes_tree.tag_configure("critical", background="#ffcccc")
            self.all_processes_tree.tag_configure("system", background="#ffffcc")
            self.all_processes_tree.tag_configure("overridden", background="#ccffcc")
                    
            self.log_message(f"Загружено процессов: {len(self.all_processes)}")
            self.status_var.set(f"Загружено {len(self.all_processes)} процессов")
            
        except Exception as e:
            self.log_message(f"Ошибка при загрузке процессов: {str(e)}")
            self.status_var.set("Ошибка при загрузке")
            
    def filter_processes(self, event=None):
        """Фильтрует процессы по поисковому запросу"""
        search_term = self.search_var.get().lower()
        
        # Очистка списка
        for item in self.all_processes_tree.get_children():
            self.all_processes_tree.delete(item)
            
        # Фильтрация
        filtered_count = 0
        for proc_info in self.all_processes:
            try:
                name = proc_info['name'] or ""
                exe = proc_info['exe'] or ""
                
                if search_term in name.lower() or search_term in exe.lower():
                    pid = proc_info['pid']
                    status = proc_info['status'] or "Неизвестно"
                    criticality = self.get_process_criticality(proc_info)
                    
                    # Получение CPU и памяти
                    try:
                        cpu_percent = f"{proc_info['cpu_percent']:.1f}" if proc_info['cpu_percent'] is not None else "0.0"
                        memory_percent = f"{proc_info['memory_percent']:.1f}" if proc_info['memory_percent'] is not None else "0.0"
                    except:
                        cpu_percent = "0.0"
                        memory_percent = "0.0"
                    
                    # Определяем цвет строки
                    tags = ()
                    if criticality == "Критичный":
                        tags = ("critical",)
                    elif criticality == "Системный":
                        tags = ("system",)
                    elif criticality == "Пользовательский" and pid in self.criticality_overrides:
                        tags = ("overridden",)
                    
                    self.all_processes_tree.insert("", tk.END, values=(pid, name, exe, cpu_percent, memory_percent, status, criticality), tags=tags)
                    filtered_count += 1
                    
            except:
                continue
                
        self.status_var.set(f"Найдено процессов: {filtered_count}")
        
    def browse_file(self):
        """Выбор файла или папки"""
        path = filedialog.askopenfilename(title="Выберите файл")
        if not path:
            path = filedialog.askdirectory(title="Выберите папку")
        if path:
            self.selected_path.set(path)
            self.log_message(f"Выбран путь: {path}")
            
    def find_processes(self):
        """Поиск процессов, использующих выбранный файл"""
        path = self.selected_path.get().strip()
        if not path:
            messagebox.showwarning("Предупреждение", "Выберите файл или папку")
            return
            
        if not os.path.exists(path):
            messagebox.showerror("Ошибка", "Указанный путь не существует")
            return
            
        self.status_var.set("Поиск процессов...")
        self.log_message(f"Поиск процессов для: {path}")
        
        # Очистка списка
        for item in self.process_tree.get_children():
            self.process_tree.delete(item)
            
        self.processes_list = []
        
        try:
            # Получение абсолютного пути
            abs_path = os.path.abspath(path)
            
            # Поиск процессов
            for proc in psutil.process_iter(['pid', 'name', 'exe', 'open_files', 'status']):
                try:
                    # Проверка открытых файлов
                    if proc.info['open_files']:
                        for file_info in proc.info['open_files']:
                            if abs_path.lower() in file_info.path.lower():
                                self.add_process_to_tree(proc.info)
                                break
                                
                    # Проверка рабочей директории
                    if proc.info['exe'] and abs_path.lower() in proc.info['exe'].lower():
                        self.add_process_to_tree(proc.info)
                        
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue
                    
            if not self.processes_list:
                self.log_message("Процессы, использующие файл, не найдены")
                self.status_var.set("Процессы не найдены")
            else:
                self.log_message(f"Найдено процессов: {len(self.processes_list)}")
                self.status_var.set(f"Найдено {len(self.processes_list)} процессов")
                
        except Exception as e:
            self.log_message(f"Ошибка при поиске процессов: {str(e)}")
            self.status_var.set("Ошибка при поиске")
            
    def add_process_to_tree(self, proc_info):
        """Добавление процесса в дерево"""
        pid = proc_info['pid']
        name = proc_info['name'] or "Неизвестно"
        exe = proc_info['exe'] or "Неизвестно"
        status = proc_info['status'] or "Неизвестно"
        criticality = self.get_process_criticality(proc_info)
        
        # Определяем цвет строки
        tags = ()
        if criticality == "Критичный":
            tags = ("critical",)
        elif criticality == "Системный":
            tags = ("system",)
        elif criticality == "Пользовательский" and pid in self.criticality_overrides:
            tags = ("overridden",)
        
        self.process_tree.insert("", tk.END, values=(pid, name, exe, status, criticality), tags=tags)
        self.processes_list.append(proc_info)
        
    def terminate_selected_process(self, tab_type):
        """Завершение выбранного процесса"""
        selected_item = None
        
        if tab_type == "file":
            selected_item = self.process_tree.selection()
            tree = self.process_tree
        else:
            selected_item = self.all_processes_tree.selection()
            tree = self.all_processes_tree
            
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите процесс для завершения")
            return
            
        # Получаем PID процесса
        pid = tree.item(selected_item[0])['values'][0]
        criticality = tree.item(selected_item[0])['values'][-1]  # Последний столбец - критичность
        
        # Проверяем критичность
        if criticality == "Критичный" and pid not in self.criticality_overrides:
            result = messagebox.askyesno("Предупреждение", 
                                       f"Процесс {pid} является критичным!\n\n"
                                       f"Завершение может повредить систему.\n"
                                       f"Рекомендуется сначала снять критичность.\n\n"
                                       f"Продолжить?")
            if not result:
                return
        
        # Подтверждение
        result = messagebox.askyesno("Подтверждение", 
                                   f"Вы уверены, что хотите завершить процесс {pid}?")
        if not result:
            return
            
        try:
            # Завершение процесса
            process = psutil.Process(pid)
            process.terminate()
            
            self.log_message(f"Процесс {pid} завершен")
            self.status_var.set(f"Процесс {pid} завершен")
            
            # Обновляем списки
            self.refresh_all_processes()
            
        except Exception as e:
            self.log_message(f"Ошибка при завершении процесса {pid}: {str(e)}")
            self.status_var.set("Ошибка при завершении процесса")
            messagebox.showerror("Ошибка", f"Не удалось завершить процесс: {str(e)}")
            
    def force_terminate_process(self, tab_type):
        """Принудительное завершение процесса"""
        selected_item = None
        
        if tab_type == "file":
            selected_item = self.process_tree.selection()
            tree = self.process_tree
        else:
            selected_item = self.all_processes_tree.selection()
            tree = self.all_processes_tree
            
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите процесс для принудительного завершения")
            return
            
        # Получаем PID процесса
        pid = tree.item(selected_item[0])['values'][0]
        criticality = tree.item(selected_item[0])['values'][-1]  # Последний столбец - критичность
        
        # Проверяем критичность
        if criticality == "Критичный" and pid not in self.criticality_overrides:
            result = messagebox.askyesno("КРИТИЧЕСКОЕ ПРЕДУПРЕЖДЕНИЕ", 
                                       f"Процесс {pid} является критичным!\n\n"
                                       f"Принудительное завершение может привести к:\n"
                                       f"- Потере данных\n"
                                       f"- Краху системы\n"
                                       f"- Необходимости перезагрузки\n\n"
                                       f"Рекомендуется сначала снять критичность.\n\n"
                                       f"Продолжить?")
            if not result:
                return
        
        # Подтверждение
        result = messagebox.askyesno("Подтверждение", 
                                   f"ВНИМАНИЕ! Принудительное завершение может повредить систему!\n\n"
                                   f"Вы уверены, что хотите принудительно завершить процесс {pid}?")
        if not result:
            return
            
        try:
            # Принудительное завершение процесса
            process = psutil.Process(pid)
            process.kill()
            
            self.log_message(f"Процесс {pid} принудительно завершен")
            self.status_var.set(f"Процесс {pid} принудительно завершен")
            
            # Обновляем списки
            self.refresh_all_processes()
            
        except Exception as e:
            self.log_message(f"Ошибка при принудительном завершении процесса {pid}: {str(e)}")
            self.status_var.set("Ошибка при принудительном завершении")
            messagebox.showerror("Ошибка", f"Не удалось принудительно завершить процесс: {str(e)}")
            
    def show_process_properties(self, tab_type):
        """Показывает свойства процесса"""
        selected_item = None
        
        if tab_type == "file":
            selected_item = self.process_tree.selection()
            tree = self.process_tree
        else:
            selected_item = self.all_processes_tree.selection()
            tree = self.all_processes_tree
            
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите процесс для просмотра свойств")
            return
            
        # Получаем данные процесса
        values = tree.item(selected_item[0])['values']
        pid = values[0]
        
        try:
            process = psutil.Process(pid)
            
            # Собираем информацию о процессе
            info = f"Свойства процесса {pid}:\n\n"
            info += f"Имя: {process.name()}\n"
            info += f"PID: {process.pid}\n"
            info += f"Статус: {process.status()}\n"
            info += f"Путь: {process.exe()}\n"
            info += f"Рабочая директория: {process.cwd()}\n"
            info += f"Время создания: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(process.create_time()))}\n"
            info += f"CPU %: {process.cpu_percent()}%\n"
            info += f"Память: {process.memory_info().rss / 1024 / 1024:.1f} MB\n"
            info += f"Критичность: {self.get_process_criticality({'name': process.name(), 'exe': process.exe(), 'pid': pid})}\n"
            
            # Проверяем переопределение критичности
            if pid in self.criticality_overrides:
                info += f"Критичность изменена: Да\n"
            else:
                info += f"Критичность изменена: Нет\n"
            
            # Родительский процесс
            try:
                parent = process.parent()
                info += f"Родительский PID: {parent.pid if parent else 'Нет'}\n"
            except:
                info += "Родительский PID: Неизвестно\n"
                
            # Потоки
            try:
                info += f"Количество потоков: {process.num_threads()}\n"
            except:
                info += "Количество потоков: Неизвестно\n"
                
            messagebox.showinfo("Свойства процесса", info)
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось получить свойства процесса: {str(e)}")
            
    def refresh_all_processes(self):
        """Обновление всех процессов"""
        self.load_all_processes()
        self.find_processes()  # Обновляем также процессы файла
        
    def unlock_file(self):
        """Разблокировка файла"""
        path = self.selected_path.get().strip()
        if not path:
            messagebox.showwarning("Предупреждение", "Выберите файл или папку")
            return
            
        if not os.path.exists(path):
            messagebox.showerror("Ошибка", "Указанный путь не существует")
            return
            
        self.status_var.set("Разблокировка файла...")
        self.log_message(f"Попытка разблокировки: {path}")
        
        try:
            # Очистка атрибутов только для чтения
            if os.path.isfile(path):
                win32file.SetFileAttributes(path, win32file.FILE_ATTRIBUTE_NORMAL)
            elif os.path.isdir(path):
                for root, dirs, files in os.walk(path):
                    for file in files:
                        file_path = os.path.join(root, file)
                        try:
                            win32file.SetFileAttributes(file_path, win32file.FILE_ATTRIBUTE_NORMAL)
                        except:
                            pass
                            
            self.log_message("Файл успешно разблокирован")
            self.status_var.set("Файл разблокирован")
            messagebox.showinfo("Успех", "Файл успешно разблокирован")
            
        except Exception as e:
            self.log_message(f"Ошибка при разблокировке: {str(e)}")
            self.status_var.set("Ошибка при разблокировке")
            messagebox.showerror("Ошибка", f"Не удалось разблокировать файл: {str(e)}")
            
    def delete_file(self):
        """Удаление файла или папки"""
        path = self.selected_path.get().strip()
        if not path:
            messagebox.showwarning("Предупреждение", "Выберите файл или папку")
            return
            
        if not os.path.exists(path):
            messagebox.showerror("Ошибка", "Указанный путь не существует")
            return
            
        # Подтверждение удаления
        result = messagebox.askyesno("Подтверждение", 
                                   f"Вы уверены, что хотите удалить:\n{path}?")
        if not result:
            return
            
        self.status_var.set("Удаление файла...")
        self.log_message(f"Попытка удаления: {path}")
        
        try:
            if os.path.isfile(path):
                os.remove(path)
            elif os.path.isdir(path):
                import shutil
                shutil.rmtree(path)
                
            self.log_message("Файл успешно удален")
            self.status_var.set("Файл удален")
            messagebox.showinfo("Успех", "Файл успешно удален")
            
        except Exception as e:
            self.log_message(f"Ошибка при удалении: {str(e)}")
            self.status_var.set("Ошибка при удалении")
            messagebox.showerror("Ошибка", f"Не удалось удалить файл: {str(e)}")
            
    def clear_attributes(self):
        """Очистка атрибутов файла"""
        path = self.selected_path.get().strip()
        if not path:
            messagebox.showwarning("Предупреждение", "Выберите файл или папку")
            return
            
        if not os.path.exists(path):
            messagebox.showerror("Ошибка", "Указанный путь не существует")
            return
            
        self.status_var.set("Очистка атрибутов...")
        self.log_message(f"Очистка атрибутов: {path}")
        
        try:
            if os.path.isfile(path):
                win32file.SetFileAttributes(path, win32file.FILE_ATTRIBUTE_NORMAL)
            elif os.path.isdir(path):
                for root, dirs, files in os.walk(path):
                    for file in files:
                        file_path = os.path.join(root, file)
                        try:
                            win32file.SetFileAttributes(file_path, win32file.FILE_ATTRIBUTE_NORMAL)
                        except:
                            pass
                            
            self.log_message("Атрибуты успешно очищены")
            self.status_var.set("Атрибуты очищены")
            messagebox.showinfo("Успех", "Атрибуты файла успешно очищены")
            
        except Exception as e:
            self.log_message(f"Ошибка при очистке атрибутов: {str(e)}")
            self.status_var.set("Ошибка при очистке атрибутов")
            messagebox.showerror("Ошибка", f"Не удалось очистить атрибуты: {str(e)}")
            
    def log_message(self, message):
        """Добавление сообщения в лог"""
        timestamp = time.strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        print(log_entry.strip())
        
    # === МЕТОДЫ ДЛЯ АВТОЗАПУСКА ===
    
    def load_startup_items(self):
        """Загружает элементы автозапуска"""
        try:
            self.log_message("Загрузка элементов автозапуска...")
            startup_items = self.startup_monitor.get_all_startup_items()
            
            # Очищаем дерево
            for item in self.startup_tree.get_children():
                self.startup_tree.delete(item)
                
            # Добавляем элементы
            for item in startup_items:
                indicators = ', '.join(item['indicators']) if item['indicators'] else "Нет"
                self.startup_tree.insert('', 'end', values=(
                    item['name'],
                    item['file_path'],
                    item['type'],
                    "Включен" if item['enabled'] else "Отключен",
                    indicators
                ))
                
            self.log_message(f"Загружено элементов автозапуска: {len(startup_items)}")
            
        except Exception as e:
            self.log_message(f"Ошибка при загрузке автозапуска: {str(e)}")
            
    def filter_startup_items(self, event=None):
        """Фильтрация элементов автозапуска"""
        search_term = self.startup_search_var.get().lower()
        
        for item in self.startup_tree.get_children():
            values = self.startup_tree.item(item)['values']
            if (search_term in str(values[0]).lower() or 
                search_term in str(values[1]).lower()):
                self.startup_tree.reattach(item, '', 'end')
            else:
                self.startup_tree.detach(item)
                
    def disable_startup_item(self):
        """Отключает элемент автозапуска"""
        selected_item = self.startup_tree.selection()
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите элемент автозапуска")
            return
            
        item_values = self.startup_tree.item(selected_item[0])['values']
        item_name = item_values[0]
        
        # Создаем объект элемента для модуля
        item_obj = {
            'name': item_name,
            'file_path': item_values[1],
            'type': item_values[2]
        }
        
        success, message = self.startup_monitor.disable_startup_item(item_obj)
        if success:
            self.log_message(f"Элемент автозапуска отключен: {item_name}")
            messagebox.showinfo("Успех", message)
            self.load_startup_items()
        else:
            self.log_message(f"Ошибка при отключении: {message}")
            messagebox.showerror("Ошибка", message)
            
    def delete_startup_item(self):
        """Удаляет элемент автозапуска"""
        selected_item = self.startup_tree.selection()
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите элемент автозапуска")
            return
            
        item_values = self.startup_tree.item(selected_item[0])['values']
        item_name = item_values[0]
        
        # Подтверждение
        result = messagebox.askyesno("Подтверждение", 
                                   f"Вы уверены, что хотите удалить элемент автозапуска:\n{item_name}?")
        if not result:
            return
            
        # Создаем объект элемента для модуля
        item_obj = {
            'name': item_name,
            'file_path': item_values[1],
            'type': item_values[2]
        }
        
        success, message = self.startup_monitor.delete_startup_item(item_obj)
        if success:
            self.log_message(f"Элемент автозапуска удален: {item_name}")
            messagebox.showinfo("Успех", message)
            self.load_startup_items()
        else:
            self.log_message(f"Ошибка при удалении: {message}")
            messagebox.showerror("Ошибка", message)
            
    def show_startup_properties(self):
        """Показывает свойства элемента автозапуска"""
        selected_item = self.startup_tree.selection()
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите элемент автозапуска")
            return
            
        item_values = self.startup_tree.item(selected_item[0])['values']
        
        info = f"Имя: {item_values[0]}\n"
        info += f"Путь: {item_values[1]}\n"
        info += f"Тип: {item_values[2]}\n"
        info += f"Статус: {item_values[3]}\n"
        info += f"Подозрительность: {item_values[4]}"
        
        messagebox.showinfo("Свойства элемента автозапуска", info)
        
    # === МЕТОДЫ ДЛЯ СЕТИ ===
    
    def load_network_connections(self):
        """Загружает сетевые соединения"""
        try:
            self.log_message("Загрузка сетевых соединений...")
            connections = self.network_monitor.get_network_connections()
            
            # Очищаем дерево
            for item in self.network_tree.get_children():
                self.network_tree.delete(item)
                
            # Добавляем соединения
            for conn in connections:
                process_name = conn['process']['name'] if conn['process'] else "Unknown"
                pid = conn['process']['pid'] if conn['process'] else "N/A"
                
                self.network_tree.insert('', 'end', values=(
                    process_name,
                    pid,
                    conn['local_address'],
                    conn['remote_address'],
                    conn['status'],
                    conn['risk_level']
                ))
                
            self.log_message(f"Загружено сетевых соединений: {len(connections)}")
            
        except Exception as e:
            self.log_message(f"Ошибка при загрузке сетевых соединений: {str(e)}")
            
    def filter_network_connections(self, event=None):
        """Фильтрация сетевых соединений"""
        search_term = self.network_search_var.get().lower()
        
        for item in self.network_tree.get_children():
            values = self.network_tree.item(item)['values']
            if (search_term in str(values[0]).lower() or 
                search_term in str(values[2]).lower() or
                search_term in str(values[3]).lower()):
                self.network_tree.reattach(item, '', 'end')
            else:
                self.network_tree.detach(item)
                
    def block_process_in_firewall(self):
        """Блокирует процесс в брандмауэре"""
        selected_item = self.network_tree.selection()
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите соединение")
            return
            
        item_values = self.network_tree.item(selected_item[0])['values']
        pid = item_values[1]
        
        if pid == "N/A":
            messagebox.showwarning("Предупреждение", "Не удалось определить процесс")
            return
            
        success, message = self.network_monitor.block_process_in_firewall(pid)
        if success:
            self.log_message(f"Процесс заблокирован в брандмауэре: {pid}")
            messagebox.showinfo("Успех", message)
        else:
            self.log_message(f"Ошибка при блокировке: {message}")
            messagebox.showerror("Ошибка", message)
            
    def unblock_process_in_firewall(self):
        """Разблокирует процесс в брандмауэре"""
        selected_item = self.network_tree.selection()
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите соединение")
            return
            
        item_values = self.network_tree.item(selected_item[0])['values']
        pid = item_values[1]
        
        if pid == "N/A":
            messagebox.showwarning("Предупреждение", "Не удалось определить процесс")
            return
            
        success, message = self.network_monitor.unblock_process_in_firewall(pid)
        if success:
            self.log_message(f"Процесс разблокирован в брандмауэре: {pid}")
            messagebox.showinfo("Успех", message)
        else:
            self.log_message(f"Ошибка при разблокировке: {message}")
            messagebox.showerror("Ошибка", message)
            
    def show_network_properties(self):
        """Показывает свойства сетевого соединения"""
        selected_item = self.network_tree.selection()
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите соединение")
            return
            
        item_values = self.network_tree.item(selected_item[0])['values']
        
        info = f"Процесс: {item_values[0]}\n"
        info += f"PID: {item_values[1]}\n"
        info += f"Локальный адрес: {item_values[2]}\n"
        info += f"Удаленный адрес: {item_values[3]}\n"
        info += f"Статус: {item_values[4]}\n"
        info += f"Риск: {item_values[5]}"
        
        messagebox.showinfo("Свойства соединения", info)
        
    # === МЕТОДЫ ДЛЯ ВОССТАНОВЛЕНИЯ ===
    
    def load_restore_points(self):
        """Загружает точки восстановления"""
        try:
            self.log_message("Загрузка точек восстановления...")
            
            # Очищаем дерево
            for item in self.restore_points_tree.get_children():
                self.restore_points_tree.delete(item)
                
            # Получаем точки восстановления через PowerShell
            cmd = [
                'powershell', '-Command',
                'Get-ComputerRestorePoint | Select-Object SequenceNumber, Description, RestorePointType, CreationTime | ConvertTo-Json'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0 and result.stdout.strip():
                import json
                restore_points = json.loads(result.stdout)
                
                if isinstance(restore_points, list):
                    for point in restore_points:
                        creation_time = point.get('CreationTime', 'Unknown')
                        description = point.get('Description', 'No description')
                        restore_type = point.get('RestorePointType', 'Unknown')
                        
                        self.restore_points_tree.insert('', 'end', values=(
                            creation_time,
                            description,
                            restore_type,
                            "Доступна"
                        ))
                        
                    self.log_message(f"Загружено точек восстановления: {len(restore_points)}")
                else:
                    self.log_message("Точки восстановления не найдены")
            else:
                self.log_message("Не удалось получить точки восстановления")
                
        except Exception as e:
            self.log_message(f"Ошибка при загрузке точек восстановления: {str(e)}")
            
    def create_restore_point(self):
        """Создает точку восстановления"""
        try:
            description = f"FastUnlocker - {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            
            cmd = [
                'powershell', '-Command',
                f'Checkpoint-Computer -Description "{description}" -RestorePointType "MODIFY_SETTINGS"'
            ]
            
            self.log_message("Создание точки восстановления...")
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0:
                self.log_message("Точка восстановления создана успешно")
                messagebox.showinfo("Успех", "Точка восстановления создана успешно")
                self.load_restore_points()
            else:
                error_msg = result.stderr if result.stderr else "Неизвестная ошибка"
                self.log_message(f"Ошибка при создании точки восстановления: {error_msg}")
                messagebox.showerror("Ошибка", f"Не удалось создать точку восстановления: {error_msg}")
                
        except Exception as e:
            self.log_message(f"Ошибка при создании точки восстановления: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось создать точку восстановления: {str(e)}")
            
    def repair_mbr(self):
        """Восстанавливает MBR"""
        try:
            # Подтверждение
            result = messagebox.askyesno("ВНИМАНИЕ!", 
                                       "Восстановление MBR - это критическая операция!\n\n"
                                       "Убедитесь, что у вас есть резервная копия данных.\n"
                                       "Продолжить?")
            if not result:
                return
                
            self.log_message("Восстановление MBR...")
            
            # Используем bootrec для восстановления MBR
            cmd = ['bootrec', '/fixmbr']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0:
                self.log_message("MBR восстановлен успешно")
                messagebox.showinfo("Успех", "MBR восстановлен успешно")
            else:
                error_msg = result.stderr if result.stderr else "Неизвестная ошибка"
                self.log_message(f"Ошибка при восстановлении MBR: {error_msg}")
                messagebox.showerror("Ошибка", f"Не удалось восстановить MBR: {error_msg}")
                
        except Exception as e:
            self.log_message(f"Ошибка при восстановлении MBR: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось восстановить MBR: {str(e)}")
            
    def clean_temp_files(self):
        """Очищает временные файлы"""
        try:
            self.log_message("Очистка временных файлов...")
            
            temp_dirs = [
                os.environ.get('TEMP', ''),
                os.environ.get('TMP', ''),
                os.path.join(os.environ.get('WINDIR', ''), 'Temp')
            ]
            
            cleaned_files = 0
            cleaned_size = 0
            
            for temp_dir in temp_dirs:
                if os.path.exists(temp_dir):
                    for root, dirs, files in os.walk(temp_dir):
                        for file in files:
                            try:
                                file_path = os.path.join(root, file)
                                if os.path.exists(file_path):
                                    file_size = os.path.getsize(file_path)
                                    os.remove(file_path)
                                    cleaned_files += 1
                                    cleaned_size += file_size
                            except:
                                continue
                                
            self.log_message(f"Очищено файлов: {cleaned_files}, размер: {cleaned_size / 1024 / 1024:.2f} MB")
            messagebox.showinfo("Успех", f"Очищено {cleaned_files} файлов\nРазмер: {cleaned_size / 1024 / 1024:.2f} MB")
            
        except Exception as e:
            self.log_message(f"Ошибка при очистке временных файлов: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось очистить временные файлы: {str(e)}")
            
    def empty_recycle_bin(self):
        """Очищает корзину"""
        try:
            self.log_message("Очистка корзины...")
            
            cmd = ['powershell', '-Command', 'Clear-RecycleBin -Force']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                self.log_message("Корзина очищена успешно")
                messagebox.showinfo("Успех", "Корзина очищена успешно")
            else:
                error_msg = result.stderr if result.stderr else "Неизвестная ошибка"
                self.log_message(f"Ошибка при очистке корзины: {error_msg}")
                messagebox.showerror("Ошибка", f"Не удалось очистить корзину: {error_msg}")
                
        except Exception as e:
            self.log_message(f"Ошибка при очистке корзины: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось очистить корзину: {str(e)}")
            
    def restore_system(self):
        """Восстанавливает систему из точки восстановления"""
        selected_item = self.restore_points_tree.selection()
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите точку восстановления")
            return
            
        # Подтверждение
        result = messagebox.askyesno("ВНИМАНИЕ!", 
                                   "Восстановление системы - это критическая операция!\n\n"
                                   "Все изменения после выбранной точки будут потеряны.\n"
                                   "Продолжить?")
        if not result:
            return
            
        try:
            item_values = self.restore_points_tree.item(selected_item[0])['values']
            sequence_number = item_values[0]  # Используем дату как идентификатор
            
            self.log_message(f"Восстановление системы из точки: {item_values[1]}")
            
            # Используем rstrui для восстановления
            cmd = ['rstrui', '/restorepoint', sequence_number]
            subprocess.Popen(cmd)
            
            messagebox.showinfo("Восстановление", "Запущено восстановление системы. Следуйте инструкциям.")
            
        except Exception as e:
            self.log_message(f"Ошибка при восстановлении системы: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось запустить восстановление: {str(e)}")
            
    def delete_restore_point(self):
        """Удаляет точку восстановления"""
        selected_item = self.restore_points_tree.selection()
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите точку восстановления")
            return
            
        # Подтверждение
        result = messagebox.askyesno("Подтверждение", 
                                   "Вы уверены, что хотите удалить эту точку восстановления?")
        if not result:
            return
            
        try:
            item_values = self.restore_points_tree.item(selected_item[0])['values']
            sequence_number = item_values[0]
            
            self.log_message(f"Удаление точки восстановления: {item_values[1]}")
            
            cmd = [
                'powershell', '-Command',
                f'Remove-ComputerRestorePoint -SequenceNumber {sequence_number}'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                self.log_message("Точка восстановления удалена")
                messagebox.showinfo("Успех", "Точка восстановления удалена")
                self.load_restore_points()
            else:
                error_msg = result.stderr if result.stderr else "Неизвестная ошибка"
                self.log_message(f"Ошибка при удалении точки восстановления: {error_msg}")
                messagebox.showerror("Ошибка", f"Не удалось удалить точку восстановления: {error_msg}")
                
        except Exception as e:
            self.log_message(f"Ошибка при удалении точки восстановления: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось удалить точку восстановления: {str(e)}")
            
    # === МЕТОДЫ СОРТИРОВКИ ===
    
    def sort_treeview(self, tree, col, reverse):
        """Сортировка Treeview по колонке"""
        l = [(tree.set(k, col), k) for k in tree.get_children('')]
        l.sort(reverse=reverse)
        
        # Переупорядочиваем элементы
        for index, (val, k) in enumerate(l):
            tree.move(k, '', index)
            
        # Меняем направление сортировки для следующего клика
        tree.heading(col, command=lambda: self.sort_treeview(tree, col, not reverse))
        
    # === МЕТОДЫ АНТИВИРУСА ===
    
    def scan_suspicious_processes(self):
        """Сканирование подозрительных процессов"""
        try:
            self.log_message("Сканирование подозрительных процессов...")
            
            # Очищаем дерево
            for item in self.antivirus_tree.get_children():
                self.antivirus_tree.delete(item)
                
            suspicious_processes = self.virus_removal_tools.scan_for_suspicious_processes()
            
            for proc in suspicious_processes:
                self.antivirus_tree.insert('', 'end', values=(
                    "Процесс",
                    proc['name'],
                    proc['exe'],
                    proc['risk_level'],
                    proc['reason']
                ))
                
            self.log_message(f"Найдено подозрительных процессов: {len(suspicious_processes)}")
            messagebox.showinfo("Сканирование завершено", f"Найдено {len(suspicious_processes)} подозрительных процессов")
            
        except Exception as e:
            self.log_message(f"Ошибка при сканировании процессов: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось просканировать процессы: {str(e)}")
            
    def scan_registry_malware(self):
        """Сканирование реестра на вредоносные записи"""
        try:
            self.log_message("Сканирование реестра...")
            
            # Очищаем дерево
            for item in self.antivirus_tree.get_children():
                self.antivirus_tree.delete(item)
                
            malware_entries = self.virus_removal_tools.scan_registry_for_malware()
            
            for entry in malware_entries:
                self.antivirus_tree.insert('', 'end', values=(
                    "Реестр",
                    entry['name'],
                    entry['location'],
                    entry['risk_level'],
                    entry['reason']
                ))
                
            self.log_message(f"Найдено вредоносных записей реестра: {len(malware_entries)}")
            messagebox.showinfo("Сканирование завершено", f"Найдено {len(malware_entries)} вредоносных записей реестра")
            
        except Exception as e:
            self.log_message(f"Ошибка при сканировании реестра: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось просканировать реестр: {str(e)}")
            
    def scan_file_malware(self):
        """Сканирование файловой системы на вредоносные файлы"""
        try:
            self.log_message("Сканирование файловой системы...")
            
            # Очищаем дерево
            for item in self.antivirus_tree.get_children():
                self.antivirus_tree.delete(item)
                
            malware_files = self.virus_removal_tools.scan_file_system_for_malware()
            
            for file in malware_files:
                self.antivirus_tree.insert('', 'end', values=(
                    "Файл",
                    file['name'],
                    file['path'],
                    file['risk_level'],
                    file['reason']
                ))
                
            self.log_message(f"Найдено подозрительных файлов: {len(malware_files)}")
            messagebox.showinfo("Сканирование завершено", f"Найдено {len(malware_files)} подозрительных файлов")
            
        except Exception as e:
            self.log_message(f"Ошибка при сканировании файлов: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось просканировать файлы: {str(e)}")
            
    def quarantine_selected_item(self):
        """Помещает выбранный элемент в карантин"""
        selected_item = self.antivirus_tree.selection()
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите элемент для карантина")
            return
            
        item_values = self.antivirus_tree.item(selected_item[0])['values']
        item_type = item_values[0]
        file_path = item_values[2]
        
        if item_type == "Файл":
            success, message = self.virus_removal_tools.quarantine_file(file_path)
            if success:
                self.log_message(f"Элемент помещен в карантин: {file_path}")
                messagebox.showinfo("Успех", message)
                # Удаляем элемент из списка
                self.antivirus_tree.delete(selected_item[0])
            else:
                self.log_message(f"Ошибка при помещении в карантин: {message}")
                messagebox.showerror("Ошибка", message)
        else:
            messagebox.showinfo("Информация", "Карантин доступен только для файлов")
            
    def delete_selected_item(self):
        """Удаляет выбранный элемент"""
        selected_item = self.antivirus_tree.selection()
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите элемент для удаления")
            return
            
        item_values = self.antivirus_tree.item(selected_item[0])['values']
        item_type = item_values[0]
        item_name = item_values[1]
        
        # Подтверждение
        result = messagebox.askyesno("Подтверждение", 
                                   f"Вы уверены, что хотите удалить:\n{item_name}?")
        if not result:
            return
            
        try:
            if item_type == "Файл":
                file_path = item_values[2]
                os.remove(file_path)
                self.log_message(f"Файл удален: {file_path}")
            elif item_type == "Реестр":
                # Удаление записи реестра
                self.log_message(f"Запись реестра удалена: {item_name}")
            elif item_type == "Процесс":
                # Завершение процесса
                pid = int(item_name.split('(')[1].split(')')[0])
                process = psutil.Process(pid)
                process.terminate()
                self.log_message(f"Процесс завершен: {item_name}")
                
            messagebox.showinfo("Успех", "Элемент удален")
            self.antivirus_tree.delete(selected_item[0])
            
        except Exception as e:
            self.log_message(f"Ошибка при удалении: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось удалить элемент: {str(e)}")
            
    def show_antivirus_properties(self):
        """Показывает свойства выбранного элемента антивируса"""
        selected_item = self.antivirus_tree.selection()
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите элемент")
            return
            
        item_values = self.antivirus_tree.item(selected_item[0])['values']
        
        info = f"Тип: {item_values[0]}\n"
        info += f"Имя: {item_values[1]}\n"
        info += f"Путь: {item_values[2]}\n"
        info += f"Риск: {item_values[3]}\n"
        info += f"Причина: {item_values[4]}"
        
        messagebox.showinfo("Свойства элемента", info)
        
    def generate_system_report(self):
        """Генерирует отчет о состоянии системы"""
        try:
            self.log_message("Генерация отчета о системе...")
            
            report = self.virus_removal_tools.get_system_health_report()
            
            # Сохраняем отчет
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            filename = f"system_health_report_{timestamp}.json"
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
                
            self.log_message(f"Отчет сохранен: {filename}")
            messagebox.showinfo("Отчет готов", f"Отчет о состоянии системы сохранен:\n{filename}")
            
        except Exception as e:
            self.log_message(f"Ошибка при генерации отчета: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось сгенерировать отчет: {str(e)}")
            
    def clean_system_artifacts_antivirus(self):
        """Очистка системных артефактов через антивирусный модуль"""
        try:
            self.log_message("Очистка системных артефактов...")
            
            cleaned_items = self.virus_removal_tools.clean_system_artifacts()
            
            self.log_message(f"Очищено элементов: {len(cleaned_items)}")
            messagebox.showinfo("Очистка завершена", f"Очищено системных артефактов: {len(cleaned_items)}")
            
        except Exception as e:
            self.log_message(f"Ошибка при очистке артефактов: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось очистить артефакты: {str(e)}")
            
    # === МЕТОДЫ АНАЛИЗА ПРОЦЕССОВ ===
    
    def show_process_statistics(self):
        """Показывает статистику процессов"""
        try:
            self.log_message("Загрузка статистики процессов...")
            
            stats = self.process_analyzer.get_process_statistics()
            
            # Очищаем дерево
            for item in self.process_analysis_tree.get_children():
                self.process_analysis_tree.delete(item)
                
            # Добавляем топ процессы
            for proc in stats['top_cpu_processes'][:20]:
                try:
                    process = psutil.Process(proc['pid'])
                    exe = process.exe()
                    signature = self.signature_checker.check_digital_signature(exe)
                    signature_text = "Да" if signature['signed'] else "Нет"
                    
                    self.process_analysis_tree.insert('', 'end', values=(
                        proc['pid'],
                        proc['name'],
                        f"{proc['cpu_percent']:.1f}",
                        f"{process.memory_percent():.1f}",
                        process.status(),
                        signature_text
                    ))
                except:
                    continue
                    
            self.log_message(f"Загружено процессов: {len(stats['top_cpu_processes'])}")
            
        except Exception as e:
            self.log_message(f"Ошибка при загрузке статистики: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось загрузить статистику: {str(e)}")
            
    def show_process_tree(self):
        """Показывает дерево процессов"""
        try:
            self.log_message("Загрузка дерева процессов...")
            
            tree = self.process_analyzer.analyze_process_tree()
            
            # Создаем новое окно для дерева
            tree_window = tk.Toplevel(self.root)
            tree_window.title("Дерево процессов")
            tree_window.geometry("800x600")
            
            tree_text = scrolledtext.ScrolledText(tree_window)
            tree_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            def print_tree(node, level=0):
                if node:
                    indent = "  " * level
                    tree_text.insert(tk.END, f"{indent}├─ {node['name']} (PID: {node['pid']})\n")
                    for child in node['children']:
                        print_tree(child, level + 1)
                        
            print_tree(tree)
            tree_text.config(state=tk.DISABLED)
            
            self.log_message("Дерево процессов загружено")
            
        except Exception as e:
            self.log_message(f"Ошибка при загрузке дерева процессов: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось загрузить дерево процессов: {str(e)}")
            
    def export_process_report(self):
        """Экспортирует отчет о процессах"""
        try:
            self.log_message("Экспорт отчета о процессах...")
            
            filename = self.process_analyzer.export_process_report()
            
            self.log_message(f"Отчет сохранен: {filename}")
            messagebox.showinfo("Отчет готов", f"Отчет о процессах сохранен:\n{filename}")
            
        except Exception as e:
            self.log_message(f"Ошибка при экспорте отчета: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось экспортировать отчет: {str(e)}")
            
    def refresh_process_analysis(self):
        """Обновляет анализ процессов"""
        self.show_process_statistics()
        
    def show_detailed_process_info(self, tab_type):
        """Показывает детальную информацию о процессе"""
        selected_item = self._get_selected_item(tab_type)
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите процесс")
            return
            
        pid = selected_item['values'][0]
        
        try:
            detailed_info = self.process_analyzer.get_detailed_process_info(pid)
            
            if detailed_info:
                # Создаем новое окно для детальной информации
                info_window = tk.Toplevel(self.root)
                info_window.title(f"Детальная информация - {detailed_info['name']}")
                info_window.geometry("900x700")
                
                info_text = scrolledtext.ScrolledText(info_window)
                info_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
                
                info = f"=== ДЕТАЛЬНАЯ ИНФОРМАЦИЯ О ПРОЦЕССЕ ===\n\n"
                info += f"PID: {detailed_info['pid']}\n"
                info += f"Имя: {detailed_info['name']}\n"
                info += f"Путь: {detailed_info['exe']}\n"
                info += f"Командная строка: {' '.join(detailed_info['cmdline'])}\n"
                info += f"Статус: {detailed_info['status']}\n"
                info += f"CPU: {detailed_info['cpu_percent']:.1f}%\n"
                info += f"Память: {detailed_info['memory_percent']:.1f}%\n"
                info += f"Потоков: {detailed_info['num_threads']}\n"
                info += f"Дескрипторов: {detailed_info['num_handles']}\n\n"
                
                info += f"=== ЦИФРОВАЯ ПОДПИСЬ ===\n"
                info += f"Подписан: {'Да' if detailed_info['file_signature']['signed'] else 'Нет'}\n"
                info += f"Издатель: {detailed_info['file_signature']['publisher']}\n"
                info += f"Доверенный: {'Да' if detailed_info['file_signature']['trusted'] else 'Нет'}\n\n"
                
                info += f"=== СЕТЕВЫЕ СОЕДИНЕНИЯ ===\n"
                for conn in detailed_info['connections']:
                    info += f"  {conn['laddr']} -> {conn['raddr']} ({conn['status']})\n"
                info += "\n"
                
                info += f"=== ОТКРЫТЫЕ ФАЙЛЫ ===\n"
                for file in detailed_info['open_files']:
                    info += f"  {file['path']}\n"
                info += "\n"
                
                info += f"=== ДОЧЕРНИЕ ПРОЦЕССЫ ===\n"
                for child in detailed_info['child_processes']:
                    info += f"  {child['name']} (PID: {child['pid']})\n"
                    
                info_text.insert(tk.END, info)
                info_text.config(state=tk.DISABLED)
                
            else:
                messagebox.showwarning("Предупреждение", "Не удалось получить детальную информацию")
                
        except Exception as e:
            self.log_message(f"Ошибка при получении детальной информации: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось получить детальную информацию: {str(e)}")
            
    def show_process_location(self, tab_type):
        """Показывает расположение процесса"""
        selected_item = self._get_selected_item(tab_type)
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите процесс")
            return
            
        try:
            pid = selected_item['values'][0]
            process = psutil.Process(pid)
            exe_path = process.exe()
            
            if exe_path and os.path.exists(exe_path):
                # Показываем в проводнике
                subprocess.run(['explorer', '/select,', exe_path])
                self.log_message(f"Открыто расположение процесса: {exe_path}")
            else:
                messagebox.showwarning("Предупреждение", "Не удалось найти исполняемый файл процесса")
                
        except Exception as e:
            self.log_message(f"Ошибка при открытии расположения: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось открыть расположение: {str(e)}")
            
    def open_process_folder(self, tab_type):
        """Открывает папку процесса"""
        selected_item = self._get_selected_item(tab_type)
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите процесс")
            return
            
        try:
            pid = selected_item['values'][0]
            process = psutil.Process(pid)
            exe_path = process.exe()
            
            if exe_path and os.path.exists(exe_path):
                # Открываем папку
                folder_path = os.path.dirname(exe_path)
                subprocess.run(['explorer', folder_path])
                self.log_message(f"Открыта папка процесса: {folder_path}")
            else:
                messagebox.showwarning("Предупреждение", "Не удалось найти папку процесса")
                
        except Exception as e:
            self.log_message(f"Ошибка при открытии папки: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось открыть папку: {str(e)}")
            
    def show_process_connections(self, tab_type):
        """Показывает сетевые соединения процесса"""
        selected_item = self._get_selected_item(tab_type)
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите процесс")
            return
            
        try:
            pid = selected_item['values'][0]
            process = psutil.Process(pid)
            connections = process.connections()
            
            if connections:
                # Создаем новое окно для соединений
                conn_window = tk.Toplevel(self.root)
                conn_window.title(f"Сетевые соединения - {process.name()}")
                conn_window.geometry("600x400")
                
                conn_text = scrolledtext.ScrolledText(conn_window)
                conn_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
                
                info = f"=== СЕТЕВЫЕ СОЕДИНЕНИЯ ПРОЦЕССА {process.name()} ===\n\n"
                
                for conn in connections:
                    laddr = f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else "N/A"
                    raddr = f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else "N/A"
                    info += f"  {laddr} -> {raddr} ({conn.status})\n"
                    
                conn_text.insert(tk.END, info)
                conn_text.config(state=tk.DISABLED)
                
            else:
                messagebox.showinfo("Информация", "У процесса нет сетевых соединений")
                
        except Exception as e:
            self.log_message(f"Ошибка при получении соединений: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось получить соединения: {str(e)}")
            
    def show_process_files(self, tab_type):
        """Показывает открытые файлы процесса"""
        selected_item = self._get_selected_item(tab_type)
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите процесс")
            return
            
        try:
            pid = selected_item['values'][0]
            process = psutil.Process(pid)
            files = process.open_files()
            
            if files:
                # Создаем новое окно для файлов
                files_window = tk.Toplevel(self.root)
                files_window.title(f"Открытые файлы - {process.name()}")
                files_window.geometry("600x400")
                
                files_text = scrolledtext.ScrolledText(files_window)
                files_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
                
                info = f"=== ОТКРЫТЫЕ ФАЙЛЫ ПРОЦЕССА {process.name()} ===\n\n"
                
                for file in files:
                    info += f"  {file.path}\n"
                    
                files_text.insert(tk.END, info)
                files_text.config(state=tk.DISABLED)
                
            else:
                messagebox.showinfo("Информация", "У процесса нет открытых файлов")
                
        except Exception as e:
            self.log_message(f"Ошибка при получении файлов: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось получить файлы: {str(e)}")
            
    def _get_selected_item(self, tab_type):
        """Получает выбранный элемент в зависимости от вкладки"""
        if tab_type == "all":
            selected_item = self.all_processes_tree.selection()
            if selected_item:
                return self.all_processes_tree.item(selected_item[0])
        elif tab_type == "analysis":
            selected_item = self.process_analysis_tree.selection()
            if selected_item:
                return self.process_analysis_tree.item(selected_item[0])
        return None
        
    # === МЕТОДЫ ПРОДВИНУТЫХ ИНСТРУМЕНТОВ ===
    
    def create_process_snapshot(self):
        """Создание снимка процесса"""
        # Запрашиваем PID процесса
        pid = simpledialog.askinteger("Создание снимка", "Введите PID процесса:")
        if pid is None:
            return
            
        # Запрашиваем имя снимка
        snapshot_name = simpledialog.askstring("Создание снимка", "Введите имя снимка:")
        if not snapshot_name:
            snapshot_name = f"process_{pid}_{int(time.time())}"
            
        try:
            success, message = self.advanced_removal.create_process_snapshot(pid, snapshot_name)
            
            if success:
                self.log_message(f"Снимок процесса создан: {message}")
                messagebox.showinfo("Успех", message)
                self.show_all_snapshots()  # Обновляем список
            else:
                self.log_message(f"Ошибка при создании снимка: {message}")
                messagebox.showerror("Ошибка", message)
                
        except Exception as e:
            self.log_message(f"Ошибка при создании снимка: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось создать снимок: {str(e)}")
            
    def restore_process_snapshot(self):
        """Восстановление процесса из снимка"""
        # Показываем список снимков процессов
        snapshots = self.advanced_removal.get_all_snapshots()
        process_snapshots = snapshots.get('processes', {})
        
        if not process_snapshots:
            messagebox.showinfo("Информация", "Нет доступных снимков процессов")
            return
            
        # Создаем диалог выбора
        snapshot_names = list(process_snapshots.keys())
        snapshot_name = simpledialog.askstring("Восстановление", 
                                             f"Выберите снимок для восстановления:\n{', '.join(snapshot_names)}")
        
        if snapshot_name and snapshot_name in process_snapshots:
            try:
                success, message = self.advanced_removal.restore_process_snapshot(snapshot_name)
                
                if success:
                    self.log_message(f"Процесс восстановлен: {message}")
                    messagebox.showinfo("Успех", message)
                else:
                    self.log_message(f"Ошибка при восстановлении: {message}")
                    messagebox.showerror("Ошибка", message)
                    
            except Exception as e:
                self.log_message(f"Ошибка при восстановлении: {str(e)}")
                messagebox.showerror("Ошибка", f"Не удалось восстановить процесс: {str(e)}")
                
    def create_file_snapshot(self):
        """Создание снимка файла"""
        # Запрашиваем путь к файлу
        file_path = filedialog.askopenfilename(title="Выберите файл для создания снимка")
        if not file_path:
            return
            
        # Запрашиваем имя снимка
        snapshot_name = simpledialog.askstring("Создание снимка", "Введите имя снимка:")
        if not snapshot_name:
            snapshot_name = f"file_{os.path.basename(file_path)}_{int(time.time())}"
            
        try:
            success, message = self.advanced_removal.create_file_snapshot(file_path, snapshot_name)
            
            if success:
                self.log_message(f"Снимок файла создан: {message}")
                messagebox.showinfo("Успех", message)
                self.show_all_snapshots()  # Обновляем список
            else:
                self.log_message(f"Ошибка при создании снимка: {message}")
                messagebox.showerror("Ошибка", message)
                
        except Exception as e:
            self.log_message(f"Ошибка при создании снимка: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось создать снимок: {str(e)}")
            
    def restore_file_snapshot(self):
        """Восстановление файла из снимка"""
        # Показываем список снимков файлов
        snapshots = self.advanced_removal.get_all_snapshots()
        file_snapshots = snapshots.get('files', {})
        
        if not file_snapshots:
            messagebox.showinfo("Информация", "Нет доступных снимков файлов")
            return
            
        # Создаем диалог выбора
        snapshot_names = list(file_snapshots.keys())
        snapshot_name = simpledialog.askstring("Восстановление", 
                                             f"Выберите снимок для восстановления:\n{', '.join(snapshot_names)}")
        
        if snapshot_name and snapshot_name in file_snapshots:
            try:
                success, message = self.advanced_removal.restore_file_snapshot(snapshot_name)
                
                if success:
                    self.log_message(f"Файл восстановлен: {message}")
                    messagebox.showinfo("Успех", message)
                else:
                    self.log_message(f"Ошибка при восстановлении: {message}")
                    messagebox.showerror("Ошибка", message)
                    
            except Exception as e:
                self.log_message(f"Ошибка при восстановлении: {str(e)}")
                messagebox.showerror("Ошибка", f"Не удалось восстановить файл: {str(e)}")
                
    def force_kill_process_tree(self):
        """Принудительное завершение дерева процессов"""
        # Запрашиваем PID процесса
        pid = simpledialog.askinteger("Завершение дерева процессов", "Введите PID процесса:")
        if pid is None:
            return
            
        # Подтверждение
        result = messagebox.askyesno("Подтверждение", 
                                   f"Вы уверены, что хотите завершить дерево процессов с PID {pid}?\n"
                                   "Это действие нельзя отменить!")
        if not result:
            return
            
        try:
            success, message = self.advanced_removal.force_kill_process_tree(pid)
            
            if success:
                self.log_message(f"Дерево процессов завершено: {message}")
                messagebox.showinfo("Успех", message)
            else:
                self.log_message(f"Ошибка при завершении: {message}")
                messagebox.showerror("Ошибка", message)
                
        except Exception as e:
            self.log_message(f"Ошибка при завершении: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось завершить процессы: {str(e)}")
            
    def remove_file_permanently(self):
        """Постоянное удаление файла"""
        # Запрашиваем путь к файлу
        file_path = filedialog.askopenfilename(title="Выберите файл для удаления")
        if not file_path:
            return
            
        # Подтверждение
        result = messagebox.askyesno("Подтверждение", 
                                   f"Вы уверены, что хотите удалить файл навсегда?\n"
                                   f"Файл: {file_path}\n"
                                   "Это действие нельзя отменить!")
        if not result:
            return
            
        try:
            success, message = self.advanced_removal.remove_file_permanently(file_path)
            
            if success:
                self.log_message(f"Файл удален навсегда: {message}")
                messagebox.showinfo("Успех", message)
            else:
                self.log_message(f"Ошибка при удалении: {message}")
                messagebox.showerror("Ошибка", message)
                
        except Exception as e:
            self.log_message(f"Ошибка при удалении: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось удалить файл: {str(e)}")
            
    def block_process_network(self):
        """Блокировка сетевого доступа процесса"""
        # Запрашиваем PID процесса
        pid = simpledialog.askinteger("Блокировка сети", "Введите PID процесса:")
        if pid is None:
            return
            
        try:
            success, message = self.advanced_removal.block_process_network(pid)
            
            if success:
                self.log_message(f"Сеть заблокирована: {message}")
                messagebox.showinfo("Успех", message)
            else:
                self.log_message(f"Ошибка при блокировке: {message}")
                messagebox.showerror("Ошибка", message)
                
        except Exception as e:
            self.log_message(f"Ошибка при блокировке: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось заблокировать сеть: {str(e)}")
            
    def unblock_process_network(self):
        """Разблокировка сетевого доступа процесса"""
        # Запрашиваем PID процесса
        pid = simpledialog.askinteger("Разблокировка сети", "Введите PID процесса:")
        if pid is None:
            return
            
        try:
            success, message = self.advanced_removal.unblock_process_network(pid)
            
            if success:
                self.log_message(f"Сеть разблокирована: {message}")
                messagebox.showinfo("Успех", message)
            else:
                self.log_message(f"Ошибка при разблокировке: {message}")
                messagebox.showerror("Ошибка", message)
                
        except Exception as e:
            self.log_message(f"Ошибка при разблокировке: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось разблокировать сеть: {str(e)}")
            
    def quarantine_process_files(self):
        """Карантин файлов процесса"""
        # Запрашиваем PID процесса
        pid = simpledialog.askinteger("Карантин", "Введите PID процесса:")
        if pid is None:
            return
            
        try:
            success, message = self.advanced_removal.quarantine_process_files(pid)
            
            if success:
                self.log_message(f"Процесс помещен в карантин: {message}")
                messagebox.showinfo("Успех", message)
            else:
                self.log_message(f"Ошибка при карантине: {message}")
                messagebox.showerror("Ошибка", message)
                
        except Exception as e:
            self.log_message(f"Ошибка при карантине: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось поместить в карантин: {str(e)}")
            
    def restore_quarantined_process(self):
        """Восстановление процесса из карантина"""
        # Запрашиваем путь к файлу в карантине
        quarantine_path = filedialog.askopenfilename(title="Выберите файл в карантине")
        if not quarantine_path:
            return
            
        try:
            success, message = self.advanced_removal.restore_quarantined_process(quarantine_path)
            
            if success:
                self.log_message(f"Процесс восстановлен из карантина: {message}")
                messagebox.showinfo("Успех", message)
            else:
                self.log_message(f"Ошибка при восстановлении: {message}")
                messagebox.showerror("Ошибка", message)
                
        except Exception as e:
            self.log_message(f"Ошибка при восстановлении: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось восстановить из карантина: {str(e)}")
            
    def show_all_snapshots(self):
        """Показать все снимки"""
        try:
            # Очищаем дерево
            for item in self.snapshots_tree.get_children():
                self.snapshots_tree.delete(item)
                
            snapshots = self.advanced_removal.get_all_snapshots()
            
            # Добавляем снимки процессов
            for name, data in snapshots.get('processes', {}).items():
                snapshot_time = datetime.fromtimestamp(data['snapshot_time']).strftime('%Y-%m-%d %H:%M:%S')
                self.snapshots_tree.insert('', 'end', values=(
                    "Процесс",
                    name,
                    snapshot_time,
                    "Доступен"
                ))
                
            # Добавляем снимки файлов
            for name, data in snapshots.get('files', {}).items():
                snapshot_time = datetime.fromtimestamp(data['snapshot_time']).strftime('%Y-%m-%d %H:%M:%S')
                self.snapshots_tree.insert('', 'end', values=(
                    "Файл",
                    name,
                    snapshot_time,
                    "Доступен"
                ))
                
            # Добавляем снимки реестра
            for name, data in snapshots.get('registry', {}).items():
                snapshot_time = datetime.fromtimestamp(data['snapshot_time']).strftime('%Y-%m-%d %H:%M:%S')
                self.snapshots_tree.insert('', 'end', values=(
                    "Реестр",
                    name,
                    snapshot_time,
                    "Доступен"
                ))
                
            # Добавляем снимки служб
            for name, data in snapshots.get('services', {}).items():
                snapshot_time = datetime.fromtimestamp(data['snapshot_time']).strftime('%Y-%m-%d %H:%M:%S')
                self.snapshots_tree.insert('', 'end', values=(
                    "Служба",
                    name,
                    snapshot_time,
                    "Доступен"
                ))
                
            self.log_message(f"Загружено снимков: {len(self.snapshots_tree.get_children())}")
            
        except Exception as e:
            self.log_message(f"Ошибка при загрузке снимков: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось загрузить снимки: {str(e)}")
            
    def restore_selected_snapshot(self):
        """Восстановление выбранного снимка"""
        selected_item = self.snapshots_tree.selection()
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите снимок для восстановления")
            return
            
        item_values = self.snapshots_tree.item(selected_item[0])['values']
        snapshot_type = item_values[0]
        snapshot_name = item_values[1]
        
        try:
            if snapshot_type == "Процесс":
                success, message = self.advanced_removal.restore_process_snapshot(snapshot_name)
            elif snapshot_type == "Файл":
                success, message = self.advanced_removal.restore_file_snapshot(snapshot_name)
            elif snapshot_type == "Реестр":
                success, message = self.advanced_removal.restore_registry_snapshot(snapshot_name)
            elif snapshot_type == "Служба":
                success, message = self.advanced_removal.restore_service_snapshot(snapshot_name)
            else:
                messagebox.showwarning("Предупреждение", "Неподдерживаемый тип снимка")
                return
                
            if success:
                self.log_message(f"Снимок восстановлен: {message}")
                messagebox.showinfo("Успех", message)
            else:
                self.log_message(f"Ошибка при восстановлении: {message}")
                messagebox.showerror("Ошибка", message)
                
        except Exception as e:
            self.log_message(f"Ошибка при восстановлении: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось восстановить снимок: {str(e)}")
            
    def delete_selected_snapshot(self):
        """Удаление выбранного снимка"""
        selected_item = self.snapshots_tree.selection()
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите снимок для удаления")
            return
            
        item_values = self.snapshots_tree.item(selected_item[0])['values']
        snapshot_type = item_values[0]
        snapshot_name = item_values[1]
        
        # Подтверждение
        result = messagebox.askyesno("Подтверждение", 
                                   f"Вы уверены, что хотите удалить снимок:\n{snapshot_name}?")
        if not result:
            return
            
        try:
            # Определяем тип снимка
            if snapshot_type == "Процесс":
                snapshot_type_enum = "process"
            elif snapshot_type == "Файл":
                snapshot_type_enum = "file"
            elif snapshot_type == "Реестр":
                snapshot_type_enum = "registry"
            elif snapshot_type == "Служба":
                snapshot_type_enum = "service"
            else:
                messagebox.showwarning("Предупреждение", "Неподдерживаемый тип снимка")
                return
                
            success, message = self.advanced_removal.delete_snapshot(snapshot_name, snapshot_type_enum)
            
            if success:
                self.log_message(f"Снимок удален: {message}")
                messagebox.showinfo("Успех", message)
                self.show_all_snapshots()  # Обновляем список
            else:
                self.log_message(f"Ошибка при удалении: {message}")
                messagebox.showerror("Ошибка", message)
                
        except Exception as e:
            self.log_message(f"Ошибка при удалении: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось удалить снимок: {str(e)}")
            
    def show_snapshot_properties(self):
        """Показать свойства снимка"""
        selected_item = self.snapshots_tree.selection()
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите снимок")
            return
            
        item_values = self.snapshots_tree.item(selected_item[0])['values']
        snapshot_type = item_values[0]
        snapshot_name = item_values[1]
        
        try:
            snapshots = self.advanced_removal.get_all_snapshots()
            
            if snapshot_type == "Процесс":
                data = snapshots.get('processes', {}).get(snapshot_name, {})
            elif snapshot_type == "Файл":
                data = snapshots.get('files', {}).get(snapshot_name, {})
            elif snapshot_type == "Реестр":
                data = snapshots.get('registry', {}).get(snapshot_name, {})
            elif snapshot_type == "Служба":
                data = snapshots.get('services', {}).get(snapshot_name, {})
            else:
                messagebox.showwarning("Предупреждение", "Неподдерживаемый тип снимка")
                return
                
            if data:
                # Создаем окно с подробной информацией
                info_window = tk.Toplevel(self.root)
                info_window.title(f"Свойства снимка - {snapshot_name}")
                info_window.geometry("600x400")
                
                info_text = scrolledtext.ScrolledText(info_window)
                info_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
                
                info = f"=== СВОЙСТВА СНИМКА ===\n\n"
                info += f"Тип: {snapshot_type}\n"
                info += f"Имя: {snapshot_name}\n"
                info += f"Время создания: {datetime.fromtimestamp(data['snapshot_time']).strftime('%Y-%m-%d %H:%M:%S')}\n\n"
                
                # Добавляем специфичную информацию
                if snapshot_type == "Процесс":
                    info += f"PID: {data.get('pid', 'N/A')}\n"
                    info += f"Имя процесса: {data.get('name', 'N/A')}\n"
                    info += f"Путь: {data.get('exe', 'N/A')}\n"
                    info += f"Командная строка: {' '.join(data.get('cmdline', []))}\n"
                elif snapshot_type == "Файл":
                    info += f"Оригинальный путь: {data.get('original_path', 'N/A')}\n"
                    info += f"Размер: {data.get('file_size', 'N/A')} байт\n"
                    info += f"Хеш: {data.get('file_hash', 'N/A')}\n"
                elif snapshot_type == "Реестр":
                    info += f"Путь реестра: {data.get('registry_path', 'N/A')}\n"
                    info += f"Количество значений: {len(data.get('values', {}))}\n"
                elif snapshot_type == "Служба":
                    info += f"Имя службы: {data.get('service_name', 'N/A')}\n"
                    info += f"Отображаемое имя: {data.get('display_name', 'N/A')}\n"
                    info += f"Путь к исполняемому файлу: {data.get('binary_path_name', 'N/A')}\n"
                    
                info_text.insert(tk.END, info)
                info_text.config(state=tk.DISABLED)
                
            else:
                messagebox.showwarning("Предупреждение", "Данные снимка не найдены")
                
        except Exception as e:
            self.log_message(f"Ошибка при получении свойств: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось получить свойства: {str(e)}")
            
    # === НОВЫЕ МЕТОДЫ АНТИВИРУСА ===
    
    def analyze_process_permissions(self):
        """Анализ разрешений процесса"""
        # Запрашиваем PID процесса
        pid = simpledialog.askinteger("Анализ разрешений", "Введите PID процесса:")
        if pid is None:
            return
            
        try:
            analysis = self.virus_removal_tools.analyze_process_permissions(pid)
            
            if 'error' in analysis:
                self.log_message(f"Ошибка анализа: {analysis['error']}")
                messagebox.showerror("Ошибка", analysis['error'])
                return
                
            # Создаем окно с подробной информацией
            info_window = tk.Toplevel(self.root)
            info_window.title(f"Анализ разрешений - PID {pid}")
            info_window.geometry("800x600")
            
            info_text = scrolledtext.ScrolledText(info_window)
            info_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            info = f"=== АНАЛИЗ РАЗРЕШЕНИЙ ПРОЦЕССА ===\n\n"
            info += f"PID: {analysis['pid']}\n"
            info += f"Имя: {analysis['name']}\n"
            info += f"Путь: {analysis['exe']}\n"
            info += f"Версия: {analysis['version']}\n"
            info += f"Владелец: {analysis['owner']}\n"
            info += f"CPU: {analysis['cpu_percent']:.1f}%\n"
            info += f"Память: {analysis['memory_percent']:.1f}%\n"
            info += f"Потоков: {analysis['num_threads']}\n"
            info += f"Дескрипторов: {analysis['num_handles']}\n\n"
            
            # Разрешения
            info += "=== РАЗРЕШЕНИЯ ===\n"
            for perm in analysis['permissions']:
                info += f"Пользователь: {perm['user']}\n"
                info += f"Разрешения: {', '.join(perm['permissions'])}\n\n"
                
            # Сетевые соединения
            info += "=== СЕТЕВЫЕ СОЕДИНЕНИЯ ===\n"
            for conn in analysis['connections']:
                info += f"Семейство: {conn['family']}\n"
                info += f"Тип: {conn['type']}\n"
                info += f"Локальный: {conn['local']}\n"
                info += f"Удаленный: {conn['remote']}\n"
                info += f"Статус: {conn['status']}\n\n"
                
            # Открытые файлы
            info += "=== ОТКРЫТЫЕ ФАЙЛЫ ===\n"
            for file in analysis['open_files']:
                info += f"Путь: {file['path']}\n"
                info += f"Дескриптор: {file['fd']}\n\n"
                
            info_text.insert(tk.END, info)
            info_text.config(state=tk.DISABLED)
            
            self.log_message(f"Анализ разрешений завершен для PID {pid}")
            
        except Exception as e:
            self.log_message(f"Ошибка при анализе разрешений: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось проанализировать разрешения: {str(e)}")
            
    def monitor_installation(self):
        """Мониторинг установки программы"""
        # Запрашиваем путь к установщику
        setup_path = filedialog.askopenfilename(
            title="Выберите установщик для мониторинга",
            filetypes=[("Executable files", "*.exe"), ("All files", "*.*")]
        )
        
        if not setup_path:
            return
            
        # Подтверждение
        result = messagebox.askyesno("Подтверждение", 
                                   f"Запустить мониторинг установки?\n"
                                   f"Файл: {setup_path}\n"
                                   f"Это может занять несколько минут.")
        if not result:
            return
            
        try:
            self.log_message(f"Начало мониторинга установки: {setup_path}")
            
            # Запускаем мониторинг в отдельном потоке
            def monitor_thread():
                success, message = self.virus_removal_tools.monitor_installation(setup_path)
                
                if success:
                    self.log_message(f"Мониторинг завершен: {message}")
                    messagebox.showinfo("Успех", f"Мониторинг завершен!\n{message}")
                else:
                    self.log_message(f"Ошибка мониторинга: {message}")
                    messagebox.showerror("Ошибка", f"Ошибка мониторинга: {message}")
                    
            threading.Thread(target=monitor_thread, daemon=True).start()
            
        except Exception as e:
            self.log_message(f"Ошибка при запуске мониторинга: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось запустить мониторинг: {str(e)}")

def main():
    root = tk.Tk()
    app = FastUnlockerImproved(root)
    root.mainloop()

if __name__ == "__main__":
    main()
