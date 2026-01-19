import pyautogui
import time
import speech_recognition as sr
import pyttsx3

def press_key_combo(*keys):
    pyautogui.hotkey(*keys)
    time.sleep(0.2)

def copy():
    press_key_combo('ctrl', 'c')

def paste():
    press_key_combo('ctrl', 'v')

def cut():
    press_key_combo('ctrl', 'x')

def undo():
    press_key_combo('ctrl', 'z')

def redo():
    press_key_combo('ctrl', 'y')

def select_all():
    press_key_combo('ctrl', 'a')

def delete():
    pyautogui.press('delete')

def enter():
    pyautogui.press('enter')

def save():
    press_key_combo('ctrl', 's')

# Initialize TTS engine once
engine = pyttsx3.init()

def speak(text):
    engine.say(text)
    engine.runAndWait()

def listen():
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            print("Listening for cursor direction...")
            try:
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
            except sr.WaitTimeoutError:
                print("Listening timed out.")
                return None
            except Exception as e:
                print(f"Error during audio capture: {e}")
                return None
        
        try:
            return recognizer.recognize_google(audio).lower()
        except sr.UnknownValueError:
            return None
        except sr.RequestError:
            speak("Network error.")
            return None
    except Exception as e:
        print(f"Unexpected error in listen(): {e}")
        return None

def move_cursor_interactively():
    speak("Say a direction like up, down, left or right. Say stop to exit.")
    while True:
        direction = listen()
        if direction is None:
            speak("Say again.")
            continue
        if "stop" in direction:
            speak("Exiting cursor control.")
            break
        elif direction in ['left', 'right', 'up', 'down']:
            pyautogui.press(direction)
            speak(f"Moved {direction}.")
        else:
            speak("Invalid direction. Try again.")

def move_cursor(direction):
    if direction in ['left', 'right', 'up', 'down']:
        pyautogui.press(direction)

def type_text(text):
    pyautogui.typewrite(text, interval=0.05)

def select_top_left_item():
    # Moves to top-left area of screen and clicks (works on Desktop/File Explorer)
    pyautogui.moveTo(100, 150, duration=0.2)  # Adjust coordinates if needed
    pyautogui.click(clicks=1)
    time.sleep(0.2)
    pyautogui.press('space')  # 'space' triggers selection in Windows explorer

def open_selected():
    pyautogui.press('enter')
    time.sleep(0.5)
