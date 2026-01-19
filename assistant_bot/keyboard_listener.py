import threading
import time
from pynput import keyboard
from pynput.keyboard import Key, Listener

class HotkeyListener:
    def __init__(self, callback):
        self.callback = callback
        self.control_pressed = False
        self.listener = None
        self.running = False
        
    def on_press(self, key):
        """Handle key press events."""
        try:
            # Control key activation
            if key == Key.ctrl_l or key == Key.ctrl_r:
                if not self.control_pressed:
                    self.control_pressed = True
                    if self.callback:
                        try:
                            self.callback()
                        except Exception as e:
                            print(f"Error in hotkey callback: {e}")
            # Enter key activation
            elif key == Key.enter:
                if self.callback:
                    try:
                        self.callback()
                    except Exception as e:
                        print(f"Error in hotkey callback: {e}")
        except AttributeError:
            # Handle special keys
            pass
    
    def on_release(self, key):
        """Handle key release events."""
        try:
            if key == Key.ctrl_l or key == Key.ctrl_r:
                self.control_pressed = False
            elif key == Key.esc:
                # Stop listener on Escape key
                return False
        except AttributeError:
            pass
    
    def start(self):
        """Start the keyboard listener."""
        if not self.running:
            self.running = True
            self.listener = Listener(
                on_press=self.on_press,
                on_release=self.on_release
            )
            self.listener.start()
            print("Hotkey listener started. Press Ctrl or Enter to activate assistant.")
    
    def stop(self):
        """Stop the keyboard listener."""
        if self.running and self.listener:
            self.running = False
            self.listener.stop()
            print("Hotkey listener stopped.")

# Global instance
hotkey_listener = None

def start_hotkey_listener(callback):
    """Start the global hotkey listener (Ctrl and Enter keys)."""
    global hotkey_listener
    if hotkey_listener is None:
        hotkey_listener = HotkeyListener(callback)
        hotkey_listener.start()
    return hotkey_listener

def stop_hotkey_listener():
    """Stop the global hotkey listener."""
    global hotkey_listener
    if hotkey_listener:
        hotkey_listener.stop()
        hotkey_listener = None

# Backward compatibility functions
def start_control_key_listener(callback):
    """Start the global hotkey listener (Ctrl and Enter keys)."""
    return start_hotkey_listener(callback)

def stop_control_key_listener():
    """Stop the global hotkey listener."""
    stop_hotkey_listener()

