import os
import pyautogui  # type: ignore
import subprocess
import time
import pyttsx3  # type: ignore
import speech_recognition as sr  # type: ignore
from google import genai  # type: ignore
from google.genai import types  # type: ignore
from tkinter import Tk, filedialog
import tempfile
from dotenv import load_dotenv  # type: ignore
import requests  # type: ignore

# Initialize TTS
engine = pyttsx3.init()
engine.setProperty('rate', 160)
voices = engine.getProperty('voices')
for voice in voices:
    if "female" in voice.name.lower():
        engine.setProperty('voice', voice.id)
        break

load_dotenv()

# Check for API keys and set fallback
USE_GEMINI = False
client = None

# Try to initialize Gemini if key is available
try:
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key and api_key.strip():
        client = genai.Client(api_key=api_key)
        USE_GEMINI = True
        print("Using Google Gemini API")
    else:
        print("No GEMINI_API_KEY found. Using Ollama fallback.")
except Exception as e:
    print(f"Gemini initialization failed: {e}. Using Ollama fallback.")
    USE_GEMINI = False
    client = None

def speak(text):
    print("Bot:", text)
    engine.say(text)
    engine.runAndWait()

def listen(prompt=None, timeout=7):
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            if prompt:
                print(prompt)

            recognizer.adjust_for_ambient_noise(source)
            try:
                print("🎙️ Listening...")
                audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=timeout)
            except sr.WaitTimeoutError:
                print(" Timeout: No speech detected.")
                return None
            except Exception as e:
                print(f" Error during audio capture: {e}")
                return None
            
            try:
                text = recognizer.recognize_google(audio).lower()
                print(f" You said: {text}")
                return text
            except sr.UnknownValueError:
                print(" Could not understand.")
                return None
            except sr.RequestError as e:
                print(f" API Error: {e}")
                return None
    except Exception as e:
        print(f" Unexpected error in listen(): {e}")
        return None

def open_vscode(new_file=False):
    try:
        # Full path to VS Code executable (edit if different)
        vscode_path = r"C:\Users\Om\AppData\Local\Programs\Microsoft VS Code\Code.exe"

        # Check if VS Code exists
        if not os.path.exists(vscode_path):
            print("❌ VS Code not found at the specified path.")
            return

        args = [vscode_path]

        # If new_file is True, create a temporary Python file and open it
        if new_file:
            temp_dir = tempfile.gettempdir()
            temp_file_path = os.path.join(temp_dir, "untitled_code2.py")

            # Create the file if it doesn't exist
            if not os.path.exists(temp_file_path):
                with open(temp_file_path, 'w') as f:
                    f.write("")

            # Add new window and file path arguments
            args += ["--new-window", temp_file_path]

        # Open VS Code with the given arguments
        subprocess.Popen(args)

    except PermissionError:
        print("❌ Permission denied. Try running the script as administrator.")
    except Exception as e:
        print(f"❌ Error launching VS Code: {e}")


def write_code(prompt):
    speak("Writing your code now.")
    code = get_code_from_model(prompt)
    pyautogui.typewrite(code, interval=0.05)

def get_code_from_model(prompt):
    try:
        if USE_GEMINI and client:
            # Use the correct Gemini API format
            response = client.models.generate_content(
                model="gemini-2.0-flash-exp",
                contents=f"You are a coding assistant. Generate codes as per user's request. User: {prompt}",
                config=types.GenerateContentConfig(
                    temperature=0.5,
                    max_output_tokens=4000,
                    thinking_config=types.ThinkingConfig(thinking_budget=0)  # Disables thinking
                ),
            )
            # Extract text from response
            return response.text.strip() if hasattr(response, 'text') and response.text else "# Error getting response"
        else:
            # Fallback to local Ollama
            return get_code_from_ollama(prompt)
    except Exception as e:
        speak("Error fetching response.")
        print(e)
        # If Gemini fails, try Ollama fallback
        return get_code_from_ollama(prompt)

def get_code_from_ollama(prompt):
    """Fallback to local Ollama server for code generation"""
    try:
        response = requests.post(
            "http://localhost:11434/api/chat",
            json={
                "model": os.getenv("OLLAMA_MODEL", "llama3"),
                "messages": [
                    {"role": "system", "content": "You are a coding assistant. Generate codes as per user's request."},
                    {"role": "user", "content": prompt}
                ],
                "stream": False,
                "options": {"temperature": 0.5, "num_predict": 4000}
            },
            timeout=60
        )
        response.raise_for_status()
        data = response.json()
        return data.get("message", {}).get("content", "# Error getting response")
    except Exception as e:
        print(f"Ollama fallback error: {e}")
        return "# Error getting response. Please check if Ollama is running or set GEMINI_API_KEY."

def read_open_file_content():
    file_path = get_active_vscode_file_path()
    if not file_path or not os.path.exists(file_path):
        speak("Unable to find the current file.")
        return None
    with open(file_path, 'r', encoding='utf-8') as file:
        return file.read(), file_path

def get_active_vscode_file_path():
    root = Tk()
    root.withdraw()  # Hide the root window
    file_path = filedialog.askopenfilename(
        title="Select the file to fix",
        filetypes=[("Python files", "*.py"), ("All files", "*.*")]
    )
    return file_path if file_path else None

def fix_code():
    content, path = read_open_file_content()
    if not content:
        return
    prompt = f"Fix this Python code:\n{content}"
    speak("Fixing the code.")
    fixed_code = get_code_from_model(prompt)
    with open(path, 'w', encoding='utf-8') as file:
        file.write(fixed_code)
    speak("Code has been fixed and saved.")

def code_assistant_flow():
    speak("Do you want to write new code or fix existing code?")
    response = listen()

    if "new code" in response:
        open_vscode(new_file=True)
        speak("Tell me what you want to code.")
        query = listen(timeout=10)
        if query:
            write_code(query)
        else:
            speak("I didn't catch that.")
    elif "fix code" in response:
        file_path = get_active_vscode_file_path()
        if file_path:
            subprocess.Popen(["code", file_path])  # Open file in VS Code
            time.sleep(5)
            fix_code()
        else:
            speak("No file was selected.")
    else:
        speak("Please say write or fix.")


