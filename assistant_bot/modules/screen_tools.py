# modules/screen_tools.py
import pyautogui
import cv2
import numpy as np
import pyaudio
import wave
import threading
import time
import os

screenshot_folder = r"C:\Users\Om\Pictures\Screenshots"
os.makedirs(screenshot_folder, exist_ok=True)

recording = False
record_thread = None
video_writer = None

def take_screenshot():
    filename = os.path.join(screenshot_folder, f"screenshot_{int(time.time())}.png")
    image = pyautogui.screenshot()
    image.save(filename)
    return filename

def start_screen_recording():
    global recording, record_thread
    if not recording:
        recording = True
        record_thread = threading.Thread(target=_record_screen)
        record_thread.start()
        return True
    return False

def stop_screen_recording():
    global recording
    if recording:
        recording = False
        return True
    return False

def _record_screen():
    global recording
    width, height = pyautogui.size()
    fourcc = cv2.VideoWriter_fourcc(*"XVID")
    out = cv2.VideoWriter(
        os.path.join(screenshot_folder, f"recording_{int(time.time())}.avi"),
        fourcc,
        10.0,
        (width, height)
    )

    while recording:
        img = pyautogui.screenshot()
        frame = np.array(img)
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        out.write(frame)
        time.sleep(0.1)  # Small delay to prevent excessive CPU usage

    out.release()
    print("Screen recording saved.")
