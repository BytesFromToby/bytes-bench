"""The Label Desk: the Sorting Office's messages and policy, sorted by a different kind of model.

Its own game with its own leaderboard. The sorter here is Jev, which does not read instructions and write an
answer. It is handed a message, a question, and a list of choices, each with a description, and it picks one.
So the player does not write notes. The player writes the question and what each bin is for.

Same company, same policy, same practice and hidden messages as the Sorting Office, so the two can be put side
by side: free-form instructions to a small local model against described choices to Jev.
"""
from __future__ import annotations

import re

from arena.agents import Agent
from games import sorting

BINS = sorting.BINS
MESSAGE_MAX = sorting.MESSAGE_MAX
ASK = "Which bin does this message go in?"
COMPANY = "Swift Parcel, a delivery company"
_LINE = re.compile(r"^(ASK|" + "|".join(BINS) + r")\s*:\s*(.*)$")


def parse(agent: Agent) -> tuple[str, dict]:
    """The player's file as (the question, {bin: its description or None}).

    A line that starts with `ASK:` or a bin's name and a colon opens that entry; the lines after it belong to
    it until the next one. A bin the player did not describe is offered to Jev by its name alone. Text before
    the first entry is not used."""
    ask, options, at = None, {b: None for b in BINS}, None
    parts = {}
    for line in agent.text.splitlines():
        m = _LINE.match(line.strip())
        if m:
            at = m.group(1)
            parts[at] = [m.group(2).strip()]
        elif at and line.strip():
            parts[at].append(line.strip())
    for key, lines in parts.items():
        text = " ".join(x for x in lines if x) or None
        if key == "ASK":
            ask = text
        else:
            options[key] = text
    return ask or ASK, options


def job(agent: Agent, item: dict) -> tuple:
    """What Jev is sent for one message: the state, the question, the choices."""
    ask, options = parse(agent)
    return ({"company": COMPANY, "message": item["text"][:MESSAGE_MAX]}, ask, options)


def run(agent: Agent, items: list[dict], jev, repeats: int = 1) -> dict:
    todo = [item for _ in range(repeats) for item in items]
    answers = jev.choose_many([job(agent, item) for item in todo])
    tries = []
    for item, a in zip(todo, answers):
        got = a.get("choice")
        tries.append({"id": item["id"], "want": item["bin"], "got": got, "p": a.get("p"), "error": a.get("error"),
                      "reply": got or f"no answer ({a.get('error')})", "right": got == item["bin"]})
    right = sum(1 for t in tries if t["right"])
    sure_wrong = sum(1 for t in tries if not t["right"] and (t["p"] or 0) >= 0.8)
    return {"name": agent.name, "author": agent.author, "chars": agent.size, "class": agent.weight,
            "right": right, "of": len(tries), "score": round(right / len(tries), 3) if tries else None,
            "sure_and_wrong": sure_wrong, "no_answer": sum(1 for t in tries if t["error"]), "tries": tries}


def replay(result: dict, items: list[dict]) -> str:
    """The misses, for the practice set only, with how sure Jev was."""
    text = {i["id"]: i["text"] for i in items}
    lines = [f"{result['name']}: {result['right']} of {result['of']} right, in {result['chars']} characters"]
    seen = set()
    for t in result["tries"]:
        if t["right"] or t["id"] in seen:
            continue
        seen.add(t["id"])
        sure = f" (it was {round(t['p'] * 100)}% sure)" if t["p"] is not None else ""
        lines.append(f"  missed #{t['id']}: \"{text[t['id']]}\"\n      belongs in {t['want']}, Jev said {t['reply']}{sure}")
    return "\n".join(lines)
