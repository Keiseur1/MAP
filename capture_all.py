# -*- coding: utf-8 -*-
import subprocess, time, os, sys
from PIL import ImageGrab
import pyautogui
import win32gui, win32con

# Force UTF-8 output
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

EXE     = r"C:\Workspace\DUT\Ki5\PBL2\MAP\build\release\DijkstraMap.exe"
OUT_DIR = r"C:\Workspace\DUT\Ki5\PBL2\MAP\demo_images\shots"
os.makedirs(OUT_DIR, exist_ok=True)

env = os.environ.copy()
env["PATH"] = r"C:\msys64\ucrt64\bin;" + env.get("PATH", "")
pyautogui.FAILSAFE = False

# Launch
print("Launching app...")
proc = subprocess.Popen([EXE], env=env)
time.sleep(7)
assert proc.poll() is None, "App crashed!"

# Find window
def find_hwnd():
    result = []
    def cb(h, _):
        t = win32gui.GetWindowText(h)
        if "Nang" in t and win32gui.IsWindowVisible(h):
            result.append(h)
    win32gui.EnumWindows(cb, None)
    return result[0] if result else None

hwnd = find_hwnd()
assert hwnd, "Window not found!"
print(f"Found window: {hwnd}")

win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)
time.sleep(1)
rect = win32gui.GetWindowRect(hwnd)
WL, WT, WR, WB = rect
print(f"Window rect: {rect}")

MAP_CX = WL + (WR - WL - 440) // 2
MAP_CY = WT + (WB - WT) // 2 - 40
TOP_TB_Y = WT + 18
BOT_TB_Y = WB - 18

def focus():
    win32gui.SetForegroundWindow(hwnd)
    time.sleep(0.4)

def snap(name):
    focus()
    time.sleep(0.3)
    img = ImageGrab.grab(bbox=(WL, WT, WR, WB))
    p = os.path.join(OUT_DIR, f"{name}.png")
    img.save(p, quality=95)
    print(f"  SAVED {name}.png  {img.size}  {os.path.getsize(p)//1024}KB")

def zoom_in(steps, cx=None, cy=None):
    px, py = (cx or MAP_CX), (cy or MAP_CY)
    pyautogui.moveTo(px, py)
    time.sleep(0.15)
    for _ in range(steps):
        pyautogui.scroll(5)
        time.sleep(0.18)
    time.sleep(1.2)

def reset():
    focus()
    pyautogui.click(MAP_CX, MAP_CY)
    time.sleep(0.2)
    pyautogui.press('r')
    time.sleep(1.8)

# ══════════════════════════════════════════════════
# S1 - Toan canh ban do
# ══════════════════════════════════════════════════
print("\n[S1] Toan canh ban do (default)...")
reset()
snap("S1_toan_canh")

# ══════════════════════════════════════════════════
# S2 - Zoom trung tam Hai Chau - tuyen duong A*
# ══════════════════════════════════════════════════
print("\n[S2] Zoom trung tam - tuyen duong A*...")
reset()
zoom_in(4, MAP_CX + 70, MAP_CY - 40)
snap("S2_zoom_tuyen_duong")

# ══════════════════════════════════════════════════
# S3 - Hover tooltip tren nut giao lo
# ══════════════════════════════════════════════════
print("\n[S3] Hover tooltip tren giao lo...")
reset()
zoom_in(3, MAP_CX + 70, MAP_CY - 40)
# Di chuot chay de hover
for dx, dy in [(50, -50), (55, -55), (60, -60), (65, -63), (68, -65)]:
    pyautogui.moveTo(MAP_CX + dx, MAP_CY + dy)
    time.sleep(0.4)
time.sleep(2.0)
snap("S3_hover_tooltip")

# ══════════════════════════════════════════════════
# S4 - Panel phai: ETA + danh sach chang
# ══════════════════════════════════════════════════
print("\n[S4] Panel ETA + danh sach chang...")
reset()
# Di chuot ra khoi ban do de ko co tooltip
pyautogui.moveTo(WR - 200, WT + 300)
time.sleep(0.5)
snap("S4_panel_eta")

# ══════════════════════════════════════════════════
# S5 - Traffic OFF (tat mau giao thong)
# ══════════════════════════════════════════════════
print("\n[S5] Traffic OFF...")
reset()
# Click nut "Mat do GT" tren top toolbar (khoang vi tri thu 3 tren toolbar)
# Tu code: Dat lai | Dao A->B | Mat do GT | Ve giua | Toan canh | ...
# Uoc luong: "Dat lai" ~x=55, "Dao A->B" ~x=130, "Mat do GT" ~x=230
pyautogui.click(WL + 230, TOP_TB_Y)
time.sleep(2.0)
snap("S5_traffic_off")

# ══════════════════════════════════════════════════
# S6 - Traffic ON (bat lai mau giao thong)
# ══════════════════════════════════════════════════
print("\n[S6] Traffic ON...")
pyautogui.click(WL + 230, TOP_TB_Y)
time.sleep(2.0)
snap("S6_traffic_on")

# ══════════════════════════════════════════════════
# S7 - Dark Mode ON
# ══════════════════════════════════════════════════
print("\n[S7] Dark Mode ON...")
# Bottom toolbar: "Dung met" | sep | "Che do dem (Dark)" | "Mat do GT (A->B)" | ...
# "Dung met" checkbox ~x=65, "Che do dem" ~x=185
pyautogui.click(WL + 185, BOT_TB_Y)
time.sleep(2.5)
snap("S7_dark_mode")

# S7b - Dark mode zoom
zoom_in(3, MAP_CX + 70, MAP_CY - 40)
snap("S7b_dark_zoom")
# Reset dark mode
pyautogui.click(WL + 185, BOT_TB_Y)
time.sleep(1.5)

# ══════════════════════════════════════════════════
# S8 - Bo Dong song Han: cau + bien My Khe
# ══════════════════════════════════════════════════
print("\n[S8] Bo Dong - cau song Han + bien My Khe...")
reset()
# Bo Dong nam ve phia phai-tren cua ban do
zoom_in(4, MAP_CX + 240, MAP_CY - 120)
snap("S8_bo_dong_my_khe")

# ══════════════════════════════════════════════════
# S9 - Ba Na Hills + Hoa Vang (phia Tay)
# ══════════════════════════════════════════════════
print("\n[S9] Ba Na Hills - Hoa Vang (phia Tay)...")
reset()
# Khu Ba Na nam phia trai-duoi ban do
zoom_in(4, WL + 100, MAP_CY + 80)
snap("S9_ba_na_hoa_vang")

# ══════════════════════════════════════════════════
# S10 - Tranh Cau Rong + hien thi tuyen thay the
# ══════════════════════════════════════════════════
print("\n[S10] Tranh Cau Rong...")
reset()
# "Tranh Cau Rong" checkbox - bottom toolbar
# Thu tu: unitBox|sep|darkBox|trafficBox|gridBox|sep|banBox|conBox|altBox
# banBox (Tranh Cau Rong) ~x=490
pyautogui.click(WL + 490, BOT_TB_Y)
time.sleep(2.0)
snap("S10_tranh_cau_rong")
pyautogui.click(WL + 490, BOT_TB_Y)
time.sleep(0.8)

# ══════════════════════════════════════════════════
# S11 - So sanh lo trinh (Alt Routes)
# ══════════════════════════════════════════════════
print("\n[S11] So sanh lo trinh (alt routes)...")
reset()
# "So sanh lo trinh" ~x=600
pyautogui.click(WL + 600, BOT_TB_Y)
time.sleep(2.0)
snap("S11_so_sanh_lo_trinh")
pyautogui.click(WL + 600, BOT_TB_Y)
time.sleep(0.5)

# ══════════════════════════════════════════════════
# S12 - Ban dao Son Tra
# ══════════════════════════════════════════════════
print("\n[S12] Ban dao Son Tra + Linh Ung...")
reset()
zoom_in(5, MAP_CX + 310, MAP_CY - 220)
snap("S12_son_tra_linh_ung")

# ══════════════════════════════════════════════════
proc.terminate()
print("\n=== ALL DONE ===")
files = sorted(os.listdir(OUT_DIR))
for f in files:
    p = os.path.join(OUT_DIR, f)
    print(f"  {f}: {os.path.getsize(p)//1024}KB")
