from flask import Flask, Response, jsonify
import cv2
import numpy as np
import pyttsx3
import time

app = Flask(__name__)

# ---------------- TTS ----------------
engine = pyttsx3.init()
engine.setProperty('rate', 150)

# ---------------- GLOBAL STATE ----------------
camera_on = False
voice_on = True
sentence = ""
last_word = ""
last_time = 0

# ---------------- GESTURE DETECTION ----------------
def detect_gesture(frame):
    global last_word, sentence, last_time

    roi = frame[100:400, 100:400]
    cv2.rectangle(frame, (100,100), (400,400), (255,0,0), 2)

    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)

    lower = np.array([0, 40, 60])
    upper = np.array([25, 255, 255])

    mask = cv2.inRange(hsv, lower, upper)
    mask = cv2.GaussianBlur(mask, (5,5), 0)

    contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

    text = ""

    if contours:
        cnt = max(contours, key=cv2.contourArea)
        area = cv2.contourArea(cnt)

        if area > 3000:
            hull = cv2.convexHull(cnt)
            hull2 = cv2.convexHull(cnt, returnPoints=False)
            defects = cv2.convexityDefects(cnt, hull2)

            finger_count = 0

            if defects is not None:
                for i in range(defects.shape[0]):
                    s, e, f, d = defects[i][0]

                    start = tuple(cnt[s][0])
                    end = tuple(cnt[e][0])
                    far = tuple(cnt[f][0])

                    a = np.linalg.norm(np.array(start)-np.array(end))
                    b = np.linalg.norm(np.array(start)-np.array(far))
                    c = np.linalg.norm(np.array(end)-np.array(far))

                    angle = np.arccos((b*b + c*c - a*a)/(2*b*c)) * 57

                    if angle <= 90:
                        finger_count += 1

            # Gesture Mapping
            if finger_count == 0:
                text = "ONE"
            elif finger_count == 1:
                text = "TWO"
            elif finger_count == 2:
                text = "THREE"
            elif finger_count == 3:
                text = "FOUR"
            else:
                text = "HELLO"

            # Stability control
            current_time = time.time()
            if text != last_word and current_time - last_time > 2:
                sentence += text + " "
                last_word = text
                last_time = current_time

                if voice_on:
                    engine.say(text)
                    engine.runAndWait()

            cv2.drawContours(roi, [cnt], -1, (0,255,0), 2)
            cv2.drawContours(roi, [hull], -1, (255,0,0), 2)

    return frame, text

# ---------------- VIDEO STREAM ----------------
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

# ---------------- ROUTES ----------------
@app.route('/')
def index():
    return """
    <html>
    <head>
    <title>Sign Language AI System</title>
    <style>
        body {
            font-family: Arial;
            background: linear-gradient(to right,#0f2027,#203a43,#2c5364);
            color:white;
            text-align:center;
        }
        h1 { margin-top:20px; }

        img {
            width:700px;
            border-radius:15px;
            border:5px solid white;
        }

        button {
            padding:10px 20px;
            margin:10px;
            border:none;
            border-radius:10px;
            font-size:16px;
            cursor:pointer;
        }

        .start { background:green; color:white; }
        .stop { background:red; color:white; }
        .voice { background:blue; color:white; }
        .clear { background:orange; color:white; }

        .box {
            margin-top:20px;
            padding:10px;
            border:2px solid white;
            width:60%;
            margin-left:auto;
            margin-right:auto;
        }
    </style>
    </head>

    <body>

    <h1>🤟 Sign Language to Voice Converter</h1>

    <button class="start" onclick="fetch('/start')">Start</button>
    <button class="stop" onclick="fetch('/stop')">Stop</button>
    <button class="voice" onclick="fetch('/voice')">Voice</button>
    <button class="clear" onclick="fetch('/clear')">Clear</button>

    <br><br>

    <img src="/video">

    <div class="box">
        <h3>Sentence Output:</h3>
        <p id="text">Loading...</p>
    </div>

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
    return "started"

@app.route('/stop')
def stop():
    global camera_on
    camera_on = False
    return "stopped"

@app.route('/voice')
def voice():
    global voice_on
    voice_on = not voice_on
    return "voice toggled"

@app.route('/clear')
def clear():
    global sentence
    sentence = ""
    return "cleared"

@app.route('/get_text')
def get_text():
    return jsonify({"text": sentence})

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)
    import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)