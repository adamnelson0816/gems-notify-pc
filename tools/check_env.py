"""快速檢查所有必要套件是否已安裝。"""
import sys

print(f"Python: {sys.version}")
print(f"Path:   {sys.executable}")
print()

packages = {
    "win32gui": "pywin32",
    "win32ui": "pywin32",
    "cv2": "opencv-python",
    "numpy": "numpy",
    "plyer": "plyer",
}

all_ok = True
for module, pkg_name in packages.items():
    try:
        mod = __import__(module)
        ver = getattr(mod, "__version__", getattr(mod, "VERSION", "OK"))
        print(f"  [OK] {pkg_name:20s} ({module}) -- {ver}")
    except ImportError as e:
        print(f"  [MISSING] {pkg_name:20s} ({module}) -- {e}")
        all_ok = False

print()
if all_ok:
    print("All packages ready! Run: python capture.py")
else:
    print("Some packages missing! Run: pip install -r requirements.txt")
