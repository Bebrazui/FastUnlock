import os
import hashlib
import requests
import json
import time
import threading
from pathlib import Path
import base64

class VirusTotalAPI:
    """Интеграция с VirusTotal API"""
    
    def __init__(self, api_key=None):
        self.api_key = api_key
        self.base_url = "https://www.virustotal.com/vtapi/v2"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'FastUnlocker/2.0'
        })
        
        # Кэш для результатов
        self.cache = {}
        self.cache_file = "vt_cache.json"
        self.load_cache()
    
    def load_cache(self):
        """Загрузка кэша из файла"""
        try:
            if os.path.exists(self.cache_file):
                with open(self.cache_file, 'r') as f:
                    self.cache = json.load(f)
        except:
            self.cache = {}
    
    def save_cache(self):
        """Сохранение кэша в файл"""
        try:
            with open(self.cache_file, 'w') as f:
                json.dump(self.cache, f)
        except:
            pass
    
    def calculate_file_hash(self, file_path):
        """Вычисление хеша файла"""
        try:
            with open(file_path, 'rb') as f:
                file_hash = hashlib.sha256(f.read()).hexdigest()
            return file_hash
        except:
            return None
    
    def scan_file(self, file_path):
        """Сканирование файла в VirusTotal"""
        if not self.api_key:
            return {"error": "API ключ не настроен"}
        
        try:
            file_hash = self.calculate_file_hash(file_path)
            if not file_hash:
                return {"error": "Не удалось вычислить хеш файла"}
            
            # Проверяем кэш
            if file_hash in self.cache:
                return self.cache[file_hash]
            
            # Отправляем файл на сканирование
            with open(file_path, 'rb') as f:
                files = {'file': f}
                params = {'apikey': self.api_key}
                
                response = self.session.post(
                    f"{self.base_url}/file/scan",
                    files=files,
                    params=params
                )
                
                if response.status_code == 200:
                    result = response.json()
                    
                    # Получаем результаты сканирования
                    scan_id = result.get('scan_id')
                    if scan_id:
                        report = self.get_file_report(file_hash)
                        self.cache[file_hash] = report
                        self.save_cache()
                        return report
                    else:
                        return {"error": "Не удалось получить scan_id"}
                else:
                    return {"error": f"Ошибка API: {response.status_code}"}
                    
        except Exception as e:
            return {"error": f"Ошибка сканирования: {str(e)}"}
    
    def get_file_report(self, file_hash):
        """Получение отчета о файле по хешу"""
        if not self.api_key:
            return {"error": "API ключ не настроен"}
        
        try:
            params = {
                'apikey': self.api_key,
                'resource': file_hash
            }
            
            response = self.session.get(
                f"{self.base_url}/file/report",
                params=params
            )
            
            if response.status_code == 200:
                result = response.json()
                
                # Обработка результатов
                if result.get('response_code') == 1:
                    positives = result.get('positives', 0)
                    total = result.get('total', 0)
                    
                    return {
                        'hash': file_hash,
                        'positives': positives,
                        'total': total,
                        'detection_rate': (positives / total * 100) if total > 0 else 0,
                        'scan_date': result.get('scan_date'),
                        'permalink': result.get('permalink'),
                        'scans': result.get('scans', {}),
                        'status': 'found'
                    }
                else:
                    return {
                        'hash': file_hash,
                        'status': 'not_found',
                        'message': 'Файл не найден в базе VirusTotal'
                    }
            else:
                return {"error": f"Ошибка API: {response.status_code}"}
                
        except Exception as e:
            return {"error": f"Ошибка получения отчета: {str(e)}"}
    
    def scan_url(self, url):
        """Сканирование URL в VirusTotal"""
        if not self.api_key:
            return {"error": "API ключ не настроен"}
        
        try:
            params = {
                'apikey': self.api_key,
                'url': url
            }
            
            response = self.session.post(
                f"{self.base_url}/url/scan",
                data=params
            )
            
            if response.status_code == 200:
                result = response.json()
                scan_id = result.get('scan_id')
                
                if scan_id:
                    # Ждем немного и получаем отчет
                    time.sleep(2)
                    return self.get_url_report(url)
                else:
                    return {"error": "Не удалось получить scan_id"}
            else:
                return {"error": f"Ошибка API: {response.status_code}"}
                
        except Exception as e:
            return {"error": f"Ошибка сканирования URL: {str(e)}"}
    
    def get_url_report(self, url):
        """Получение отчета о URL"""
        if not self.api_key:
            return {"error": "API ключ не настроен"}
        
        try:
            params = {
                'apikey': self.api_key,
                'resource': url
            }
            
            response = self.session.get(
                f"{self.base_url}/url/report",
                params=params
            )
            
            if response.status_code == 200:
                result = response.json()
                
                if result.get('response_code') == 1:
                    positives = result.get('positives', 0)
                    total = result.get('total', 0)
                    
                    return {
                        'url': url,
                        'positives': positives,
                        'total': total,
                        'detection_rate': (positives / total * 100) if total > 0 else 0,
                        'scan_date': result.get('scan_date'),
                        'permalink': result.get('permalink'),
                        'scans': result.get('scans', {}),
                        'status': 'found'
                    }
                else:
                    return {
                        'url': url,
                        'status': 'not_found',
                        'message': 'URL не найден в базе VirusTotal'
                    }
            else:
                return {"error": f"Ошибка API: {response.status_code}"}
                
        except Exception as e:
            return {"error": f"Ошибка получения отчета URL: {str(e)}"}
    
    def get_ip_report(self, ip_address):
        """Получение отчета об IP адресе"""
        if not self.api_key:
            return {"error": "API ключ не настроен"}
        
        try:
            params = {
                'apikey': self.api_key,
                'ip': ip_address
            }
            
            response = self.session.get(
                f"{self.base_url}/ip-address/report",
                params=params
            )
            
            if response.status_code == 200:
                result = response.json()
                
                if result.get('response_code') == 1:
                    positives = result.get('positives', 0)
                    total = result.get('total', 0)
                    
                    return {
                        'ip': ip_address,
                        'positives': positives,
                        'total': total,
                        'detection_rate': (positives / total * 100) if total > 0 else 0,
                        'country': result.get('country'),
                        'as_owner': result.get('as_owner'),
                        'resolutions': result.get('resolutions', []),
                        'detected_urls': result.get('detected_urls', []),
                        'status': 'found'
                    }
                else:
                    return {
                        'ip': ip_address,
                        'status': 'not_found',
                        'message': 'IP не найден в базе VirusTotal'
                    }
            else:
                return {"error": f"Ошибка API: {response.status_code}"}
                
        except Exception as e:
            return {"error": f"Ошибка получения отчета IP: {str(e)}"}

class MalwareAnalyzer:
    """Анализатор вредоносного ПО"""
    
    def __init__(self, vt_api=None):
        self.vt_api = vt_api
        self.suspicious_patterns = [
            'temp', 'appdata', 'users', 'downloads', 'desktop',
            'system32', 'windows', 'program files', 'recycler',
            'prefetch', 'windows.old', 'programdata'
        ]
        self.suspicious_extensions = [
            '.exe', '.dll', '.bat', '.cmd', '.scr', '.pif',
            '.com', '.vbs', '.js', '.jar', '.msi', '.reg'
        ]
        self.suspicious_names = [
            'svchost', 'lsass', 'csrss', 'winlogon', 'explorer',
            'chrome', 'firefox', 'edge', 'iexplore', 'rundll32',
            'regsvr32', 'wscript', 'cscript', 'powershell'
        ]
    
    def analyze_file_safety(self, file_path):
        """Анализ безопасности файла"""
        if not os.path.exists(file_path):
            return {"error": "Файл не существует"}
        
        analysis = {
            'file_path': file_path,
            'file_name': os.path.basename(file_path),
            'file_size': os.path.getsize(file_path),
            'suspicious_indicators': [],
            'risk_score': 0,
            'vt_scan': None
        }
        
        # Проверка подозрительных паттернов в пути
        file_path_lower = file_path.lower()
        for pattern in self.suspicious_patterns:
            if pattern in file_path_lower:
                analysis['suspicious_indicators'].append(f"Подозрительный путь: {pattern}")
                analysis['risk_score'] += 10
        
        # Проверка расширения файла
        file_ext = os.path.splitext(file_path)[1].lower()
        if file_ext in self.suspicious_extensions:
            analysis['suspicious_indicators'].append(f"Подозрительное расширение: {file_ext}")
            analysis['risk_score'] += 15
        
        # Проверка имени файла
        file_name = os.path.basename(file_path).lower()
        for name in self.suspicious_names:
            if name in file_name:
                analysis['suspicious_indicators'].append(f"Подозрительное имя: {name}")
                analysis['risk_score'] += 5
        
        # Проверка размера файла
        if analysis['file_size'] < 1024:  # Меньше 1KB
            analysis['suspicious_indicators'].append("Очень маленький размер файла")
            analysis['risk_score'] += 5
        
        # Сканирование в VirusTotal
        if self.vt_api:
            try:
                vt_result = self.vt_api.scan_file(file_path)
                analysis['vt_scan'] = vt_result
                
                if vt_result.get('status') == 'found':
                    detection_rate = vt_result.get('detection_rate', 0)
                    if detection_rate > 0:
                        analysis['suspicious_indicators'].append(f"Обнаружен антивирусами: {detection_rate:.1f}%")
                        analysis['risk_score'] += int(detection_rate)
            except:
                pass
        
        # Определение уровня риска
        if analysis['risk_score'] >= 50:
            analysis['risk_level'] = 'High'
        elif analysis['risk_score'] >= 20:
            analysis['risk_level'] = 'Medium'
        else:
            analysis['risk_level'] = 'Low'
        
        return analysis
    
    def analyze_process_safety(self, process_info):
        """Анализ безопасности процесса"""
        analysis = {
            'pid': process_info.get('pid'),
            'name': process_info.get('name'),
            'exe': process_info.get('exe'),
            'suspicious_indicators': [],
            'risk_score': 0,
            'vt_scan': None
        }
        
        # Проверка пути к исполняемому файлу
        exe_path = process_info.get('exe', '')
        if exe_path and os.path.exists(exe_path):
            file_analysis = self.analyze_file_safety(exe_path)
            analysis['suspicious_indicators'].extend(file_analysis.get('suspicious_indicators', []))
            analysis['risk_score'] += file_analysis.get('risk_score', 0)
            analysis['vt_scan'] = file_analysis.get('vt_scan')
        
        # Проверка сетевых соединений
        connections = process_info.get('network_connections', [])
        for conn in connections:
            if conn.get('remote_address'):
                remote_ip = conn['remote_address'].split(':')[0]
                if self.vt_api:
                    try:
                        ip_report = self.vt_api.get_ip_report(remote_ip)
                        if ip_report.get('status') == 'found':
                            detection_rate = ip_report.get('detection_rate', 0)
                            if detection_rate > 0:
                                analysis['suspicious_indicators'].append(f"Подозрительный IP: {remote_ip} ({detection_rate:.1f}%)")
                                analysis['risk_score'] += int(detection_rate / 10)
                    except:
                        pass
        
        # Проверка высокого потребления ресурсов
        cpu_percent = process_info.get('cpu_percent', 0)
        memory_percent = process_info.get('memory_percent', 0)
        
        if cpu_percent > 80:
            analysis['suspicious_indicators'].append(f"Высокое потребление CPU: {cpu_percent}%")
            analysis['risk_score'] += 10
        
        if memory_percent > 80:
            analysis['suspicious_indicators'].append(f"Высокое потребление памяти: {memory_percent}%")
            analysis['risk_score'] += 10
        
        # Определение уровня риска
        if analysis['risk_score'] >= 50:
            analysis['risk_level'] = 'High'
        elif analysis['risk_score'] >= 20:
            analysis['risk_level'] = 'Medium'
        else:
            analysis['risk_level'] = 'Low'
        
        return analysis

class ThreatIntelligence:
    """Сбор разведывательной информации об угрозах"""
    
    def __init__(self, vt_api=None):
        self.vt_api = vt_api
        self.threat_indicators = {}
    
    def collect_threat_intelligence(self, file_path=None, process_info=None, url=None, ip=None):
        """Сбор разведывательной информации"""
        intelligence = {
            'timestamp': time.time(),
            'indicators': [],
            'reports': [],
            'recommendations': []
        }
        
        # Анализ файла
        if file_path and os.path.exists(file_path):
            if self.vt_api:
                vt_report = self.vt_api.scan_file(file_path)
                if vt_report.get('status') == 'found':
                    intelligence['reports'].append({
                        'type': 'file',
                        'source': 'VirusTotal',
                        'data': vt_report
                    })
        
        # Анализ процесса
        if process_info:
            exe_path = process_info.get('exe')
            if exe_path and os.path.exists(exe_path):
                if self.vt_api:
                    vt_report = self.vt_api.scan_file(exe_path)
                    if vt_report.get('status') == 'found':
                        intelligence['reports'].append({
                            'type': 'process',
                            'source': 'VirusTotal',
                            'data': vt_report
                        })
        
        # Анализ URL
        if url:
            if self.vt_api:
                vt_report = self.vt_api.scan_url(url)
                if vt_report.get('status') == 'found':
                    intelligence['reports'].append({
                        'type': 'url',
                        'source': 'VirusTotal',
                        'data': vt_report
                    })
        
        # Анализ IP
        if ip:
            if self.vt_api:
                vt_report = self.vt_api.get_ip_report(ip)
                if vt_report.get('status') == 'found':
                    intelligence['reports'].append({
                        'type': 'ip',
                        'source': 'VirusTotal',
                        'data': vt_report
                    })
        
        # Генерация рекомендаций
        intelligence['recommendations'] = self.generate_recommendations(intelligence)
        
        return intelligence
    
    def generate_recommendations(self, intelligence):
        """Генерация рекомендаций на основе разведывательной информации"""
        recommendations = []
        
        for report in intelligence['reports']:
            if report['source'] == 'VirusTotal':
                data = report['data']
                detection_rate = data.get('detection_rate', 0)
                
                if detection_rate > 50:
                    recommendations.append({
                        'priority': 'High',
                        'action': 'immediate_quarantine',
                        'description': f"Высокий уровень обнаружения ({detection_rate:.1f}%) - немедленно изолировать"
                    })
                elif detection_rate > 20:
                    recommendations.append({
                        'priority': 'Medium',
                        'action': 'monitor',
                        'description': f"Средний уровень обнаружения ({detection_rate:.1f}%) - мониторить активность"
                    })
                elif detection_rate > 0:
                    recommendations.append({
                        'priority': 'Low',
                        'action': 'investigate',
                        'description': f"Низкий уровень обнаружения ({detection_rate:.1f}%) - провести расследование"
                    })
        
        return recommendations
