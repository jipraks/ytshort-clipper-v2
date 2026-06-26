# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_data_files

datas = []
datas += collect_data_files('certifi')


a = Analysis(
    ['E:\\Aji Prakoso\\Codes\\yt-short-clipper-v2\\scripts\\sidecar_entry.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=['mediapipe', 'mediapipe.python.solutions.face_mesh', 'mediapipe.python.solutions.face_detection', 'cv2', 'numpy'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['torch', 'torchvision', 'tensorflow', 'transformers', 'datasets', 'cv2', 'pandas', 'scipy', 'sklearn', 'matplotlib', 'numba', 'llvmlite', 'onnxruntime', 'pyarrow', 'sounddevice', 'sentry_sdk', 'boto3', 'botocore', 'uvicorn', 'tkinter', 'PIL'],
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
    name='ytclip-sidecar-x86_64-pc-windows-msvc',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
