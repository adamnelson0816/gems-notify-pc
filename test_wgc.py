import cv2
import numpy as np
from PIL import Image
from windows_capture import WindowsCapture

capture = WindowsCapture(
    window_name="萬國覺醒"
)

@capture.event
def on_frame_arrived(frame, capture_control):
    try:
        # frame.frame_buffer return a list of bytes or similar Buffer object.
        # Converting it directly to PIL image is safer.
        buff = bytes(frame.frame_buffer)
        
        # BGRA to PIL Image (RGBA)
        img = Image.frombuffer('RGBA', (frame.width, frame.height), buff, 'raw', 'BGRA', 0, 1)
        
        # Convert to RGB and save
        img = img.convert("RGB")
        img.save("wgc_screenshot.png")
        print(f"成功擷取！解析度: {frame.width}x{frame.height}")
    except Exception as e:
        print(f"處理影像錯誤: {e}")
    finally:
        # 停止擷取
        capture_control.stop()

@capture.event
def on_closed():
    print("視窗已關閉")

print("開始使用 Windows Graphics Capture API 進行硬體觸發擷取...")
try:
    capture.start()
except Exception as e:
    print(f"啟動擷取失敗: {e}")
