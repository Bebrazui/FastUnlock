# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['fast_unlocker_improved.py'],
    pathex=[],
    binaries=[],
    datas=[('virus_removal_tools.py', '.'), ('advanced_virus_removal.py', '.'), ('startup_monitor.py', '.'), ('network_monitor.py', '.'), ('digital_signature_checker.py', '.'), ('process_analyzer.py', '.')],
    hiddenimports=['win32api', 'win32con', 'win32file', 'win32process', 'win32security', 'win32service', 'win32serviceutil', 'winreg', 'psutil', 'tkinter', 'tkinter.ttk', 'tkinter.filedialog', 'tkinter.messagebox', 'tkinter.scrolledtext', 'tkinter.simpledialog', 'threading', 'subprocess', 'json', 'hashlib', 'time', 'datetime', 'random', 'string', 'os', 'pathlib', 'shutil'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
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
)
