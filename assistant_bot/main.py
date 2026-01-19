import sys
import os
import time
import speech_recognition as sr
import pyttsx3
from PyQt5.QtWidgets import QApplication, QMainWindow
from PyQt5.QtWebEngineWidgets import QWebEngineView
from modules import screen_tools
from PyQt5.QtCore import QUrl
from modules.utils import VoiceAssistant
from modules import app_opener, youtube_search, web_search, chat, keyboard_tools
from face_auth import authenticate_user
from memory_handler import save_memory, load_memory
from modules import brightness_control,volume_control
import threading
from modules.virtual_mouse import start_virtual_mouse
from modules.code_assistant import code_assistant_flow
from modules.virtual_keyboard import start_virtual_keyboard
# Control key listener removed - using only voice activation now

# Import global control variables from gui
try:
    from gui import should_stop, is_muted
except ImportError:
    should_stop = False
    is_muted = False

stop_speaking = False
# Initialize TTS engine once
engine = pyttsx3.init()
assistant = VoiceAssistant()
# GUI references
window = None
view = None

# Global variables
memory_instance = None

def update_gui_state(state):
    if view:
        # Forward state to embedded frontend API
        js_code = f"""
            if (window.noraSetState) {{
                window.noraSetState('{state}');
            }}
        """
        view.page().runJavaScript(js_code)

def speak(text):
    # Check if muted
    try:
        from gui import is_muted
        if is_muted:
            print(f"[MUTED] Would say: {text}")
            return
    except ImportError:
        pass
    # Animate Speaking in the embedded UI
    update_gui_state("speaking")
    engine.say(text)
    engine.runAndWait()
    update_gui_state("idle")
def listen(timeout=None, phrase_time_limit=None):
    """
    Listen from microphone and convert speech to text.
    Updates GUI to listening GIF while capturing audio.
    """
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            update_gui_state("listening")
            print("Listening...")
            try:
                audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            except sr.WaitTimeoutError:
                print("Listening timed out while waiting for phrase.")
                update_gui_state("idle")
                return None
            except Exception as e:
                print(f"Error during audio capture: {e}")
                update_gui_state("idle")
                return None
            update_gui_state("idle")
        
        try:
            text = recognizer.recognize_google(audio)
            print(f"You said: {text}")
            return text.lower()
        except sr.UnknownValueError:
            return None
        except sr.RequestError:
            speak("Network error. Please check your connection.")
            return None
    except Exception as e:
        print(f"Unexpected error in listen(): {e}")
        update_gui_state("idle")
        return None
def call_screen_tools(command):
    if "screenshot" in command:
        path = screen_tools.take_screenshot()
        speak("Screenshot taken and saved.")
        print(f"Saved at: {path}")
    elif "start screen recording" in command:
        success = screen_tools.start_screen_recording()
        if success:
            speak("Screen recording started.")
        else:
            speak("Recording is already in progress.")
    elif "stop recording" in command:
        success = screen_tools.stop_screen_recording()
        if success:
            speak("Screen recording stopped.")
        else:
            speak("No recording was in progress.")
virtual_mouse_active = False
def virtual_mouse_mode():
    print("Virtual Mouse Mode Activated")
    start_virtual_mouse()
    print("Virtual Mouse Mode Deactivated")
def control_keyboard_actions():
    speak("Keyboard assistant active. Say a command like copy, paste, move up, type hello, or stop to exit.")
    
    while True:
        command = listen()
        if not command:
            speak("Say again.")
            continue

        command = command.lower()

        if "stop" in command:
            speak("Exiting keyboard control.")
            break

        elif "select item" in command or "select top" in command:
            keyboard_tools.select_top_left_item()

        elif "copy" in command:
            keyboard_tools.copy()

        elif "cut" in command:
            keyboard_tools.cut()

        elif "paste" in command:
            keyboard_tools.paste()

        elif "open" in command:
            keyboard_tools.open_selected()

        elif "delete" in command:
            keyboard_tools.delete()

        elif "select all" in command:
            keyboard_tools.select_all()

        elif "undo" in command:
            keyboard_tools.undo()

        elif "redo" in command:
            keyboard_tools.redo()

        elif "save" in command:
            keyboard_tools.save()

        elif "move" in command:
            if "left" in command:
                keyboard_tools.move_cursor("left")
            elif "right" in command:
                keyboard_tools.move_cursor("right")
            elif "up" in command:
                keyboard_tools.move_cursor("up")
            elif "down" in command:
                keyboard_tools.move_cursor("down")

        elif "type" in command:
            # Extract text to type
            typed_text = command.split("type", 1)[-1].strip()
            if typed_text:
                keyboard_tools.type_text(typed_text)
                speak(f"Typed: {typed_text}")
            else:
                speak("Please say the text after 'type'.")

        else:
            speak("Command not recognized. Try again.")

def process_command(cmd, memory):
    """
    Process the user command and take action.
    Returns True if program should exit.
    """
    if not cmd:
        speak("I didn't catch that. Please say again.")
        return False

    print(f"Processing command: {cmd}")

    if cmd in ["goodbye", "exit", "quit", "bye"]:
        speak("Goodbye! Have a nice day.")
        return True

    if cmd.startswith("play "):
        song = cmd[5:]
        if song.endswith(" on youtube"):
            song = song[:-11].strip()
        speak(f"Playing {song} on YouTube.")
        youtube_search.play_youtube_video(song)
        return False
    elif "keyboard control" in cmd or "control keys" in cmd:
        control_keyboard_actions()
    
    elif "with code" in cmd:
        code_assistant_flow()

    elif "select top item" in cmd or "select top left item" in cmd:
        keyboard_tools.select_top_left_item()
        speak("Item selected.")

    elif "copy item" in cmd or "copy selected" in cmd:
        keyboard_tools.copy()
        speak("Copied selected item.")

    elif "cut item" in cmd or "cut selected" in cmd:
        keyboard_tools.cut()
        speak("Cut selected item.")

    elif "paste item" in cmd or "paste here" in cmd:
        keyboard_tools.paste()
        speak("Pasted item.")

    elif "delete item" in cmd or "delete selected" in cmd:
        keyboard_tools.delete()
        speak("Deleted selected item.")
    
    elif "move cursor" in cmd and "interactively" in cmd:
        keyboard_tools.move_cursor_interactively()

    elif "open item" in cmd or "open selected" in cmd:
        keyboard_tools.open_selected()
        speak("Opened selected item.")

    elif "move cursor" in cmd:
        if "left" in cmd:
            keyboard_tools.move_cursor("left")
        elif "right" in cmd:
            keyboard_tools.move_cursor("right")
        elif "up" in cmd:
            keyboard_tools.move_cursor("up")
        elif "down" in cmd:
            keyboard_tools.move_cursor("down")
        speak("Moved cursor.")

    elif cmd.startswith("start type"):
        text = cmd.replace("type", "").strip()
        keyboard_tools.type_text(text)
        speak(f"Typed: {text}")

    elif (
        "volume" in cmd and (
            "increase" in cmd or "decrease" in cmd or "up" in cmd or "down" in cmd
        )
    ):
        # Determine direction
        is_increase = ("increase" in cmd) or ("up" in cmd)
        is_decrease = ("decrease" in cmd) or ("down" in cmd)

        try:
            # Extract number if present; default to 10 if not spoken
            words = cmd.split()
            number = next((int(w) for w in words if w.isdigit()), None)
            if number is None:
                number = 10
            if is_decrease:
                number = -number

            volume_control.change_volume(number)
            direction = "increased" if is_increase and not is_decrease else "decreased"
            speak(f"Volume {direction} by {abs(number)} percent.")
        except Exception as e:
            speak("Sorry, I couldn't change the volume.")
            print(f"[Volume Error] {e}")
            
    elif any(keyword in cmd for keyword in ["screenshot", "screen recording", "stop recording"]):
        call_screen_tools(cmd)
        
    elif "activate virtual mouse" in cmd:
        global virtual_mouse_active
        if not virtual_mouse_active:
            virtual_mouse_active = True
            speak("Activating virtual mouse.")
            threading.Thread(target=virtual_mouse_mode, daemon=True).start()
        else:
            speak("Virtual mouse is already active.")
    
    elif "activate virtual keyboard" in cmd or "virtual keyboard" in cmd:
        speak("Activating virtual keyboard. Use your index finger to hover over keys for 0.7 seconds to press them.")
        threading.Thread(target=start_virtual_keyboard, daemon=True).start()
    
    
    elif "keyboard control" in cmd or "control keys" in cmd:
        control_keyboard_actions()

        
    elif (
        "brightness" in cmd and (
            "increase" in cmd or "decrease" in cmd or "up" in cmd or "down" in cmd
        )
    ):
        is_increase = ("increase" in cmd) or ("up" in cmd)
        is_decrease = ("decrease" in cmd) or ("down" in cmd)

        try:
            words = cmd.split()
            number = next((int(w) for w in words if w.isdigit()), None)
            if number is None:
                number = 10
            if is_decrease:
                number = -number

            new_level = brightness_control.change_brightness(number)
            if new_level is not None:
                direction = "increased" if is_increase and not is_decrease else "decreased"
                speak(f"Brightness {direction} to {new_level} percent.")
            else:
                speak("Failed to adjust brightness.")
        except Exception as e:
            speak("Sorry, I couldn't change the brightness.")
            print(f"[Brightness Error] {e}")

    elif cmd.startswith("open "):
        app_name = cmd[5:].strip()
        speak(f"Opening {app_name}.")
        app_opener.open_app(app_name)
        return False
    
    
    elif "weather of" in cmd:
        from modules import weather

        # Extract city name from the command
        city = cmd.replace("weather of", "").strip()
        info = weather.get_weather_info(city)

        if "error" in info:
            speak(f"Sorry, I couldn't get the weather for {city}. {info['error']}")
            return

        speak(f"What do you want to know about the weather in {city}? You can ask about temperature, humidity, wind, or pressure.")

        # Voice follow-up: listen to user's weather query
        follow_up = listen(timeout=5, phrase_time_limit=5)
        if not follow_up:
            speak("Sorry, I didn't hear your weather question.")
            return

        if "temperature" in follow_up:
            speak(f"The temperature in {city} is {info['temperature']} degrees Celsius.")
        elif "humidity" in follow_up:
            speak(f"The humidity in {city} is {info['humidity']} percent.")
        elif "condition" in follow_up or "description" in follow_up:
            speak(f"The weather condition in {city} is {info['description']}.")
        elif "pressure" in follow_up:
            speak(f"The atmospheric pressure in {city} is {info['pressure']} hectopascals.")
        elif "wind" in follow_up or "wind speed" in follow_up:
            speak(f"The wind speed in {city} is {info['wind_speed']} meters per second.")
        else:
            speak("Sorry, I can provide details like temperature, humidity, pressure, wind speed, or general condition.")


    elif "send message" in cmd or "whatsapp message" in cmd:
        import modules.whatsapp as whatsapp
        speak("Whom do you want to message?")
        contact = listen()
        if not contact:
            speak("Contact name not recognized.")
            return False
        speak("What message should I send?")
        message = listen()
        if not message:
            speak("Message not recognized.")
            return False
        whatsapp.send_whatsapp_message(contact, message)
        return False

    elif "call" in cmd or "whatsapp call" in cmd:
        import modules.whatsapp as whatsapp
        speak("Whom do you want to call?")
        contact = listen()
        if not contact:
            speak("Contact name not recognized.")
            return False
        whatsapp.call_whatsapp_contact(contact)
        return False

    elif "file explorer" in cmd:
        from modules.file_explorer import start_gui
        start_gui()
        return False

    else:
        response = chat.chat_with_gpt(cmd)
        speak(response)
        return False

def launch_gui():
    """
    Launch the PyQt GUI and load the HTML containing the GIF.
    Returns the QApplication and QMainWindow instances.
    """
    global window, view
    app = QApplication(sys.argv)
    window = QMainWindow()
    window.setWindowTitle("Nora Assistant")
    window.setFixedSize(600, 600)

    view = QWebEngineView()
    html_path = os.path.abspath("static/index.html")
    local_url = QUrl.fromLocalFile(html_path)
    view.load(local_url)

    window.setCentralWidget(view)
    window.show()
    return app, window

def check_read_chats_request():
    if not view:
        return False
    result_holder = {"val": False}
    def _capture(res):
        result_holder["val"] = bool(res)
    try:
        view.page().runJavaScript("window.__readChatsRequested === true", _capture)
        # Allow event loop to process the JS callback
        QApplication.processEvents()
    except Exception:
        return False
    return result_holder["val"]

def main():
    global memory_instance
    app, _ = launch_gui()
    memory = load_memory()
    memory_instance = memory  # Store globally for Control key handler

    update_gui_state("idle")
    speak("Please look at the camera for authentication.")

    if not authenticate_user():
        speak("Face authentication failed. Exiting.")
        return

    speak("Authentication successful. Assistant is ready. Say 'Nora' to activate me.")
    
    # Hotkey listener disabled - using only voice activation

    recognizer = sr.Recognizer()
    mic = sr.Microphone()
    
    while True:
        # Check if stop was requested
        try:
            from gui import should_stop
            if should_stop:
                print("Stop requested by user")
                speak("Stopping assistant")
                break
        except ImportError:
            pass
            
        update_gui_state("idle")
        print("Waiting for hotword 'Nora'...")

        try:
            with mic as source:
                recognizer.adjust_for_ambient_noise(source,duration=1)
                try:
                    audio = recognizer.listen(source, timeout=1)
                except sr.WaitTimeoutError:
                    continue
                except Exception as e:
                    print(f"Listening error: {e}")
                    continue
        except Exception as e:
            print(f"Error setting up microphone: {e}")
            continue

        phrase = ""
        try:
            phrase = recognizer.recognize_google(audio).lower()
            print(f"Heard: {phrase}")
        except sr.UnknownValueError:
            print("Speech not recognized.")
            continue
        except sr.RequestError:
            print("Network error.")
            continue
        except Exception as e:
            print(f"Unknown error: {e}")
            continue

    # Process hotword
        if check_read_chats_request():
            # Open side chat panel with recent placeholders or dynamic items
            chat_items = [
                "Weather forecast request",
                "Timer set for 10 minutes",
                "Playing music playlist",
                "Brightness increased",
                "Volume decreased"
            ]
            payload = str(chat_items).replace("'", "\"")  # simple JSON-like
            view.page().runJavaScript(f"window.noraOpenChats({payload})")
            view.page().runJavaScript("window.__readChatsRequested = false")
            continue

        if any(k in phrase for k in ["hello nora", "nora", "laura", "hello laura","hello navra"]):
            speak("Yes, how can I help?")
            update_gui_state("listening")

            command = listen(timeout=7, phrase_time_limit=7)
            update_gui_state("idle")

            if command:
                # Check for stop before processing command
                try:
                    from gui import should_stop
                    if should_stop:
                        print("Stop requested during command processing")
                        speak("Stopping assistant")
                        break
                except ImportError:
                    pass
                    
                should_exit = process_command(command, memory)
                save_memory(memory)
                if should_exit:
                    speak("Goodbye!")
                    break
            else:
                speak("Sorry, I didn't hear any command.")

    # Clean up and exit
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()