#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Модуль для проверки цифровых подписей файлов
"""

import os
import hashlib
import win32api
import win32con
import win32security
import win32crypt
import ctypes
from ctypes import wintypes
import time

class DigitalSignatureChecker:
    def __init__(self):
        self.suspicious_publishers = [
            "Unknown", "Self Signed", "Test Certificate", 
            "Development Certificate", "Untrusted"
        ]
        
    def get_file_hash(self, file_path):
        """Получение SHA256 хеша файла"""
        try:
            if not os.path.exists(file_path):
                return None
                
            hash_sha256 = hashlib.sha256()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_sha256.update(chunk)
            return hash_sha256.hexdigest()
        except Exception as e:
            return None
            
    def check_digital_signature(self, file_path):
        """Проверка цифровой подписи файла"""
        try:
            if not os.path.exists(file_path):
                return {
                    'signed': False,
                    'publisher': 'File not found',
                    'trusted': False,
                    'suspicious': True,
                    'error': 'File not found'
                }
                
            # Используем Windows API для проверки подписи
            result = self._verify_signature_windows(file_path)
            
            # Дополнительная проверка на подозрительность
            if result['signed'] and result['publisher']:
                result['suspicious'] = self._is_suspicious_publisher(result['publisher'])
                
            return result
            
        except Exception as e:
            return {
                'signed': False,
                'publisher': 'Error',
                'trusted': False,
                'suspicious': True,
                'error': str(e)
            }
            
    def _verify_signature_windows(self, file_path):
        """Проверка подписи через Windows API"""
        try:
            # Используем упрощенный метод через PowerShell
            return self._verify_signature_powershell(file_path)
        except Exception as e:
            return {
                'signed': False,
                'publisher': 'Error',
                'trusted': False,
                'suspicious': True,
                'error': str(e)
            }
            
    def _verify_signature_powershell(self, file_path):
        """Проверка подписи через PowerShell"""
        try:
            import subprocess
            
            cmd = [
                'powershell', '-Command',
                f'Get-AuthenticodeSignature "{file_path}" | ConvertTo-Json'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0 and result.stdout.strip():
                import json
                signature_info = json.loads(result.stdout)
                
                status = signature_info.get('Status', 0)
                
                if status == 0:  # Valid
                    publisher = signature_info.get('SignerCertificate', {}).get('Subject', 'Unknown Publisher')
                    return {
                        'signed': True,
                        'publisher': publisher,
                        'trusted': True,
                        'suspicious': False,
                        'error': None
                    }
                else:
                    return {
                        'signed': False,
                        'publisher': 'Not signed',
                        'trusted': False,
                        'suspicious': True,
                        'error': f'Signature status: {status}'
                    }
            else:
                return {
                    'signed': False,
                    'publisher': 'Not signed',
                    'trusted': False,
                    'suspicious': True,
                    'error': 'PowerShell command failed'
                }
                
        except Exception as e:
            return {
                'signed': False,
                'publisher': 'Error',
                'trusted': False,
                'suspicious': True,
                'error': str(e)
            }
            
    def _get_publisher_info(self, file_path):
        """Получение информации об издателе"""
        try:
            # Используем PowerShell для получения информации о сертификате
            import subprocess
            
            cmd = [
                'powershell', '-Command',
                f'Get-AuthenticodeSignature "{file_path}" | Select-Object -ExpandProperty SignerCertificate | Select-Object -ExpandProperty Subject'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0 and result.stdout.strip():
                return result.stdout.strip()
            else:
                return "Signed (Unknown Publisher)"
                
        except Exception:
            return "Signed (Unknown Publisher)"
            
    def _is_suspicious_publisher(self, publisher):
        """Проверка на подозрительного издателя"""
        if not publisher:
            return True
            
        publisher_lower = publisher.lower()
        
        # Проверяем известные подозрительные издатели
        for suspicious in self.suspicious_publishers:
            if suspicious.lower() in publisher_lower:
                return True
                
        # Проверяем на самоподписанные сертификаты
        if "self" in publisher_lower and "signed" in publisher_lower:
            return True
            
        # Проверяем на тестовые сертификаты
        if "test" in publisher_lower or "development" in publisher_lower:
            return True
            
        return False
        
    def analyze_process_file(self, process_info):
        """Анализ файла процесса"""
        exe_path = process_info.get('exe', '')
        
        if not exe_path or exe_path == "Неизвестно":
            return {
                'hash': None,
                'signature': {
                    'signed': False,
                    'publisher': 'Unknown',
                    'trusted': False,
                    'suspicious': True,
                    'error': 'No executable path'
                }
            }
            
        # Получаем хеш файла
        file_hash = self.get_file_hash(exe_path)
        
        # Проверяем подпись
        signature_info = self.check_digital_signature(exe_path)
        
        return {
            'hash': file_hash,
            'signature': signature_info,
            'file_path': exe_path
        }
        
    def get_suspicious_indicators(self, process_info, analysis_result):
        """Получение индикаторов подозрительности"""
        indicators = []
        
        # Проверяем путь к файлу
        exe_path = process_info.get('exe', '').lower()
        if exe_path:
            suspicious_paths = ['temp', 'appdata', 'downloads', 'desktop']
            for path in suspicious_paths:
                if path in exe_path:
                    indicators.append(f"Запущен из {path}")
                    break
                    
        # Проверяем подпись
        signature = analysis_result.get('signature', {})
        if signature.get('suspicious', False):
            indicators.append("Подозрительная подпись")
            
        if not signature.get('signed', False):
            indicators.append("Не подписан")
            
        # Проверяем имя процесса
        process_name = process_info.get('name', '').lower()
        suspicious_names = [
            'svhost', 'svchost', 'lsass', 'csrss', 'smss',
            'winlogon', 'services', 'spoolsv', 'explorer'
        ]
        
        # Ищем похожие имена (типичные для вирусов)
        for suspicious in suspicious_names:
            if suspicious in process_name and process_name != suspicious:
                indicators.append(f"Похоже на {suspicious}")
                break
                
        return indicators
        
    def is_suspicious_process(self, process_info, analysis_result):
        """Определение подозрительности процесса"""
        indicators = self.get_suspicious_indicators(process_info, analysis_result)
        return len(indicators) > 0, indicators

# Пример использования
if __name__ == "__main__":
    checker = DigitalSignatureChecker()
    
    # Тестируем на системном файле
    test_file = r"C:\Windows\System32\notepad.exe"
    
    if os.path.exists(test_file):
        result = checker.check_digital_signature(test_file)
        print(f"Файл: {test_file}")
        print(f"Подписан: {result['signed']}")
        print(f"Издатель: {result['publisher']}")
        print(f"Доверенный: {result['trusted']}")
        print(f"Подозрительный: {result['suspicious']}")
        
        if result['error']:
            print(f"Ошибка: {result['error']}")
    else:
        print(f"Файл {test_file} не найден")
