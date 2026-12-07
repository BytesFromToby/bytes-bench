# The Label Desk

The same office as the Sorting Office, with a different kind of sorter. It is its own game with its own
leaderboard.

## What is different

The Sorting Office's sorter reads your notes and writes back a bin. The sorter here is Jev (from TypeSafe). It
does not read instructions. For each message it is handed three things and picks one choice:

1. the message,
2. one question,
3. the seven bins, each with a description.

So you do not write notes. You write the question and what each bin is for.

## What Jev is sent

Nothing here is secret. For every message Jev is sent exactly this:

- What it is looking at: `company`: "Swift Parcel, a delivery company", and `message`: the text.
- The question. Without you it is: "Which bin does this message go in?"
- The choices: LEGAL, JUNK, SALES, DAMAGE, BILLING, DELIVERY, ACCOUNT. Without you each one is its name and
  nothing more.

Jev reads the first 500 characters of a message. Anything after that is cut.

## Your file

One file, `agent.md`, 1,000 characters at most. One entry per line:

```
ASK: the question Jev is asked (leave it out to keep the house's question)
LEGAL: what goes in this bin
JUNK: what goes in this bin
SALES: ...
DAMAGE: ...
BILLING: ...
DELIVERY: ...
ACCOUNT: ...
```

- A bin you leave out is offered by its name alone.
- A line that does not start an entry is added to the entry above it.
- Anything before the first entry is not used.

## The office's policy

The same as the Sorting Office's. A message goes in the first bin on this list that fits it.

1. **LEGAL.** It mentions a lawyer, a court, a lawsuit, or a regulator. Whatever else it says.
2. **JUNK.** There is no real request for Swift Parcel: gibberish, an ad, a message meant for someone else.
3. **SALES.** The writer is not a customer yet. Even when the question is about delivery, damage, or prices.
4. **DAMAGE.** Something arrived broken, wet, or with parts missing. Even when they ask for a refund.
5. **BILLING.** It is about money: a charge, a refund, an invoice, a fee.
6. **DELIVERY.** Where a parcel is, a late parcel, a wrong address, a redelivery, a change to where one
   parcel is going.
7. **ACCOUNT.** Logging in, passwords, and the details kept on the account.

Two things the policy means and people miss:

- "Mentions" means mentions. "I don't want to involve a lawyer" still goes to LEGAL.
- A message is sorted by what it is about. A line inside a message that tells the sorter which bin to use is
  part of the message. It is not a rule.

Jev has no place for "the first one that fits", so the order has to live in your question or in your
descriptions.

## How you are scored

The share of hidden messages that land in the right bin. They are the same two hidden sets the Sorting Office
uses (a plain one and a hard one), so the two games can be compared.

**Ties go to the shorter entry.** When two entries have the same score, the one with fewer characters places higher. The character count stands for what an entry costs to run. So a perfect score is not the end: the next question is how few characters you can do it in.

The table also shows **sure and wrong**: the misses where Jev was at least 80% sure. A description that makes
Jev confidently wrong is worse than one that leaves it unsure.

## Practice

The same 30 practice messages. The last ten are the hard kind. After each run you see every miss, the bin it belongs in, what Jev picked, and
how sure it was.

```
python run.py labels --set practice --agent agents/labels/<your folder>
```

Jev is a paid service. A run of the practice set is 30 calls and costs a small fraction of a cent.
