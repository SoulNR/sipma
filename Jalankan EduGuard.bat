@echo off
title EduGuard - Sistem Peringatan Dini Risiko Putus Kuliah
cd /d "%~dp0"

echo ============================================================
echo   EduGuard - Sistem Peringatan Dini Risiko Putus Kuliah
echo ============================================================
echo.

if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] Virtual environment .venv tidak ditemukan di folder proyek.
    echo Jalankan setup venv terlebih dahulu atau hubungi pembuat proyek.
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

echo [INFO] Menjalankan aplikasi EduGuard di http://localhost:8501 ...
echo [INFO] Browser akan terbuka otomatis. Jangan tutup jendela ini selama memakai aplikasi.
echo [INFO] Tekan Ctrl+C untuk menghentikan aplikasi.
echo.

".venv\Scripts\python.exe" -m streamlit run app.py --server.port 8501 --server.headless false
if errorlevel 1 (
    echo.
    echo [ERROR] Aplikasi berhenti dengan error. Periksa pesan di atas.
    pause
)
