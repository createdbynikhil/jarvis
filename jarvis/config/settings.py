from __future__ import annotations

from pydantic import BaseModel, Field


class Settings(BaseModel):
    wake_word: str = "hello jarvis"
    sample_rate: int = 16000
    frame_ms: int = 30
    standby_energy_threshold: float = 0.012
    max_utterance_seconds: int = 10
    local_llm_model: str = "llama3.1:8b"
    ollama_base_url: str = "http://localhost:11434"
    cloud_fallback_enabled: bool = False
    tts_rate: int = 190
    interruption_rms_threshold: float = Field(default=0.03)


settings = Settings()
