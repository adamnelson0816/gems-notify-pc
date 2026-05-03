"""
RoK Gather Notifier — Phase 3: 通知模組
負責觸發 Windows 系統原生通知。
"""

import logging
from plyer import notification

# 強制在這裡引入 plyer.platforms.win.notification，
# 這樣 PyInstaller 就會自動掃描到，不再出現 "No module named 'plyer.platforms'"
try:
    import plyer.platforms.win.notification
except ImportError:
    pass

import config

logger = logging.getLogger(__name__)

def send_notification(title: str = None, message: str = None, timeout: int = None):
    """發送 Windows Toast 系統通知"""
    if title is None:
        title = config.NOTIFICATION_TITLE
    if message is None:
        message = config.NOTIFICATION_MESSAGE
    if timeout is None:
        timeout = config.NOTIFICATION_TIMEOUT
        
    try:
        notification.notify(
            title=title,
            message=message,
            app_name="RoK Gather Notifier",
            timeout=timeout
        )
        logger.info(f"推播通知已發送：【{title}】{message}")
    except Exception as e:
        logger.error(f"發送通知失敗: {e}")

# 獨立測試
if __name__ == "__main__":
    send_notification("測試通知", "這是一則來自 RoK Tool 的測試訊息！", 5)
