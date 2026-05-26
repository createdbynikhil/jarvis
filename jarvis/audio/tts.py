from __future__ import annotations

import threading

import pyttsx3


class TTSEngine:
    def __init__(self, rate: int = 190):
        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", rate)
        self._lock = threading.Lock()

    def speak_interruptible(self, text: str, interrupt_event: threading.Event) -> None:
        with self._lock:
            self.engine.stop()

            def on_word(_name, _location, _length):
                if interrupt_event.is_set():
                    self.engine.stop()

            token = self.engine.connect("started-word", on_word)
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            finally:
                self.engine.disconnect(token)

    def stop(self) -> None:
        with self._lock:
            self.engine.stop()
