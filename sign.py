from flask import Flask, Response, jsonify
import cv2
import numpy as np
import pyttsx3
import time

app = Flask(__name__)

engine = pyttsx3.init()
engine.setProperty('rate', 150)

camera_on = False
sentence = ""
last_text = ""

# -------- DETECTION --------
def detect_gesture(frame):
    global sentence, last_text

    roi = frame[100:300, 100:300]
    cv2.rectangle(frame, (100,100), (300,300), (255,0,0), 2)

    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (35,35), 0)

    _, thresh = cv2.threshold(blur, 60, 255, cv2.THRESH_BINARY_INV)

    contours, _ = cv2.findContours(thresh, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

    text = ""

    if contours:
        cnt = max(contours, key=cv2.contourArea)
        area = cv2.contourArea(cnt)

        if area > 4000:
            # Bounding box
            x,y,w,h = cv2.boundingRect(cnt)
            aspect_ratio = float(w)/h

            # Gesture logic
            if area > 15000:
                text = "HELLO"   # open palm
            elif aspect_ratio > 0.8 and aspect_ratio < 1.2:
                text = "STOP"    # fist
            else:
                text = "YES"     # thumb-like

            # Avoid repeat
            if text != last_text:
                sentence += text + " "
                last_text = text

                engine.say(text)
                engine.runAndWait()

            cv2.drawContours(roi, [cnt], -1, (0,255,0), 2)

    return frame, text

# -------- VIDEO --------
def generate_frames():
    global camera_on
    cap = cv2.VideoCapture(0)

    while True:
        if not camera_on:
            time.sleep(0.1)
            continue

        success, frame = cap.read()
        if not success:
            break

        frame = cv2.flip(frame, 1)
        frame, text = detect_gesture(frame)

        cv2.putText(frame, f"Gesture: {text}",
                    (20,50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0,255,0),2)

        _, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

# -------- ROUTES --------
@app.route('/')
def index():
    return """
    <html>
    <head>
    <title>Sign Language System</title>
    <style>
        body { text-align:center; font-family:Arial; background:#111; color:white; }
        img { width:600px; border:3px solid white; }
        button { padding:10px; margin:10px; }
    </style>
    </head>

    <body>
    <h1>🤟 Sign Language Demo</h1>

    <button onclick="fetch('/start')">Start</button>
    <button onclick="fetch('/stop')">Stop</button>
    <button onclick="fetch('/clear')">Clear</button>

    <br><br>
    <img src="/video">

    <h3 id="text">Output...</h3>

    <script>
    setInterval(()=>{
        fetch('/get_text')
        .then(res=>res.json())
        .then(data=>{
            document.getElementById("text").innerText = data.text;
        });
    },1000);
    </script>

    </body>
    </html>
    """

@app.route('/video')
def video():
    return Response(generate_frames(),
        mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/start')
def start():
    global camera_on
    camera_on = True
    return "ok"

@app.route('/stop')
def stop():
    global camera_on
    camera_on = False
    return "ok"

@app.route('/clear')
def clear():
    global sentence
    sentence = ""
    return "ok"

@app.route('/get_text')
def get_text():
    return jsonify({"text": sentence})

# -------- RUN --------
if __name__ == "__main__":
    app.run(debug=True)