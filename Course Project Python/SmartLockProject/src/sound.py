"""
sound.py
Handles sound feedback for the Smart Lock System.
"""

import threading


import threading


import time

_last_beep_time = 0

def play_beep():
    """
    Play a beep sound, but only once per second to avoid annoyance.
    """
    global _last_beep_time
    now = time.time()
    if now - _last_beep_time < 1:
        return
    _last_beep_time = now
    def _beep():
        import winsound
        winsound.Beep(1000, 300)
    threading.Thread(target=_beep, daemon=True).start()
