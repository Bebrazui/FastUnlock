import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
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

class FastUnlocker:
    def __init__(self, root):
        self.root = root
        self.root.title("FastUnlocker - Улучшенный разблокировщик файлов")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # Проверка прав администратора
        self.is_admin = self.check_admin_rights()
        
        # Переменные
        self.selected_path = tk.StringVar()
        self.processes_list = []
        
        self.setup_ui()
        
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
        ttk.Button(buttons_frame, text="🔄 Обновить", 
                  command=self.refresh_processes).grid(row=0, column=4, padx=5)
        
        # Список процессов
        ttk.Label(main_frame, text="Процессы, использующие файл:").grid(row=4, column=0, sticky=tk.W, pady=(10, 5))
        
        # Treeview для процессов
        self.process_tree = ttk.Treeview(main_frame, columns=("PID", "Имя", "Путь"), show="headings", height=10)
        self.process_tree.heading("PID", text="PID")
        self.process_tree.heading("Имя", text="Имя процесса")
        self.process_tree.heading("Путь", text="Путь к процессу")
        self.process_tree.column("PID", width=80)
        self.process_tree.column("Имя", width=150)
        self.process_tree.column("Путь", width=300)
        self.process_tree.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        # Скроллбар для списка процессов
        process_scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.process_tree.yview)
        process_scrollbar.grid(row=5, column=3, sticky=(tk.N, tk.S))
        self.process_tree.configure(yscrollcommand=process_scrollbar.set)
        
        # Контекстное меню для процессов
        self.process_menu = tk.Menu(self.root, tearoff=0)
        self.process_menu.add_command(label="Завершить процесс", command=self.kill_selected_process)
        self.process_menu.add_command(label="Завершить дерево процессов", command=self.kill_process_tree)
        
        self.process_tree.bind("<Button-3>", self.show_process_menu)
        
        # Лог действий
        ttk.Label(main_frame, text="Лог действий:").grid(row=6, column=0, sticky=tk.W, pady=(10, 5))
        
        self.log_text = scrolledtext.ScrolledText(main_frame, height=8, width=80)
        self.log_text.grid(row=7, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        # Статус бар
        self.status_var = tk.StringVar()
        self.status_var.set("Готов к работе")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.grid(row=8, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        
    def browse_file(self):
        """Выбор файла или папки"""
        path = filedialog.askopenfilename(title="Выберите файл")
        if not path:
            path = filedialog.askdirectory(title="Выберите папку")
        if path:
            self.selected_path.set(path)
            self.log_message(f"Выбран путь: {path}")
            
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
        self.log_message(f"Поиск процессов для: {path}")
        
        # Очистка списка
        for item in self.process_tree.get_children():
            self.process_tree.delete(item)
            
        self.processes_list = []
        
        try:
            # Получение абсолютного пути
            abs_path = os.path.abspath(path)
            
            # Поиск процессов
            for proc in psutil.process_iter(['pid', 'name', 'exe', 'open_files']):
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
        
        self.process_tree.insert("", tk.END, values=(pid, name, exe))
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
                                   f"Вы уверены, что хотите удалить:\n{path}\n\nЭто действие нельзя отменить!")
        if not result:
            return
            
        self.status_var.set("Удаление файла...")
        self.log_message(f"Удаление: {path}")
        
        try:
            # Сначала завершаем процессы
            self.find_processes()
            if self.processes_list:
                self.kill_all_processes()
                
            # Удаление файла/папки
            if os.path.isfile(path):
                os.remove(path)
            elif os.path.isdir(path):
                import shutil
                shutil.rmtree(path)
                
            self.log_message("Файл успешно удален")
            self.status_var.set("Файл удален")
            self.selected_path.set("")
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
                    for dir_name in dirs:
                        dir_path = os.path.join(root, dir_name)
                        try:
                            win32file.SetFileAttributes(dir_path, win32file.FILE_ATTRIBUTE_NORMAL)
                        except:
                            pass
                            
            self.log_message("Атрибуты успешно очищены")
            self.status_var.set("Атрибуты очищены")
            messagebox.showinfo("Успех", "Атрибуты файла успешно очищены")
            
        except Exception as e:
            self.log_message(f"Ошибка при очистке атрибутов: {str(e)}")
            self.status_var.set("Ошибка при очистке")
            messagebox.showerror("Ошибка", f"Не удалось очистить атрибуты: {str(e)}")
            
    def refresh_processes(self):
        """Обновление списка процессов"""
        self.find_processes()
        
    def show_process_menu(self, event):
        """Показ контекстного меню для процессов"""
        try:
            self.process_tree.selection()
            self.process_menu.post(event.x_root, event.y_root)
        except:
            pass
            
    def kill_selected_process(self):
        """Завершение выбранного процесса"""
        selection = self.process_tree.selection()
        if not selection:
            return
            
        item = selection[0]
        pid = self.process_tree.item(item, "values")[0]
        
        try:
            proc = psutil.Process(int(pid))
            proc.terminate()
            self.log_message(f"Процесс {pid} завершен")
            self.refresh_processes()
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
            proc = psutil.Process(int(pid))
            children = proc.children(recursive=True)
            
            for child in children:
                try:
                    child.terminate()
                except:
                    pass
                    
            proc.terminate()
            self.log_message(f"Дерево процессов {pid} завершено")
            self.refresh_processes()
        except Exception as e:
            self.log_message(f"Ошибка при завершении дерева процессов {pid}: {str(e)}")
            
    def kill_all_processes(self):
        """Завершение всех найденных процессов"""
        for proc_info in self.processes_list:
            try:
                proc = psutil.Process(proc_info['pid'])
                proc.terminate()
                self.log_message(f"Процесс {proc_info['pid']} завершен")
            except Exception as e:
                self.log_message(f"Ошибка при завершении процесса {proc_info['pid']}: {str(e)}")

def main():
    """Главная функция"""
    root = tk.Tk()
    app = FastUnlocker(root)
    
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
