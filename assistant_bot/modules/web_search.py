import webbrowser
from modules.utils import VoiceAssistant

assistant = VoiceAssistant()

def search_web(query: str):
    if not query:
        assistant.speak("Search query is required.")
        return
    try:
        assistant.speak(f"Searching Google for {query}")
        webbrowser.open(f"https://www.google.com/search?q={query}")
    except Exception as e:
        assistant.speak("Failed to search.")
        print(f"Error: {e}")

def voice_search():
    query = assistant.listen("Say what you want to search")
    if query:
        search_web(query)
    else:
        assistant.speak("I didn't catch that. Please try again.")
