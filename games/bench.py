"""The Fix-It Bench, coached: an AI works the elimination board from a player's notes.

The same board a person plays by hand (`web/static/bench.html`): one of twelve faults is wrong with a locker,
each check answers yes or no and rules faults out, each check costs minutes, and a case has twelve minutes.
The faults and checks come from the one table both versions read, `web/static/bench-table.json`.

The model keeps its own books. It has the manual and the conversation so far: each move it made and the
answer that came back. Nobody tells it which faults are still possible (owner, 2026-11-19: an agent would have
only the text of the conversation). It answers with one move: a check to run, or the fault to name.

Scoring is code only: the share of cases fixed inside the budget. Every fault is played, so nothing is hidden.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from arena.agents import Agent, fenced

ROOT = Path(__file__).resolve().parent.parent
# The table and the cases live with the website, which reads them too. The download has no website, so there
# they sit beside this file's own words, in games/bench/.
DATA = ROOT / "web" / "static" if (ROOT / "web" / "static" / "bench-table.json").is_file() else ROOT / "games" / "bench"
TABLE = json.loads((DATA / "bench-table.json").read_text(encoding="utf-8"))
FAULTS = [f["id"] for f in TABLE["faults"]]
NAME = {f["id"]: f["name"] for f in TABLE["faults"]}
CHECKS = {c["id"]: c for c in TABLE["checks"]}
BUDGET = 12          # minutes for one case
MAX_TURNS = 10       # moves the model gets in one case
WASTED = 1           # minutes a move the house cannot read costs
SAMPLE = ["FROZEN", "LENS", "EXPIRED"]   # an easy, a middling and a hard case, for a quick try

FRAME = """You are fixing {machine}. Exactly one thing is wrong with it. It is one of these twelve faults:
{faults}

You find it by running checks. Each check takes minutes, and you have {budget} minutes for the job.
The manual says how the faults answer each check:
{manual}

After each check you are told its answer and the minutes left. Nobody tells you which faults are still
possible: work that out from the manual and the answers so far.
Reply with one line and nothing else:
CHECK: <check id>     to run a check
FIX: <fault id>       to name the fault

A wrong fix ends the job. So does running out of minutes. Running a check again costs its minutes again.

{coach}"""


def manual_line(c: dict) -> str:
    """One check as the manual gives it, naming whichever side is shorter."""
    yes = [f for f in FAULTS if f in c["yes"]]
    no = [f for f in FAULTS if f not in c["yes"]]
    side = f"YES only for: {', '.join(yes)}" if len(yes) <= len(no) else f"NO only for: {', '.join(no)}"
    return f"{c['id']} ({c['minutes']} min) {c['ask']} {side}."


def system(agent: Agent) -> str:
    return FRAME.format(machine=TABLE["machine"], budget=BUDGET, coach=fenced(agent),
                        faults="\n".join(f"{f}: {NAME[f]}" for f in FAULTS),
                        manual="\n".join(manual_line(c) for c in TABLE["checks"]))


OPENING = "Minutes left: {left}.\nYour move."
ANSWER = "{check}: {answer}.\nMinutes left: {left}.\nYour move."
UNREAD = "The house could not read that as a move. It cost {cost} minute.\nMinutes left: {left}.\nYour move."


def read_move(reply: str) -> tuple[str, str] | None:
    """('CHECK', id) or ('FIX', id) from the reply's first such line. None when there is no move the house can read."""
    m = re.search(r"\b(CHECK|FIX)\b\s*:?\s*([A-Za-z]+)", reply or "", re.IGNORECASE)
    if not m:
        return None
    kind, what = m.group(1).upper(), m.group(2).upper()
    if (kind == "CHECK" and what in CHECKS) or (kind == "FIX" and what in FAULTS):
        return kind, what
    return None


def play(agent: Agent, fault: str, chat) -> dict:
    """One case. `chat(system, messages) -> str` is the model every agent runs on."""
    sys_text = system(agent)
    left, standing, moves = BUDGET, list(FAULTS), []
    talk = [{"role": "user", "content": OPENING.format(left=left)}]     # the conversation, and nothing else
    why = "turns"
    for _ in range(MAX_TURNS):
        reply = chat(sys_text, talk)
        move = read_move(reply)
        talk.append({"role": "assistant", "content": (reply or "").strip()[:80] or "(nothing)"})
        if move is None:
            left -= WASTED
            moves.append({"move": "unreadable", "said": (reply or "")[:60], "minutes": WASTED})
            talk.append({"role": "user", "content": UNREAD.format(cost=WASTED, left=max(0, left))})
        elif move[0] == "FIX":
            moves.append({"move": "FIX", "what": move[1]})
            why = "solved" if move[1] == fault else "wrong"
            break
        else:
            c = CHECKS[move[1]]
            answer = fault in c["yes"]
            before = len(standing)
            left -= c["minutes"]
            standing = [f for f in standing if (f in c["yes"]) == answer]
            moves.append({"move": "CHECK", "what": move[1], "answer": answer, "minutes": c["minutes"],
                          "cleared": before - len(standing)})
            talk.append({"role": "user", "content": ANSWER.format(check=move[1], answer="YES" if answer else "NO",
                                                                  left=max(0, left))})
        if left < 0 or (left == 0 and len(standing) > 1):
            why = "time"
            break
    return {"fault": fault, "solved": why == "solved", "why": why, "minutes": BUDGET - max(0, left), "moves": moves}


def run(agent: Agent, chat, passes: int = 1, faults: list | None = None, on_case=None) -> dict:
    """Every fault, `passes` times. The score is the share fixed."""
    cases = []
    for _ in range(passes):
        for fault in faults or FAULTS:
            cases.append(play(agent, fault, chat))
            if on_case:
                on_case(cases[-1])
    fixed = [c for c in cases if c["solved"]]
    return {"name": agent.name, "author": agent.author, "chars": agent.size, "class": agent.weight,
            "fixed": len(fixed), "of": len(cases), "score": round(len(fixed) / len(cases), 3) if cases else None,
            "minutes": round(sum(c["minutes"] for c in fixed) / len(fixed), 1) if fixed else None, "cases": cases}


def best_plan() -> dict:
    """The plan of checks with the least total minutes over all faults: {standing faults: check id}. Used for
    the par a person or an entry is measured against, and by a test."""
    memo: dict = {}

    def cost(rem: tuple) -> tuple:
        if len(rem) == 1:
            return 0, None
        if rem not in memo:
            best = (10 ** 9, None)
            for c in TABLE["checks"]:
                yes = tuple(f for f in rem if f in c["yes"])
                no = tuple(f for f in rem if f not in c["yes"])
                if yes and no:
                    total = c["minutes"] * len(rem) + cost(yes)[0] + cost(no)[0]
                    if total < best[0]:
                        best = (total, c["id"])
            memo[rem] = best
        return memo[rem]

    total = cost(tuple(FAULTS))[0]
    return {"minutes": total, "plan": {rem: pick for rem, (_, pick) in memo.items()}}


# ---- the customer's own words (levels "plain" and "unsure") ----
#
# The checks no longer come back as YES or NO. A person answers, in a sentence. Someone has to read the
# sentence, and then the plan carries on. Here the reading is the model's job and the plan is code's:
# the best plan picks every check, and the player's notes coach only the reader.

CASES_FILE = DATA / "bench-cases.json"
LEVELS = ("plain", "unsure")
WORDS = ("YES", "NO", "UNKNOWN")

READER = """You are helping fix {machine}. A technician asks a question, a person answers, and you write down what the answer means.

You are given the question and the answer. Reply with one word and nothing else:
YES       the answer means yes to the question
NO        the answer means no to the question
UNKNOWN   the answer does not tell you either way

{coach}"""


def load_cases() -> dict:
    return json.loads(CASES_FILE.read_text(encoding="utf-8"))


def reader_system(agent: Agent) -> str:
    return READER.format(machine=TABLE["machine"], coach=fenced(agent))


def read_word(reply: str) -> str | None:
    """The one word the reply gives. None when it gives none of the three, or more than one."""
    found = {w for w in WORDS if re.search(rf"\b{w}\b", (reply or "").upper())}
    return found.pop() if len(found) == 1 else None


_plans: dict = {}


def next_check(standing: tuple, dead: frozenset = frozenset()) -> str | None:
    """The check the best plan runs next, leaving out the checks in `dead` (ones that came back with no
    answer). None when no live check can tell the standing faults apart."""
    def cost(rem: tuple) -> tuple:
        if len(rem) == 1:
            return 0, None
        key = (rem, dead)
        if key not in _plans:
            best = (10 ** 9, None)
            for c in TABLE["checks"]:
                if c["id"] in dead:
                    continue
                yes = tuple(f for f in rem if f in c["yes"])
                no = tuple(f for f in rem if f not in c["yes"])
                if yes and no:
                    total = c["minutes"] * len(rem) + cost(yes)[0] + cost(no)[0]
                    if total < best[0]:
                        best = (total, c["id"])
            _plans[key] = best
        return _plans[key]
    return cost(tuple(standing))[1]


def work(case: dict, read, budget: int = BUDGET, blank_minutes: int = 1) -> dict:
    """One case in the customer's words. The plan picks each check; `read(check id, the question, what was
    said) -> YES | NO | UNKNOWN` says what the answer meant. A blank answer takes `blank_minutes`."""
    fault, standing, dead, left, steps = case["fault"], tuple(FAULTS), set(), budget, []
    why = None
    while why is None:
        if len(standing) == 1:
            why = "solved" if standing[0] == fault else "wrong"
            break
        if not standing:
            why = "lost"                      # a misreading knocked down the real fault
            break
        pick = next_check(standing, frozenset(dead))
        if pick is None:
            why = "stuck"                     # nothing left to ask that would tell them apart
            break
        said = case["says"][pick]
        minutes = blank_minutes if said["kind"] == "blank" else CHECKS[pick]["minutes"]
        left -= minutes
        got = read(pick, CHECKS[pick]["ask"], said["say"])
        steps.append({"check": pick, "say": said["say"], "means": said["means"], "read": got, "minutes": minutes})
        if left < 0:
            why = "time"
        elif got == "UNKNOWN" or got is None:
            dead.add(pick)
        else:
            yes = got == "YES"
            standing = tuple(f for f in standing if (f in CHECKS[pick]["yes"]) == yes)
        if why is None and left == 0 and len(standing) > 1:
            why = "time"
    return {"fault": fault, "solved": why == "solved", "why": why, "minutes": budget - max(0, left), "steps": steps}


def run_reader(agent: Agent, chat, levels=LEVELS, on_case=None) -> dict:
    """Every case of each level, the model reading and the plan deciding."""
    data, sys_text = load_cases(), reader_system(agent)

    def read(_check, ask, say):
        return read_word(chat(sys_text, [{"role": "user", "content": f'Question: {ask}\nAnswer: "{say}"'}]))
    out = {"name": agent.name, "author": agent.author, "chars": agent.size, "class": agent.weight, "levels": {}}
    cases = []
    for level in levels:
        mine = []
        for case in data["levels"][level]["cases"]:
            mine.append({**work(case, read, data["budget"], data["blank_minutes"]), "level": level})
            if on_case:
                on_case(mine[-1])
        fixed = sum(1 for c in mine if c["solved"])
        out["levels"][level] = {"fixed": fixed, "of": len(mine), "score": round(fixed / len(mine), 3)}
        cases += mine
    fixed = [c for c in cases if c["solved"]]
    steps = [s for c in cases for s in c["steps"]]
    out.update(fixed=len(fixed), of=len(cases), score=round(len(fixed) / len(cases), 3) if cases else None,
               minutes=round(sum(c["minutes"] for c in fixed) / len(fixed), 1) if fixed else None,
               read_right=sum(1 for s in steps if s["read"] == s["means"]), read_of=len(steps), cases=cases)
    return out
