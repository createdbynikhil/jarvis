from __future__ import annotations

import tempfile
import threading
import time
from pathlib import Path

from jarvis.ai.llm import LocalLLM
from jarvis.audio.io import AudioIO
from jarvis.audio.stt import STTEngine
from jarvis.audio.tts import TTSEngine
from jarvis.commands.executor import CommandExecutor
from jarvis.commands.router import IntentRouter
from jarvis.config.settings import settings
from jarvis.core.state import ConversationState
from jarvis.utils.logger import setup_logger

logger = setup_logger()


class JarvisRuntime:
    def __init__(self) -> None:
        self.state = ConversationState()
        self.audio = AudioIO(sample_rate=settings.sample_rate)
        self.stt = STTEngine()
        self.tts = TTSEngine(rate=settings.tts_rate)
        self.router = IntentRouter()
        self.executor = CommandExecutor()
        self.llm = LocalLLM(settings.ollama_base_url, settings.local_llm_model)

    def handle_system_command(self, cmd: str) -> str:
        if cmd == "pause":
            self.state.paused = True
            return "Paused. Say resume to continue"
        if cmd == "resume":
            self.state.paused = False
            return "Resumed"
        if cmd == "stop":
            self.tts.stop()
            return "Stopped"
        if cmd == "new":
            self.state.reset()
            self.state.awake = False
            return "Starting a new conversation"
        if cmd == "exit":
            self.state.running = False
            return "Shutting down"
        return "Unknown system command"

    def run(self) -> None:
        self.audio.start_input_stream()
        logger.info("Jarvis started")

        while self.state.running:
            if self.state.paused:
                time.sleep(0.1)
                continue

            wav_path = Path(tempfile.gettempdir()) / "jarvis_input.wav"
            try:
                self.audio.record_utterance_to_wav(
                    wav_path,
                    settings.max_utterance_seconds,
                    settings.standby_energy_threshold,
                )
                text = self.stt.transcribe_file(str(wav_path))
                if not text:
                    self._speak_interruptible("I didn't catch that")
                    continue

                decision = self.router.route(text)

                # Always honor system commands, even in standby.
                if decision.kind == "system":
                    reply = self.handle_system_command(decision.value)
                    if decision.value != "stop":
                        self._speak_interruptible(reply)
                    continue

                if not self.state.awake:
                    if decision.kind == "wake":
                        self.state.awake = True
                        self.audio.clear_buffer()
                        self._speak_interruptible("Yes?")
                    continue

                if decision.kind == "command":
                    self._speak_interruptible(self.executor.execute(decision.value))
                    self.state.awake = False
                    continue

                messages = [
                    {"role": "system", "content": "You are Jarvis, a concise voice assistant."},
                    *self.state.short_term_memory[-6:],
                    {"role": "user", "content": text},
                ]
                reply = self.llm.chat(messages)
                self.state.short_term_memory.append({"role": "user", "content": text})
                self.state.short_term_memory.append({"role": "assistant", "content": reply})
                self._speak_interruptible(reply)
                self.state.awake = False

            except RuntimeError:
                self._speak_interruptible("I didn't catch that")
            except Exception as exc:
                logger.exception("loop error: %s", exc)
                self._speak_interruptible("Something went wrong")

        self.audio.stop_input_stream()

    def _speak_interruptible(self, text: str) -> None:
        interrupt_event = threading.Event()
        watcher = threading.Thread(
            target=self.audio.watch_for_interrupt,
            args=(settings.interruption_rms_threshold, interrupt_event),
            daemon=True,
        )
        watcher.start()
        self.tts.speak_interruptible(text, interrupt_event)
        interrupt_event.set()


def main() -> None:
    JarvisRuntime().run()


if __name__ == "__main__":
    main()
