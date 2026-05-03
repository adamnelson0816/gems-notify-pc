import win32gui
import win32con

def enum_child_windows(hwnd, title=""):
    children = []
    def callback(child, _):
        children.append((child, win32gui.GetClassName(child), win32gui.GetWindowText(child)))
        return True
    
    win32gui.EnumChildWindows(hwnd, callback, None)
    return children

hwnd = win32gui.FindWindow(None, "萬國覺醒")
if hwnd == 0:
    print("找不到主視窗")
else:
    class_name = win32gui.GetClassName(hwnd)
    print(f"主視窗: Handle={hwnd}, Class={class_name}")
    
    children = enum_child_windows(hwnd)
    print("子視窗列表:")
    if not children:
        print("  無子視窗")
    for child, cls, text in children:
        print(f"  - Handle={child}, Class={cls}, Text='{text}'")

