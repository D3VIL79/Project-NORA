import pywhatkit
from modules.utils import VoiceAssistant  # Make sure utils.py has this class defined

assistant = VoiceAssistant()

def play_youtube_video(query: str):
    if not query:
        assistant.speak("Video title is required.")
        return
    try:
        assistant.speak(f"Playing {query} on YouTube.")
        pywhatkit.playonyt(query)
    except Exception as e:
        assistant.speak("Could not play the video.")
        print(f"Error: {e}")

def voice_play():
    query = assistant.recognize_speech("Say the YouTube video title")
    if query:
        play_youtube_video(query)
    else:
        assistant.speak("I didn't catch that. Please try again.")
