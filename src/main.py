"""
RoK Gather Notifier — 主控模組 (Phase 4)
整合截圖、辨識與通知，形成一個定時監控的長效穩定後台程式。
"""

import logging
import time
import sys

import config
from capture import capture_window, RokCapture
from recognize import ImageRecognizer
from notifier import send_notification
import ctypes

def is_window_minimized(window_title):
    hwnd = ctypes.windll.user32.FindWindowW(None, window_title)
    if hwnd:
        return ctypes.windll.user32.IsIconic(hwnd) != 0
    # 如果找不到視窗，也視為丟失
    return True

# 設定全域日誌格式
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("Notifier")

def run_monitor_loop():
    logger.info("=" * 60)
    logger.info(f" 🚀 RoK Gather Notifier 啟動！")
    logger.info(f" 監控視窗: {config.WINDOW_TITLE}")
    logger.info(f" 檢查頻率: 每 {config.MONITOR_INTERVAL} 秒")
    logger.info(f" 通知冷卻: {config.COOLDOWN_SECONDS} 秒")
    logger.info("=" * 60)

    recognizer = ImageRecognizer()
    rok_capture = RokCapture()
    
    last_returning_count = 0
    consecutive_failures = 0
    cooldown_until = 0

    while True:
        try:
            # 1. 擷取畫面
            if is_window_minimized(config.WINDOW_TITLE):
                frame = None
            else:
                frame = rok_capture.grab_frame()
            
            if frame is None:
                status_time = time.strftime('%Y-%m-%d %H:%M:%S')
                status_msg = f"[{status_time}] [WARN] 偵測狀態：遊戲視窗丟失 (請勿最小化)"
                sys.stdout.write(f"\r{status_msg:<70}")
                sys.stdout.flush()

                consecutive_failures += 1
                if consecutive_failures >= config.MAX_CONSECUTIVE_FAILURES:
                    print() # 斷行，避免與狀態行重疊
                    logger.warning(f"連續 {config.MAX_CONSECUTIVE_FAILURES} 次無法擷取遊戲畫面，請檢查遊戲是否開啟。將暫停監控 30 秒...")
                    time.sleep(30)
                    consecutive_failures = 0
                    continue
            else:
                consecutive_failures = 0  # 歸零

                # 2. 影像辨識
                counts, _ = recognizer.analyze_frame(frame)
                current_returning = counts.get("returning", 0)
                
                # 3. 狀態判斷與通知邏輯
                status_time = time.strftime('%Y-%m-%d %H:%M:%S')
                status_msg = f"[{status_time}] [INFO] 偵測狀態：撤退中 {current_returning} 隊 (上次紀錄: {last_returning_count} 隊)"
                sys.stdout.write(f"\r{status_msg:<70}")
                sys.stdout.flush()
                
                # 如果目前的撤退數量比上次紀錄「多」，代表有新部隊開始撤退了
                if current_returning > last_returning_count:
                    print() # 換行，保留目前的狀態輸出
                    new_returning = current_returning - last_returning_count
                    logger.info(f"🔥 偵測到 {new_returning} 支部隊進入「撤退/返回」狀態！")
                    
                    # 檢查是否在冷卻期內
                    if time.time() > cooldown_until:
                        # 發送通知
                        send_notification(
                            title=config.NOTIFICATION_TITLE,
                            message=f"{config.NOTIFICATION_MESSAGE} (新增 {new_returning} 隊撤退)"
                        )
                        # 進入冷卻期 (防洗版機制)
                        cooldown_until = time.time() + config.COOLDOWN_SECONDS
                        logger.info(f"進入通知冷卻期 {config.COOLDOWN_SECONDS} 秒防洗版...")
                    else:
                        remaining = int(cooldown_until - time.time())
                        logger.info(f"推播已抑制 (冷卻中，剩餘 {remaining} 秒)")

                # 更新最新狀態
                last_returning_count = current_returning

        except Exception as e:
            print() # 換行
            logger.error(f"監控迴圈發生未預期錯誤: {e}", exc_info=True)
            
        # 4. 睡眠等待下一次迴圈
        time.sleep(config.MONITOR_INTERVAL)

if __name__ == "__main__":
    try:
        run_monitor_loop()
    except KeyboardInterrupt:
        print() # 換行
        logger.info("🛑 收到終止指令 (Ctrl+C)，安全退出監控程式。")
