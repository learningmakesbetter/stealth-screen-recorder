import customtkinter as ctk
import pystray
from PIL import Image, ImageDraw
import threading
import keyboard
import sys
import os
from recorder import ScreenRecorder
import time

class StealthRecorderApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- Window Setup ---
        self.title("Screen Recorder")
        self.geometry("400x250")
        self.resizable(False, False)
        
        # Override close button to minimize
        self.protocol("WM_DELETE_WINDOW", self.minimize_to_tray)

        # --- State ---
        self.is_recording = False
        self.recorder = ScreenRecorder(output_dir="recordings")
        
        # --- UI Elements ---
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure((0, 1, 2), weight=1)

        self.status_label = ctk.CTkLabel(self, text="Ready", font=("Arial", 16))
        self.status_label.grid(row=0, column=0, pady=20)

        self.record_btn = ctk.CTkButton(
            self, 
            text="Start Recording (Ctrl+F9)", 
            command=self.toggle_recording,
            fg_color="green",
            hover_color="darkgreen"
        )
        self.record_btn.grid(row=1, column=0, pady=10)
        
        self.info_label = ctk.CTkLabel(self, text="Close window to minimize to tray.\nGlobal Hotkey: Ctrl+F9", text_color="gray")
        self.info_label.grid(row=2, column=0, pady=10)

        # --- System Tray Setup ---
        self.tray_icon = None
        self.tray_thread = None
        
        # --- Hotkeys ---
        keyboard.add_hotkey('ctrl+f9', self.toggle_recording_from_hotkey)

    def toggle_recording(self):
        if not self.is_recording:
            self.start_recording()
        else:
            self.stop_recording()

    def toggle_recording_from_hotkey(self):
        # Hotkeys run in a separate thread, must use after() to update UI in main thread
        print("Hotkey triggered")
        self.after(0, self.toggle_recording)

    def start_recording(self):
        if self.is_recording:
            return
        
        self.is_recording = True
        self.status_label.configure(text="Recording...", text_color="red")
        self.record_btn.configure(text="Stop Recording (Ctrl+F9)", fg_color="red", hover_color="darkred")
        
        # Start recorder in non-blocking way (recorder class handles threads)
        self.recorder.start_recording()
        
        # If we want to automatically hide when recording starts:
        # self.minimize_to_tray() 

    def stop_recording(self):
        if not self.is_recording:
            return
        
        # Stop recorder first (this may take a moment)
        self.recorder.stop_recording()
        
        # Update state and UI
        self.is_recording = False
        self.status_label.configure(text="Saved locally", text_color="#00AA00")  # green color
        self.record_btn.configure(text="Start Recording (Ctrl+F9)", fg_color="#2fa572", hover_color="#106a43")
        
        # Force UI refresh
        self.update_idletasks()
        
        # Reset text after a few seconds
        self.after(2000, lambda: self.status_label.configure(text="Ready", text_color="gray"))

    def create_tray_icon(self):
        # Create an icon image
        image = Image.new('RGB', (64, 64), color = (73, 109, 137))
        d = ImageDraw.Draw(image)
        d.rectangle([16, 16, 48, 48], fill=(255, 255, 255))
        
        menu = pystray.Menu(
            pystray.MenuItem("Show", self.show_window),
            pystray.MenuItem("Exit", self.quit_app)
        )
        
        self.tray_icon = pystray.Icon("StealthRecorder", image, "Screen Recorder", menu)
        self.tray_icon.run()

    def minimize_to_tray(self):
        self.withdraw() # Hide window
        if not self.tray_thread or not self.tray_thread.is_alive():
             self.tray_thread = threading.Thread(target=self.create_tray_icon)
             self.tray_thread.start()

    def show_window(self, icon=None, item=None):
        if self.tray_icon:
            self.tray_icon.stop() # Stop the tray loop to remove icon
        self.after(0, self.deiconify) # Show window (must be on main thread logic ideally, but deiconify is usually safe)

    def quit_app(self, icon=None, item=None):
        if self.tray_icon:
            self.tray_icon.stop()
        self.recorder.stop_recording()
        self.quit()
        sys.exit()

if __name__ == "__main__":
    app = StealthRecorderApp()
    app.mainloop()
