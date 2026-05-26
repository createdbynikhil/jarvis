from __future__ import annotations

import queue
import threading
import time
import wave
from pathlib import Path

import numpy as np
import sounddevice as sd


class AudioIO:
    def __init__(self, sample_rate: int = 16000, channels: int = 1):
        self.sample_rate = sample_rate
        self.channels = channels
        self._queue: queue.Queue[np.ndarray] = queue.Queue()
        self._stream: sd.InputStream | None = None
        self._latest_rms: float = 0.0
        self._rms_lock = threading.Lock()

    def start_input_stream(self) -> None:
        def callback(indata, _frames, _time, status):
            if status:
                return
            chunk = indata.copy()
            rms = float(np.sqrt(np.mean(np.square(chunk))))
            with self._rms_lock:
                self._latest_rms = rms
            self._queue.put(chunk)

        self._stream = sd.InputStream(
            samplerate=self.sample_rate,
            channels=self.channels,
            callback=callback,
            dtype="float32",
            blocksize=1024,
        )
        self._stream.start()

    def stop_input_stream(self) -> None:
        if self._stream:
            self._stream.stop()
            self._stream.close()
            self._stream = None

    def read_chunk(self, timeout: float = 0.5) -> np.ndarray | None:
        try:
            return self._queue.get(timeout=timeout)
        except queue.Empty:
            return None

    def clear_buffer(self) -> None:
        while not self._queue.empty():
            try:
                self._queue.get_nowait()
            except queue.Empty:
                break

    def record_utterance_to_wav(
        self,
        destination: Path,
        max_seconds: int,
        silence_threshold: float,
    ) -> Path:
        frames = []
        silent_count = 0
        max_frames = int(self.sample_rate * max_seconds / 1024)

        for _ in range(max_frames):
            chunk = self.read_chunk(timeout=1.0)
            if chunk is None:
                continue
            frames.append(chunk)
            rms = float(np.sqrt(np.mean(np.square(chunk))))
            silent_count = silent_count + 1 if rms < silence_threshold else 0
            if silent_count >= 8 and len(frames) > 10:
                break

        if not frames:
            raise RuntimeError("No speech detected")

        audio = np.concatenate(frames, axis=0)
        audio_int16 = np.int16(np.clip(audio, -1.0, 1.0) * 32767)
        with wave.open(str(destination), "wb") as wf:
            wf.setnchannels(self.channels)
            wf.setsampwidth(2)
            wf.setframerate(self.sample_rate)
            wf.writeframes(audio_int16.tobytes())
        return destination

    def watch_for_interrupt(self, threshold: float, stop_event: threading.Event) -> None:
        while not stop_event.is_set():
            with self._rms_lock:
                rms = self._latest_rms
            if rms >= threshold:
                stop_event.set()
                return
            time.sleep(0.03)
