#!/bin/bash

echo "🚀 FastUnlocker - Автоматическая установка"
echo "==========================================="
echo

# Проверка Python
echo "🔍 Проверка Python..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 не найден! Установите Python 3.7+"
    echo "   Ubuntu/Debian: sudo apt-get install python3"
    echo "   Fedora: sudo dnf install python3"
    echo "   macOS: brew install python3"
    exit 1
fi

echo "✅ Python найден!"
echo

# Проверка tkinter
echo "🔍 Проверка tkinter..."
python3 check_tkinter.py
if [ $? -ne 0 ]; then
    echo
    echo "❌ Tkinter не установлен! Следуйте инструкциям выше."
    exit 1
fi

echo
echo "📦 Установка зависимостей..."
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Ошибка при установке зависимостей!"
    exit 1
fi

echo
echo "✅ Установка завершена успешно!"
echo
echo "🎉 Теперь можете запускать FastUnlocker:"
echo "   python3 run_pro.py"
echo
