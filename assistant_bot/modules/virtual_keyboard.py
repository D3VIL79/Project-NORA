import cv2
import numpy as np
import time
import threading
import pyautogui
import speech_recognition as sr
from autocorrect import Speller

# Try to import mediapipe, but handle the case where it fails
try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
    # Initialize MediaPipe
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        max_num_hands=2,  # Support both hands
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7
    )
    mp_drawing = mp.solutions.drawing_utils
except ImportError as e:
    print(f"MediaPipe not available for virtual keyboard: {e}")
    MEDIAPIPE_AVAILABLE = False
    mp_hands = None
    hands = None
    mp_drawing = None

class VirtualKeyboard:
    def __init__(self):
        self.speller = Speller()
        self.hover_threshold = 0.7  # seconds
        self.key_hover_start = {}  # Track when finger started hovering over each key
        self.current_text = ""
        self.keyboard_layout = self.create_keyboard_layout()
        self.key_size = 50  # Smaller keys for bottom placement
        self.key_spacing = 5  # Tighter spacing for bottom
        self.start_x = 50
        self.start_y = 500  # Position keyboard at bottom of screen
        self.stop_flag = {'stop': False}
        
    def create_keyboard_layout(self):
        """Create a QWERTY keyboard layout similar to desktop keyboard."""
        layout = [
            ['`', '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '-', '=', 'Backspace'],
            ['Tab', 'q', 'w', 'e', 'r', 't', 'y', 'u', 'i', 'o', 'p', '[', ']', '\\'],
            ['Caps', 'a', 's', 'd', 'f', 'g', 'h', 'j', 'k', 'l', ';', "'", 'Enter'],
            ['Shift', 'z', 'x', 'c', 'v', 'b', 'n', 'm', ',', '.', '/', 'Shift'],
            ['Ctrl', 'Alt', 'Space', 'Alt', 'Ctrl']
        ]
        return layout
    
    def get_key_position(self, row, col):
        """Get the position of a key on the virtual keyboard."""
        x = self.start_x + col * (self.key_size + self.key_spacing)
        y = self.start_y + row * (self.key_size + self.key_spacing)
        return (x, y)
    
    def draw_keyboard(self, frame):
        """Draw the virtual keyboard on the frame with enhanced visibility."""
        height, width = frame.shape[:2]
        
        # Scale keyboard based on screen size and position at bottom
        scale_factor = min(width / 1280, height / 720)
        scaled_key_size = int(self.key_size * scale_factor)
        scaled_spacing = int(self.key_spacing * scale_factor)
        scaled_start_x = int(self.start_x * scale_factor)
        # Position keyboard at bottom of screen
        scaled_start_y = height - (5 * (scaled_key_size + scaled_spacing)) - 20
        
        # Draw keyboard background with stronger visibility
        keyboard_bg_x = scaled_start_x - 15
        keyboard_bg_y = scaled_start_y - 15
        keyboard_bg_width = 15 * (scaled_key_size + scaled_spacing) + 30
        keyboard_bg_height = 5 * (scaled_key_size + scaled_spacing) + 30
        
        # Darker background for better contrast
        overlay = frame.copy()
        cv2.rectangle(overlay, (keyboard_bg_x, keyboard_bg_y), 
                     (keyboard_bg_x + keyboard_bg_width, keyboard_bg_y + keyboard_bg_height), 
                     (20, 20, 20), -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
        
        # Draw keyboard border
        cv2.rectangle(frame, (keyboard_bg_x, keyboard_bg_y), 
                     (keyboard_bg_x + keyboard_bg_width, keyboard_bg_y + keyboard_bg_height), 
                     (255, 255, 255), 4)
        
        for row_idx, row in enumerate(self.keyboard_layout):
            for col_idx, key in enumerate(row):
                x = scaled_start_x + col_idx * (scaled_key_size + scaled_spacing)
                y = scaled_start_y + row_idx * (scaled_key_size + scaled_spacing)
                
                # Special sizing for certain keys
                key_width = scaled_key_size
                if key == 'Space':
                    key_width = scaled_key_size * 6
                elif key in ['Backspace', 'Enter', 'Shift', 'Caps', 'Tab']:
                    key_width = scaled_key_size * 2
                elif key in ['Ctrl', 'Alt']:
                    key_width = int(scaled_key_size * 1.5)
                
                # Draw key with enhanced visibility - filled background
                cv2.rectangle(frame, (x, y), (x + key_width, y + scaled_key_size), (240, 240, 240), -1)
                cv2.rectangle(frame, (x, y), (x + key_width, y + scaled_key_size), (0, 0, 0), max(2, int(4 * scale_factor)))
                
                # Draw key text with better visibility
                font = cv2.FONT_HERSHEY_SIMPLEX
                font_scale = max(0.5, 0.8 * scale_factor)  # Scale font with screen
                thickness = max(1, int(3 * scale_factor))
                
                # Center text in key
                text_size = cv2.getTextSize(key, font, font_scale, thickness)[0]
                text_x = x + (key_width - text_size[0]) // 2
                text_y = y + (scaled_key_size + text_size[1]) // 2
                
                # Draw text with strong outline for maximum visibility
                cv2.putText(frame, key, (text_x, text_y), font, font_scale, (0, 0, 0), thickness + 2)
                cv2.putText(frame, key, (text_x, text_y), font, font_scale, (0, 0, 255), thickness)
    
    def get_key_at_position(self, x, y, frame_width, frame_height):
        """Get the key at the given position."""
        # Calculate scale factor
        scale_factor = min(frame_width / 1280, frame_height / 720)
        scaled_key_size = int(self.key_size * scale_factor)
        scaled_spacing = int(self.key_spacing * scale_factor)
        scaled_start_x = int(self.start_x * scale_factor)
        # Position keyboard at bottom of screen
        scaled_start_y = frame_height - (5 * (scaled_key_size + scaled_spacing)) - 20
        
        for row_idx, row in enumerate(self.keyboard_layout):
            for col_idx, key in enumerate(row):
                key_x = scaled_start_x + col_idx * (scaled_key_size + scaled_spacing)
                key_y = scaled_start_y + row_idx * (scaled_key_size + scaled_spacing)
                
                # Special sizing for certain keys
                key_width = scaled_key_size
                if key == 'Space':
                    key_width = scaled_key_size * 6
                elif key in ['Backspace', 'Enter', 'Shift', 'Caps', 'Tab']:
                    key_width = scaled_key_size * 2
                elif key in ['Ctrl', 'Alt']:
                    key_width = int(scaled_key_size * 1.5)
                
                if key_x <= x <= key_x + key_width and key_y <= y <= key_y + scaled_key_size:
                    return key
        return None
    
    def get_finger_tip_position(self, hand_landmarks, frame_height, frame_width):
        """Get the position of the index finger tip."""
        if not MEDIAPIPE_AVAILABLE:
            return None
            
        # Get index finger tip landmark
        index_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
        
        # Convert normalized coordinates to pixel coordinates
        x = int(index_tip.x * frame_width)
        y = int(index_tip.y * frame_height)
        
        return (x, y)
    
    def identify_hand(self, hand_landmarks, handedness=None):
        """Identify if the hand is left or right based on landmark positions."""
        if not MEDIAPIPE_AVAILABLE:
            return "unknown"
        
        # Try to use MediaPipe's handedness classification if available
        if handedness is not None and handedness.classification:
            # MediaPipe returns handedness as a ClassificationList
            hand_label = handedness.classification[0].label.lower()
            # Since camera is mirrored, flip the labels
            if hand_label == "left":
                return "right"  # Flipped for mirrored camera
            elif hand_label == "right":
                return "left"   # Flipped for mirrored camera
        
        # Fallback to landmark-based detection
        wrist = hand_landmarks.landmark[mp_hands.HandLandmark.WRIST]
        middle_finger_mcp = hand_landmarks.landmark[mp_hands.HandLandmark.MIDDLE_FINGER_MCP]
        
        # Since camera is mirrored, we need to flip the logic
        # In mirrored view: if middle finger MCP is to the right of wrist, it's actually a RIGHT hand
        if middle_finger_mcp.x > wrist.x:
            return "right"  # Flipped for mirrored camera
        else:
            return "left"   # Flipped for mirrored camera
    
    def get_hand_color(self, hand_type):
        """Get color for different hand types."""
        if hand_type == "left":
            return (0, 255, 255)  # Yellow for left hand
        elif hand_type == "right":
            return (255, 0, 255)  # Magenta for right hand
        else:
            return (0, 255, 0)  # Green for unknown
    
    def process_key_press(self, key):
        """Process a key press with auto-correction."""
        if key is None:
            return
            
        # Add small delay to ensure external typing works
        time.sleep(0.1)
        
        if key == 'Backspace':
            if self.current_text:
                self.current_text = self.current_text[:-1]
            pyautogui.press('backspace')
        elif key == 'Enter':
            # Auto-correct the current text
            if self.current_text:
                corrected_text = self.speller(self.current_text)
                if corrected_text != self.current_text:
                    print(f"Auto-corrected: '{self.current_text}' -> '{corrected_text}'")
                    self.current_text = corrected_text
                # Type the corrected text
                pyautogui.typewrite(self.current_text)
                pyautogui.press('enter')
                self.current_text = ""
        elif key == 'Space':
            # Auto-correct current word before adding space
            if self.current_text:
                corrected_text = self.speller(self.current_text)
                if corrected_text != self.current_text:
                    print(f"Auto-corrected: '{self.current_text}' -> '{corrected_text}'")
                    self.current_text = corrected_text
                pyautogui.typewrite(self.current_text)
                pyautogui.press('space')
                self.current_text = ""
        elif key in ['Shift', 'Caps', 'Tab', 'Ctrl', 'Alt']:
            # Handle special keys
            pyautogui.press(key.lower())
        elif len(key) == 1:  # Regular character
            self.current_text += key
            print(f"Current text: {self.current_text}")
    
    def listen_for_deactivation(self):
        """Listen for voice commands to deactivate virtual keyboard."""
        recognizer = sr.Recognizer()
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source)
                while not self.stop_flag['stop']:
                    try:
                        try:
                            audio = recognizer.listen(source, phrase_time_limit=3, timeout=1)
                        except sr.WaitTimeoutError:
                            continue
                        except Exception as e:
                            continue
                        
                        try:
                            command = recognizer.recognize_google(audio).lower()
                            print("Voice command:", command)
                            if "deactivate virtual keyboard" in command or "exit virtual keyboard" in command:
                                self.stop_flag['stop'] = True
                                print("Virtual keyboard deactivated by voice.")
                                break
                        except sr.UnknownValueError:
                            continue
                        except sr.RequestError:
                            continue
                        except Exception:
                            continue
                    except Exception:
                        continue
        except Exception:
            pass
    
    def start_virtual_keyboard(self):
        """Start the virtual keyboard with camera hand detection."""
        if not MEDIAPIPE_AVAILABLE:
            print("Virtual keyboard requires MediaPipe. Please install MediaPipe to use this feature.")
            return
            
        cap = cv2.VideoCapture(1)
        if not cap.isOpened():
            print("Camera not available for virtual keyboard.")
            return
        
        # Set camera resolution for better visibility
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        
        print("Virtual keyboard activated!")
        print("Instructions:")
        print("- Keyboard is positioned at the BOTTOM of the camera screen")
        print("- Camera is MIRRORED for natural hand movement")
        print("- Use BOTH HANDS to type - hover index fingers over keys for 0.7 seconds to press them")
        print("- Left hand appears in YELLOW, right hand appears in MAGENTA")
        print("- Each hand can independently hover over different keys")
        print("- Say 'deactivate virtual keyboard' to exit")
        print("- Press 'q' to quit")
        
        # Start voice deactivation listener
        voice_thread = threading.Thread(target=self.listen_for_deactivation, daemon=True)
        voice_thread.start()
        
        while cap.isOpened() and not self.stop_flag['stop']:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            height, width = frame.shape[:2]
            
            # Convert BGR to RGB for MediaPipe
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb_frame)
            
            # Draw keyboard
            self.draw_keyboard(frame)
            
            # Draw title and instructions on screen (top area)
            cv2.putText(frame, "VIRTUAL KEYBOARD - KEYBOARD AT BOTTOM", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 3)
            cv2.putText(frame, "MIRRORED CAMERA - NATURAL HAND MOVEMENT", (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(frame, "LEFT HAND = YELLOW | RIGHT HAND = MAGENTA", (10, 90), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            # Draw current text
            cv2.putText(frame, f"Typing: {self.current_text}", (10, 120), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            if results.multi_hand_landmarks:
                for hand_idx, hand_landmarks in enumerate(results.multi_hand_landmarks):
                    # Get handedness information if available
                    handedness = None
                    if results.multi_handedness:
                        handedness = results.multi_handedness[hand_idx]
                    
                    # Identify hand type
                    hand_type = self.identify_hand(hand_landmarks, handedness)
                    hand_color = self.get_hand_color(hand_type)
                    
                    # Draw hand landmarks with hand-specific color
                    mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS, 
                                            mp_drawing.DrawingSpec(color=hand_color, thickness=2, circle_radius=2),
                                            mp_drawing.DrawingSpec(color=hand_color, thickness=2))
                    
                    # Get finger tip position
                    finger_pos = self.get_finger_tip_position(hand_landmarks, height, width)
                    if finger_pos:
                        x, y = finger_pos
                        
                        # Draw finger tip circle with hand-specific color
                        cv2.circle(frame, (x, y), 12, hand_color, -1)
                        cv2.circle(frame, (x, y), 12, (255, 255, 255), 2)
                        
                        # Add hand type label
                        cv2.putText(frame, f"{hand_type.upper()} HAND", (x - 30, y - 20), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, hand_color, 2)
                        
                        # Check if finger is over a key
                        key = self.get_key_at_position(x, y, width, height)
                        if key:
                            # Calculate scale factor for highlighting
                            scale_factor = min(width / 1280, height / 720)
                            scaled_key_size = int(self.key_size * scale_factor)
                            scaled_spacing = int(self.key_spacing * scale_factor)
                            scaled_start_x = int(self.start_x * scale_factor)
                            # Position keyboard at bottom of screen
                            scaled_start_y = height - (5 * (scaled_key_size + scaled_spacing)) - 20
                            
                            # Highlight the key being hovered with hand-specific color
                            for row_idx, row in enumerate(self.keyboard_layout):
                                for col_idx, k in enumerate(row):
                                    if k == key:
                                        key_x = scaled_start_x + col_idx * (scaled_key_size + scaled_spacing)
                                        key_y = scaled_start_y + row_idx * (scaled_key_size + scaled_spacing)
                                        key_width = scaled_key_size
                                        if key == 'Space':
                                            key_width = scaled_key_size * 6
                                        elif key in ['Backspace', 'Enter', 'Shift', 'Caps', 'Tab']:
                                            key_width = scaled_key_size * 2
                                        elif key in ['Ctrl', 'Alt']:
                                            key_width = int(scaled_key_size * 1.5)
                                        
                                        cv2.rectangle(frame, (key_x, key_y), 
                                                     (key_x + key_width, key_y + scaled_key_size), 
                                                     hand_color, max(3, int(4 * scale_factor)))
                                        break
                            
                            # Track hover time with hand-specific key
                            hover_key = f"{hand_type}_{key}"
                            current_time = time.time()
                            if hover_key not in self.key_hover_start:
                                self.key_hover_start[hover_key] = current_time
                            
                            hover_duration = current_time - self.key_hover_start[hover_key]
                            
                            # Show hover progress with hand info
                            cv2.putText(frame, f"{hand_type.upper()}: {key} ({hover_duration:.1f}s)", 
                                       (10, 150 + hand_idx * 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, hand_color, 3)
                            
                            # Check if hover threshold reached
                            if hover_duration >= self.hover_threshold:
                                self.process_key_press(key)
                                self.key_hover_start[hover_key] = current_time  # Reset timer
                        else:
                            # Clear hover tracking for this hand when not over any key
                            keys_to_remove = [k for k in self.key_hover_start.keys() if k.startswith(f"{hand_type}_")]
                            for k in keys_to_remove:
                                del self.key_hover_start[k]
            
            # Show frame with resizable window
            cv2.imshow("Virtual Keyboard - 1280x720", frame)
            cv2.resizeWindow("Virtual Keyboard - 1280x720", 1280, 720)
            
            # Check for 'q' key press
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
        print("Virtual keyboard deactivated.")

def start_virtual_keyboard():
    """Start the virtual keyboard."""
    keyboard = VirtualKeyboard()
    keyboard.start_virtual_keyboard()

