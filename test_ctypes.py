import ctypes
import ctypes.wintypes
import win32gui
import numpy as np
import cv2

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32

def capture_with_ctypes(hwnd):
    # Set DPI awareness
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2) # PROCESS_PER_MONITOR_DPI_AWARE
    except:
        user32.SetProcessDPIAware()
        
    left, top, right, bottom = win32gui.GetClientRect(hwnd)
    w = right - left
    h = bottom - top
    if w <= 0 or h <= 0:
        print("Invalid window size")
        return

    hwndDC = user32.GetDCEx(hwnd, 0, 3) # DCX_WINDOW | DCX_CACHE
    if not hwndDC:
        hwndDC = user32.GetWindowDC(hwnd)
        
    mfcDC = gdi32.CreateCompatibleDC(hwndDC)
    saveBitMap = gdi32.CreateCompatibleBitmap(hwndDC, w, h)
    
    gdi32.SelectObject(mfcDC, saveBitMap)
    
    # 2 = PW_RENDERFULLCONTENT
    result = user32.PrintWindow(hwnd, mfcDC, 2)
    print(f"PrintWindow result: {result}")
    
    if result != 0:
        # Get bits
        bmpinfo = ctypes.wintypes.BITMAPINFO()
        bmpinfo.bmiHeader.biSize = ctypes.sizeof(ctypes.wintypes.BITMAPINFOHEADER)
        bmpinfo.bmiHeader.biWidth = w
        bmpinfo.bmiHeader.biHeight = -h # top-down
        bmpinfo.bmiHeader.biPlanes = 1
        bmpinfo.bmiHeader.biBitCount = 32
        bmpinfo.bmiHeader.biCompression = 0 # BI_RGB
        
        buffer = ctypes.create_string_buffer(w * h * 4)
        gdi32.GetDIBits(mfcDC, saveBitMap, 0, h, buffer, ctypes.byref(bmpinfo), 0) # DIB_RGB_COLORS
        
        img = np.frombuffer(buffer, dtype=np.uint8).reshape((h, w, 4))
        img = img[:, :, :3]
        
        avg_brightness = np.mean(img)
        print(f"Captured: {w}x{h}, Avg Brightness: {avg_brightness:.2f}")
        cv2.imwrite("ctypes_test.png", img)
    else:
        print("Failed to capture using ctypes PrintWindow.")

    gdi32.DeleteObject(saveBitMap)
    gdi32.DeleteDC(mfcDC)
    user32.ReleaseDC(hwnd, hwndDC)

hwnd = win32gui.FindWindow(None, "萬國覺醒")
if hwnd:
    capture_with_ctypes(hwnd)
else:
    print("找不到視窗")
