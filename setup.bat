@echo off
chcp 65001 >nul
echo ============================================================
echo   RoK Gather Notifier — 環境安裝腳本
echo ============================================================
echo.

cd /d "%~dp0"

echo [1/4] 建立虛擬環境 ...
python -m venv venv
if errorlevel 1 (
    echo ❌ 建立虛擬環境失敗！請確認 Python 3 已安裝。
    pause
    exit /b 1
)
echo ✅ 虛擬環境建立完成

echo.
echo [2/4] 啟用虛擬環境 ...
call venv\Scripts\activate.bat
echo ✅ 虛擬環境已啟用

echo.
echo [3/4] 安裝依賴套件 ...
pip install -r requirements.txt
if errorlevel 1 (
    echo ❌ 套件安裝失敗！
    pause
    exit /b 1
)
echo ✅ 套件安裝完成

echo.
echo [4/4] 建立資料夾 ...
if not exist templates mkdir templates
if not exist logs mkdir logs
echo ✅ 資料夾建立完成

echo.
echo ============================================================
echo   環境安裝完成！驗證已安裝的套件：
echo ============================================================
pip list
echo.
echo ============================================================
echo   接下來請執行：
echo     venv\Scripts\activate
echo     python capture.py
echo ============================================================
pause
