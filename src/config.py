"""
RoK Gather Notifier — 集中設定檔
所有可調參數統一在此管理。
"""

import os
import sys

def get_base_dir():
    """取得程式執行的根目錄，支援 PyInstaller 打包後的環境"""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(__file__)

BASE_DIR = get_base_dir()

# ============================================================
# 遊戲視窗
# ============================================================
WINDOW_TITLE = "萬國覺醒"

# ============================================================
# 監控迴圈
# ============================================================
MONITOR_INTERVAL = 5        # 每次檢查間隔（秒）
COOLDOWN_SECONDS = 30       # 通知冷卻期（秒），防止重複通知

# ============================================================
# 影像辨識
# ============================================================
MATCH_THRESHOLD = 0.74      # 模板匹配信心閾值 (0~1) 調整為 0.74 以包含分數較低的部隊

# ROI 裁切區域：部隊狀態欄 (長條區域)
# 基於什麼解析度測量出的 ROI (寬, 高)
ROI_BASE_RESOLUTION = (1748, 1020)

# 格式：(x, y, width, height) - 這是基於上述解析度的絕對座標
ROI_TROOPS_PANEL = (1658, 230, 79, 361)

# 不再需要手動設定每個部隊欄位，我們採用全區塊多重比對 (Multi-Template Matching)

# ============================================================
# 模板圖片
# ============================================================
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
TEMPLATE_RETURNING = os.path.join(TEMPLATES_DIR, "returning.png")  # 撤退/返回圖示

# ============================================================
# 通知
# ============================================================
NOTIFICATION_TITLE = "萬國覺醒 - 部隊撤退通知"
NOTIFICATION_MESSAGE = "偵測到部隊正在撤退中！"
NOTIFICATION_TIMEOUT = 5    # 通知停留時間（秒）

# ============================================================
# 日誌與除錯
# ============================================================
LOG_DIR = os.path.join(BASE_DIR, "logs")
DEBUG_SCREENSHOT_PATH = os.path.join(BASE_DIR, "debug_screenshot.png")

# 黑畫面偵測閾值 — 圖片平均亮度低於此值視為截圖失敗
BLACK_SCREEN_THRESHOLD = 10

# 連續截圖失敗次數上限，超過則暫停並警告
MAX_CONSECUTIVE_FAILURES = 5
