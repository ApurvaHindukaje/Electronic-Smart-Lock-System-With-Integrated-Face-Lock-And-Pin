"""
pin_auth.py
Handles PIN authentication logic.
"""
from user_management import UserManager

class PinAuthenticator:
    def __init__(self, user_manager: UserManager):
        self.user_manager = user_manager

    def verify_pin(self, username: str, pin: str) -> bool:
        user = self.user_manager.get_user(username)
        if not user:
            return False
        return user['pin'] == pin
