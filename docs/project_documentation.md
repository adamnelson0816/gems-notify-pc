# RoK 背景採集監控通知工具 — 開發與技術文檔

## 1. 專案概述 (Project Overview)
**產品名稱：** RoK Gather Notifier (萬國覺醒背景撤退通知工具)
**目標情境：** 針對使用《萬國覺醒》PC版、單螢幕一邊工作一邊掛機的玩家。
**核心價值：** 透過 100% 安全的被動式「純讀取」影像辨識，突破遊戲視窗被其他工作軟體完全遮擋的限制，即時捕捉部隊「撤退/返回」狀態，並透過 Windows 原生系統通知提醒玩家，以達到最高掛機效率。

## 2. 核心技術演進與決策 (Technical Evolution)

### 2.1 突破硬體加速限制 (Windows Graphics Capture)
* **初期挑戰：** 由於《萬國覺醒》PC 版採用 Unity 引擎與現代硬體加速渲染模式（DirectX/OpenGL），傳統的 `PrintWindow` API 無法從背景捕捉被完全遮擋的畫面（會回傳 0 或黑畫面）。
* **最終方案：** 導入微軟原生的 **Windows Graphics Capture (WGC)** API (透過 `windows-capture` Python 套件)。WGC 能夠直接從 Desktop Window Manager (DWM) 提取合成緩衝區，完美實現在視窗被 100% 遮擋的情況下，依然能擷取到高品質的即時遊戲畫面。

### 2.2 影像辨識邏輯優化 (性能與防呆提升)
* **自適應視窗與多尺度辨識：** 程式會根據截圖時的視窗解析度，動態按比例計算「部隊狀態欄」的裁切範圍 (ROI)。同時導入多尺度模板匹配 (Multi-scale template matching) 與 NMS，確保遊戲視窗被玩家縮放時，依然能精準辨識等比例縮放的 UI 圖示。
* **從多狀態到單一狀態：** 為了降低 CPU 與記憶體消耗，將偵測邏輯由最初的「採集中 / 行軍中」精簡為只偵測 **「撤退/返回」圖示**。
* **彩色比對取代灰階：** 使用 OpenCV 的 `cv2.matchTemplate` 搭配 `TM_CCOEFF_NORMED`，並保留 BGR 色彩維度，有效排除了形狀相似但顏色不同的雜訊。
* **防呆計數機制：** 當 `current_returning > last_returning` 時才觸發通知，並內建冷卻時間（預設 30 秒），避免重複發送推播造成洗版干擾。
* **單行狀態更新 (Console In-place Overwrite)：** 改善主迴圈頻繁輸出狀態導致終端機洗版的問題。採用 `\r` 單行覆寫機制即時更新偵測進度，並僅在發生關鍵事件（如發現新部隊撤退、錯誤）時換行，大幅提升監控畫面整潔度。
* **視窗狀態主動檢查 (Window State Detection)：** 針對 Windows Graphics Capture 遇到視窗最小化時會擷取凍結舊畫面的特性，導入作業系統原生 API (`ctypes.windll.user32.IsIconic`) 主動檢查視窗狀態。若發現遊戲被最小化或關閉，將立刻終止辨識並即時提示「遊戲視窗丟失」。

## 3. 系統架構與檔案說明 (Architecture)

專案結構如下：
```text
gems-notify-pc/
├── docs/                  # 文件區
│   ├── PRD.md             # 產品需求文件
│   └── project_documentation.md # 系統架構與開發文件
├── src/                   # 核心原始碼區
│   ├── config.py          # 全域參數設定（視窗名稱、ROI座標、閾值、冷卻時間）
│   ├── capture.py         # 影像擷取模組 (封裝 Windows Graphics Capture)
│   ├── recognize.py       # 影像辨識模組 (執行 OpenCV 模板比對)
│   ├── notifier.py        # 通知發送模組 (封裝 plyer 的 Toast notification)
│   ├── main.py            # 主控台與無限監控迴圈 (狀態判斷與防洗版邏輯)
│   └── templates/         # 存放開發測試用的原始圖檔
│       └── returning.png
├── tools/                 # 開發與測試輔助工具區
│   ├── get_roi.py         # 協助測量部隊狀態欄 ROI 座標的圖形化工具
│   └── ...                # 其他除錯與測試腳本
├── build.bat              # PyInstaller 一鍵打包腳本
├── setup.bat              # 虛擬環境一鍵安裝腳本
├── requirements.txt       # Python 依賴套件清單
├── .gitignore             # Git 版控忽略清單
└── dist/                  # (打包後產生) 獨立執行檔所在目錄
    ├── RoK_Gather_Notifier.exe 
    └── templates/
        └── returning.png  # 使用者必備的「撤退中」模板圖檔
```

## 4. 環境配置與打包指南 (Setup & Deployment)

### 4.1 開發環境建置
程式依賴於 Python 3.x 以及虛擬環境，開發階段所需的套件定義於 `requirements.txt`：
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 4.2 PyInstaller 打包流程
為了讓程式能在未安裝 Python 的電腦上獨立執行，專案內建了 `build.bat`。
* **打包指令：** 
  直接執行 `build.bat` 或在終端機輸入：
  `pyinstaller --clean --name "RoK_Gather_Notifier" --onefile main.py`
* **隱藏導入修復 (Hidden Imports)：**
  為了修正 `plyer` 在打包後無法讀取 Windows notification module 的問題，已在 `notifier.py` 頂端加入顯式的 `import plyer.platforms.win.notification`。
* **發布成品：**
  打包完成後，將 `dist/RoK_Gather_Notifier.exe` 與同目錄下的 `templates/returning.png` 一併壓縮即可發布。

## 5. 使用指南 (User Guide)

1. **圖示設定**：使用者需手動將遊戲內「部隊撤退中」的狀態欄小圖示截圖下來，命名為 `returning.png`，並放置於執行檔旁邊的 `templates/` 資料夾內。
2. **座標校準**：如果需要在全新的解析度環境下重新設定，可執行 `get_roi.py`，手動框選遊戲畫面右側的「部隊狀態欄」，並將取得的 `(x, y, width, height)` 數字填入 `config.py` 的 `ROI_TROOPS_PANEL`，同時將顯示的基準解析度填入 `ROI_BASE_RESOLUTION` 中。未來程式便會以此為基準，自動適應視窗縮放。
3. **啟動監控**：開啟遊戲後（可被其他視窗遮擋，但不可最小化），雙擊 `RoK_Gather_Notifier.exe` 啟動監控。
4. **接收通知**：當背景部隊採集完畢開始撤退時，Windows 右下角即會彈出「部隊撤退通知」。

## 6. 常見問題與排除 (Troubleshooting)

* **打包腳本 (`build.bat`) 執行時出現亂碼或錯誤**：
  請確保 `build.bat` 的換行字元編碼為 Windows 標準的 `CRLF` 而不是 Unix 的 `LF`。若使用 `LF`，CMD 在解析含有中文的批次檔時會發生指令斷行錯誤。
* **執行 `get_roi.py` 時找不到 `config` 模組**：
  此問題已透過在腳本內動態加入 `sys.path.append` 修復。請確保在專案根目錄下使用 `python tools\get_roi.py` 來執行。
* **辨識不到圖示（或完全沒有跳出通知）**：
  1. 請檢查 `main.py` 的終端機輸出，觀察「撤退中」的數量與信心分數。
  2. 確保 `config.py` 中的 `ROI_BASE_RESOLUTION` 與您實際擷取 `returning.png` 時的遊戲視窗解析度**完全一致**。若比例設定錯誤，自適應縮放會將模板縮放到錯誤的大小導致無法比對。

---
*文件產生時間：2026-05-03*
