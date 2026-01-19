import cv2
import pyautogui
import numpy as np
import time
import speech_recognition as sr
import threading

# Try to import mediapipe, but handle the case where it fails
try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
    # Initialize MediaPipe
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(max_num_hands=2, min_detection_confidence=0.7, min_tracking_confidence=0.7)
    mp_drawing = mp.solutions.drawing_utils
except ImportError as e:
    print(f"MediaPipe not available for virtual mouse: {e}")
    MEDIAPIPE_AVAILABLE = False
    mp_hands = None
    hands = None
    mp_drawing = None

def distance(p1, p2):
    return np.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)

def is_fist(hand_landmarks):
    fingers_down = 0
    for tip, dip in [
        (mp_hands.HandLandmark.THUMB_TIP, mp_hands.HandLandmark.THUMB_IP),
        (mp_hands.HandLandmark.INDEX_FINGER_TIP, mp_hands.HandLandmark.INDEX_FINGER_DIP),
        (mp_hands.HandLandmark.MIDDLE_FINGER_TIP, mp_hands.HandLandmark.MIDDLE_FINGER_DIP),
        (mp_hands.HandLandmark.RING_FINGER_TIP, mp_hands.HandLandmark.RING_FINGER_DIP),
        (mp_hands.HandLandmark.PINKY_TIP, mp_hands.HandLandmark.PINKY_DIP)
    ]:
        if hand_landmarks.landmark[tip].y > hand_landmarks.landmark[dip].y:
            fingers_down += 1
    return fingers_down == 5

def is_palm(hand_landmarks):
    fingers_up = 0
    for tip, pip in [
        (mp_hands.HandLandmark.INDEX_FINGER_TIP, mp_hands.HandLandmark.INDEX_FINGER_PIP),
        (mp_hands.HandLandmark.MIDDLE_FINGER_TIP, mp_hands.HandLandmark.MIDDLE_FINGER_PIP),
        (mp_hands.HandLandmark.RING_FINGER_TIP, mp_hands.HandLandmark.RING_FINGER_PIP),
        (mp_hands.HandLandmark.PINKY_TIP, mp_hands.HandLandmark.PINKY_PIP)
    ]:
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[pip].y:
            fingers_up += 1

    thumb_tip = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
    thumb_mcp = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_MCP]

    return fingers_up == 4 and thumb_tip.x < thumb_mcp.x

def control_scroll(hand_landmarks):
    if is_fist(hand_landmarks):
        pyautogui.scroll(-100)
        print("Scrolling Down")
    elif is_palm(hand_landmarks):
        pyautogui.scroll(100)
        print("Scrolling Up")

def control_mouse(hand_landmarks, prev_index_pos, click_hold_state):
    thumb_tip = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
    index_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
    middle_tip = hand_landmarks.landmark[mp_hands.HandLandmark.MIDDLE_FINGER_TIP]

    screen_width, screen_height = pyautogui.size()
    screen_index = (index_tip.x * screen_width, index_tip.y * screen_height)
    screen_middle = (middle_tip.x * screen_width, middle_tip.y * screen_height)
    screen_thumb = (thumb_tip.x * screen_width, thumb_tip.y * screen_height)

    if prev_index_pos:
        dx = screen_index[0] - prev_index_pos[0]
        dy = screen_index[1] - prev_index_pos[1]
        current_mouse_x, current_mouse_y = pyautogui.position()
        new_x = max(0, min(screen_width, current_mouse_x + dx))
        new_y = max(0, min(screen_height, current_mouse_y + dy))
        pyautogui.moveTo(new_x, new_y)

    if distance(screen_middle, screen_thumb) < 50:
        if time.time() - click_hold_state['last_right_click'] > 1.0:
            pyautogui.rightClick()
            click_hold_state['last_right_click'] = time.time()
            print("Right Click")

    if distance(screen_thumb, screen_index) < 50:
        if not click_hold_state['holding']:
            pyautogui.mouseDown()
            click_hold_state['holding'] = True
            print("Left Hold")
    else:
        if click_hold_state['holding']:
            pyautogui.mouseUp()
            click_hold_state['holding'] = False
            print("Left Release")

    return screen_index

def listen_for_deactivation(stop_flag):
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source)
            while not stop_flag['stop']:
                try:
                    try:
                        audio = recognizer.listen(source, phrase_time_limit=5, timeout=1)
                    except sr.WaitTimeoutError:
                        continue
                    except Exception as e:
                        continue
                    
                    try:
                        command = recognizer.recognize_google(audio).lower()
                        print("Command in virtual mode:", command)
                        if "deactivate virtual mouse" in command:
                            stop_flag['stop'] = True
                            print("Virtual mouse deactivated by voice.")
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

def start_virtual_mouse():
    if not MEDIAPIPE_AVAILABLE:
        print("Virtual mouse requires MediaPipe. Please install MediaPipe to use this feature.")
        return
        
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Camera not available for virtual mouse.")
        return
        
    prev_index_pos = None
    click_hold_state = {'holding': False, 'last_right_click': 0}
    stop_flag = {'stop': False}

    threading.Thread(target=listen_for_deactivation, args=(stop_flag,), daemon=True).start()

    while cap.isOpened() and not stop_flag['stop']:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb_frame)

        if results.multi_hand_landmarks:
            for hand_landmarks, handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
                label = handedness.classification[0].label
                mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                if label == 'Right':
                    prev_index_pos = control_mouse(hand_landmarks, prev_index_pos, click_hold_state)
                elif label == 'Left':
                    control_scroll(hand_landmarks)

        cv2.imshow("Virtual Mouse", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

        time.sleep(0.05)

    cap.release()
    cv2.destroyAllWindows()
