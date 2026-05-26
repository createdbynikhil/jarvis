from __future__ import annotations

from dataclasses import dataclass

SYSTEM_COMMANDS = {"pause", "resume", "stop", "new", "exit"}


@dataclass
class RouteDecision:
    kind: str
    value: str


class IntentRouter:
    def route(self, text: str) -> RouteDecision:
        cleaned = text.strip().lower()

        if cleaned in SYSTEM_COMMANDS:
            return RouteDecision("system", cleaned)

        if cleaned == "hello jarvis":
            return RouteDecision("wake", cleaned)

        if any(
            cmd in cleaned
            for cmd in ["open ", "launch ", "search ", "volume", "increase volume", "decrease volume"]
        ):
            return RouteDecision("command", cleaned)

        return RouteDecision("ai", cleaned)
