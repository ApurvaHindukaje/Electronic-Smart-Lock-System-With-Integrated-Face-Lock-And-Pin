# Project Context: Electronic Smart Lock System

## Project Overview
This project is a Python desktop application simulating an electronic smart lock system.
It integrates PIN and face recognition authentication with multi-user support, an interactive GUI using PyQt5, and real-time feedback.
The AI agent should implement everything automatically, including installing required libraries if missing.

## Goals
- Functional smart lock system with user-selectable authentication methods.
- Multi-user support with separate PINs and face data.
- Retry limits and cooldown after failed attempts.
- Sound feedback on failure.
- GUI with buttons and live webcam feed for face recognition.

## Features

### 1. Authentication Methods
- PIN only: numeric input validated against stored JSON data.
- Face recognition only: use OpenCV LBPHFaceRecognizer.
    - Capture multiple images per user for training.
    - Display rectangle around detected faces in live webcam feed.
- Multi-factor (PIN + Face): both must succeed.

### 2. Retry & Lockout
- Lock out user after 3 failed attempts.
- Cooldown timer (e.g., 10 seconds) before next attempt.

### 3. Multi-user Support
- Each user has a unique PIN and face data.
- Admin account can add or remove users.
- Store user data in JSON for persistence.

### 4. User Interface
- GUI using PyQt5.
- Buttons for login, registration, and admin options.
- Webcam feed displayed in GUI window.

### 5. Face Recognition
- Use OpenCV LBPHFaceRecognizer.
- Train on multiple images per user.
- Show rectangle around detected faces during login.

### 6. Sound Feedback
- Play a beep sound on failed attempts using playsound.

## Tech Stack
- Language: Python 3
- IDE: VS Code
- Libraries (auto-installable by AI):
    - opencv-python, opencv-contrib-python
    - PyQt5
    - playsound
    - json (built-in)
    - os, time, sys (built-in)

## Deliverables
- Full working Python source code.
- Instructions to run in VS Code.
- Demo showing multi-user login, face recognition, PIN login + lockout, sound feedback, and GUI.

## AI Agent Role
- Generate complete Python code with all features above.
- Organize in modular functions/classes.
- Include auto-install code snippet for required packages.
- Make it run with a single command in VS Code.

## Suggested Folder/File Structure

SmartLockProject/
│
├─ README.md                  # Instructions to run the project
├─ context.md                 # Project context for AI coding agent
│
├─ src/
│   ├─ main.py                 # Main entry point
│   ├─ gui.py                  # GUI (PyQt5)
│   ├─ face_recognition.py     # Face recognition logic
│   ├─ pin_auth.py             # PIN validation
│   ├─ user_management.py      # Add/remove users, store data
│   └─ sound.py                # Play beep sound
│
├─ data/
│   ├─ users/                  # Each user folder with images
│   └─ user_data.json          # PINs and user info
│
├─ resources/                  # Optional: GUI assets
│
└─ requirements.txt            # Optional; AI can auto-generate
