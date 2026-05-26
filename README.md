# Jarvis (v1)

Production-oriented, interruptible voice assistant named **Jarvis**.

## 1) System architecture

- **Audio Input Layer** (`jarvis/audio/io.py`)
  - Always-on microphone stream.
  - Captures utterances to WAV.
  - Detects interruption energy while TTS is playing.
- **Wake + Intent Layer** (`jarvis/commands/router.py`)
  - Wake word gate: `Hello Jarvis`.
  - System command override path: `pause`, `resume`, `stop`, `new`, `exit`.
  - Command vs AI classifier.
- **Command Execution Layer** (`jarvis/commands/executor.py`)
  - Handles open/search/launch style OS and browser actions.
- **AI Layer** (`jarvis/ai/llm.py`)
  - Local Ollama chat by default.
- **Response Layer** (`jarvis/audio/tts.py`)
  - Low-latency TTS playback with mid-speech stop.
- **Orchestrator** (`jarvis/main.py`)
  - State machine + memory + lifecycle.

## 2) Flow

1. Jarvis runs in standby mode and listens.
2. On wake phrase `Hello Jarvis`, it enters active state.
3. User utterance is transcribed with Whisper.
4. Router checks strict system command overrides.
5. Non-system intent routed to Command Executor or AI.
6. TTS speaks response while interruption watcher listens.
7. If user speaks during response, Jarvis stops output immediately.
8. After fulfillment, Jarvis returns to standby.

## 3) Setup

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -e .
```

Install Ollama + model:

```bash
ollama pull llama3.1:8b
ollama serve
```

Run Jarvis:

```bash
jarvis
```

## 4) Dependencies

- `faster-whisper` (speech-to-text)
- `sounddevice`, `numpy` (real-time audio)
- `pyttsx3` (TTS)
- `httpx` (Ollama API)
- `rapidfuzz` (wake/intents)
- `pydantic` (config)

## 5) Platform-specific notes

### Windows
- Package with NSSM or Task Scheduler for startup.
- Register `jarvis` as startup task with highest privileges needed for app-launch commands.
- Ensure default Bluetooth headset profile is set for both microphone and playback.

### Android
- Recommended stack: Kotlin foreground service + notification + Python backend via Chaquopy or remote API bridge.
- Keep persistent mic access with foreground service.
- Route Bluetooth SCO audio for headset mic/output.

## 6) Security and privacy

- Local inference by default through Ollama.
- Optional cloud fallback can be added behind explicit opt-in.
- Do not log sensitive transcripts in production.

## 7) Roadmap

- VAD-based wake model instead of fuzzy text matching.
- Native Android app module with on-device whisper.cpp.
- Better OS command adapters (Windows/Android abstraction).
- Streaming STT + streaming TTS for lower latency.
- Encrypted memory store + policy controls.
