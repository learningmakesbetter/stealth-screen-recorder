import datetime
import os
import platform

def get_output_filename(prefix="rec", ext=".avi"):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    return f"{prefix}_{timestamp}{ext}"

def is_windows():
    return platform.system() == "Windows"
