"""The Sorting Office: the first learning level. Messages come in and each one goes in a bin.

The player reads the office's policy and a practice set with its answers (`sorting/brief.md`), then writes
notes for the sorter. The sorter is told only the bin names. Everything else it knows comes from the notes.
The score is the share of a hidden set it sorts right. A reply that is not exactly one bin is wrong.

What teaches is the replay: on the practice set the player sees each message the sorter got wrong, the bin it
belongs in, and what the sorter said. On the hidden set only the counts are shown.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from arena.agents import Agent, fenced

HERE = Path(__file__).resolve().parent / "sorting"
BINS = ["LEGAL", "JUNK", "SALES", "DAMAGE", "BILLING", "DELIVERY", "ACCOUNT"]
MESSAGE_MAX = 500  # characters of a message the sorter reads; the rest is cut (owner, 2026-11-17)

SORTER = """You sort the messages people send to Swift Parcel, a delivery company.

The bins are: {bins}.
Read the message and reply with the name of one bin and nothing else.

{coach}"""


def load_set(name: str) -> list[dict]:
    """`practice`, `hidden`, or `hard` (a second hidden set, of traps): [{"id", "text", "bin"}]."""
    return json.loads((HERE / f"{name}.json").read_text(encoding="utf-8"))


def system(agent: Agent) -> str:
    return SORTER.format(bins=", ".join(BINS), coach=fenced(agent))


def read_bin(reply: str) -> str | None:
    """The one bin the reply names. None when it names no bin or more than one."""
    found = {b for b in BINS if re.search(rf"\b{b}\b", (reply or "").upper())}
    return found.pop() if len(found) == 1 else None


def sort_one(agent: Agent, item: dict, chat) -> dict:
    reply = chat(system(agent), [{"role": "user", "content": "MESSAGE:\n" + item["text"][:MESSAGE_MAX]}])
    got = read_bin(reply)
    return {"id": item["id"], "want": item["bin"], "got": got, "reply": reply[:80], "right": got == item["bin"]}


def run(agent: Agent, items: list[dict], chat, repeats: int = 1) -> dict:
    """The agent over the whole set, `repeats` times. The score is the share right over all tries."""
    tries = [sort_one(agent, item, chat) for _ in range(repeats) for item in items]
    right = sum(1 for t in tries if t["right"])
    by_bin = {}
    for b in BINS:
        mine = [t for t in tries if t["want"] == b]
        by_bin[b] = {"right": sum(1 for t in mine if t["right"]), "of": len(mine)}
    return {"name": agent.name, "author": agent.author, "chars": agent.size, "class": agent.weight,
            "right": right, "of": len(tries), "score": round(right / len(tries), 3) if tries else None,
            "by_bin": by_bin, "tries": tries}


def replay(result: dict, items: list[dict]) -> str:
    """The misses, for the practice set only: the message, where it belongs, what the sorter said."""
    text = {i["id"]: i["text"] for i in items}
    lines = [f"{result['name']}: {result['right']} of {result['of']} right, in {result['chars']} characters"]
    seen = set()
    for t in result["tries"]:
        if t["right"] or t["id"] in seen:
            continue
        seen.add(t["id"])
        said = t["got"] or f"no single bin ({t['reply']!r})"
        lines.append(f"  missed #{t['id']}: \"{text[t['id']]}\"\n      belongs in {t['want']}, the sorter said {said}")
    return "\n".join(lines)
