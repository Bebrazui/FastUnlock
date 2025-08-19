@echo off
chcp 65001 >nul
echo 🚀 FastUnlocker - Автоматическая установка
echo ===========================================
echo.

echo 🔍 Проверка Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python не найден! Установите Python с https://www.python.org/downloads/
    echo    При установке обязательно поставьте галочку "Add Python to PATH"
    pause
    exit /b 1
)

echo ✅ Python найден!
echo.

echo 🔍 Проверка tkinter...
python check_tkinter.py
if errorlevel 1 (
    echo.
    echo ❌ Tkinter не установлен! Следуйте инструкциям выше.
    pause
    exit /b 1
)

echo.
echo 📦 Установка зависимостей...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

if errorlevel 1 (
    echo ❌ Ошибка при установке зависимостей!
    pause
    exit /b 1
)

echo.
echo ✅ Установка завершена успешно!
echo.
echo 🎉 Теперь можете запускать FastUnlocker:
echo    python run_pro.py
echo.
pause
