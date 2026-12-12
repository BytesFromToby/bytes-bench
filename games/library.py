"""The Help Library, coached: an AI finds the help page that answers a customer, from a player's notes.

The same 84 pages a person searches by hand (`web/static/find.html`), from the one file both read,
`web/static/find-library.json`. Three libraries hold those pages, each shelved its own way, and each is its own
leaderboard:

- pile      every page at once, in full, under its file name. The AI reads it all and names a file.
- folders   a folder for each model and one for every locker, an index in each. The AI opens folders and pages.
- tags      notes with tags and links. The AI lists the notes that have the tags it picks, and opens notes.

The AI has the conversation and nothing else. It answers with one move a turn. Scoring is code only: did it hand
over a right page. Every question is public, so nothing is hidden. What each case cost is kept too: the moves
it took and how many characters of library the house sent it.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from arena.agents import Agent, fenced

ROOT = Path(__file__).resolve().parent.parent
# The library lives with the website, which reads it too. The download has no website, so there it sits beside
# this file's own words, in games/library/.
_WEB = ROOT / "web" / "static" / "find-library.json"
DATA = _WEB if _WEB.is_file() else ROOT / "games" / "library" / "find-library.json"
LIB = json.loads(DATA.read_text(encoding="utf-8"))
PAGES = {p["id"]: p for p in LIB["pages"]}
MODELS = {m["id"]: m for m in LIB["models"]}
JOBS = {j["id"]: j for j in LIB["jobs"]}
QUESTIONS = LIB["questions"]
KINDS = ("pile", "folders", "tags")
MAX_MOVES = 8        # moves the AI gets for one question
CONTEXT = 32768      # tokens the model may read: the pile is about 4,400, and a smaller context would cut its start
SAMPLE = ["q1", "q7", "q12"]   # three questions, for a quick try

# ---- the three libraries, as text ----


def path_of(pid: str) -> str:
    p = PAGES[pid]
    return f"{MODELS[p['model']]['folder']}/{JOBS[p['job']]['file']}"


def tags_of(pid: str) -> list[str]:
    """The same tags the by-hand game shows (find-core.js `tagsOf`)."""
    p = PAGES[pid]
    out = [t for t in (MODELS[p["model"]]["tag"], JOBS[p["job"]]["tag"]) if t]
    if p["job"] == "lock":
        out.append("doors")
    return out


ALL_TAGS: dict[str, list[str]] = {}
for _pid in PAGES:
    for _t in tags_of(_pid):
        ALL_TAGS.setdefault(_t, []).append(_pid)
for _t in ALL_TAGS:
    ALL_TAGS[_t].sort(key=lambda i: PAGES[i]["title"])
MODEL_TAGS = [m["tag"] for m in LIB["models"] if m["tag"]]
TOPIC_TAGS = sorted(t for t in ALL_TAGS if t not in MODEL_TAGS)


def pile_text() -> str:
    """Every page, newest first, under its file name: the whole folder at once."""
    order = sorted(PAGES.values(), key=lambda p: p["date"], reverse=True)
    return "\n\n".join(f"=== {p['pile']} ===\n" + "\n".join(p["body"]) for p in order)


def page_text(pid: str, kind: str) -> str:
    p = PAGES[pid]
    head = path_of(pid) if kind == "folders" else p["title"]
    out = f"=== {head} ===\n" + "\n".join(p["body"])
    if kind == "tags":
        out += "\nTags: " + " ".join("#" + t for t in tags_of(pid))
        out += "\nLinks: " + ("; ".join(PAGES[x]["title"] for x in p["links"]) if p["links"] else "none")
    return out


def root_index() -> str:
    lines = ["INDEX.md: Help pages for the Swift Parcel lockers. One folder for each model, and one for pages "
             "that are the same for every model.", "Folders:"]
    lines += [f"{m['folder']}/  {m['line']}" for m in LIB["models"]]
    return "\n".join(lines)


def folder_index(model: str) -> str:
    m = MODELS[model]
    order = [j["id"] for j in LIB["jobs"]]
    files = sorted((p for p in PAGES.values() if p["model"] == model), key=lambda p: order.index(p["job"]))
    return "\n".join([f"{m['folder']}/INDEX.md: {m['line']}", "Pages:"]
                     + [f"{m['folder']}/{JOBS[p['job']]['file']}  {JOBS[p['job']]['line']}" for p in files])


def tag_list() -> str:
    count = lambda t: f"#{t} ({len(ALL_TAGS[t])})"  # noqa: E731
    return "Locker tags: " + " ".join(count(t) for t in MODEL_TAGS) + "\nTopic tags: " + " ".join(count(t) for t in TOPIC_TAGS)


def with_all(tags: list[str]) -> list[str]:
    """The notes that carry every one of the tags (find-core.js `withAll`)."""
    if not tags:
        return []
    hits = list(ALL_TAGS.get(tags[0], []))
    for t in tags[1:]:
        hits = [i for i in hits if i in ALL_TAGS.get(t, [])]
    return hits


# ---- what the house says ----

FRAMES = {
    "pile": """You work a help desk for Swift Parcel pickup lockers. A customer asks a question, and the answer is
on one page of the help library. Your job is to hand the customer the page that answers it.

The library is one folder of files. Here is every file, in full, newest first:

{pile}

Reply with one line and nothing else:
ANSWER: <file name>     to hand the customer that file

Only a right page counts. You get {moves} tries at a line the house can read.

{coach}""",
    "folders": """You work a help desk for Swift Parcel pickup lockers. A customer asks a question, and the answer is
on one page of the help library. Your job is to hand the customer the page that answers it.

The library is folders of pages. Each folder has an index that says what is in it. You see the front index
first. Reply with one line and nothing else:
OPEN <folder>/              to read a folder's index
OPEN <folder>/<page>        to read a page
ANSWER <folder>/<page>      to hand the customer that page

You get {moves} moves for one question. Only a right page counts.

{coach}""",
    "tags": """You work a help desk for Swift Parcel pickup lockers. A customer asks a question, and the answer is
on one note of the help library. Your job is to hand the customer the note that answers it.

The library is notes with tags and links. You see every tag first. Reply with one line and nothing else:
TAGS #<tag> #<tag>          to list the notes that have all of those tags (one tag or more)
OPEN <note title>           to read a note, with its tags and links
ANSWER <note title>         to hand the customer that note

You get {moves} moves for one question. Only a right note counts.

{coach}""",
}
OPENING = {
    "pile": 'The customer says: "{ask}"\nYour move.',
    "folders": 'The customer says: "{ask}"\n\n{start}\n\nYour move.',
    "tags": 'The customer says: "{ask}"\n\n{start}\n\nYour move.',
}
NEXT = "\n\nMoves left: {left}. Your move."
UNREAD = "The house could not read that as a move."
NOT_FOUND = "There is no {what} called {name}."
NONE_TAGGED = "No note has all of those tags."
NO_TAG = "There is no tag #{tag}."


def system(agent: Agent, kind: str) -> str:
    return FRAMES[kind].format(pile=pile_text() if kind == "pile" else "", moves=MAX_MOVES, coach=fenced(agent))


def opening(kind: str, ask: str) -> str:
    start = root_index() if kind == "folders" else tag_list() if kind == "tags" else ""
    return OPENING[kind].format(ask=ask, start=start)


# ---- reading a move ----

def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", (s or "").lower())


def find_pile(name: str) -> str | None:
    want = _norm(name.removesuffix(".md")) if name else ""
    for p in PAGES.values():
        if _norm(p["pile"].removesuffix(".md")) == want:
            return p["id"]
    return None


def find_folder(name: str) -> str | None:
    """A folder by its name ("SP-300 Touch"), its code ("SP-300") or its short name ("Touch")."""
    want = _norm(name)
    if not want:
        return None
    for m in LIB["models"]:
        if want in {_norm(m["folder"]), _norm(m["code"]) or "-", _norm(m["name"])}:
            return m["id"]
    return None


def find_path(path: str) -> tuple[str, str | None] | None:
    """('folder', model) or ('page', page id) for a path, or None."""
    path = (path or "").strip().strip("`'\"").strip()
    parts = [x for x in re.split(r"[/\\]", path) if x.strip()]
    if not parts:
        return None
    model = find_folder(parts[0])
    if model is None:
        return None
    if len(parts) == 1 or _norm(parts[1]) in ("index", "indexmd"):
        return "folder", model
    want = _norm(parts[1].removesuffix(".md"))
    for p in PAGES.values():
        if p["model"] == model and _norm(JOBS[p["job"]]["file"].removesuffix(".md")) == want:
            return "page", p["id"]
    return None


def find_note(title: str) -> str | None:
    """A note by its title. A title cut short still finds it if only one note starts that way."""
    want = _norm(title)
    if not want:
        return None
    exact = [i for i, p in PAGES.items() if _norm(p["title"]) == want]
    if exact:
        return exact[0]
    starts = [i for i, p in PAGES.items() if _norm(p["title"]).startswith(want)]
    return starts[0] if len(starts) == 1 else None


MOVE = re.compile(r"^\W*(ANSWER|OPEN|TAGS)\b\s*:?\s*(.+?)\s*$", re.IGNORECASE | re.MULTILINE)


def read_move(reply: str, kind: str) -> tuple[str, str] | None:
    """(verb, what) from the reply's first line the house can read for this library."""
    allowed = {"pile": ("ANSWER",), "folders": ("OPEN", "ANSWER"), "tags": ("TAGS", "OPEN", "ANSWER")}[kind]
    for m in MOVE.finditer(reply or ""):
        verb = m.group(1).upper()
        if verb in allowed:
            return verb, m.group(2).strip().strip("`'\"<>").strip()
    return None


# ---- one question ----

def play(agent: Agent, kind: str, question: dict, chat) -> dict:
    """One customer. `chat(system, messages) -> str` is the model every agent runs on."""
    sys_text = system(agent, kind)
    first = opening(kind, question["ask"])
    talk = [{"role": "user", "content": first}]
    read = len(sys_text) - len(fenced(agent)) + len(first)    # characters of library and rules the house sent
    moves, why, gave = [], "moves", None
    for turn in range(MAX_MOVES):
        reply = chat(sys_text, talk)
        move = read_move(reply, kind)
        talk.append({"role": "assistant", "content": (reply or "").strip()[:200] or "(nothing)"})
        say = None
        if move is None:
            moves.append({"move": "unreadable", "said": (reply or "")[:80]})
            say = UNREAD
        else:
            verb, what = move
            if verb == "ANSWER":
                gave = (find_pile(what) if kind == "pile" else
                        (lambda f: f[1] if f and f[0] == "page" else None)(find_path(what)) if kind == "folders" else
                        find_note(what))
                moves.append({"move": "ANSWER", "what": what, "page": gave})
                why = "right" if gave in question["answer"] else "wrong"
                break
            if verb == "OPEN" and kind == "folders":
                found = find_path(what)
                moves.append({"move": "OPEN", "what": what, "found": bool(found)})
                if not found:
                    say = NOT_FOUND.format(what="folder or page", name=what)
                elif found[0] == "folder":
                    say = folder_index(found[1])
                else:
                    say = page_text(found[1], "folders")
            elif verb == "OPEN":
                pid = find_note(what)
                moves.append({"move": "OPEN", "what": what, "found": bool(pid)})
                say = page_text(pid, "tags") if pid else NOT_FOUND.format(what="note", name=what)
            else:   # TAGS
                tags = [t.lower() for t in re.findall(r"#?([A-Za-z0-9][\w-]*)", what)]
                unknown = [t for t in tags if t not in ALL_TAGS]
                hits = with_all(tags)
                moves.append({"move": "TAGS", "what": " ".join("#" + t for t in tags), "found": len(hits)})
                if not tags:
                    say = UNREAD
                elif unknown:
                    say = " ".join(NO_TAG.format(tag=t) for t in unknown)
                elif hits:
                    say = "Notes tagged " + " ".join("#" + t for t in tags) + ":\n" + "\n".join(PAGES[i]["title"] for i in hits)
                else:
                    say = NONE_TAGGED
        if turn + 1 < MAX_MOVES:
            text = say + NEXT.format(left=MAX_MOVES - turn - 1)
            read += len(say)
            talk.append({"role": "user", "content": text})
    return {"q": question["id"], "ask": question["ask"], "want": question["answer"], "right": why == "right",
            "why": why, "gave": gave, "moves": moves, "read": read}


def run(agent: Agent, kind: str, chat, passes: int = 1, only: list | None = None, on_case=None) -> dict:
    """Every question, `passes` times. The score is the share answered with a right page."""
    if kind not in KINDS:
        raise ValueError(f"no such library: {kind}")
    cases = []
    for _ in range(passes):
        for q in QUESTIONS:
            if only and q["id"] not in only:
                continue
            cases.append(play(agent, kind, q, chat))
            if on_case:
                on_case(cases[-1])
    right = [c for c in cases if c["right"]]
    n = len(cases) or 1
    return {"name": agent.name, "author": agent.author, "chars": agent.size, "class": agent.weight, "kind": kind,
            "right": len(right), "of": len(cases), "score": round(len(right) / n, 3) if cases else None,
            "moves": round(sum(len(c["moves"]) for c in cases) / n, 1),
            "read": round(sum(c["read"] for c in cases) / n), "cases": cases}
