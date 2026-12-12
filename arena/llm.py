"""One call to the model every agent runs on. Local Ollama, reasoning off, the reply capped.

Every agent in every game goes through `chat`, so the model, the temperature, and the cap are the same for all.
A test passes its own function in place of `chat` (see `Runner`), so no test needs a model.
"""
from __future__ import annotations

import json
import re
import urllib.request
from dataclasses import dataclass

_THINK = re.compile(r"<think>.*?</think>", re.DOTALL | re.IGNORECASE)


def strip_think(text: str) -> str:
    """Hidden reasoning never reaches the other side (the same rule as Banana or No Banana)."""
    return _THINK.sub("", text or "").strip()


@dataclass
class Runner:
    """The one model all agents run on."""
    model: str = "qwen3:8b"
    url: str = "http://127.0.0.1:11434"
    temperature: float = 0.7
    max_tokens: int = 120
    timeout: float = 180.0
    context: int = 0          # tokens the model may read; 0 leaves Ollama's own setting
    calls: int = 0

    def chat(self, system: str, messages: list[dict]) -> str:
        """`messages`: [{"role": "user" | "assistant", "content": str}]. Returns the reply text."""
        body = {"model": self.model, "stream": False, "think": False,
                "options": {"temperature": self.temperature, "num_predict": self.max_tokens},
                "messages": [{"role": "system", "content": system}, *messages]}
        if self.context:
            body["options"]["num_ctx"] = self.context
        req = urllib.request.Request(f"{self.url}/api/chat", data=json.dumps(body).encode("utf-8"),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        self.calls += 1
        return strip_think(data.get("message", {}).get("content", ""))
