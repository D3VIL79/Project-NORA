import os
import tkinter as tk
from tkinter import Listbox, END
import threading
import pyttsx3
import speech_recognition as sr

# Globals
current_path = os.path.expanduser("~")
engine = pyttsx3.init()
recognizer = sr.Recognizer()
window = None
listbox = None

# Speak function
def speak(text):
    engine.say(text)
    engine.runAndWait()

# Listen for voice command
def listen(prompt="Say file or folder name"):
    try:
        with sr.Microphone() as source:
            speak(prompt)
            recognizer.adjust_for_ambient_noise(source)
            try:
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=6)
            except sr.WaitTimeoutError:
                speak("Listening timed out.")
                return ""
            except Exception as e:
                speak("Sorry, I couldn't capture audio.")
                return ""
            
            try:
                return recognizer.recognize_google(audio).lower()
            except sr.UnknownValueError:
                speak("Sorry, I didn't catch that.")
                return ""
            except sr.RequestError:
                speak("Network error.")
                return ""
    except Exception as e:
        speak("Sorry, an error occurred.")
        return ""

# Refresh listbox with current directory contents
def refresh_directory():
    global listbox, current_path
    listbox.delete(0, END)
    listbox.insert(END, f"📂 {current_path}")
    try:
        for item in os.listdir(current_path):
            listbox.insert(END, item)
    except Exception as e:
        listbox.insert(END, f"Error reading directory: {e}")

# Handle voice commands
def voice_control_loop():
    global current_path
    while True:
        command = listen("Say folder or file name, 'back' or 'stop'")
        if "stop" in command:
            speak("Stopping file explorer.")
            break
        elif "back" in command:
            parent = os.path.dirname(current_path)
            if parent and parent != current_path:
                current_path = parent
                speak(f"Moved to {current_path}")
                refresh_directory()
        else:
            items = os.listdir(current_path)
            matches = [item for item in items if command in item.lower()]
            if matches:
                selected = matches[0]
                path = os.path.join(current_path, selected)
                if os.path.isdir(path):
                    current_path = path
                    speak(f"Opening folder {selected}")
                    refresh_directory()
                else:
                    os.startfile(path)
                    speak(f"Opening file {selected}")
            else:
                speak("No matching file or folder found.")

# Launch tkinter window
def start_gui():
    global window, listbox
    window = tk.Tk()
    window.title("Voice File Explorer")
    window.geometry("500x400")

    listbox = Listbox(window, font=("Courier", 12))
    listbox.pack(fill=tk.BOTH, expand=True)

    refresh_directory()

    # Run voice commands in background
    threading.Thread(target=voice_control_loop, daemon=True).start()

    window.mainloop()
