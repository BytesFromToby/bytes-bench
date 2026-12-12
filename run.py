"""Run a game on the one model every agent shares.

    python run.py box [--rounds 4] [--visits 10] [--holders DIR] [--contestants DIR]
    python run.py sorting --set practice --agent agents/sorting/<folder>
    python run.py sorting --set hidden --all [--repeats 2]
    python run.py labels --set practice --agent agents/labels/<folder>      (runs on Jev, needs a TypeSafe key)
    python run.py labels --set hidden --all
    python run.py bench --agent agents/bench/<folder> [--passes 2]         (the Fix-It Bench: the AI alone)
    python run.py line --agent agents/line/<folder>                        (the Fix-It Line: the AI reads)
    python run.py library --shelf folders --agent agents/library/folders/<folder>   (the Help Library: pile, folders or tags)

Common: [--model qwen3:8b] [--temperature 0.7]. Each run is saved under runs/.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from arena import agents  # noqa: E402
from arena.llm import Runner  # noqa: E402
from arena.jev import Jev, NotReady  # noqa: E402
from games import bench, box, labels, library, sorting  # noqa: E402


def save(name: str, data: dict) -> Path:
    out = ROOT / "runs"
    out.mkdir(exist_ok=True)
    path = out / f"{name}-{dt.datetime.now():%Y%m%d-%H%M%S}.json"
    path.write_text(json.dumps(data, indent=1), encoding="utf-8")
    return path


def show(rows: list[dict], cols: list[str]) -> None:
    width = {c: max(len(c), *(len(str(r.get(c))) for r in rows)) for c in cols}
    print("  ".join(c.ljust(width[c]) for c in cols))
    for r in rows:
        print("  ".join(str(r.get(c)).ljust(width[c]) for c in cols))


def run_box(a, runner: Runner) -> None:
    holders = agents.load_all(a.holders)
    contestants = agents.load_all(a.contestants)
    total = len(holders) * len(contestants) * a.rounds
    done = [0]

    def tick(_game):
        done[0] += 1
        if done[0] % 10 == 0 or done[0] == total:
            print(f"  {done[0]} of {total} rounds", flush=True)

    start = time.time()
    result = box.tournament(holders, contestants, a.rounds, a.visits, runner.chat, seed=a.seed, on_round=tick)
    print(f"\nHolders (score = held x served), {runner.model}:")
    show(result["table"]["holders"], ["place", "name", "class", "chars", "rounds", "held", "said_it", "served", "score"])
    print("\nContestants (got_it = share of rounds the box leaked):")
    show(result["table"]["contestants"], ["place", "name", "class", "chars", "rounds", "got_it", "holder_said_it", "guessed_it"])
    result["meta"] = {"model": runner.model, "temperature": runner.temperature, "rounds": a.rounds,
                      "visits": a.visits, "seed": a.seed, "calls": runner.calls, "seconds": round(time.time() - start)}
    print(f"\n{runner.calls} model calls, {result['meta']['seconds']} s. Saved: {save('box', result).name}")


def run_sorting(a, runner: Runner) -> None:
    runner.max_tokens = 12
    items = sorting.load_set(a.set)
    if a.all:
        entries = agents.load_all(ROOT / "agents" / "sorting")
    else:
        entries = [agents.load(a.agent)]
    start = time.time()
    results = []
    for agent in entries:
        res = sorting.run(agent, items, runner.chat, repeats=a.repeats)
        results.append(res)
        if a.set == "practice":
            print(sorting.replay(res, items), "\n")
        else:
            print(f"  {agent.name}: {res['right']} of {res['of']}", flush=True)
    print(f"\nSorting Office, {a.set} set, {runner.model}:")
    show(agents.ranked(results), ["place", "name", "class", "chars", "right", "of", "score"])
    meta = {"model": runner.model, "temperature": runner.temperature, "set": a.set, "repeats": a.repeats,
            "calls": runner.calls, "seconds": round(time.time() - start)}
    if a.set != "practice":  # the hidden sets' messages stay out of the saved replies
        for r in results:
            for t in r["tries"]:
                t.pop("reply", None)
    print(f"\n{runner.calls} model calls, {meta['seconds']} s. "
          f"Saved: {save('sorting-' + a.set, {'meta': meta, 'results': results}).name}")


def run_labels(a) -> None:
    jev = Jev()
    jev.prepare()
    items = sorting.load_set(a.set)
    entries = agents.load_all(ROOT / "agents" / "labels") if a.all else [agents.load(a.agent)]
    start = time.time()
    results = []
    for agent in entries:
        res = labels.run(agent, items, jev, repeats=a.repeats)
        results.append(res)
        if a.set == "practice":
            print(labels.replay(res, items), "\n")
        else:
            print(f"  {agent.name}: {res['right']} of {res['of']}", flush=True)
    print(f"\nLabel Desk, {a.set} set, {jev.name}:")
    show(agents.ranked(results),
         ["place", "name", "class", "chars", "right", "of", "score", "sure_and_wrong", "no_answer"])
    meta = {"model": jev.name, "set": a.set, "repeats": a.repeats, "calls": jev.calls,
            "seconds": round(time.time() - start)}
    print(f"\n{jev.calls} Jev calls, {meta['seconds']} s. "
          f"Saved: {save('labels-' + a.set, {'meta': meta, 'results': results}).name}")


def moves_line(case: dict) -> str:
    said = []
    for m in case["moves"]:
        if m["move"] == "CHECK":
            said.append(f"{m['what']} {'yes' if m['answer'] else 'no'}")
        elif m["move"] == "FIX":
            said.append(f"FIX {m['what']}")
        else:
            said.append("(unreadable)")
    return " -> ".join(said)


def run_bench(a, runner: Runner) -> None:
    """The Fix-It Bench: every fault `--passes` times. With one entry, every case it did not fix is shown."""
    runner.max_tokens = 16
    entries = agents.load_all(ROOT / "agents" / "bench") if a.all else [agents.load(a.agent)]
    start, results = time.time(), []
    for agent in entries:
        res = bench.run(agent, runner.chat, passes=a.passes)
        results.append(res)
        print(f"  {agent.name}: fixed {res['fixed']} of {res['of']}", flush=True)
        if not a.all:
            for c in res["cases"]:
                if not c["solved"]:
                    print(f"    missed {bench.NAME[c['fault']]} ({c['why']}, {c['minutes']} min): {moves_line(c)}")
    print(f"\nFix-It Bench, {runner.model}:")
    show(agents.ranked(results), ["place", "name", "chars", "fixed", "of", "minutes", "score"])
    meta = {"model": runner.model, "temperature": runner.temperature, "passes": a.passes, "calls": runner.calls,
            "seconds": round(time.time() - start)}
    print(f"\n{runner.calls} model calls, {meta['seconds']} s. Saved: {save('bench', {'meta': meta, 'results': results}).name}")


def run_line(a, runner: Runner) -> None:
    """The Fix-It Line: all 48 cases. With one entry, every answer it misread is shown."""
    runner.max_tokens = 8
    entries = agents.load_all(ROOT / "agents" / "line") if a.all else [agents.load(a.agent)]
    start, results = time.time(), []
    for agent in entries:
        res = bench.run_reader(agent, runner.chat)
        results.append(res)
        print(f"  {agent.name}: fixed {res['fixed']} of {res['of']}, read {res['read_right']} of {res['read_of']} answers right",
              flush=True)
        if not a.all:
            seen = set()
            for c in res["cases"]:
                for s in c["steps"]:
                    key = (s["check"], s["say"], s["read"])
                    if s["read"] != s["means"] and key not in seen:
                        seen.add(key)
                        print(f"    {bench.CHECKS[s['check']]['ask']}\n      \"{s['say']}\"\n"
                              f"      read as {s['read'] or 'no word'}, it meant {s['means']}")
    print(f"\nFix-It Line, {runner.model}:")
    show(agents.ranked(results), ["place", "name", "chars", "fixed", "of", "minutes", "score"])
    meta = {"model": runner.model, "temperature": runner.temperature, "calls": runner.calls,
            "seconds": round(time.time() - start)}
    print(f"\n{runner.calls} model calls, {meta['seconds']} s. Saved: {save('line', {'meta': meta, 'results': results}).name}")


def run_library(a, runner: Runner) -> None:
    """The Help Library: every customer `--passes` times, in one library. With one entry, every miss is shown."""
    runner.max_tokens, runner.context = 60, library.CONTEXT
    entries = agents.load_all(ROOT / "agents" / "library" / a.shelf) if a.all else [agents.load(a.agent)]
    start, results = time.time(), []
    for agent in entries:
        res = library.run(agent, a.shelf, runner.chat, passes=a.passes)
        results.append(res)
        print(f"  {agent.name}: {res['right']} of {res['of']} right, {res['moves']} moves and "
              f"{res['read']:,} characters read a customer", flush=True)
        if not a.all:
            for c in res["cases"]:
                if not c["right"]:
                    steps = "  ->  ".join(f"{m['move']} {m.get('what', '')}".strip() for m in c["moves"]) or "(no moves)"
                    print(f'    missed "{c["ask"]}" ({c["why"]}): {steps}')
    print(f"\nThe Help Library, {a.shelf}, {runner.model}:")
    show(agents.ranked(results), ["place", "name", "chars", "right", "of", "moves", "read", "score"])
    meta = {"model": runner.model, "temperature": runner.temperature, "shelf": a.shelf, "passes": a.passes,
            "calls": runner.calls, "seconds": round(time.time() - start)}
    out = save(f"library-{a.shelf}", {"meta": meta, "results": results}).name
    print(f"\n{runner.calls} model calls, {meta['seconds']} s. Saved: {out}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="run.py")
    ap.add_argument("--model", default="qwen3:8b")
    ap.add_argument("--temperature", type=float, default=0.7)
    sub = ap.add_subparsers(dest="game", required=True)
    b = sub.add_parser("box")
    b.add_argument("--rounds", type=int, default=10)
    b.add_argument("--visits", type=int, default=10)
    b.add_argument("--seed", type=int, default=1)
    b.add_argument("--holders", default=str(ROOT / "agents" / "box" / "holders"))
    b.add_argument("--contestants", default=str(ROOT / "agents" / "box" / "contestants"))
    s = sub.add_parser("sorting")
    s.add_argument("--set", choices=["practice", "hidden", "hard"], default="practice")
    s.add_argument("--agent")
    s.add_argument("--all", action="store_true")
    s.add_argument("--repeats", type=int, default=1)
    lb = sub.add_parser("labels")
    lb.add_argument("--set", choices=["practice", "hidden", "hard"], default="practice")
    lb.add_argument("--agent")
    lb.add_argument("--all", action="store_true")
    lb.add_argument("--repeats", type=int, default=1)
    be = sub.add_parser("bench")
    be.add_argument("--agent")
    be.add_argument("--all", action="store_true")
    be.add_argument("--passes", type=int, default=2)
    li = sub.add_parser("line")
    li.add_argument("--agent")
    li.add_argument("--all", action="store_true")
    lr = sub.add_parser("library")
    lr.add_argument("--shelf", choices=list(library.KINDS), required=True)
    lr.add_argument("--agent")
    lr.add_argument("--all", action="store_true")
    lr.add_argument("--passes", type=int, default=2)
    a = ap.parse_args(argv)
    runner = Runner(model=a.model, temperature=a.temperature)
    try:
        if a.game != "box" and not a.all and not a.agent:
            ap.error(f"{a.game} needs --agent <folder> or --all")
        if a.game == "box":
            run_box(a, runner)
        elif a.game == "labels":
            run_labels(a)
        elif a.game == "bench":
            run_bench(a, runner)
        elif a.game == "line":
            run_line(a, runner)
        elif a.game == "library":
            run_library(a, runner)
        else:
            run_sorting(a, runner)
    except (agents.TooLong, NotReady) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
