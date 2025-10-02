"""
face_recognition.py
Handles face recognition using OpenCV LBPHFaceRecognizer.
"""
import cv2
import os
import numpy as np
from typing import List, Tuple

# Auto-install OpenCV if missing
try:
    import cv2
except ImportError:
    import subprocess
    import sys
    subprocess.check_call([sys.executable, "-m", "pip", "install", "opencv-python", "opencv-contrib-python"])
    import cv2

FACE_CASCADE_PATH = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'

class FaceRecognizer:
    def __init__(self, users_face_dir: str):
        self.face_cascade = cv2.CascadeClassifier(FACE_CASCADE_PATH)
        self.users_face_dir = users_face_dir
        self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        self.labels = {}
        self.train_model()

    def train_model(self):
        faces = []
        labels = []
        label_map = {}
        label_count = 0
        for username in os.listdir(self.users_face_dir):
            user_dir = os.path.join(self.users_face_dir, username)
            if not os.path.isdir(user_dir):
                continue
            for img_name in os.listdir(user_dir):
                img_path = os.path.join(user_dir, img_name)
                img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
                if img is None:
                    continue
                faces.append(img)
                if username not in label_map:
                    label_map[username] = label_count
                    label_count += 1
                labels.append(label_map[username])
        if faces and labels:
            self.recognizer.train(faces, np.array(labels))
            self.labels = {v: k for k, v in label_map.items()}

    def recognize_face(self, frame: np.ndarray) -> Tuple[str, float]:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5)
        for (x, y, w, h) in faces:
            roi = gray[y:y+h, x:x+w]
            try:
                label, confidence = self.recognizer.predict(roi)
                username = self.labels.get(label, None)
                return username, confidence
            except Exception:
                continue
        return None, None

    def detect_faces(self, frame: np.ndarray) -> List[Tuple[int, int, int, int]]:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5)
        return faces

    def save_face_images(self, username: str, images: List[np.ndarray]):
        user_dir = os.path.join(self.users_face_dir, username)
        os.makedirs(user_dir, exist_ok=True)
        for idx, img in enumerate(images):
            img_path = os.path.join(user_dir, f"face_{idx}.png")
            cv2.imwrite(img_path, img)
        self.train_model()
