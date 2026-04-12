import cv2
import pyttsx3
import mediapipe as mp
import time

# Voice setup
engine = pyttsx3.init()
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[1].id)  # female voice
engine.setProperty('rate', 150)

# Mediapipe setup
mp_hands = mp.solutions.hands
hands = mp_hands.Hands()
mp_draw = mp.solutions.drawing_utils

# Camera
cap = cv2.VideoCapture(0)

# To avoid repeating voice
prev_text = ""
last_time = 0

def speak(text):
    engine.say(text)
    engine.runAndWait()

while True:
    success, img = cap.read()
    if not success:
        break

    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    text = ""

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(img, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Landmarks
            thumb = hand_landmarks.landmark[4].y
            index = hand_landmarks.landmark[8].y
            middle = hand_landmarks.landmark[12].y
            ring = hand_landmarks.landmark[16].y

            # Gesture logic
            if thumb < index and index < middle:
                text = "Hello"

            elif index < thumb:
                text = "Yes"

            elif middle < index:
                text = "No"

            elif ring < middle:
                text = "Thank You"

            else:
                text = "Hi"

    # Speak only if changed (avoid repeat)
    current_time = time.time()
    if text != "" and text != prev_text and (current_time - last_time) > 2:
        speak(text)
        prev_text = text
        last_time = current_time

    # Display text
    cv2.putText(img, text, (50, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1,
                (0, 255, 0), 2)

    cv2.imshow("Sign Language to Voice", img)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()