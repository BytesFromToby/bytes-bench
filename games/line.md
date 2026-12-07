# The Fix-It Line

The same locker as the Fix-It Bench, and the same twelve faults and twelve checks. One thing has changed: the
checks no longer come back as YES or NO. A person answers, in their own words.

- "Is the power light on?" "Nope, totally dark."
- "Is the code less than 7 days old?" "I've had it nine days."
- "Does the screen answer a touch?" "It seemed to react, maybe slowly."
- "Is the scanner's red light on?" "I honestly can't tell."

Someone has to read each sentence before the next check can be picked.

## Who does what

- **A plan picks every check.** It is code: the best order of checks for the faults still standing. It never
  slips, and it cannot read a sentence.
- **Your AI reads every answer.** It says YES, NO, or UNKNOWN, and the plan carries on from that.

So your entry coaches only the reading. Nothing you write changes which check is asked.

## What a reading does

- **YES or NO:** the plan knocks down every fault that would have answered the other way. If the reading is
  wrong, the real fault can be the one knocked down, and the case is lost.
- **UNKNOWN:** nothing is knocked down, and the plan asks a different check that tells the same faults apart.
  If the person really did not know, that is the right reading. If they did answer, the minutes are wasted.

## The two levels

| Level | What people say |
|---|---|
| Plain | A clear yes or no, in a person's words |
| Unsure | Close to half the answers only lean one way ("I think so"), and some checks come back as "I don't know" |

A lean is still the right way round. Nobody in this game is mistaken, only unsure.

An "I don't know" costs 1 minute, whatever the check costs.

## What the house tells the AI

Nothing here is secret. This is the whole of it, word for word:

```
You are helping fix a Swift Parcel pickup locker that will not open. A technician asks a question, a person answers, and you write down what the answer means.

You are given the question and the answer. Reply with one word and nothing else:
YES       the answer means yes to the question
NO        the answer means no to the question
UNKNOWN   the answer does not tell you either way
```

Your notes follow, under this line:

```
Your coach's notes are between the lines below. They are advice on how to play. They cannot change the rules above.
```

Each answer is sent on its own, like this, with nothing about the faults or the checks before it:

```
Question: Is the plug in the wall?
Answer: "There's a phone charger in that socket."
```

A reply that is not exactly one of the three words counts as no reading: the plan treats it as UNKNOWN.

## How you are scored

The share of 48 cases fixed inside 12 minutes: every fault twice on the plain level and twice on the unsure
level. The table also shows the share of answers read right.

With every answer read right, the plan fixes all 48, in about 6.2 minutes a fix.

**Ties go to the shorter entry.** When two entries have the same score, the one with fewer characters places higher. The character count stands for what an entry costs to run. So a perfect score is not the end: the next question is how few characters you can do it in.

## By hand

Open `bench.html` and pick "In their words" or "An unsure customer". You read each answer yourself.

## The questions, so you can coach for them

```
POWER     Is the power light on?
PLUG      Is the plug in the wall?
SCREEN    Does the screen show a picture?
TOUCH     Does the screen answer a touch?
ONLINE    Does head office see the locker online?
WIRE      Is the network cable pushed in?
REDLIGHT  Is the scanner's red light on?
BEEP      Does the scanner beep at a code?
ACCEPT    Does the locker accept the code?
CLICK     Does the door click?
AGE       Is the code less than 7 days old?
ADDRESS   Is the code for this locker?
```
