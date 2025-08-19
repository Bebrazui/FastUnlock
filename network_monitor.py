#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Модуль для сетевого мониторинга
"""

import psutil
import socket
import subprocess
import time
import threading
from collections import defaultdict

class NetworkMonitor:
    def __init__(self):
        self.suspicious_processes = [
            'calc', 'notepad', 'cmd', 'powershell', 'explorer',
            'svchost', 'lsass', 'csrss', 'smss', 'winlogon'
        ]
        
        self.suspicious_ports = [
            22, 23, 25, 53, 80, 443, 8080, 8443, 3389, 5900
        ]
        
        self.suspicious_ips = [
            '0.0.0.0', '127.0.0.1', '::1', '::'
        ]
        
    def get_network_connections(self):
        """Получение всех сетевых соединений"""
        connections = []
        
        try:
            # Получаем все сетевые соединения
            net_connections = psutil.net_connections(kind='inet')
            
            for conn in net_connections:
                try:
                    # Получаем информацию о процессе
                    process_info = None
                    if conn.pid:
                        try:
                            process = psutil.Process(conn.pid)
                            process_info = {
                                'pid': conn.pid,
                                'name': process.name(),
                                'exe': process.exe(),
                                'cmdline': ' '.join(process.cmdline()),
                                'create_time': process.create_time()
                            }
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            process_info = {
                                'pid': conn.pid,
                                'name': 'Unknown',
                                'exe': 'Unknown',
                                'cmdline': 'Unknown',
                                'create_time': 0
                            }
                    
                    # Анализируем соединение
                    analysis = self._analyze_connection(conn, process_info)
                    
                    connection_info = {
                        'local_address': f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else "N/A",
                        'remote_address': f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else "N/A",
                        'status': conn.status,
                        'type': 'TCP' if conn.type == socket.SOCK_STREAM else 'UDP',
                        'process': process_info,
                        'suspicious': analysis['suspicious'],
                        'indicators': analysis['indicators'],
                        'risk_level': analysis['risk_level']
                    }
                    
                    connections.append(connection_info)
                    
                except Exception as e:
                    print(f"Ошибка при обработке соединения: {e}")
                    continue
                    
        except Exception as e:
            print(f"Ошибка при получении сетевых соединений: {e}")
            
        return connections
        
    def _analyze_connection(self, conn, process_info):
        """Анализ сетевого соединения"""
        indicators = []
        risk_level = "Low"
        
        # Проверяем процесс
        if process_info:
            process_name = process_info['name'].lower()
            
            # Проверяем подозрительные процессы
            for suspicious in self.suspicious_processes:
                if suspicious in process_name and process_name != suspicious:
                    indicators.append(f"Подозрительный процесс: {process_info['name']}")
                    risk_level = "High"
                    break
                    
            # Проверяем путь к исполняемому файлу
            exe_path = process_info.get('exe', '').lower()
            if exe_path:
                suspicious_paths = ['temp', 'appdata', 'downloads', 'desktop']
                for path in suspicious_paths:
                    if path in exe_path:
                        indicators.append(f"Процесс из подозрительной папки: {path}")
                        risk_level = "Medium"
                        break
                        
        # Проверяем порты
        if conn.raddr:
            remote_port = conn.raddr.port
            if remote_port in self.suspicious_ports:
                indicators.append(f"Подозрительный порт: {remote_port}")
                risk_level = "Medium"
                
        # Проверяем IP адреса
        if conn.raddr:
            remote_ip = conn.raddr.ip
            if remote_ip in self.suspicious_ips:
                indicators.append(f"Подозрительный IP: {remote_ip}")
                risk_level = "Medium"
                
        # Проверяем статус соединения
        if conn.status == 'LISTEN':
            indicators.append("Слушающий порт")
            risk_level = "Medium"
            
        # Проверяем на исходящие соединения
        if conn.raddr and conn.status == 'ESTABLISHED':
            indicators.append("Активное исходящее соединение")
            risk_level = "Medium"
            
        # Проверяем на необычные комбинации
        if process_info and conn.raddr:
            process_name = process_info['name'].lower()
            if process_name in ['calc', 'notepad'] and conn.raddr.port in [80, 443, 8080]:
                indicators.append("Необычная активность: системный процесс с веб-соединением")
                risk_level = "High"
                
        return {
            'suspicious': len(indicators) > 0,
            'indicators': indicators,
            'risk_level': risk_level
        }
        
    def get_process_connections(self, pid):
        """Получение соединений конкретного процесса"""
        connections = []
        
        try:
            process = psutil.Process(pid)
            net_connections = process.connections(kind='inet')
            
            for conn in net_connections:
                analysis = self._analyze_connection(conn, {
                    'pid': pid,
                    'name': process.name(),
                    'exe': process.exe(),
                    'cmdline': ' '.join(process.cmdline()),
                    'create_time': process.create_time()
                })
                
                connection_info = {
                    'local_address': f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else "N/A",
                    'remote_address': f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else "N/A",
                    'status': conn.status,
                    'type': 'TCP' if conn.type == socket.SOCK_STREAM else 'UDP',
                    'suspicious': analysis['suspicious'],
                    'indicators': analysis['indicators'],
                    'risk_level': analysis['risk_level']
                }
                
                connections.append(connection_info)
                
        except Exception as e:
            print(f"Ошибка при получении соединений процесса {pid}: {e}")
            
        return connections
        
    def block_process_in_firewall(self, pid):
        """Блокировка процесса в брандмауэре"""
        try:
            process = psutil.Process(pid)
            process_name = process.name()
            exe_path = process.exe()
            
            # Создаем правило брандмауэра
            cmd = [
                'netsh', 'advfirewall', 'firewall', 'add', 'rule',
                f'name="Block {process_name} (PID: {pid})"',
                'dir=out',
                'action=block',
                f'program="{exe_path}"',
                'enable=yes'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                return True, f"Процесс {process_name} заблокирован в брандмауэре"
            else:
                return False, f"Ошибка при блокировке: {result.stderr}"
                
        except Exception as e:
            return False, f"Ошибка при блокировке процесса: {str(e)}"
            
    def unblock_process_in_firewall(self, pid):
        """Разблокировка процесса в брандмауэре"""
        try:
            process = psutil.Process(pid)
            process_name = process.name()
            
            # Удаляем правило брандмауэра
            cmd = [
                'netsh', 'advfirewall', 'firewall', 'delete', 'rule',
                f'name="Block {process_name} (PID: {pid})"'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                return True, f"Процесс {process_name} разблокирован в брандмауэре"
            else:
                return False, f"Ошибка при разблокировке: {result.stderr}"
                
        except Exception as e:
            return False, f"Ошибка при разблокировке процесса: {str(e)}"
            
    def get_suspicious_connections(self):
        """Получение подозрительных соединений"""
        all_connections = self.get_network_connections()
        suspicious_connections = [
            conn for conn in all_connections 
            if conn['suspicious'] or conn['risk_level'] in ['Medium', 'High']
        ]
        return suspicious_connections
        
    def get_connection_statistics(self):
        """Получение статистики соединений"""
        connections = self.get_network_connections()
        
        stats = {
            'total_connections': len(connections),
            'suspicious_connections': len([c for c in connections if c['suspicious']]),
            'high_risk': len([c for c in connections if c['risk_level'] == 'High']),
            'medium_risk': len([c for c in connections if c['risk_level'] == 'Medium']),
            'low_risk': len([c for c in connections if c['risk_level'] == 'Low']),
            'processes_with_connections': len(set(c['process']['pid'] for c in connections if c['process'])),
            'unique_remote_ips': len(set(c['remote_address'].split(':')[0] for c in connections if c['remote_address'] != 'N/A'))
        }
        
        return stats
        
    def monitor_network_activity(self, duration=60, callback=None):
        """Мониторинг сетевой активности в реальном времени"""
        def monitor():
            start_time = time.time()
            previous_connections = set()
            
            while time.time() - start_time < duration:
                try:
                    current_connections = self.get_network_connections()
                    current_connection_set = set()
                    
                    for conn in current_connections:
                        conn_id = f"{conn['process']['pid']}-{conn['remote_address']}"
                        current_connection_set.add(conn_id)
                        
                        # Проверяем новые соединения
                        if conn_id not in previous_connections:
                            if callback:
                                callback('new_connection', conn)
                                
                    # Проверяем закрытые соединения
                    for conn_id in previous_connections - current_connection_set:
                        if callback:
                            callback('closed_connection', {'connection_id': conn_id})
                            
                    previous_connections = current_connection_set
                    time.sleep(1)  # Проверяем каждую секунду
                    
                except Exception as e:
                    print(f"Ошибка в мониторинге: {e}")
                    time.sleep(5)
                    
        # Запускаем мониторинг в отдельном потоке
        monitor_thread = threading.Thread(target=monitor)
        monitor_thread.daemon = True
        monitor_thread.start()
        
        return monitor_thread
        
    def get_network_usage(self):
        """Получение статистики использования сети"""
        try:
            net_io = psutil.net_io_counters()
            
            return {
                'bytes_sent': net_io.bytes_sent,
                'bytes_recv': net_io.bytes_recv,
                'packets_sent': net_io.packets_sent,
                'packets_recv': net_io.packets_recv,
                'errin': net_io.errin,
                'errout': net_io.errout,
                'dropin': net_io.dropin,
                'dropout': net_io.dropout
            }
        except Exception as e:
            print(f"Ошибка при получении статистики сети: {e}")
            return None

# Пример использования
if __name__ == "__main__":
    monitor = NetworkMonitor()
    
    print("🔍 Анализ сетевых соединений...")
    connections = monitor.get_network_connections()
    
    print(f"Найдено соединений: {len(connections)}")
    
    suspicious_connections = monitor.get_suspicious_connections()
    print(f"Подозрительных соединений: {len(suspicious_connections)}")
    
    for conn in suspicious_connections:
        print(f"\n🌐 {conn['process']['name']} (PID: {conn['process']['pid']})")
        print(f"   Локальный адрес: {conn['local_address']}")
        print(f"   Удаленный адрес: {conn['remote_address']}")
        print(f"   Статус: {conn['status']}")
        print(f"   Риск: {conn['risk_level']}")
        print(f"   Индикаторы: {', '.join(conn['indicators'])}")
        
    # Статистика
    stats = monitor.get_connection_statistics()
    print(f"\n📊 Статистика:")
    print(f"   Всего соединений: {stats['total_connections']}")
    print(f"   Подозрительных: {stats['suspicious_connections']}")
    print(f"   Высокий риск: {stats['high_risk']}")
    print(f"   Средний риск: {stats['medium_risk']}")
    print(f"   Процессов с соединениями: {stats['processes_with_connections']}")
    print(f"   Уникальных IP: {stats['unique_remote_ips']}")
