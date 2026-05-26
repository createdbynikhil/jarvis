from __future__ import annotations

import subprocess
import webbrowser


class CommandExecutor:
    def execute(self, text: str) -> str:
        query = text.lower()

        if query.startswith("open youtube"):
            webbrowser.open("https://youtube.com")
            return "Opening YouTube"
        if query.startswith("open "):
            target = query.replace("open ", "", 1)
            if "." in target:
                webbrowser.open(f"https://{target}")
            else:
                webbrowser.open(f"https://www.google.com/search?q={target}")
            return f"Opening {target}"
        if query.startswith("search "):
            target = query.replace("search ", "", 1)
            webbrowser.open(f"https://www.google.com/search?q={target}")
            return f"Searching for {target}"
        if "launch chrome" in query:
            subprocess.Popen(["start", "chrome"], shell=True)
            return "Launching Chrome"

        return "Command understood but no handler exists yet"
