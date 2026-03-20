import cv2
import math
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.vision import PoseLandmarker
from mediapipe.tasks.python.vision import PoseLandmarkerOptions
from mediapipe.tasks.python.vision import RunningMode
import urllib.request
import os

MODEL_PATH = "pose_landmarker_full.task"
MODEL_URL = "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/latest/pose_landmarker_full.task"

# Download model if not present
if not os.path.exists(MODEL_PATH):
    print("Downloading MediaPipe pose model... please wait...")
    urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
    print("Model downloaded!")

# Connections to draw (pairs of landmark indices)
POSE_CONNECTIONS = [
    (0,1),(1,2),(2,3),(3,7),(0,4),(4,5),(5,6),(6,8),
    (9,10),(11,12),(11,13),(13,15),(15,17),(15,19),(17,19),
    (15,21),(12,14),(14,16),(16,18),(16,20),(18,20),(16,22),
    (11,23),(12,24),(23,24),(23,25),(24,26),(25,27),(26,28),
    (27,29),(28,30),(29,31),(30,32),(27,31),(28,32)
]


class PoseDetector:
    def __init__(self, staticMode=False, modelComplexity=1, smoothLandmarks=True,
                 enableSegmentation=False, smoothSegmentation=True,
                 detectionCon=0.5, trackCon=0.5):

        running_mode = RunningMode.IMAGE if staticMode else RunningMode.VIDEO

        options = PoseLandmarkerOptions(
            base_options=python.BaseOptions(model_asset_path=MODEL_PATH),
            running_mode=running_mode,
            num_poses=1,
            min_pose_detection_confidence=detectionCon,
            min_pose_presence_confidence=detectionCon,
            min_tracking_confidence=trackCon,
            output_segmentation_masks=enableSegmentation
        )

        self.landmarker = PoseLandmarker.create_from_options(options)
        self.staticMode = staticMode
        self.lmList = []
        self.bboxInfo = {}
        self._frame_ts = 0
        self._result = None

    def findPose(self, img, draw=True):
        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=imgRGB)

        if self.staticMode:
            self._result = self.landmarker.detect(mp_image)
        else:
            self._frame_ts += 33
            self._result = self.landmarker.detect_for_video(mp_image, self._frame_ts)

        if draw and self._result and self._result.pose_landmarks:
            h, w, _ = img.shape
            for landmarks in self._result.pose_landmarks:
                for (a, b) in POSE_CONNECTIONS:
                    if a < len(landmarks) and b < len(landmarks):
                        x1 = int(landmarks[a].x * w)
                        y1 = int(landmarks[a].y * h)
                        x2 = int(landmarks[b].x * w)
                        y2 = int(landmarks[b].y * h)
                        cv2.line(img, (x1, y1), (x2, y2), (200, 200, 200), 2)
                for lm in landmarks:
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    cv2.circle(img, (cx, cy), 4, (0, 255, 0), cv2.FILLED)

        return img

    def findPosition(self, img, draw=True, bboxWithHands=False):
        self.lmList = []
        self.bboxInfo = {}

        if self._result and self._result.pose_landmarks:
            h, w, _ = img.shape
            landmarks = self._result.pose_landmarks[0]

            for lm in landmarks:
                cx, cy, cz = int(lm.x * w), int(lm.y * h), int(lm.z * w)
                self.lmList.append([cx, cy, cz])

            if len(self.lmList) > 29:
                ad = abs(self.lmList[12][0] - self.lmList[11][0]) // 2
                x1 = self.lmList[12][0] - ad
                x2 = self.lmList[11][0] + ad
                y1 = self.lmList[1][1]
                y2 = self.lmList[29][1]
                bbox = (x1, y1, x2 - x1, y2 - y1)
                cx_box = bbox[0] + bbox[2] // 2
                cy_box = bbox[1] + bbox[3] // 2
                self.bboxInfo = {"bbox": bbox, "center": (cx_box, cy_box)}

                if draw:
                    cv2.rectangle(img, (bbox[0], bbox[1]),
                                  (bbox[0] + bbox[2], bbox[1] + bbox[3]),
                                  (255, 0, 255), 3)

        return self.lmList, self.bboxInfo

    def findAngle(self, p1, p2, p3, img=None, color=(0, 0, 255), scale=10):
        x1, y1 = p1
        x2, y2 = p2
        x3, y3 = p3

        angle = math.degrees(
            math.atan2(y3 - y2, x3 - x2) - math.atan2(y1 - y2, x1 - x2)
        )
        if angle < 0:
            angle += 360

        if img is not None:
            cv2.line(img, (x1, y1), (x2, y2), color, max(1, scale // 2))
            cv2.line(img, (x3, y3), (x2, y2), color, max(1, scale // 2))
            cv2.circle(img, (x1, y1), scale, color, cv2.FILLED)
            cv2.circle(img, (x2, y2), scale, color, cv2.FILLED)
            cv2.circle(img, (x3, y3), scale, color, cv2.FILLED)
            cv2.putText(img, str(int(angle)), (x2 - 50, y2 + 50),
                        cv2.FONT_HERSHEY_PLAIN, 2, (0, 255, 255), 2)

        return angle, img
