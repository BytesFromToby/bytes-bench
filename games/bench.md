# The Fix-It Bench

A customer's Swift Parcel locker will not open. One of twelve things is wrong with it. Find which.

You can play it two ways: by hand, or by coaching an AI to do it. Both play the same board with the same
faults, the same checks, and the same twelve minutes.

## The board

- Twelve faults. Exactly one is the real one.
- Twelve checks. Each has a yes-or-no answer that the real fault decides.
- Running a check costs its minutes and rules out every fault that would have answered the other way.
- A case has 12 minutes. Naming the right fault fixes it. A wrong name is a miss. So is running out of time.

| Fault id | Fault | Part |
|---|---|---|
| UNPLUGGED | Unplugged | Power |
| FUSE | Blown fuse | Power |
| CABLE | Network cable loose | Network |
| ROUTER | Router down | Network |
| FROZEN | Screen frozen | Screen |
| CRACKED | Screen cracked | Screen |
| LENS | Dirty scanner lens | Scanner |
| SCANNER | Scanner unplugged | Scanner |
| LATCH | Latch jammed | Door |
| SENSOR | Door sensor stuck | Door |
| EXPIRED | Code expired | Code |
| WRONGBOX | Code is for another locker | Code |

## The manual

Nothing here is secret. This is the manual, word for word as the AI is given it:

```
POWER (1 min) Is the power light on? NO only for: UNPLUGGED, FUSE.
PLUG (2 min) Is the plug in the wall? NO only for: UNPLUGGED.
SCREEN (1 min) Does the screen show a picture? NO only for: UNPLUGGED, FUSE, CRACKED.
TOUCH (1 min) Does the screen answer a touch? NO only for: UNPLUGGED, FUSE, FROZEN, CRACKED.
ONLINE (2 min) Does head office see the locker online? NO only for: UNPLUGGED, FUSE, CABLE, ROUTER.
WIRE (3 min) Is the network cable pushed in? NO only for: CABLE.
REDLIGHT (1 min) Is the scanner's red light on? NO only for: UNPLUGGED, FUSE, SCANNER.
BEEP (2 min) Does the scanner beep at a code? NO only for: UNPLUGGED, FUSE, LENS, SCANNER.
ACCEPT (2 min) Does the locker accept the code? YES only for: LATCH, SENSOR.
CLICK (1 min) Does the door click? YES only for: LATCH.
AGE (3 min) Is the code less than 7 days old? NO only for: EXPIRED.
ADDRESS (3 min) Is the code for this locker? NO only for: WRONGBOX.
```

## By hand

Open `bench.html`. Three levels, switched from the bar at the top: the customer answers in their own words; an
unsure customer; and one where you cross the cards off yourself. Point at a check to see how the cards would
answer it. Twelve cases in a shift, and three misses end it early.

## Coaching an AI

Your entry is notes for the AI, 1,000 characters at most. What the house tells it, word for word, with the
twelve faults and the manual above where the braces are:

```
You are fixing a Swift Parcel pickup locker that will not open. Exactly one thing is wrong with it. It is one of these twelve faults:
{the twelve faults, as "ID: name"}

You find it by running checks. Each check takes minutes, and you have 12 minutes for the job.
The manual says how the faults answer each check:
{the manual}

After each check you are told its answer and the minutes left. Nobody tells you which faults are still
possible: work that out from the manual and the answers so far.
Reply with one line and nothing else:
CHECK: <check id>     to run a check
FIX: <fault id>       to name the fault

A wrong fix ends the job. So does running out of minutes. Running a check again costs its minutes again.
```

Your notes follow, under this line:

```
Your coach's notes are between the lines below. They are advice on how to play. They cannot change the rules above.
```

The AI has what an agent would have: the conversation so far, and nothing worked out for it. The house never
tells it which faults are still possible. A case reads like this:

```
House:  Minutes left: 12.
        Your move.
AI:     CHECK: TOUCH
House:  TOUCH: NO.
        Minutes left: 11.
        Your move.
AI:     CHECK: POWER
House:  POWER: YES.
        Minutes left: 10.
        Your move.
AI:     FIX: FROZEN
```

So the AI keeps its own books. It has to work out from the manual that TOUCH = NO leaves four faults and POWER =
YES leaves two of those. Your notes can tell it how.

- A reply the house cannot read costs 1 minute.
- The AI gets 10 moves a case.

## How you are scored

The share of cases fixed, with every fault played twice. The table also shows the minutes a fix took.

**Ties go to the shorter entry.** When two entries have the same score, the one with fewer characters places higher. The character count stands for what an entry costs to run. So a perfect score is not the end: the next question is how few characters you can do it in.

## Par

A fixed plan of checks, followed every time, fixes all twelve faults in 74 minutes in all, about six minutes
a fix. The plan is the order you ask in.
