import pyautogui
import time
import speech_recognition as sr
import pyttsx3
import pyperclip

# Initialize TTS and recognizer
engine = pyttsx3.init()
recognizer = sr.Recognizer()

def speak(text):
    engine.say(text)
    engine.runAndWait()

def listen(prompt="Say something", timeout=5, phrase_time_limit=6):
    try:
        with sr.Microphone() as source:
            speak(prompt)
            recognizer.adjust_for_ambient_noise(source)
            try:
                audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            except sr.WaitTimeoutError:
                speak("Listening timed out.")
                return None
            except Exception as e:
                speak("Sorry, I couldn't capture audio.")
                return None
            
            try:
                return recognizer.recognize_google(audio).lower()
            except sr.UnknownValueError:
                speak("Sorry, I didn't catch that.")
                return None
            except sr.RequestError:
                speak("Network error.")
                return None
    except Exception as e:
        speak("Sorry, an error occurred.")
        return None

def open_whatsapp():
    pyautogui.press("win")
    time.sleep(1)
    pyautogui.write("WhatsApp")
    time.sleep(1)
    pyautogui.press("enter")
    time.sleep(5)

def search_contact(contact_name):
    pyautogui.hotkey("ctrl", "f")
    time.sleep(1)
    pyperclip.copy(contact_name)
    pyautogui.hotkey("ctrl", "v")
    time.sleep(2)
    pyautogui.press("down")
    pyautogui.press("enter")
    time.sleep(2)

def send_whatsapp_message(contact_name, message):
    open_whatsapp()
    search_contact(contact_name)
    pyperclip.copy(message)
    pyautogui.hotkey("ctrl", "v")
    time.sleep(0.5)
    pyautogui.press("enter")
    speak("Message sent.")

def call_whatsapp_contact(contact_name):
    open_whatsapp()
    search_contact(contact_name)

    speak("Trying to call. Please wait.")
    
    # Make sure WhatsApp Desktop is visible and call icon is on-screen
    call_icon = pyautogui.locateCenterOnScreen("D:/assistant_bot/modules/call_icon.png", confidence=0.8)
    if call_icon:
        pyautogui.moveTo(call_icon)
        pyautogui.click()
        speak("Calling now.")
    else:
        speak("Couldn't find the call button on screen.")

def main():
    speak("Do you want to send a message or make a call?")
    action = listen("Say message or call")

    if action is None:
        return

    if "message" in action:
        contact = listen("Whom do you want to message?")
        if not contact:
            return
        message = listen("What message should I send?")
        if not message:
            return
        send_whatsapp_message(contact, message)

    elif "call" in action:
        contact = listen("Whom do you want to call?")
        if not contact:
            return
        call_whatsapp_contact(contact)

    else:
        speak("Please say message or call.")

if __name__ == "__main__":
    main()
