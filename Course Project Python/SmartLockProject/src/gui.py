"""
gui.py
PyQt5 GUI for Smart Lock System.
"""
import sys
import os
import threading
import time

# Auto-install PyQt5 if missing
try:
    from PyQt5.QtWidgets import (QApplication, QWidget, QLabel, QPushButton, QLineEdit, QVBoxLayout, QHBoxLayout, QComboBox, QMessageBox)
    from PyQt5.QtCore import QTimer, Qt
    from PyQt5.QtGui import QPixmap, QImage
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "PyQt5"])
    from PyQt5.QtWidgets import (QApplication, QWidget, QLabel, QPushButton, QLineEdit, QVBoxLayout, QHBoxLayout, QComboBox, QMessageBox)
    from PyQt5.QtCore import QTimer, Qt
    from PyQt5.QtGui import QPixmap, QImage

import cv2
import numpy as np
from user_management import UserManager
from pin_auth import PinAuthenticator
from face_recognition import FaceRecognizer
from sound import play_beep

USERS_FACE_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'users')


class SmartLockGUI(QWidget):
    def failed_pin(self, msg):
        self.failed_attempts += 1
        play_beep()
        self.info_label.setText(f"{msg} Attempt {self.failed_attempts}/3.")
        if self.failed_attempts >= 3:
            self.locked_out = True
            self.info_label.setText("Locked out for 10 seconds.")
            QTimer.singleShot(10000, self.unlock)
            self.failed_attempts = 0

    def unlock(self):
        self.locked_out = False
        self.info_label.setText("You may try again.")

    def failed_face(self):
        play_beep()
        self.info_label.setText("Face does not match.")
    def success(self, msg):
        self.info_label.setText(msg)
        self.failed_attempts = 0
        # Show greeting message after successful login
        if self.current_user:
            greeting = self.get_greeting_message(self.current_user)
            QMessageBox.information(self, "Greeting", greeting)

    def get_greeting_message(self, username):
        from datetime import datetime
        hour = datetime.now().hour
        if hour < 12:
            part = "Good morning"
        elif hour < 18:
            part = "Good afternoon"
        else:
            part = "Good evening"
        return f"{part}, {username}!"
    def handle_register(self):
        username = self.username_input.text().strip()
        pin = self.pin_input.text().strip()
        auth_type = self.auth_type_combo.currentText().replace(" only","").replace("Multi-factor","multi-factor")
        if not username or not pin:
            self.info_label.setText("Enter username and PIN.")
            return
        if self.user_manager.get_user(username):
            self.info_label.setText("User already exists.")
            return
        self.info_label.setText("Capturing face images. Please look at the camera...")
        images = self.capture_face_images()
        if images:
            self.user_manager.add_user(username, pin, auth_type)
            self.face_rec.save_face_images(username, images)
            self.info_label.setText("Registration successful!")
        else:
            self.info_label.setText("Face capture failed.")
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Electronic Smart Lock System")
        self.resize(800, 600)  # Make window larger
        self.user_manager = UserManager()
        self.pin_auth = PinAuthenticator(self.user_manager)
        self.face_rec = FaceRecognizer(USERS_FACE_DIR)
        self.failed_attempts = 0
        self.locked_out = False
        self.cooldown_timer = None
        self.current_user = None
        self.init_ui()
        self.cap = None
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.face_mode = False
        self.captured_images = []

    def init_ui(self):
        import os
        from PyQt5.QtWidgets import QFrame, QGraphicsDropShadowEffect
        from PyQt5.QtGui import QFontDatabase, QFont, QPalette, QColor
        # Load Poppins font
        font_path = os.path.join(os.path.dirname(__file__), '..', '..', 'GUICode', 'fonts', 'poppins', 'Poppins-Regular.ttf')
        QFontDatabase.addApplicationFont(font_path)
        poppins = QFont("Poppins", 15)

        # Soft sky blue background
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor('#e3f2fd'))
        self.setPalette(palette)
        self.setAutoFillBackground(True)

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # White glass panel with blue accent and shadow
        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background: rgba(255,255,255,0.85);
                border-radius: 32px;
                border: 2px solid #90caf9;
            }
        """)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(36)
        shadow.setColor(QColor('#90caf9'))
        shadow.setOffset(0, 10)
        panel.setGraphicsEffect(shadow)
        panel_layout = QVBoxLayout()
        panel_layout.setContentsMargins(56, 56, 56, 56)
        panel_layout.setSpacing(32)

        # Heading
        self.info_label = QLabel("Smart Lock System")
        self.info_label.setAlignment(Qt.AlignCenter)
        self.info_label.setFont(QFont("Poppins", 36, QFont.Bold))
        self.info_label.setStyleSheet("color: #1976d2; margin-bottom: 24px; letter-spacing: 2px;")
        panel_layout.addWidget(self.info_label)

        # Inputs
        input_layout = QHBoxLayout()
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        self.username_input.setFont(poppins)
        self.username_input.setStyleSheet("background: #e3f2fd; color: #1976d2; border: 2px solid #90caf9; border-radius: 18px; font-size: 20px; padding: 14px 22px; font-family: 'Poppins';")
        input_layout.addWidget(self.username_input)

        self.pin_input = QLineEdit()
        self.pin_input.setPlaceholderText("PIN")
        self.pin_input.setEchoMode(QLineEdit.Password)
        self.pin_input.setFont(poppins)
        self.pin_input.setStyleSheet("background: #e3f2fd; color: #1976d2; border: 2px solid #90caf9; border-radius: 18px; font-size: 20px; padding: 14px 22px; font-family: 'Poppins';")
        input_layout.addWidget(self.pin_input)

        self.auth_type_combo = QComboBox()
        self.auth_type_combo.addItems(["PIN only", "Face only", "Multi-factor"])
        self.auth_type_combo.setFont(poppins)
        self.auth_type_combo.setStyleSheet("background: #e3f2fd; color: #1976d2; border: 2px solid #90caf9; border-radius: 18px; font-size: 20px; padding: 14px 22px; font-family: 'Poppins';")
        input_layout.addWidget(self.auth_type_combo)
        panel_layout.addLayout(input_layout)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_style = "background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #90caf9, stop:1 #1976d2); color: #fff; border: none; border-radius: 20px; font-size: 22px; font-family: 'Poppins'; font-weight: bold; padding: 16px 36px; margin: 0 10px;"
        self.login_btn = QPushButton("Login")
        self.login_btn.setFont(QFont("Poppins", 20, QFont.Bold))
        self.login_btn.setStyleSheet(btn_style)
        self.login_btn.clicked.connect(self.handle_login)
        btn_layout.addWidget(self.login_btn)

        self.register_btn = QPushButton("Register")
        self.register_btn.setFont(QFont("Poppins", 20, QFont.Bold))
        self.register_btn.setStyleSheet(btn_style)
        self.register_btn.clicked.connect(self.handle_register)
        btn_layout.addWidget(self.register_btn)

        self.admin_btn = QPushButton("Admin Panel")
        self.admin_btn.setFont(QFont("Poppins", 20, QFont.Bold))
        self.admin_btn.setStyleSheet(btn_style)
        self.admin_btn.clicked.connect(self.open_admin_panel)
        btn_layout.addWidget(self.admin_btn)
        panel_layout.addLayout(btn_layout)

        # Webcam frame
        self.webcam_label = QLabel()
        self.webcam_label.setFixedSize(480, 320)
        self.webcam_label.setStyleSheet("border: 2px solid #90caf9; border-radius: 20px; background: #e3f2fd;")
        panel_layout.addWidget(self.webcam_label, alignment=Qt.AlignCenter)

        panel.setLayout(panel_layout)
        layout.addWidget(panel, alignment=Qt.AlignCenter)
        self.setLayout(layout)

    def handle_login(self):
        if self.locked_out:
            self.info_label.setText("Locked out. Please wait...")
            return
        username = self.username_input.text().strip()
        pin = self.pin_input.text().strip()
        auth_type = self.auth_type_combo.currentText()
        user = self.user_manager.get_user(username)
        if not user:
            self.failed_pin("User not found.")
            return
        if auth_type == "PIN only":
            if self.pin_auth.verify_pin(username, pin):
                self.success("PIN authentication successful!")
            else:
                self.failed_pin("Incorrect PIN.")
        elif auth_type == "Face only":
            self.start_face_auth(username)
        elif auth_type == "Multi-factor":
            if self.pin_auth.verify_pin(username, pin):
                self.start_face_auth(username, multi=True)
            else:
                self.failed_pin("Incorrect PIN.")

    def start_face_auth(self, username, multi=False):
        self.face_mode = True
        self.current_user = username
        self.info_label.setText("Show your face to the camera...")
        self.captured_images = []
        if self.cap is None:
            self.cap = cv2.VideoCapture(0)
        self.timer.start(30)
        self.face_auth_multi = multi

    def update_frame(self):
        if not self.cap:
            self.info_label.setText("Webcam not available.")
            return
        ret, frame = self.cap.read()
        if not ret or frame is None:
            self.info_label.setText("Cannot access webcam.")
            return
        faces = self.face_rec.detect_faces(frame)
        if len(faces) == 0:
            self.info_label.setText("No face detected. Please look at the camera.")
        else:
            self.info_label.setText("Face detected. Authenticating...")
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
        rgb_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_image.shape
        bytes_per_line = ch * w
        qt_image = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
        self.webcam_label.setPixmap(QPixmap.fromImage(qt_image))
        if self.face_mode:
            username, confidence = self.face_rec.recognize_face(frame)
            if username == self.current_user and confidence is not None and confidence < 70:
                self.timer.stop()
                self.cap.release()
                self.cap = None
                self.face_mode = False
                if getattr(self, 'face_auth_multi', False):
                    self.success("Multi-factor authentication successful!")
                else:
                    self.success("Face authentication successful!")
            elif confidence is not None:
                self.failed_face()

    # ...existing code...

    def capture_face_images(self, num_images=5):
        cap = cv2.VideoCapture(0)
        images = []
        count = 0
        start_time = time.time()
        while count < num_images and time.time() - start_time < 15:
            ret, frame = cap.read()
            if not ret:
                continue
            faces = self.face_rec.detect_faces(frame)
            for (x, y, w, h) in faces:
                face_img = cv2.cvtColor(frame[y:y+h, x:x+w], cv2.COLOR_BGR2GRAY)
                images.append(face_img)
                count += 1
                cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
            cv2.imshow("Face Capture", frame)
            cv2.waitKey(500)
        cap.release()
        cv2.destroyAllWindows()
        return images if len(images) == num_images else None

    def open_admin_panel(self):
        username = self.username_input.text().strip()
        pin = self.pin_input.text().strip()
        if not self.user_manager.is_admin(username) or not self.pin_auth.verify_pin(username, pin):
            QMessageBox.warning(self, "Admin Access Denied", "Invalid admin credentials.")
            return
        admin_panel = AdminPanel(self.user_manager, self.face_rec)
        admin_panel.exec_()

from PyQt5.QtWidgets import QInputDialog

class AdminPanel(QMessageBox):
    def __init__(self, user_manager, face_rec):
        super().__init__()
        self.user_manager = user_manager
        self.face_rec = face_rec
        self.setWindowTitle("Admin Panel")
        self.setText("Admin Functions:")
        self.addButton("List Users", QMessageBox.ActionRole)
        self.addButton("Remove User", QMessageBox.ActionRole)
        self.buttonClicked.connect(self.handle_action)

    def handle_action(self, btn):
        if btn.text() == "List Users":
            users = self.user_manager.list_users()
            QMessageBox.information(self, "Users", ", ".join(users))
        elif btn.text() == "Remove User":
            username, ok = QInputDialog.getText(self, "Remove User", "Username:")
            if ok and username:
                if self.user_manager.remove_user(username):
                    QMessageBox.information(self, "Success", f"User {username} removed.")
                else:
                    QMessageBox.warning(self, "Error", "Cannot remove user.")
