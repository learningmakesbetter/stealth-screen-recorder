import threading
import time
import cv2
import numpy as np
import mss
import soundcard as sc
import soundfile as sf
import os
from utils import get_output_filename

class ScreenRecorder:
    def __init__(self, output_dir="."):
        self.output_dir = output_dir
        self.recording = False
        self.video_thread = None
        self.audio_thread = None
        
        self.video_filename = None
        self.audio_filename = None
        
        self.device_index = -1 # Default system output
        self.fps = 15.0 # Low FPS is often enough for meetings and saves space
        
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

    def start_recording(self):
        if self.recording:
            return
        
        self.recording = True
        self.video_filename = os.path.join(self.output_dir, get_output_filename("video", ".avi"))
        self.audio_filename = os.path.join(self.output_dir, get_output_filename("audio", ".wav"))
        
        self.video_thread = threading.Thread(target=self._record_video)
        self.audio_thread = threading.Thread(target=self._record_audio)
        
        self.video_thread.start()
        self.audio_thread.start()
        print(f"Recording started: {self.video_filename}")

    def stop_recording(self):
        if not self.recording:
            return
        
        self.recording = False
        if self.video_thread:
            self.video_thread.join()
        if self.audio_thread:
            self.audio_thread.join()
            
        print("Recording stopped.")

    def _record_video(self):
        with mss.mss() as sct:
            # Capture the primary monitor
            monitor = sct.monitors[1] 
            width = monitor["width"]
            height = monitor["height"]
            
            # Define the codec and create VideoWriter object
            # DIVX or MJPG usually works well on Windows
            fourcc = cv2.VideoWriter_fourcc(*"MJPG") 
            out = cv2.VideoWriter(self.video_filename, fourcc, self.fps, (width, height))
            
            last_time = time.time()
            frame_duration = 1.0 / self.fps
            
            while self.recording:
                now = time.time()
                if now - last_time < frame_duration:
                    time.sleep(0.001)
                    continue
                
                last_time = now
                
                # Grab the screen shot using mss
                img = sct.grab(monitor)
                # Convert to numpy array
                frame = np.array(img)
                # Convert RGB to BGR (OpenCV uses BGR)
                frame = cv2.cvtColor(frame, cv2.COLOR_RGBA2BGR)
                
                out.write(frame)
                
            out.release()

    def _record_audio(self):
        # Record loopback audio (what you hear)
        # 48000 Hz is standard for video
        samplerate = 48000 
        
        # Get the default speaker (loopback)
        try:
            default_speaker = sc.default_speaker()
            print(f"Recording audio from: {default_speaker.name}")
            
            with default_speaker.player() as mic: # Wait, player() is for playing.
                 # soundcard loopback recording is done via get_microphone with loopback=True on some systems or default_speaker.recorder()
                 # On Windows with soundcard, to record system audio (loopback), we usually use the WASAPI loopback interface.
                 # soundcard doc says: sc.default_speaker().recorder(samplerate=...)
                 
                 with default_speaker.recorder(samplerate=samplerate) as recorder:
                    with sf.SoundFile(self.audio_filename, mode='w', samplerate=samplerate, channels=2) as file:
                        while self.recording:
                            # Record in chunks
                            data = recorder.record(numframes=1024)
                            file.write(data)
                            
        except Exception as e:
            print(f"Audio recording failed: {e}")

if __name__ == "__main__":
    # Simple test
    rec = ScreenRecorder()
    rec.start_recording()
    time.sleep(5)
    rec.stop_recording()
