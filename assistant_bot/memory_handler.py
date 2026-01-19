import json
import os

MEMORY_FILE = "memory.json"

def load_memory():
    """Load memory from file with proper error handling."""
    if not os.path.exists(MEMORY_FILE):
        return {"user_preferences": {}, "conversation_history": []}
    
    try:
        with open(MEMORY_FILE, "r", encoding='utf-8') as file:
            memory = json.load(file)
            # Ensure required keys exist
            if "user_preferences" not in memory:
                memory["user_preferences"] = {}
            if "conversation_history" not in memory:
                memory["conversation_history"] = []
            return memory
    except (json.JSONDecodeError, IOError) as e:
        print(f"Error loading memory: {e}")
        return {"user_preferences": {}, "conversation_history": []}

def save_memory(memory):
    """Save memory to file with proper error handling."""
    try:
        with open(MEMORY_FILE, "w", encoding='utf-8') as file:
            json.dump(memory, file, indent=4, ensure_ascii=False)
    except IOError as e:
        print(f"Error saving memory: {e}")

def add_to_history(memory, role, content):
    memory["conversation_history"].append({"role": role, "content": content})
    # Limit stored history (optional)
    if len(memory["conversation_history"]) > 2000:
        memory["conversation_history"] = memory["conversation_history"][-2000:]

def update_preference(memory, key, value):
    memory["user_preferences"][key] = value
