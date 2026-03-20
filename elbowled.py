
import cv2
import numpy as np
from PoseModule import PoseDetector
from SerialModule import SerialObject

# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────
USE_ARDUINO = False       # Set True when Arduino is connectedqq
ARDUINO_PORT = 'COM5'    # Change to your port e.g. 'COM3' or '/dev/ttyUSB0'
USE_WEBCAM = True         # True = webcam | False = video file
VIDEO_FILE = 'trainer.mp4'

ANGLE_LOW_MAX = 100       # below this → Green LED
ANGLE_MID_MAX = 160       # between low and this → Blue LED
                          # above ANGLE_MID_MAX  → Red LED
# ─────────────────────────────────────────────

# Arduino setup (optional)
arduino = None
if USE_ARDUINO:
    arduino = SerialObject(ARDUINO_PORT)

# Pose detector
detector = PoseDetector(
    staticMode=False,
    modelComplexity=1,
    smoothLandmarks=True,
    enableSegmentation=False,
    smoothSegmentation=True,
    detectionCon=0.5,
    trackCon=0.5
)

# Video source
if USE_WEBCAM:
    cap = cv2.VideoCapture(0)
    print("Using webcam...")
else:
    cap = cv2.VideoCapture(VIDEO_FILE)
    print(f"Using video file: {VIDEO_FILE}")

if not cap.isOpened():
    print("ERROR: Could not open video source.")
    exit()

print("Press 'q' to quit.")

while True:
    success, img = cap.read()
    if not success:
        print("End of video / Cannot read frame.")
        break

    img = cv2.resize(img, (1280, 720))

    # Detect pose
    img = detector.findPose(img)
    lmlist, bboxInfo = detector.findPosition(img, draw=True, bboxWithHands=False)

    if len(lmlist) > 15:
        # LEFT ARM: shoulder(11) → elbow(13) → wrist(15)
        angle, img = detector.findAngle(
            lmlist[11][0:2],
            lmlist[13][0:2],
            lmlist[15][0:2],
            img=img,
            color=(0, 0, 255),
            scale=10
        )

        # Determine LED color based on angle
        if angle < ANGLE_LOW_MAX:
            led_color = "GREEN"
            color_bgr = (0, 255, 0)
            led_status = "Low Angle → GREEN LED ON"
        elif angle < ANGLE_MID_MAX:
            led_color = "BLUE"
            color_bgr = (255, 0, 0)
            led_status = "Medium Angle → BLUE LED ON"
        else:
            led_color = "RED"
            color_bgr = (0, 0, 255)
            led_status = "High Angle → RED LED ON"

        # Send to Arduino if connected
        if arduino:
            arduino.sendData([int(angle)])

        # ── On-screen overlay ──────────────────────────────
        # LED indicator circle (top-right)
        cv2.circle(img, (1200, 60), 40, color_bgr, cv2.FILLED)
        cv2.circle(img, (1200, 60), 40, (255, 255, 255), 2)

        # Angle value
        cv2.putText(img, f"Angle: {int(angle)} deg", (30, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 0), 3)

        # Status text
        cv2.putText(img, led_status, (30, 95),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, color_bgr, 2)

        # LED label
        cv2.putText(img, led_color, (1165, 130),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, color_bgr, 2)

        # Angle bar (progress bar at bottom)
        bar_x, bar_y, bar_w, bar_h = 50, 650, 600, 30
        cv2.rectangle(img, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h),
                       (50, 50, 50), cv2.FILLED)
        filled = int(np.interp(angle, (0, 360), (0, bar_w)))
        cv2.rectangle(img, (bar_x, bar_y), (bar_x + filled, bar_y + bar_h),
                       color_bgr, cv2.FILLED)
        cv2.rectangle(img, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h),
                       (200, 200, 200), 2)
        cv2.putText(img, f"{int(angle)}", (bar_x + bar_w + 10, bar_y + 22),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        print(f"Angle: {int(angle):>6.1f}  |  LED: {led_color}")

    else:
        cv2.putText(img, "No pose detected - stand in front of camera",
                    (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 165, 255), 2)

    cv2.imshow("Elbow Gesture Activated Lighting System", img)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        print("Exiting...")
        break

cap.release()
cv2.destroyAllWindows()
