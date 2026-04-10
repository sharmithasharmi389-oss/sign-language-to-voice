import cv2
import mediapipe as mp
import pyttsx3

engine = pyttsx3.init()

def detect_hand():
    cap = cv2.VideoCapture(0)

    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands()

    while True:
        success, img = cap.read()
        if not success:
            return "Camera Error"

        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)

        if results.multi_hand_landmarks:
            text = "Hello"

            engine.say(text)
            engine.runAndWait()

            cap.release()
            cv2.destroyAllWindows()
            return text

        cv2.imshow("Detection - Press ESC to Exit", img)

        if cv2.waitKey(1) == 27:
            break

    cap.release()
    cv2.destroyAllWindows()
    return "No Sign"