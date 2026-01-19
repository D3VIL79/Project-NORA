import os
import cv2
import face_recognition
import numpy as np

# Try to import mediapipe, but handle the case where it fails
try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError as e:
    print(f"MediaPipe not available: {e}")
    MEDIAPIPE_AVAILABLE = False

def authenticate_user():
    # Check if person.jpg exists
    known_path = os.path.abspath("person.jpg")
    if not os.path.exists(known_path):
        print("person.jpg not found. Skipping face authentication.")
        return True  # Allow access without face auth if no reference image
    
    try:
        # Load known image and get encoding
        known_image = face_recognition.load_image_file(known_path)
        known_image_rgb = cv2.cvtColor(known_image, cv2.COLOR_BGR2RGB)
        known_encodings = face_recognition.face_encodings(known_image_rgb)
        
        if not known_encodings:
            print("No face found in reference image. Skipping face authentication.")
            return True
            
        known_encoding = known_encodings[0]
    except Exception as e:
        print(f"Error loading reference image: {e}. Skipping face authentication.")
        return True

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Camera not available. Skipping face authentication.")
        return True

    print("Starting face authentication. Press 'q' to skip.")
    
    if MEDIAPIPE_AVAILABLE:
        # Use MediaPipe for face detection
        mp_face_detection = mp.solutions.face_detection
        mp_drawing = mp.solutions.drawing_utils

        with mp_face_detection.FaceDetection(model_selection=1, min_detection_confidence=0.5) as face_detection:
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    print("Failed to grab frame")
                    break

                # Convert to RGB for both MediaPipe and face_recognition
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                # MediaPipe face detection
                results = face_detection.process(rgb_frame)

                if results.detections:
                    print("Face detected by MediaPipe.")
                    # Proceed to use face_recognition
                    face_locations = face_recognition.face_locations(rgb_frame)

                    if face_locations:
                        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
                        for face_encoding in face_encodings:
                            matches = face_recognition.compare_faces([known_encoding], face_encoding)
                            if True in matches:
                                print("User authenticated!")
                                cap.release()
                                cv2.destroyAllWindows()
                                return True
                        print("Face found but not matched.")
                    else:
                        print("Face not found by face_recognition.")
                else:
                    print("No face detected by MediaPipe.")

                # Optional: show frame
                cv2.imshow("Face Auth", frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
    else:
        # Fallback to face_recognition only
        print("Using face_recognition only (MediaPipe not available)")
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                print("Failed to grab frame")
                break

            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_frame)

            if face_locations:
                print("Face detected.")
                face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
                for face_encoding in face_encodings:
                    matches = face_recognition.compare_faces([known_encoding], face_encoding)
                    if True in matches:
                        print("User authenticated!")
                        cap.release()
                        cv2.destroyAllWindows()
                        return True
                print("Face found but not matched.")
            else:
                print("No face detected.")

            cv2.imshow("Face Auth", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    cap.release()
    cv2.destroyAllWindows()
    return False
