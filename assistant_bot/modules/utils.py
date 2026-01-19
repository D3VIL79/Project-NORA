import pyttsx3
import speech_recognition as sr

class VoiceAssistant:
    def __init__(self):
        self.engine = pyttsx3.init()
        self.recognizer = sr.Recognizer()
        self.mic = sr.Microphone()

    def speak(self, text: str):
        print(f"Assistant: {text}")
        self.engine.say(text)
        self.engine.runAndWait()

    def listen(self, prompt: str = "Listening...", timeout: int = 5, phrase_time_limit: int = 5):
        try:
            with self.mic as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                self.speak(prompt)
                print("Listening...")

                try:
                    audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
                except sr.WaitTimeoutError:
                    print("Listening timed out.")
                    self.speak("Listening timed out.")
                    return None
                except Exception as e:
                    print(f"Listening failed: {e}")
                    self.speak("Sorry, I couldn't hear anything.")
                    return None

                try:
                    text = self.recognizer.recognize_google(audio).lower()
                    print(f"You said: {text}")
                    return text
                except sr.UnknownValueError:
                    print("Speech not recognized.")
                    self.speak("I didn't catch that. Please say again.")
                    return None
                except sr.RequestError:
                    print("Network error.")
                    self.speak("Network issue. Try again later.")
                    return None
                except Exception as e:
                    print(f"Unexpected error during recognition: {e}")
                    self.speak("Something went wrong.")
                    return None
        except Exception as e:
            print(f"Unexpected error in listen(): {e}")
            self.speak("Something went wrong.")
            return None
