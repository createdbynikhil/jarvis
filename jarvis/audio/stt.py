from __future__ import annotations

from faster_whisper import WhisperModel


class STTEngine:
    def __init__(self, model_size: str = "base") -> None:
        self.model = WhisperModel(model_size, device="cpu", compute_type="int8")

    def transcribe_file(self, path: str) -> str:
        segments, _ = self.model.transcribe(path, beam_size=1)
        return " ".join([seg.text for seg in segments]).strip().lower()
