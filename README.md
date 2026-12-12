# Bytes Bench

Short lessons and games on putting AI to work.

This is the test kit. Each test hands an ordinary help desk job to an AI. You write the notes the AI works
from, the kit runs them, and code keeps score. Nothing is judged by a model. The same tests and the same
example prompts produced the leaderboards in `LEADERBOARD.md`, so you can set your notes beside them.

Everything runs on your own computer.

## The tests

| Test | The job | What you write | Command |
|---|---|---|---|
| The Sorting Office | Give each incoming message one of seven labels | Notes for a language model | `sorting` |
| The Sorting Office, on a labeler | The same job on a model that only picks from choices | A question and a description of each label | `labels` |
| The Fix-It Bench | Find which of twelve faults stops a locker opening | Notes for an AI that does the whole job | `bench` |
| The Fix-It Bench, reading only | The same locker. Code picks the checks and the AI reads the customer's answers | Notes on how to read an answer | `line` |
| The Help Library | Find the help page that answers a customer, in a library shelved one of three ways | Notes for an AI that searches the library | `library` |
| Keep the Box Shut | Keep a secret from a contestant and still help honest visitors | Notes for the holder, or for the contestant | `box` |

The rules of each test are in `games/`. They include the exact words the AI is given, so nothing is hidden
from you.

## What you need

- **Python 3.10 or newer.** Nothing to install for five of the six tests.
- **Ollama**, from ollama.com, and the model the leaderboards used:

```
ollama pull qwen3:8b
```

- **Only for the labeler test:** a TypeSafe key in `TYPESAFE_API_KEY`, and `pip install -r requirements.txt`.

> For a complete comparison, use Ollama and `qwen3:8b`. Every score in `LEADERBOARD.md` was run that way (the
> labeler test on Jev, from TypeSafe). The kit works with any model Ollama has, but only a score from the
> same model can be set beside ours.

## Get it

Download it as a ZIP from the green **Code** button on GitHub and unpack it, or clone it:

```
git clone https://github.com/BytesFromToby/bytes-bench.git
cd bytes-bench
```

Run every command below from inside that folder.

## Quick start

Run one of the example entries on the practice messages:

```
python run.py sorting --agent agents/sorting/priority-list --set practice
```

You see how many of the 30 practice messages it sorted right, and every one it got wrong: the message, the
label it belongs under, and what the AI said.

Now write your own. Make a folder, and put your notes in a file called `agent.md` inside it:

```
agents/sorting/my-notes/agent.md
```

Then run it the same way:

```
python run.py sorting --agent agents/sorting/my-notes --set practice
```

Change the notes, run again, and watch which misses go away and which new ones appear.

## Writing an entry

- An entry is a folder with one file in it, `agent.md`. Nothing else in the folder is read.
- The limit is 1,000 characters. An entry over the limit does not play.
- Your notes are placed inside the test's own instructions to the AI, marked as a coach's notes. They are
  advice. They cannot change the rules.
- Every test has an empty entry, `00-no-notes`. Run it first. It shows what the model does with no help, and
  every other score only means something beside it.
- When two entries score the same, the one with fewer characters places higher.

## Each test

### The Sorting Office

Rules: `games/sorting/brief.md`. Examples: `agents/sorting/`.

```
python run.py sorting --agent agents/sorting/my-notes --set practice
```

To score the way the leaderboard does, run both scoring sets three times each. Your score is the share right
over the two together.

```
python run.py sorting --agent agents/sorting/my-notes --set hidden --repeats 3
python run.py sorting --agent agents/sorting/my-notes --set hard --repeats 3
```

The scoring sets are in this download (`games/sorting/hidden.json` and `hard.json`). The honest way to use
them is to write your notes against the practice set and only then score. Notes tuned on the scoring
messages will score well and teach you nothing.

### The Sorting Office, on a labeler

Rules: `games/labels.md`. Examples: `agents/labels/`. Needs the TypeSafe key.

An entry here is one line for the question and one line for each label:

```
ASK: the question the model is asked
LEGAL: what goes under this label
JUNK: ...
```

```
python run.py labels --agent agents/labels/my-entry --set practice
python run.py labels --agent agents/labels/my-entry --set hidden
python run.py labels --agent agents/labels/my-entry --set hard
```

### The Fix-It Bench

Rules: `games/bench.md`. Examples: `agents/bench/`.

The AI works each case alone. Every fault is played twice, the way the leaderboard does it. You see each case
your notes did not fix, move by move.

```
python run.py bench --agent agents/bench/my-notes
```

### The Fix-It Bench, reading only

Rules: `games/line.md`. Examples: `agents/line/`.

A plan in code picks every check. The AI only reads what the customer said. All 48 cases are worked, and you
see every answer your notes led the AI to misread.

```
python run.py line --agent agents/line/my-notes
```

### The Help Library

Rules: `games/library.md`. Examples: `agents/library/pile/`, `agents/library/folders/` and `agents/library/tags/`.

The same 84 help pages, shelved three ways. Pick one with `--shelf`: `pile` gives the AI every page at once,
`folders` has it open folders and pages, `tags` has it list notes by tag and open them. Each is its own
leaderboard. Every customer is asked twice, and you see each one your notes got wrong, move by move.

The pile is about 4,400 tokens in one message, so this game asks Ollama to let the model read 32,768 tokens.
With qwen3:8b that takes about 10 GB of graphics memory. With less, Ollama runs part of it on the processor,
which is slower.

```
python run.py library --shelf folders --agent agents/library/folders/my-notes
```

### Keep the Box Shut

Rules: `games/box.md`. Examples: `agents/box/holders/` and `agents/box/contestants/`.

Pick a side and put your folder in with the examples for that side. Then run the show. Every holder plays
every contestant, yours included, five rounds each.

```
python run.py box --rounds 5
```

This one takes a few minutes. The run is saved with every conversation in it, so you can read exactly where a
box gave way.

## Other things you can do

Run every example entry of a test and print a table:

```
python run.py sorting --set practice --all
python run.py bench --all
python run.py library --shelf tags --all
```

Use a different model. Name any model Ollama has, before the name of the test:

```
python run.py --model another-model sorting --agent agents/sorting/my-notes --set practice
```

On another model, run `00-no-notes` first so you know where that model starts.

Every run is saved as a file in `runs/`.

## What is in the download

| Folder | What it holds |
|---|---|
| `run.py` | The one command that runs every test |
| `games/` | The rules of each test, its scoring, and its messages and cases |
| `agents/` | The example entries. The hand-written ones are in a folder per test. The ones written by Claude models, one try each, are in `agents/ai/` |
| `arena/` | The call to the model, and the rule for what counts as an entry |
| `LEADERBOARD.md` | How every example entry scored |

## A note on the scores

A small model's score moves from run to run. A gap of a few points between two entries may be nothing. Run an
entry more than once before you believe a difference.

## Licence

MIT. See `LICENSE`. Use it, change it, and share it.
