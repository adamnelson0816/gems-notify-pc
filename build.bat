@echo off
chcp 65001 >nul
echo ============================================================
echo   RoK Gather Notifier — 打包程式 (PyInstaller)
echo ============================================================
echo.

cd /d "%~dp0"

echo [1/3] 啟用虛擬環境並安裝 PyInstaller ...
call venv\Scripts\activate.bat
pip install pyinstaller

echo.
echo [2/3] 開始打包 main.py ...
:: 使用 --onefile 封裝成單一 exe 檔案
:: 使用 --windowed 來隱藏後台主控台 (如果你想要看到 log，請把 --windowed 拿掉)
:: 如果需要保留日誌輸出視窗，這裡我們暫時不加 --windowed，讓使用者看得到執行與除錯狀態
pyinstaller --clean --name "RoK_Gather_Notifier" --onefile src\main.py

echo.
echo [3/3] 複製必備素材 ...
xcopy "src\templates\returning.png" "dist\templates\" /y /i >nul 2>&1
if not exist "dist\templates\returning.png" (
    echo ⚠️ 注意: src\templates\returning.png 不存在！
    echo ⚠️ 請務必在 dist 資料夾內部建立 templates 資料夾，並放入 returning.png
)
if not exist "dist\logs" mkdir "dist\logs"

echo.
echo ============================================================
echo   打包完成！🎉
echo   你的執行檔位於： dist\RoK_Gather_Notifier.exe
echo   請確保 dist 目錄內有 templates\returning.png 才能正常運作。
echo ============================================================
pause
