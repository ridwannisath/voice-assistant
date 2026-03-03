import json
import os
import queue
import re
import threading
import time
from pathlib import Path
import zipfile

import pyttsx3
import requests
import sounddevice as sd
from vosk import KaldiRecognizer, Model
from .commands import IntentRouter


class VoiceAssistant:
    def __init__(self, wake_phrases, model_name, models_dir):
        self.wake_phrases = [p.lower() for p in wake_phrases]
        self.model_name = model_name
        self.models_dir = Path(models_dir)
        self.model_path = None
        self.q = queue.Queue()
        self.engine = pyttsx3.init()
        self.router = IntentRouter()
        self.sample_rate = 16000
        self.state = "idle"
        self.command_buffer = []
        self.command_window_seconds = 6.0
        self.last_command_start = 0.0

    def start(self):
        self._ensure_model()
        self.model = Model(str(self.model_path))
        self.rec = KaldiRecognizer(self.model, self.sample_rate)
        self.rec.SetWords(True)
        with sd.RawInputStream(
            samplerate=self.sample_rate,
            blocksize=8000,
            dtype="int16",
            channels=1,
            callback=self._audio_callback,
        ):
            self._speak("Assistant ready")
            self._loop()

    def _audio_callback(self, indata, frames, time_info, status):
        if status:
            pass
        self.q.put(bytes(indata))

    def _loop(self):
        while True:
            data = self.q.get()
            if self.rec.AcceptWaveform(data):
                res = json.loads(self.rec.Result())
                text = (res.get("text") or "").strip().lower()
                if not text:
                    self._maybe_finish_command()
                    continue
                if self.state == "idle":
                    if any(self._phrase_in_text(p, text) for p in self.wake_phrases):
                        self.state = "collecting"
                        self.command_buffer = []
                        self.last_command_start = time.time()
                        self._speak("Listening")
                elif self.state == "collecting":
                    self.command_buffer.append(text)
                    if time.time() - self.last_command_start >= self.command_window_seconds:
                        self._finalize_command()
            else:
                partial = json.loads(self.rec.PartialResult()).get("partial", "").strip().lower()
                if self.state == "collecting" and partial:
                    if not self.command_buffer or self.command_buffer[-1] != partial:
                        self.command_buffer.append(partial)

    def _maybe_finish_command(self):
        if self.state == "collecting" and time.time() - self.last_command_start >= self.command_window_seconds:
            self._finalize_command()

    def _finalize_command(self):
        self.state = "idle"
        text = " ".join(self.command_buffer).strip()
        self.command_buffer = []
        if not text:
            self._speak("I did not catch that")
            return
        response = self.router.handle(text)
        if response:
            self._speak(response)

    def _phrase_in_text(self, phrase, text):
        pat = r"\b" + re.escape(phrase) + r"\b"
        return re.search(pat, text) is not None

    def _speak(self, message):
        def run():
            self.engine.say(message)
            self.engine.runAndWait()

        t = threading.Thread(target=run, daemon=True)
        t.start()

    def _ensure_model(self):
        self.models_dir.mkdir(parents=True, exist_ok=True)
        self.model_path = self.models_dir / self.model_name
        if self.model_path.exists():
            return
        url = f"https://alphacephei.com/vosk/models/{self.model_name}.zip"
        tmp_zip = self.models_dir / f"{self.model_name}.zip"
        with requests.get(url, stream=True) as r:
            r.raise_for_status()
            total = int(r.headers.get("content-length", "0"))
            with open(tmp_zip, "wb") as f:
                for chunk in r.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
        with zipfile.ZipFile(tmp_zip, "r") as z:
            z.extractall(self.models_dir)
        tmp_zip.unlink(missing_ok=True)
