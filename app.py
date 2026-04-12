from flask import Flask, render_template, jsonify
import cv2
import mediapipe as mp
import pyttsx3
import time
import threading

app = Flask(__name__)

# 🔊 Voice
engine = pyttsx3.init()
engine.setProperty('rate', 150)

def speak(text):
    def run():
        engine.say(text)
        engine.runAndWait()
    threading.Thread(target=run).start()

# ✋ Mediapipe
mp_hands = mp.solutions.hands
hands = mp_hands.Hands()

last_text = ""
last_time = 0

# ✋ Finger count
def count_fingers(hand):
    fingers = []

    if hand.landmark[4].x < hand.landmark[3].x:
        fingers.append(1)
    else:
        fingers.append(0)

    tips = [8, 12, 16, 20]
    for tip in tips:
        if hand.landmark[tip].y < hand.landmark[tip - 2].y:
            fingers.append(1)
        else:
            fingers.append(0)

    return sum(fingers)

# 🧠 Gesture mapping (IMPORTANT)
def get_text(count):
    return {
        0: "Hello",
        1: "Yes",
        2: "No",
        3: "Help",
        4: "Thank you",
        5: "Good"
    }.get(count, "Unknown")

# 🎥 Safe camera
def get_frame():
    cap = cv2.VideoCapture(0)
    success, frame = cap.read()
    cap.release()
    return success, frame

@app.route('/')
def home():
    return render_template("dashboard.html")

@app.route('/gesture')
def gesture():
    global last_text, last_time

    success, frame = get_frame()

    if not success:
        return jsonify({"gesture": "Camera error"})

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    text = "No hand"

    if results.multi_hand_landmarks:
        for hand in results.multi_hand_landmarks:
            count = count_fingers(hand)
            text = get_text(count)

    # 🔊 Speak only once (important)
    if text != last_text and time.time() - last_time > 2:
        speak(text)
        last_text = text
        last_time = time.time()

    return jsonify({"gesture": text})

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)