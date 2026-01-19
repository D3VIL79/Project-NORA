import screen_brightness_control as sbc

def change_brightness(change_percent):
    try:
        current_brightness = sbc.get_brightness(display=0)[0]  # Get current brightness
        new_brightness = current_brightness + change_percent
        new_brightness = max(0, min(100, new_brightness))  # Clamp to 0–100
        sbc.set_brightness(new_brightness, display=0)
        return new_brightness
    except Exception as e:
        print(f"[Brightness Error] {e}")
        return None
