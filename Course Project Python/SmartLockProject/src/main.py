"""
main.py
Entry point for Smart Lock System. Integrates all modules and launches GUI.
"""
import sys
import os


# Auto-install all required packages robustly
REQUIRED_PACKAGES = [
    "opencv-python",
    "opencv-contrib-python",
    "PyQt5"
]
def install_packages():
    import subprocess
    import sys
    # Ensure pkg_resources is available
    try:
        import pkg_resources
        installed = {pkg.key for pkg in pkg_resources.working_set}
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "setuptools"])
        import pkg_resources
        installed = {pkg.key for pkg in pkg_resources.working_set}
    # Fallback: use pip freeze if pkg_resources fails
    if not installed:
        result = subprocess.run([sys.executable, "-m", "pip", "freeze"], capture_output=True, text=True)
        installed = {line.split('==')[0].lower() for line in result.stdout.splitlines()}
    for package in REQUIRED_PACKAGES:
        pkg_name = package.replace('-', '_').lower()
        if pkg_name not in installed and package.lower() not in installed:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])

try:
    install_packages()
except Exception as e:
    print(f"Error installing packages: {e}")

# Ensure OpenCV is installed before importing gui
try:
    import cv2
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "opencv-python", "opencv-contrib-python"])
    import cv2

from gui import SmartLockGUI

if __name__ == "__main__":
    from PyQt5.QtWidgets import QApplication
    app = QApplication(sys.argv)
    window = SmartLockGUI()
    window.show()
    sys.exit(app.exec_())
