import os
import pyttsx3  # type: ignore
import speech_recognition as sr  # type: ignore
from google import genai  # type: ignore
from google.genai import types  # type: ignore
from dotenv import load_dotenv  # type: ignore
import requests  # type: ignore

# ========== Initialize TTS ==========
engine = pyttsx3.init()
voices = engine.getProperty('voices')
for voice in voices:
    if "female" in voice.name.lower() or "zira" in voice.name.lower():
        engine.setProperty('voice', voice.id)
        break

def speak(text):
    engine.say(text)
    engine.runAndWait()

def listen():
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            print("Listening...")
            recognizer.adjust_for_ambient_noise(source)
            try:
                audio = recognizer.listen(source, timeout=7, phrase_time_limit=7)
            except sr.WaitTimeoutError:
                print("Listening timed out.")
                return None
            except Exception as e:
                print(f"Error during audio capture: {e}")
                return None
            
            try:
                text = recognizer.recognize_google(audio).lower()
                print(f"You said: {text}")
                return text
            except sr.UnknownValueError:
                print("Didn't catch that.")
                return None
            except sr.RequestError:
                print("Network error.")
                return None
    except Exception as e:
        print(f"Unexpected error in listen(): {e}")
        return None

# ========== AI API Configuration ==========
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

def chat_with_gpt(message):
    try:
        if USE_GEMINI and client:
            # Use the correct Gemini API format
            response = client.models.generate_content(
                model="gemini-2.0-flash-exp",
                contents=f"You are a daily life assistant AI who is friendly and helpful. User: {message}",
                config=types.GenerateContentConfig(
                    temperature=0.7,
                    max_output_tokens=300,
                    thinking_config=types.ThinkingConfig(thinking_budget=0)  # Disables thinking
                ),
            )
            # Extract text from response
            return response.text.strip() if hasattr(response, 'text') and response.text else "Sorry, I couldn't get a response."
        else:
            # Fallback to local Ollama
            return chat_with_ollama(message)
    except Exception as e:
        print(f"Chat error: {e}")
        # If Gemini fails, try Ollama fallback
        return chat_with_ollama(message)

def chat_with_ollama(message):
    """Fallback to local Ollama server"""
    try:
        response = requests.post(
            "http://localhost:11434/api/chat",
            json={
                "model": os.getenv("OLLAMA_MODEL", "llama3"),
                "messages": [
                    {"role": "system", "content": "You are a daily life assistant AI who is friendly and helpful."},
                    {"role": "user", "content": message}
                ],
                "stream": False,
                "options": {"temperature": 0.7, "num_predict": 300}
            },
            timeout=30
        )
        response.raise_for_status()
        data = response.json()
        return data.get("message", {}).get("content", "Sorry, I couldn't get a response.")
    except Exception as e:
        print(f"Ollama fallback error: {e}")
        return "Sorry, I couldn't get a response. Please check if Ollama is running or set GEMINI_API_KEY."

# ========== Main Loop ==========
def main():
    speak("Hello! I am ready. Say 'goodbye' or 'exit' anytime to stop.")
    while True:
        command = listen()
        if command:
            if any(word in command for word in ["good bye", "goodbye", "exit", "quit"]):
                speak("Good bye! Have a nice day.")
                break
            else:
                reply = chat_with_gpt(command)
                speak(reply)
        else:
            print("No input.")

if __name__ == "__main__":
    main()
