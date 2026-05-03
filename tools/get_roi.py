import cv2
import sys
import os

# 將 src 目錄加入 sys.path 以便匯入 config
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'src'))

import config

print("=" * 60)
print("  RoK Gather Notifier — 座標框選工具")
print("=" * 60)
print("1. 請用滑鼠在彈出的圖片中，將「包含所有 5-6 隊部隊」的長條形狀態欄全部框起來。")
print("2. 框選完後，按下鍵盤的 [Space] 或 [Enter] 鍵確認。")
print("3. 如果框錯了可以重新拉，想取消請按 [C] 鍵。")
print("=" * 60)

img = cv2.imread(config.DEBUG_SCREENSHOT_PATH)
if img is None:
    print("找不到截圖！請先確認 debug_screenshot.png 存在。")
    exit()

# 顯示視窗並讓使用者框選
roi = cv2.selectROI("Select Troops Panel (Press SPACE or ENTER to confirm, C to cancel)", img, showCrosshair=True, fromCenter=False)
cv2.destroyAllWindows()

x, y, w, h = roi
if w > 0 and h > 0:
    print(f"\n🎉 恭喜！你框選的部隊狀態欄座標找到了：")
    print(f"  X: {x}")
    print(f"  Y: {y}")
    print(f"  寬度 (Width): {w}")
    print(f"  高度 (Height): {h}")
    print(f"  基準解析度 (Base Resolution): ({img.shape[1]}, {img.shape[0]})")
    print(f"\n👉 請把這些數字更新到 config.py 中對應的設定！")
else:
    print("\n沒有框選任何區域或取消了操作。")
