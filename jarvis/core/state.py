from dataclasses import dataclass, field


@dataclass
class ConversationState:
    paused: bool = False
    awake: bool = False
    running: bool = True
    speaking: bool = False
    short_term_memory: list[dict[str, str]] = field(default_factory=list)

    def reset(self) -> None:
        self.short_term_memory.clear()
