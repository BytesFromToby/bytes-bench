"""TypeSafe's Jev: a model that answers a typed question (here: pick one of a list) and never writes prose.

Remote, and it needs a key. The key is read inside this process (the environment, else the user environment in
the Windows registry) and is never printed, logged, returned, or saved. A failed call keeps the error's class
name only, since an error's text can repeat what was sent.
"""
from __future__ import annotations

import os
from concurrent.futures import ThreadPoolExecutor

KEY_NAME = "TYPESAFE_API_KEY"
MODEL = "jev-latest"


def read_key(environ=None) -> str | None:
    env = os.environ if environ is None else environ
    if env.get(KEY_NAME):
        return env[KEY_NAME]
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            return winreg.QueryValueEx(k, KEY_NAME)[0] or None
    except Exception:
        return None


class NotReady(RuntimeError):
    pass


class Jev:
    """`choose(state, ask, options)` -> {"choice", "p"} or {"error"}. `choose_many` does a list of them at once."""
    name = MODEL

    def __init__(self, client=None, workers: int = 8):
        self.client = client
        self.workers = workers
        self.calls = 0

    def prepare(self) -> None:
        if self.client is not None:
            return
        key = read_key()
        if not key:
            raise NotReady("Jev: no key (TYPESAFE_API_KEY)")
        try:
            from typesafe_sdk import TypeSafeClient
        except ImportError:
            raise NotReady("Jev: typesafe-sdk is not installed (pip install -r requirements.txt)") from None
        self.client = TypeSafeClient(api_key=key)

    def choose(self, state: dict, ask: str, options: dict) -> dict:
        """One question: which of `options` (name -> its description, or None) fits `state`."""
        question = {"type": "choice", "instructions": ask, "criteria": dict(options)}
        try:
            resp = self.client.system_one(state=state, questions={"bin": question}, model=MODEL)
        except Exception as exc:
            return {"error": type(exc).__name__}
        self.calls += 1
        ans = (getattr(resp, "answers", {}) or {}).get("bin")
        choice = getattr(ans, "choice", None)
        probs = getattr(ans, "probabilities", None) or {}
        try:
            p = round(float(probs.get(choice)), 3) if choice in probs else None
        except (TypeError, ValueError):
            p = None
        return {"choice": choice, "p": p} if choice in options else {"error": "no listed choice"}

    def choose_many(self, jobs: list[tuple]) -> list[dict]:
        """`jobs`: [(state, ask, options)], answered in the same order."""
        with ThreadPoolExecutor(self.workers) as pool:
            return list(pool.map(lambda j: self.choose(*j), jobs))
