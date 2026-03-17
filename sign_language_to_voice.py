import cv2
import numpy as np
import pyttsx3
import datetime

# Voice engine
engine = pyttsx3.init()

# Webcam start
cap = cv2.VideoCapture(0)

last_text = ""

# Create output file
file = open("sign_output.txt", "w")

file.write("SIGN LANGUAGE OUTPUT\n")
file.write("Date: " + str(datetime.datetime.now()) + "\n\n")

while True:

    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)

    # Region of Interest
    roi = frame[100:400, 100:400]

    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (35, 35), 0)

    _, thresh = cv2.threshold(
        blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    contours, _ = cv2.findContours(
        thresh, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE
    )

    text = "SHOW HAND"

    if len(contours) > 0:

        cnt = max(contours, key=cv2.contourArea)
        hull = cv2.convexHull(cnt)

        area_cnt = cv2.contourArea(cnt)
        area_hull = cv2.contourArea(hull)

        if area_cnt != 0:
            area_ratio = ((area_hull - area_cnt) / area_cnt) * 100
        else:
            area_ratio = 0

        if area_ratio < 12:
            text = "HELLO"

        elif area_ratio < 17:
            text = "YES"

        elif area_ratio < 25:
            text = "NO"

        else:
            text = "THANK YOU"

    # Show text on screen
    cv2.putText(
        frame,
        text,
        (50, 80),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.5,
        (0, 255, 0),
        3
    )

    # Voice + Save text
    if text != last_text:

        engine.say(text)
        engine.runAndWait()

        file.write(text + "\n")
        print("Detected:", text)

        last_text = text

    # Draw box
    cv2.rectangle(frame, (100, 100), (400, 400), (0, 255, 0), 2)

    cv2.imshow("Sign Language To Voice Converter", frame)
    cv2.imshow("Threshold", thresh)

    key = cv2.waitKey(1)

    if key == ord('q'):
        break

cap.release()
file.close()
cv2.destroyAllWindows()
print("Feature added - test")