import logging
import time
import numpy as np
import cv2
from PIL import Image
from windows_capture import WindowsCapture

import config

logger = logging.getLogger(__name__)

class RokCapture:
    def __init__(self):
        self.latest_bgr_image = None
        self.capture_error = None

    def _on_frame_arrived(self, frame, capture_control):
        try:
            buff = bytes(frame.frame_buffer)
            # BGRA to PIL RGBA -> RGB
            img = Image.frombuffer('RGBA', (frame.width, frame.height), buff, 'raw', 'BGRA', 0, 1)
            img = img.convert("RGB")
            
            # 轉換給 OpenCV 使用 (RGB -> BGR)
            img_cv = np.array(img)
            self.latest_bgr_image = img_cv[:, :, ::-1].copy()
        except Exception as e:
            self.capture_error = e
        finally:
            # 拿到一幀後立刻停止，減少資源耗損
            capture_control.stop()

    def _on_closed(self):
        # 遊戲視窗被關閉
        self.latest_bgr_image = None

    def grab_frame(self) -> np.ndarray | None:
        """
        使用 Windows Graphics Capture API 擷取背景視窗。
        """
        self.latest_bgr_image = None
        self.capture_error = None
        
        capture = WindowsCapture(
            window_name=config.WINDOW_TITLE
        )
        
        @capture.event
        def on_frame_arrived(frame, capture_control):
            self._on_frame_arrived(frame, capture_control)

        @capture.event
        def on_closed():
            self._on_closed()
            
        try:
            # start() 會阻塞直到 capture_control.stop() 被呼叫
            capture.start()
            
            if self.capture_error:
                logger.error(f"擷取畫面處理錯誤: {self.capture_error}")
                return None
                
            if self.latest_bgr_image is not None:
                # 黑畫面偵測
                avg_brightness = np.mean(self.latest_bgr_image)
                if avg_brightness < config.BLACK_SCREEN_THRESHOLD:
                    logger.warning(f"擷取到疑似黑畫面 (亮度 {avg_brightness:.1f})")
                    return None
                    
                return self.latest_bgr_image
            else:
                logger.warning("未收到任何畫面幀。請確認視窗是否確實存在。")
                return None
                
        except Exception as e:
            logger.error(f"Windows Graphics Capture 啟動失敗: {e}")
            return None

def capture_window() -> np.ndarray | None:
    """提供與原本 API 相同的呼叫介面"""
    rok = RokCapture()
    return rok.grab_frame()

if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    print("=" * 60)
    print("  RoK Gather Notifier — Phase 1 技術驗證 (PoC)")
    print("  測試 Windows Graphics Capture 背景視窗截圖")
    print("=" * 60)
    print()

    print(f"[1/2] 擷取遊戲視窗 '{config.WINDOW_TITLE}' ...")
    img = capture_window()
    
    if img is None:
        print("\n[ERROR] 截圖失敗！請確認：")
        print("   1. 《萬國覺醒》PC 版已開啟")
        print("   2. 遊戲視窗未被最小化（可遮擋，不可最小化）")
        import sys
        sys.exit(1)

    print(f"   [OK] 截圖成功：{img.shape[1]}x{img.shape[0]} pixels")

    output_path = config.DEBUG_SCREENSHOT_PATH
    print(f"\n[2/2] 儲存截圖到：{output_path} ...")
    cv2.imwrite(output_path, img)
    print(f"   [OK] 已儲存！")

    print()
    print("=" * 60)
    print("  Phase 1 驗證完成！")
    print(f"  請開啟 {output_path} 確認畫面是否正常。")
    print()
    print("  [NEXT] 下一步：")
    print("     從截圖中找到右側部隊狀態欄的位置，")
    print("     記下座標 (x, y, width, height) 供 Phase 2 使用。")
    print("=" * 60)
