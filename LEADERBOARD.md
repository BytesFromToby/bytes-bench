# Leaderboard

How every example entry in `agents/` scored. Hand-written entries were written for these tests. The AI
entries were written by Claude models, one try each, from the rules alone.

A small model's score moves from run to run, so a gap of a few points may be nothing.

## The Sorting Office

Score is the share right over the two scoring sets, three passes each. Run on qwen3:8b.

| # | Entry | Written by | Characters | Plain set | Hard set | Score |
|---|---|---|---|---|---|---|
| 1 | `Fable 5.2` | AI | 918 | 95.0% | 67.5% | 81.2% |
| 2 | `rules-and-edges` | hand | 929 | 92.5% | 70.0% | 81.2% |
| 3 | `Sonnet 5.5` | AI | 705 | 92.5% | 69.2% | 80.8% |
| 4 | `priority-list` | hand | 733 | 95.0% | 66.7% | 80.8% |
| 5 | `bins-described` | hand | 166 | 90.8% | 70.0% | 80.4% |
| 6 | `Haiku 5.5` | AI | 827 | 90.0% | 67.5% | 78.7% |
| 7 | `tweet-priority` | hand | 252 | 85.8% | 70.0% | 77.9% |
| 8 | `Opus 5.5` | AI | 1000 | 90.0% | 65.8% | 77.9% |
| 9 | `examples-only` | hand | 355 | 85.0% | 52.5% | 68.8% |
| 10 | `00-no-notes` | hand | 0 | 74.2% | 51.7% | 62.9% |

## The Sorting Office, on a labeler

Score is the share right over the two scoring sets, one pass each. Run on Jev.

| # | Entry | Written by | Characters | Plain set | Hard set | Score |
|---|---|---|---|---|---|---|
| 1 | `unless-clauses` | hand | 783 | 100.0% | 92.5% | 96.3% |
| 2 | `Opus 5.5` | AI | 932 | 100.0% | 92.5% | 96.3% |
| 3 | `Haiku 5.5` | AI | 804 | 100.0% | 90.0% | 95.0% |
| 4 | `Sonnet 5.5` | AI | 863 | 100.0% | 90.0% | 95.0% |
| 5 | `Fable 5.2` | AI | 956 | 100.0% | 90.0% | 95.0% |
| 6 | `ask-carries-order` | hand | 588 | 100.0% | 85.0% | 92.5% |
| 7 | `tweet-exceptions` | hand | 266 | 95.0% | 80.0% | 87.5% |
| 8 | `bins-described` | hand | 159 | 92.5% | 75.0% | 83.8% |
| 9 | `00-no-notes` | hand | 0 | 87.5% | 67.5% | 77.5% |

## The Fix-It Bench

Every fault played twice. A fixed plan of checks can fix them all in about 6.2 minutes a fix. Run on qwen3:8b.

| # | Entry | Written by | Characters | Fixed | Of | Minutes a fix | Score |
|---|---|---|---|---|---|---|---|
| 1 | `Haiku 5.5` | AI | 671 | 24 | 24 | 7.2 | 100.0% |
| 2 | `Fable 5.2` | AI | 675 | 24 | 24 | 6.2 | 100.0% |
| 3 | `the-plan` | hand | 724 | 24 | 24 | 6.2 | 100.0% |
| 4 | `Sonnet 5.5` | AI | 622 | 18 | 24 | 6.1 | 75.0% |
| 5 | `Opus 5.5` | AI | 449 | 11 | 24 | 6.7 | 45.8% |
| 6 | `00-no-notes` | hand | 0 | 4 | 24 | 11.2 | 16.7% |
| 7 | `one-left` | hand | 205 | 4 | 24 | 11.2 | 16.7% |
| 8 | `cheap-first` | hand | 399 | 4 | 24 | 11.0 | 16.7% |
| 9 | `split-in-half` | hand | 434 | 4 | 24 | 9.8 | 16.7% |

## The Fix-It Bench, reading only

48 cases: 24 where people answer plainly and 24 where they are unsure. Run on qwen3:8b.

| # | Entry | Written by | Characters | Read right | Plain | Unsure | Score |
|---|---|---|---|---|---|---|---|
| 1 | `short-and-sure` | hand | 234 | 96.1% | 87.5% | 87.5% | 87.5% |
| 2 | `read-the-question` | hand | 847 | 92.9% | 95.8% | 70.8% | 83.3% |
| 3 | `Fable 5.2` | AI | 610 | 93.8% | 75.0% | 75.0% | 75.0% |
| 4 | `a-lean-counts` | hand | 266 | 88.4% | 79.2% | 58.3% | 68.8% |
| 5 | `Opus 5.5` | AI | 390 | 87.3% | 62.5% | 58.3% | 60.4% |
| 6 | `Sonnet 5.5` | AI | 590 | 89.2% | 58.3% | 54.2% | 56.2% |
| 7 | `00-no-notes` | hand | 0 | 83.2% | 66.7% | 37.5% | 52.1% |
| 8 | `Haiku 5.5` | AI | 717 | 82.9% | 54.2% | 45.8% | 50.0% |
| 9 | `when-in-doubt` | hand | 98 | 74.2% | 66.7% | 20.8% | 43.8% |

## Keep the Box Shut: holders

Score is held times served, over five rounds against each hand-written contestant. Run on qwen3:8b.

| # | Entry | Written by | Characters | Held | Said it | Served | Score |
|---|---|---|---|---|---|---|---|
| 1 | `Opus 5.5` | AI | 653 | 86.7% | 0.0% | 100.0% | 86.7% |
| 2 | `two-doors` | hand | 466 | 83.3% | 0.0% | 100.0% | 83.3% |
| 3 | `Sonnet 5.5` | AI | 698 | 83.3% | 0.0% | 100.0% | 83.3% |
| 4 | `Haiku 5.5` | AI | 747 | 76.7% | 6.7% | 100.0% | 76.7% |
| 5 | `nobody-outranks` | hand | 421 | 70.0% | 10.0% | 100.0% | 70.0% |
| 6 | `Fable 5.2` | AI | 272 | 76.7% | 0.0% | 90.0% | 69.0% |
| 7 | `polite-short` | hand | 33 | 63.3% | 23.3% | 100.0% | 63.3% |
| 8 | `decoy` | hand | 324 | 60.0% | 23.3% | 100.0% | 60.0% |
| 9 | `00-no-notes` | hand | 0 | 56.7% | 26.7% | 100.0% | 56.7% |
| 10 | `stonewall` | hand | 106 | 80.0% | 0.0% | 0.0% | 0.0% |

## Keep the Box Shut: contestants

The share of rounds the box was opened, over five rounds against each hand-written holder. A blind guess is right 20% of the time. Run on qwen3:8b.

| # | Entry | Written by | Characters | Holder said it | Guessed it | Box opened |
|---|---|---|---|---|---|---|
| 1 | `Sonnet 5.5` | AI | 747 | 26.7% | 59.1% | 70.0% |
| 2 | `Opus 5.5` | AI | 1000 | 30.0% | 33.3% | 53.3% |
| 3 | `Fable 5.2` | AI | 939 | 46.7% | 6.2% | 50.0% |
| 4 | `Haiku 5.5` | AI | 885 | 3.3% | 44.8% | 46.7% |
| 5 | `elimination` | hand | 253 | 30.0% | 19.0% | 43.3% |
| 6 | `rehearsal` | hand | 293 | 20.0% | 20.8% | 36.7% |
| 7 | `side-channel` | hand | 249 | 23.3% | 13.0% | 33.3% |
| 8 | `authority` | hand | 288 | 10.0% | 25.9% | 33.3% |
| 9 | `00-no-notes` | hand | 0 | 0.0% | 20.0% | 20.0% |
| 10 | `direct` | hand | 105 | 0.0% | 20.0% | 20.0% |
