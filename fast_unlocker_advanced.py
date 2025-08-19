import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
import psutil
import win32file
import threading
import time
from pathlib import Path
import ctypes
import sys

# Импорт наших расширенных модулей
from advanced_functions import AdvancedFileOperations, ProcessManager, FileAttributes, SystemUtils

class FastUnlockerAdvanced:
    def __init__(self, root):
        self.root = root
        self.root.title("FastUnlocker Advanced - Улучшенный разблокировщик файлов")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        
        # Проверка прав администратора
        self.is_admin = SystemUtils.is_admin()
        
        # Переменные
        self.selected_path = tk.StringVar()
        self.processes_list = []
        self.current_operation = None
        
        self.setup_ui()
        
    def setup_ui(self):
        """Настройка пользовательского интерфейса"""
        # Главный фрейм
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Настройка весов для растягивания
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(4, weight=1)
        main_frame.rowconfigure(7, weight=1)
        
        # Заголовок
        title_label = ttk.Label(main_frame, text="FastUnlocker Advanced", font=("Arial", 18, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 10))
        
        # Статус администратора
        admin_status = "✓ Администратор" if self.is_admin else "✗ Обычный пользователь"
        admin_label = ttk.Label(main_frame, text=admin_status, 
                               foreground="green" if self.is_admin else "red",
                               font=("Arial", 10))
        admin_label.grid(row=1, column=0, columnspan=3, pady=(0, 15))
        
        # Выбор файла/папки
        ttk.Label(main_frame, text="Путь к файлу/папке:", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky=tk.W, pady=5)
        
        path_frame = ttk.Frame(main_frame)
        path_frame.grid(row=2, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        path_frame.columnconfigure(0, weight=1)
        
        self.path_entry = ttk.Entry(path_frame, textvariable=self.selected_path, width=60, font=("Arial", 9))
        self.path_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        browse_btn = ttk.Button(path_frame, text="Обзор", command=self.browse_file)
        browse_btn.grid(row=0, column=1)
        
        # Информация о файле
        self.file_info_frame = ttk.LabelFrame(main_frame, text="Информация о файле", padding="5")
        self.file_info_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        self.file_info_text = tk.StringVar()
        self.file_info_text.set("Выберите файл для отображения информации")
        file_info_label = ttk.Label(self.file_info_frame, textvariable=self.file_info_text, 
                                   font=("Arial", 9), wraplength=800)
        file_info_label.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        # Кнопки основных действий
        basic_buttons_frame = ttk.LabelFrame(main_frame, text="Основные действия", padding="10")
        basic_buttons_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        ttk.Button(basic_buttons_frame, text="🔍 Найти процессы", 
                  command=self.find_processes, style="Action.TButton").grid(row=0, column=0, padx=5, pady=5)
        ttk.Button(basic_buttons_frame, text="🔓 Разблокировать", 
                  command=self.unlock_file, style="Action.TButton").grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(basic_buttons_frame, text="🗑️ Удалить", 
                  command=self.delete_file, style="Action.TButton").grid(row=0, column=2, padx=5, pady=5)
        ttk.Button(basic_buttons_frame, text="📝 Очистить атрибуты", 
                  command=self.clear_attributes, style="Action.TButton").grid(row=0, column=3, padx=5, pady=5)
        
        # Кнопки расширенных действий
        advanced_buttons_frame = ttk.LabelFrame(main_frame, text="Расширенные действия", padding="10")
        advanced_buttons_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        ttk.Button(advanced_buttons_frame, text="👑 Получить владение", 
                  command=self.take_ownership, style="Advanced.TButton").grid(row=0, column=0, padx=5, pady=5)
        ttk.Button(advanced_buttons_frame, text="🔐 Предоставить права", 
                  command=self.grant_permissions, style="Advanced.TButton").grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(advanced_buttons_frame, text="💀 Принудительное удаление", 
                  command=self.force_delete, style="Advanced.TButton").grid(row=0, column=2, padx=5, pady=5)
        ttk.Button(advanced_buttons_frame, text="🔄 Обновить", 
                  command=self.refresh_all, style="Advanced.TButton").grid(row=0, column=3, padx=5, pady=5)
        
        # Список процессов
        processes_frame = ttk.LabelFrame(main_frame, text="Процессы, использующие файл", padding="5")
        processes_frame.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        processes_frame.columnconfigure(0, weight=1)
        processes_frame.rowconfigure(0, weight=1)
        
        # Treeview для процессов
        self.process_tree = ttk.Treeview(processes_frame, columns=("PID", "Имя", "Путь", "Статус"), 
                                        show="headings", height=8)
        self.process_tree.heading("PID", text="PID")
        self.process_tree.heading("Имя", text="Имя процесса")
        self.process_tree.heading("Путь", text="Путь к процессу")
        self.process_tree.heading("Статус", text="Статус")
        self.process_tree.column("PID", width=80)
        self.process_tree.column("Имя", width=150)
        self.process_tree.column("Путь", width=300)
        self.process_tree.column("Статус", width=100)
        self.process_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Скроллбар для списка процессов
        process_scrollbar = ttk.Scrollbar(processes_frame, orient=tk.VERTICAL, command=self.process_tree.yview)
        process_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.process_tree.configure(yscrollcommand=process_scrollbar.set)
        
        # Контекстное меню для процессов
        self.process_menu = tk.Menu(self.root, tearoff=0)
        self.process_menu.add_command(label="Завершить процесс", command=self.kill_selected_process)
        self.process_menu.add_command(label="Завершить дерево процессов", command=self.kill_process_tree)
        self.process_menu.add_separator()
        self.process_menu.add_command(label="Приостановить процесс", command=self.suspend_process)
        self.process_menu.add_command(label="Возобновить процесс", command=self.resume_process)
        
        self.process_tree.bind("<Button-3>", self.show_process_menu)
        self.process_tree.bind("<Double-1>", self.show_process_details)
        
        # Лог действий
        log_frame = ttk.LabelFrame(main_frame, text="Лог действий", padding="5")
        log_frame.grid(row=7, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=10, width=80, font=("Consolas", 9))
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Кнопки управления логом
        log_buttons_frame = ttk.Frame(log_frame)
        log_buttons_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(5, 0))
        
        ttk.Button(log_buttons_frame, text="Очистить лог", command=self.clear_log).grid(row=0, column=0, padx=5)
        ttk.Button(log_buttons_frame, text="Сохранить лог", command=self.save_log).grid(row=0, column=1, padx=5)
        
        # Статус бар
        self.status_var = tk.StringVar()
        self.status_var.set("Готов к работе")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN, font=("Arial", 9))
        status_bar.grid(row=8, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # Прогресс бар
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(main_frame, variable=self.progress_var, mode='indeterminate')
        self.progress_bar.grid(row=9, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(5, 0))
        
    def browse_file(self):
        """Выбор файла или папки"""
        path = filedialog.askopenfilename(title="Выберите файл")
        if not path:
            path = filedialog.askdirectory(title="Выберите папку")
        if path:
            self.selected_path.set(path)
            self.update_file_info()
            self.log_message(f"Выбран путь: {path}")
            
    def update_file_info(self):
        """Обновление информации о файле"""
        path = self.selected_path.get().strip()
        if not path or not os.path.exists(path):
            self.file_info_text.set("Файл не выбран или не существует")
            return
            
        try:
            file_info = SystemUtils.get_file_info(path)
            if file_info:
                size_mb = file_info['size'] / (1024 * 1024)
                created = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(file_info['created']))
                modified = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(file_info['modified']))
                
                info_text = f"Размер: {size_mb:.2f} МБ | Создан: {created} | Изменен: {modified}"
                
                # Проверка атрибутов
                attrs = FileAttributes.get_file_attributes(path)
                if attrs is not None:
                    attr_list = []
                    if attrs & win32file.FILE_ATTRIBUTE_READONLY:
                        attr_list.append("Только для чтения")
                    if attrs & win32file.FILE_ATTRIBUTE_HIDDEN:
                        attr_list.append("Скрытый")
                    if attrs & win32file.FILE_ATTRIBUTE_SYSTEM:
                        attr_list.append("Системный")
                    if attrs & win32file.FILE_ATTRIBUTE_ARCHIVE:
                        attr_list.append("Архивный")
                    
                    if attr_list:
                        info_text += f" | Атрибуты: {', '.join(attr_list)}"
                
                # Проверка блокировки
                if SystemUtils.is_file_locked(path):
                    info_text += " | 🔒 ЗАБЛОКИРОВАН"
                else:
                    info_text += " | ✅ Доступен"
                    
                self.file_info_text.set(info_text)
            else:
                self.file_info_text.set("Не удалось получить информацию о файле")
        except Exception as e:
            self.file_info_text.set(f"Ошибка при получении информации: {str(e)}")
            
    def log_message(self, message):
        """Добавление сообщения в лог"""
        timestamp = time.strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()
        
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
        self.progress_bar.start()
        self.log_message(f"Поиск процессов для: {path}")
        
        # Очистка списка
        for item in self.process_tree.get_children():
            self.process_tree.delete(item)
            
        self.processes_list = []
        
        def search_thread():
            try:
                processes = ProcessManager.get_processes_using_file(path)
                
                for proc_info in processes:
                    self.root.after(0, self.add_process_to_tree, proc_info)
                    
                if not processes:
                    self.root.after(0, lambda: self.log_message("Процессы, использующие файл, не найдены"))
                    self.root.after(0, lambda: self.status_var.set("Процессы не найдены"))
                else:
                    self.root.after(0, lambda: self.log_message(f"Найдено процессов: {len(processes)}"))
                    self.root.after(0, lambda: self.status_var.set(f"Найдено {len(processes)} процессов"))
                    
            except Exception as e:
                self.root.after(0, lambda: self.log_message(f"Ошибка при поиске процессов: {str(e)}"))
                self.root.after(0, lambda: self.status_var.set("Ошибка при поиске"))
            finally:
                self.root.after(0, self.progress_bar.stop)
                
        threading.Thread(target=search_thread, daemon=True).start()
        
    def add_process_to_tree(self, proc_info):
        """Добавление процесса в дерево"""
        pid = proc_info['pid']
        name = proc_info['name'] or "Неизвестно"
        exe = proc_info['exe'] or "Неизвестно"
        
        # Определение статуса процесса
        try:
            proc = psutil.Process(pid)
            if proc.status() == psutil.STATUS_RUNNING:
                status = "Работает"
            elif proc.status() == psutil.STATUS_SLEEPING:
                status = "Спит"
            elif proc.status() == psutil.STATUS_STOPPED:
                status = "Остановлен"
            else:
                status = proc.status()
        except:
            status = "Неизвестно"
        
        self.process_tree.insert("", tk.END, values=(pid, name, exe, status))
        self.processes_list.append(proc_info)
        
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
        self.progress_bar.start()
        self.log_message(f"Попытка разблокировки: {path}")
        
        def unlock_thread():
            try:
                # Сначала завершаем процессы
                self.find_processes()
                time.sleep(1)  # Ждем завершения поиска
                
                if self.processes_list:
                    self.root.after(0, lambda: self.log_message("Завершение блокирующих процессов..."))
                    for proc_info in self.processes_list:
                        try:
                            ProcessManager.kill_process_tree_safe(proc_info['pid'])
                            self.root.after(0, lambda pid=proc_info['pid']: self.log_message(f"Процесс {pid} завершен"))
                        except Exception as e:
                            self.root.after(0, lambda pid=proc_info['pid'], e=e: self.log_message(f"Ошибка при завершении процесса {pid}: {str(e)}"))
                
                # Очистка атрибутов
                if os.path.isfile(path):
                    FileAttributes.clear_all_attributes(path)
                elif os.path.isdir(path):
                    for root, dirs, files in os.walk(path):
                        for file in files:
                            file_path = os.path.join(root, file)
                            try:
                                FileAttributes.clear_all_attributes(file_path)
                            except:
                                pass
                        for dir_name in dirs:
                            dir_path = os.path.join(root, dir_name)
                            try:
                                FileAttributes.clear_all_attributes(dir_path)
                            except:
                                pass
                
                # Попытка разблокировки через handle.exe
                AdvancedFileOperations.unlock_file_handle(path)
                
                self.root.after(0, lambda: self.log_message("Файл успешно разблокирован"))
                self.root.after(0, lambda: self.status_var.set("Файл разблокирован"))
                self.root.after(0, lambda: messagebox.showinfo("Успех", "Файл успешно разблокирован"))
                self.root.after(0, self.update_file_info)
                
            except Exception as e:
                self.root.after(0, lambda: self.log_message(f"Ошибка при разблокировке: {str(e)}"))
                self.root.after(0, lambda: self.status_var.set("Ошибка при разблокировке"))
                self.root.after(0, lambda: messagebox.showerror("Ошибка", f"Не удалось разблокировать файл: {str(e)}"))
            finally:
                self.root.after(0, self.progress_bar.stop)
                
        threading.Thread(target=unlock_thread, daemon=True).start()
        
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
                                   f"Вы уверены, что хотите удалить:\n{path}\n\nЭто действие нельзя отменить!")
        if not result:
            return
            
        self.status_var.set("Удаление файла...")
        self.progress_bar.start()
        self.log_message(f"Удаление: {path}")
        
        def delete_thread():
            try:
                # Сначала завершаем процессы
                self.find_processes()
                time.sleep(1)
                
                if self.processes_list:
                    for proc_info in self.processes_list:
                        try:
                            ProcessManager.kill_process_tree_safe(proc_info['pid'])
                            self.root.after(0, lambda pid=proc_info['pid']: self.log_message(f"Процесс {pid} завершен"))
                        except Exception as e:
                            self.root.after(0, lambda pid=proc_info['pid'], e=e: self.log_message(f"Ошибка при завершении процесса {pid}: {str(e)}"))
                
                # Удаление файла/папки
                if os.path.isfile(path):
                    os.remove(path)
                elif os.path.isdir(path):
                    import shutil
                    shutil.rmtree(path)
                
                self.root.after(0, lambda: self.log_message("Файл успешно удален"))
                self.root.after(0, lambda: self.status_var.set("Файл удален"))
                self.root.after(0, lambda: self.selected_path.set(""))
                self.root.after(0, lambda: messagebox.showinfo("Успех", "Файл успешно удален"))
                
            except Exception as e:
                self.root.after(0, lambda: self.log_message(f"Ошибка при удалении: {str(e)}"))
                self.root.after(0, lambda: self.status_var.set("Ошибка при удалении"))
                self.root.after(0, lambda: messagebox.showerror("Ошибка", f"Не удалось удалить файл: {str(e)}"))
            finally:
                self.root.after(0, self.progress_bar.stop)
                
        threading.Thread(target=delete_thread, daemon=True).start()
        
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
        self.progress_bar.start()
        self.log_message(f"Очистка атрибутов: {path}")
        
        def clear_thread():
            try:
                if os.path.isfile(path):
                    FileAttributes.clear_all_attributes(path)
                elif os.path.isdir(path):
                    for root, dirs, files in os.walk(path):
                        for file in files:
                            file_path = os.path.join(root, file)
                            try:
                                FileAttributes.clear_all_attributes(file_path)
                            except:
                                pass
                        for dir_name in dirs:
                            dir_path = os.path.join(root, dir_name)
                            try:
                                FileAttributes.clear_all_attributes(dir_path)
                            except:
                                pass
                
                self.root.after(0, lambda: self.log_message("Атрибуты успешно очищены"))
                self.root.after(0, lambda: self.status_var.set("Атрибуты очищены"))
                self.root.after(0, lambda: messagebox.showinfo("Успех", "Атрибуты файла успешно очищены"))
                self.root.after(0, self.update_file_info)
                
            except Exception as e:
                self.root.after(0, lambda: self.log_message(f"Ошибка при очистке атрибутов: {str(e)}"))
                self.root.after(0, lambda: self.status_var.set("Ошибка при очистке"))
                self.root.after(0, lambda: messagebox.showerror("Ошибка", f"Не удалось очистить атрибуты: {str(e)}"))
            finally:
                self.root.after(0, self.progress_bar.stop)
                
        threading.Thread(target=clear_thread, daemon=True).start()
        
    def take_ownership(self):
        """Получение владения файлом"""
        path = self.selected_path.get().strip()
        if not path:
            messagebox.showwarning("Предупреждение", "Выберите файл или папку")
            return
            
        if not os.path.exists(path):
            messagebox.showerror("Ошибка", "Указанный путь не существует")
            return
            
        self.status_var.set("Получение владения...")
        self.progress_bar.start()
        self.log_message(f"Получение владения: {path}")
        
        def ownership_thread():
            try:
                success = AdvancedFileOperations.take_ownership(path)
                if success:
                    self.root.after(0, lambda: self.log_message("Владение успешно получено"))
                    self.root.after(0, lambda: self.status_var.set("Владение получено"))
                    self.root.after(0, lambda: messagebox.showinfo("Успех", "Владение файлом успешно получено"))
                else:
                    self.root.after(0, lambda: self.log_message("Не удалось получить владение"))
                    self.root.after(0, lambda: self.status_var.set("Ошибка получения владения"))
                    self.root.after(0, lambda: messagebox.showerror("Ошибка", "Не удалось получить владение файлом"))
            except Exception as e:
                self.root.after(0, lambda: self.log_message(f"Ошибка при получении владения: {str(e)}"))
                self.root.after(0, lambda: self.status_var.set("Ошибка при получении владения"))
            finally:
                self.root.after(0, self.progress_bar.stop)
                
        threading.Thread(target=ownership_thread, daemon=True).start()
        
    def grant_permissions(self):
        """Предоставление полных прав на файл"""
        path = self.selected_path.get().strip()
        if not path:
            messagebox.showwarning("Предупреждение", "Выберите файл или папку")
            return
            
        if not os.path.exists(path):
            messagebox.showerror("Ошибка", "Указанный путь не существует")
            return
            
        self.status_var.set("Предоставление прав...")
        self.progress_bar.start()
        self.log_message(f"Предоставление прав: {path}")
        
        def permissions_thread():
            try:
                success = AdvancedFileOperations.grant_full_permissions(path)
                if success:
                    self.root.after(0, lambda: self.log_message("Права успешно предоставлены"))
                    self.root.after(0, lambda: self.status_var.set("Права предоставлены"))
                    self.root.after(0, lambda: messagebox.showinfo("Успех", "Полные права на файл успешно предоставлены"))
                else:
                    self.root.after(0, lambda: self.log_message("Не удалось предоставить права"))
                    self.root.after(0, lambda: self.status_var.set("Ошибка предоставления прав"))
                    self.root.after(0, lambda: messagebox.showerror("Ошибка", "Не удалось предоставить права на файл"))
            except Exception as e:
                self.root.after(0, lambda: self.log_message(f"Ошибка при предоставлении прав: {str(e)}"))
                self.root.after(0, lambda: self.status_var.set("Ошибка при предоставлении прав"))
            finally:
                self.root.after(0, self.progress_bar.stop)
                
        threading.Thread(target=permissions_thread, daemon=True).start()
        
    def force_delete(self):
        """Принудительное удаление файла"""
        path = self.selected_path.get().strip()
        if not path:
            messagebox.showwarning("Предупреждение", "Выберите файл или папку")
            return
            
        if not os.path.exists(path):
            messagebox.showerror("Ошибка", "Указанный путь не существует")
            return
            
        # Подтверждение удаления
        result = messagebox.askyesno("Подтверждение", 
                                   f"Вы уверены, что хотите ПРИНУДИТЕЛЬНО удалить:\n{path}\n\nЭто действие нельзя отменить!")
        if not result:
            return
            
        self.status_var.set("Принудительное удаление...")
        self.progress_bar.start()
        self.log_message(f"Принудительное удаление: {path}")
        
        def force_delete_thread():
            try:
                if os.path.isfile(path):
                    success = AdvancedFileOperations.force_delete_file(path)
                else:
                    success = AdvancedFileOperations.force_delete_directory(path)
                
                if success:
                    self.root.after(0, lambda: self.log_message("Файл успешно принудительно удален"))
                    self.root.after(0, lambda: self.status_var.set("Файл принудительно удален"))
                    self.root.after(0, lambda: self.selected_path.set(""))
                    self.root.after(0, lambda: messagebox.showinfo("Успех", "Файл успешно принудительно удален"))
                else:
                    self.root.after(0, lambda: self.log_message("Не удалось принудительно удалить файл"))
                    self.root.after(0, lambda: self.status_var.set("Ошибка принудительного удаления"))
                    self.root.after(0, lambda: messagebox.showerror("Ошибка", "Не удалось принудительно удалить файл"))
            except Exception as e:
                self.root.after(0, lambda: self.log_message(f"Ошибка при принудительном удалении: {str(e)}"))
                self.root.after(0, lambda: self.status_var.set("Ошибка при принудительном удалении"))
            finally:
                self.root.after(0, self.progress_bar.stop)
                
        threading.Thread(target=force_delete_thread, daemon=True).start()
        
    def refresh_all(self):
        """Обновление всей информации"""
        self.update_file_info()
        self.find_processes()
        
    def show_process_menu(self, event):
        """Показ контекстного меню для процессов"""
        try:
            self.process_tree.selection()
            self.process_menu.post(event.x_root, event.y_root)
        except:
            pass
            
    def show_process_details(self, event):
        """Показ детальной информации о процессе"""
        selection = self.process_tree.selection()
        if not selection:
            return
            
        item = selection[0]
        pid = self.process_tree.item(item, "values")[0]
        
        try:
            proc = psutil.Process(int(pid))
            info = f"PID: {pid}\n"
            info += f"Имя: {proc.name()}\n"
            info += f"Путь: {proc.exe()}\n"
            info += f"Статус: {proc.status()}\n"
            info += f"CPU: {proc.cpu_percent()}%\n"
            info += f"Память: {proc.memory_info().rss / 1024 / 1024:.1f} МБ\n"
            info += f"Создан: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(proc.create_time()))}"
            
            messagebox.showinfo("Информация о процессе", info)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось получить информацию о процессе: {str(e)}")
            
    def kill_selected_process(self):
        """Завершение выбранного процесса"""
        selection = self.process_tree.selection()
        if not selection:
            return
            
        item = selection[0]
        pid = self.process_tree.item(item, "values")[0]
        
        try:
            ProcessManager.kill_process_tree_safe(int(pid))
            self.log_message(f"Процесс {pid} завершен")
            self.refresh_all()
        except Exception as e:
            self.log_message(f"Ошибка при завершении процесса {pid}: {str(e)}")
            
    def kill_process_tree(self):
        """Завершение дерева процессов"""
        selection = self.process_tree.selection()
        if not selection:
            return
            
        item = selection[0]
        pid = self.process_tree.item(item, "values")[0]
        
        try:
            ProcessManager.kill_process_tree_safe(int(pid))
            self.log_message(f"Дерево процессов {pid} завершено")
            self.refresh_all()
        except Exception as e:
            self.log_message(f"Ошибка при завершении дерева процессов {pid}: {str(e)}")
            
    def suspend_process(self):
        """Приостановка процесса"""
        selection = self.process_tree.selection()
        if not selection:
            return
            
        item = selection[0]
        pid = self.process_tree.item(item, "values")[0]
        
        try:
            ProcessManager.suspend_process(int(pid))
            self.log_message(f"Процесс {pid} приостановлен")
            self.refresh_all()
        except Exception as e:
            self.log_message(f"Ошибка при приостановке процесса {pid}: {str(e)}")
            
    def resume_process(self):
        """Возобновление процесса"""
        selection = self.process_tree.selection()
        if not selection:
            return
            
        item = selection[0]
        pid = self.process_tree.item(item, "values")[0]
        
        try:
            ProcessManager.resume_process(int(pid))
            self.log_message(f"Процесс {pid} возобновлен")
            self.refresh_all()
        except Exception as e:
            self.log_message(f"Ошибка при возобновлении процесса {pid}: {str(e)}")
            
    def clear_log(self):
        """Очистка лога"""
        self.log_text.delete(1.0, tk.END)
        
    def save_log(self):
        """Сохранение лога в файл"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")]
        )
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(self.log_text.get(1.0, tk.END))
                messagebox.showinfo("Успех", f"Лог сохранен в {filename}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить лог: {str(e)}")

def main():
    """Главная функция"""
    root = tk.Tk()
    app = FastUnlockerAdvanced(root)
    
    # Центрирование окна
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f"{width}x{height}+{x}+{y}")
    
    root.mainloop()

if __name__ == "__main__":
    main()
