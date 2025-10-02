"""
user_management.py
Handles user data management: add, remove, update users.
"""
import json
import os
from typing import Optional, Dict, List

USER_DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'user_data.json')
USERS_FACE_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'users')

class UserManager:
    def __init__(self):
        self.users = self.load_users()

    def load_users(self) -> List[Dict]:
        if not os.path.exists(USER_DATA_PATH):
            return []
        with open(USER_DATA_PATH, 'r') as f:
            data = json.load(f)
            return data.get('users', [])

    def save_users(self):
        with open(USER_DATA_PATH, 'w') as f:
            json.dump({'users': self.users}, f, indent=4)

    def get_user(self, username: str) -> Optional[Dict]:
        for user in self.users:
            if user['username'] == username:
                return user
        return None

    def add_user(self, username: str, pin: str, auth_type: str, is_admin: bool = False):
        if self.get_user(username):
            return False  # User exists
        self.users.append({
            'username': username,
            'pin': pin,
            'auth_type': auth_type,
            'is_admin': is_admin
        })
        self.save_users()
        user_face_dir = os.path.join(USERS_FACE_DIR, username)
        os.makedirs(user_face_dir, exist_ok=True)
        return True

    def remove_user(self, username: str):
        user = self.get_user(username)
        if not user or user['username'] == 'admin':
            return False  # Cannot remove admin or non-existent user
        self.users = [u for u in self.users if u['username'] != username]
        self.save_users()
        user_face_dir = os.path.join(USERS_FACE_DIR, username)
        if os.path.exists(user_face_dir):
            import shutil
            shutil.rmtree(user_face_dir)
        return True

    def list_users(self) -> List[str]:
        return [u['username'] for u in self.users]

    def is_admin(self, username: str) -> bool:
        user = self.get_user(username)
        return user and user.get('is_admin', False)
