@echo off
title SIPMA - Sistem Informasi Prediksi Mahasiswa dan Akademik
cd /d "%~dp0"

echo ============================================================
echo   SIPMA - Sistem Informasi Prediksi Mahasiswa dan Akademik
echo ============================================================
echo.

if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] Virtual environment .venv tidak ditemukan di folder proyek.
    pause
    exit /b 1
)

if not exist "model.joblib" (
    echo [INFO] File model.joblib belum ditemukan. Melatih model terlebih dahulu...
    ".venv\Scripts\python.exe" train_model.py
    if errorlevel 1 (
        echo [ERROR] Pelatihan model gagal.
        pause
        exit /b 1
    )
)

echo [INFO] Menjalankan SIPMA di http://localhost:8501 ...
echo [INFO] Jangan tutup jendela ini selama memakai aplikasi.
echo.
start "" http://localhost:8501
".venv\Scripts\python.exe" server.py
if errorlevel 1 (
    echo.
    echo [ERROR] Aplikasi berhenti dengan error.
    pause
)
