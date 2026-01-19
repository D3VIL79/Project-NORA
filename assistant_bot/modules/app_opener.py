import pyautogui
import time
from modules.utils import VoiceAssistant

assistant = VoiceAssistant()

def open_app(app_name):
    if not app_name:
        assistant.speak("App name is required.")
        return
    try:
        pyautogui.press("win")
        time.sleep(1)
        pyautogui.typewrite(app_name, interval=0.1)
        time.sleep(1)
        pyautogui.press("enter")
        assistant.speak(f"Opening {app_name}")
    except Exception as e:
        assistant.speak("Failed to open app.")
        print(f"Error: {e}")

def voice_open():
    name = assistant.recognize_speech("Say the name of the application")
    open_app(name)
