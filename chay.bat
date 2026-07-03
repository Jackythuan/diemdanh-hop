@echo off
chcp 65001 > nul
echo.
echo ================================================
echo    HE THONG DIEM DANH QR CODE
echo ================================================
echo.

REM Kiem tra Python
python --version > nul 2>&1
if errorlevel 1 (
    echo [LOI] Chua cai Python! Tai tai: https://python.org
    pause
    exit
)

REM Tao moi truong ao neu chua co
if not exist "venv\" (
    echo [1/3] Dang tao moi truong ao...
    python -m venv venv
)

REM Kich hoat moi truong ao
call venv\Scripts\activate.bat

REM Cai thu vien
echo [2/3] Dang cai thu vien...
pip install -r requirements.txt -q

REM Chay ung dung
echo [3/3] Khoi dong he thong...
echo.
echo >>> Mo trinh duyet va truy cap: http://localhost:5000
echo >>> Nhan Ctrl+C de dung chuong trinh
echo.
python app.py

pause
