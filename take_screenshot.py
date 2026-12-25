import subprocess
import time
import os
from PIL import ImageGrab
import ctypes

EXE = r"C:\Workspace\DUT\Ki5\PBL2\MAP\build\release\DijkstraMap.exe"
OUT = r"C:\Workspace\DUT\Ki5\PBL2\MAP\demo_screenshot.png"

# Add Qt DLL path
env = os.environ.copy()
env["PATH"] = r"C:\msys64\ucrt64\bin;" + env.get("PATH", "")

print("Launching app...")
proc = subprocess.Popen([EXE], env=env)

# Wait for the window to fully load
print("Waiting for app to load...")
time.sleep(5)

# Check if process is still running
if proc.poll() is not None:
    print(f"Process exited with code: {proc.returncode}")
else:
    print("App is running, taking screenshot...")
    # Take a full screen screenshot
    screenshot = ImageGrab.grab()
    screenshot.save(OUT)
    print(f"Screenshot saved: {OUT}")
    print(f"Size: {screenshot.size}")
    
    # Wait a bit more then kill
    time.sleep(2)
    proc.terminate()
    print("App terminated.")
