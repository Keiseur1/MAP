"""
Chup anh demo ung dung ban do Da Nang - V2
Su dung win32 de focus window truoc khi chup
"""
import subprocess
import time
import os
from PIL import ImageGrab, Image
import ctypes

try:
    import pyautogui
    import win32gui
    import win32con
    HAS_GUI = True
except ImportError as e:
    print(f"Missing: {e}")
    HAS_GUI = False

EXE = r"C:\Workspace\DUT\Ki5\PBL2\MAP\build\release\DijkstraMap.exe"
OUT_DIR = r"C:\Workspace\DUT\Ki5\PBL2\MAP\demo_images"
os.makedirs(OUT_DIR, exist_ok=True)

env = os.environ.copy()
env["PATH"] = r"C:\msys64\ucrt64\bin;" + env.get("PATH", "")

def find_window_by_title(partial_title):
    """Find window handle by partial title"""
    result = []
    def callback(hwnd, _):
        title = win32gui.GetWindowText(hwnd)
        if partial_title.lower() in title.lower() and win32gui.IsWindowVisible(hwnd):
            result.append(hwnd)
    win32gui.EnumWindows(callback, None)
    return result[0] if result else None

def focus_and_capture(hwnd, name):
    """Bring window to front and capture"""
    if hwnd:
        win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
        win32gui.SetForegroundWindow(hwnd)
        time.sleep(0.8)
    img = ImageGrab.grab()
    path = os.path.join(OUT_DIR, f"{name}.png")
    img.save(path)
    sz = os.path.getsize(path)
    print(f"  Saved: {name}.png ({img.size}, {sz:,} bytes)")
    return img

print("=" * 55)
print("Launching Da Nang Map Application for Screenshots...")
print("=" * 55)

proc = subprocess.Popen([EXE], env=env)
print("Waiting for app to load (7 seconds)...")
time.sleep(7)

if proc.poll() is not None:
    print("App crashed!")
    exit(1)

# Find the app window
hwnd = find_window_by_title("Bản đồ Đà Nẵng") if HAS_GUI else None
if hwnd:
    print(f"Found window handle: {hwnd}")
else:
    print("Window not found by title, using full screen capture")

pyautogui.FAILSAFE = False

print("\n[1/6] Screenshot: Tong the ban do (default state)...")
focus_and_capture(hwnd, "01_ban_do_tong_the")

print("\n[2/6] Zoom vao vung trung tam thanh pho...")
if hwnd:
    # Click center of map area
    win32gui.SetForegroundWindow(hwnd)
    time.sleep(0.3)
rect = win32gui.GetWindowRect(hwnd) if hwnd else (0, 0, 1920, 1080)
map_cx = rect[0] + (rect[2] - rect[0]) // 3
map_cy = rect[1] + (rect[3] - rect[1]) // 2
pyautogui.moveTo(map_cx, map_cy)
time.sleep(0.2)
for _ in range(4):
    pyautogui.scroll(5)
    time.sleep(0.25)
time.sleep(2)
focus_and_capture(hwnd, "02_zoom_trung_tam")

print("\n[3/6] Hover qua mot giao lo de hien tooltip card...")
if hwnd:
    win32gui.SetForegroundWindow(hwnd)
    time.sleep(0.3)
# Move mouse to a node area (center of map)
pyautogui.moveTo(map_cx + 30, map_cy - 20)
time.sleep(2)
focus_and_capture(hwnd, "03_hover_tooltip")

print("\n[4/6] Bat Dark Mode...")
if hwnd:
    win32gui.SetForegroundWindow(hwnd)
    time.sleep(0.3)
# Dark mode checkbox is in toolbar at bottom
# Try clicking around bottom toolbar
toolbar_y = rect[3] - 30 if hwnd else 795
pyautogui.click(rect[0] + 290, toolbar_y)
time.sleep(2.5)
focus_and_capture(hwnd, "04_dark_mode")

print("\n[5/6] Dark Mode - zoom vao xem chi tiet...")
if hwnd:
    win32gui.SetForegroundWindow(hwnd)
    time.sleep(0.3)
pyautogui.moveTo(map_cx, map_cy)
for _ in range(2):
    pyautogui.scroll(4)
    time.sleep(0.3)
time.sleep(1.5)
focus_and_capture(hwnd, "05_dark_mode_zoom")

print("\n[6/6] Reset ve Light Mode, toan canh...")
if hwnd:
    win32gui.SetForegroundWindow(hwnd)
    time.sleep(0.3)
pyautogui.click(rect[0] + 290, toolbar_y)  # Toggle dark mode off
time.sleep(1)
# Press R to reset view
pyautogui.keyDown('alt')
pyautogui.keyUp('alt')
time.sleep(0.3)
pyautogui.click(map_cx, map_cy)
pyautogui.press('r')  # Reset view hotkey
time.sleep(2)
focus_and_capture(hwnd, "06_light_mode_reset")

time.sleep(0.5)
proc.terminate()
print("\n" + "=" * 55)
print("All screenshots saved!")
print("=" * 55)
for f in sorted(os.listdir(OUT_DIR)):
    p = os.path.join(OUT_DIR, f)
    print(f"  {f}: {os.path.getsize(p):,} bytes")
