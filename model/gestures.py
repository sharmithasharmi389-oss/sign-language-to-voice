import cv2
import mediapipe as mp

mp_hands = mp.solutions.hands
hands = mp_hands.Hands()
mp_draw = mp.solutions.drawing_utils

def count_fingers(hand_landmarks):
    fingers = []

    # Thumb (horizontal check)
    if hand_landmarks.landmark[4].x < hand_landmarks.landmark[3].x:
        fingers.append(1)
    else:
        fingers.append(0)

    # Other fingers (vertical check)
    tips = [8, 12, 16, 20]
    for tip in tips:
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
            fingers.append(1)
        else:
            fingers.append(0)

    return sum(fingers)


def detect_gesture(frame):
    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, handLms, mp_hands.HAND_CONNECTIONS)

            finger_count = count_fingers(handLms)

            gestures = {
                0: "Hello 👊",
                1: "How are you ☝️",
                2: "Thank you ✌️",
                3: "I need help 🤟",
                4: "Good job 🖐️",
                5: "Good morning 🌞"
            }

            text = gestures.get(finger_count, "Unknown")
            confidence = 0.9

            return text, confidence

    return "No hand detected", 0.0