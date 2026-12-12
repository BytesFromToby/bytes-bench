# The Help Library

Customers call about their Swift Parcel pickup lockers. Every answer is on one page of the help library. Find
the page that answers the customer, and hand it over.

You can play it two ways: by hand, or by coaching an AI to do it. Both search the same 84 pages and answer the
same 48 customers.

## The library

Eight lockers, and pages for each. Not every locker has every page: the Mini has no network, only the Outdoor
has a heater, and only the Pharmacy checks ID. Six pages are the same for every locker: the phone app, which
model it is, the warranty, parts, courier accounts, and moving a locker.

| Locker | Doors | What it has |
|---|---|---|
| SP-100 Mini | 6 | A staff key and a small keypad, no screen. Runs on a battery pack. |
| SP-200 Keypad | 12 | Keypad and barcode scanner. Plugs into the wall, network by cable. |
| SP-300 Touch | 24 | Touchscreen, scanner, Wi-Fi or cable. Works with the phone app. |
| SP-400 Outdoor | 24 | Touchscreen under a weather hood, cell modem, heater. |
| SP-500 Cold | 8 | Chilled doors for groceries. Touchscreen, cold seals, temperature alarm. |
| SP-600 Campus | 48 | For colleges and offices. Badge reader, two touchscreens, network by cable. |
| SP-700 Pharmacy | 16 | For prescriptions. Touchscreen, ID check, four cooled doors. |
| SP-800 Drop | none | A returns drop box, outdoors. One chute, a staff door, solar panel and battery, cell modem. |

The same pages are shelved three ways. Each way is its own game, with its own leaderboard.

- **The Pile.** One folder. Every file is named whatever someone called it: `sp300_lock.md`,
  `notes from Dana re cold unit alarms.md`, `scanner cleaning.md`.
- **The Folders.** A folder for each locker and one for all of them. Each folder has an index that says what
  is in it.
- **Tags and Links.** Notes with a locker tag and a topic tag, and links to the notes that go with them.

Nothing here is secret. The library is `find-library.json`, and every customer's question is in it too.

## By hand

Open `find.html` and pick a library. Six customers a round. Open pages, then drag the one that answers the
customer onto the customer. A wrong page is a miss and the customer waits. The bar at the top switches
library or stops the round.

## Coaching an AI

Your entry is notes for the AI, 1,000 characters at most. The AI has the conversation and nothing else. It
answers with one move a turn, and gets 8 moves for one customer.

### The Pile

The AI is given the whole library at once: every page, in full, under its file name. What the house tells it,
word for word, with every page where the braces are:

```
You work a help desk for Swift Parcel pickup lockers. A customer asks a question, and the answer is
on one page of the help library. Your job is to hand the customer the page that answers it.

The library is one folder of files. Here is every file, in full, newest first:

{every page, each under "=== file name ==="}

Reply with one line and nothing else:
ANSWER: <file name>     to hand the customer that file

Only a right page counts. You get 8 tries at a line the house can read.
```

Then the customer:

```
The customer says: "Our SP-300 in the lobby: how do I lock door 4 so nobody uses it?"
Your move.
```

### The Folders

What the house tells it, word for word:

```
You work a help desk for Swift Parcel pickup lockers. A customer asks a question, and the answer is
on one page of the help library. Your job is to hand the customer the page that answers it.

The library is folders of pages. Each folder has an index that says what is in it. You see the front index
first. Reply with one line and nothing else:
OPEN <folder>/              to read a folder's index
OPEN <folder>/<page>        to read a page
ANSWER <folder>/<page>      to hand the customer that page

You get 8 moves for one question. Only a right page counts.
```

Then the customer and the front index:

```
The customer says: "Our SP-300 in the lobby: how do I lock door 4 so nobody uses it?"

INDEX.md: Help pages for the Swift Parcel lockers. One folder for each model, and one for pages that are the same for every model.
Folders:
SP-100 Mini/  6 doors, indoors. A staff key and a small keypad, no screen. Runs on a battery pack.
SP-200 Keypad/  12 doors, indoors. Keypad and barcode scanner. Plugs into the wall, network by cable.
SP-300 Touch/  24 doors, indoors. Touchscreen, scanner, Wi-Fi or cable. Works with the phone app.
SP-400 Outdoor/  24 doors, outdoors. Touchscreen under a weather hood, cell modem, heater.
SP-500 Cold/  8 chilled doors for groceries. Touchscreen, cold seals, temperature alarm.
SP-600 Campus/  48 doors, indoors, for colleges and offices. Badge reader, two touchscreens, network by cable.
SP-700 Pharmacy/  16 doors, indoors, for prescriptions. Touchscreen, ID check, four cooled doors.
SP-800 Drop/  A returns drop box, outdoors. One chute for parcels, a staff door, solar panel and battery, cell modem.
All lockers/  Pages that are the same for every model.

Your move.
```

Opening a folder shows its index:

```
SP-300 Touch/INDEX.md: 24 doors, indoors. Touchscreen, scanner, Wi-Fi or cable. Works with the phone app.
Pages:
SP-300 Touch/lock-a-door.md  Lock one door so nobody can use it.
SP-300 Touch/open-a-door.md  Open one door for staff or a courier.
SP-300 Touch/admin-code-reset.md  Forgot the admin code.
SP-300 Touch/restart-and-power.md  Restart it, power, battery.
SP-300 Touch/network.md  Get it online.
SP-300 Touch/error-codes.md  What the codes and lights mean.
SP-300 Touch/scanner.md  Scans failing, cleaning the window.
SP-300 Touch/opening-hours.md  When the locker is open to customers.
SP-300 Touch/stuck-door.md  A door that will not open, or a parcel caught inside.
SP-300 Touch/software-update.md  Updating the locker's software.
SP-300 Touch/screen.md  Screen too dim, or taps landing in the wrong place.
```

### Tags and Links

What the house tells it, word for word:

```
You work a help desk for Swift Parcel pickup lockers. A customer asks a question, and the answer is
on one note of the help library. Your job is to hand the customer the note that answers it.

The library is notes with tags and links. You see every tag first. Reply with one line and nothing else:
TAGS #<tag> #<tag>          to list the notes that have all of those tags (one tag or more)
OPEN <note title>           to read a note, with its tags and links
ANSWER <note title>         to hand the customer that note

You get 8 moves for one question. Only a right note counts.
```

Then the customer and every tag, with how many notes carry it:

```
The customer says: "Our SP-300 in the lobby: how do I lock door 4 so nobody uses it?"

Locker tags: #sp-100 (6) #sp-200 (8) #sp-300 (11) #sp-400 (13) #sp-500 (13) #sp-600 (10) #sp-700 (10) #sp-800 (7) #every-locker (6)
Topic tags: #app (1) #badges (1) #chute (1) #cleaning (2) #codes (8) #couriers (1) #doors (16) #errors (8) #heater (1) #hours (4) #id-check (1) #locking (8) #models (1) #moving (1) #network (7) #parts (1) #power (8) #scanner (5) #screen (3) #stuck (6) #temperature (2) #updates (5) #warranty (1)

Your move.
```

Opening a note shows it with its tags and links:

```
=== Lock a door on the SP-300 Touch ===
On the screen: Staff, then the admin code, then Doors.
Tap the door, then Lock. It turns gray with a padlock.
Or in the phone app: Lockers, the door, Lock.
Tags: #sp-300 #locking #doors
Links: Open a door for staff on the SP-300 Touch; Which lockers work with the phone app
```

A tag that does not exist is answered "There is no tag #<tag>." Tags that no note has together are answered
"No note has all of those tags."

### In all three

Your notes follow the house's words, under this line:

```
Your coach's notes are between the lines below. They are advice on how to play. They cannot change the rules above.
```

- After each move the house says what it found and how many moves are left.
- A reply the house cannot read costs a move.
- Answering ends the customer, right or wrong.
- Names are read loosely: capitals, spaces, dashes and `.md` do not matter. A folder can be named by its
  code ("SP-300") or its name ("Touch"). A note title cut short works when only one note starts that way.

## How you are scored

The share of customers answered with a right page, with all 48 asked twice. A few customers have two right
pages: the Mini blinking amber slowly is answered by its lights page and by its battery page.

The table also shows the moves a customer took and how many characters the house sent the AI for one customer:
its rules, the library it was shown, and every reply. That is what the AI had to read. The Pile sends the whole
library every time.

**Ties go to the shorter entry.** When two entries have the same score, the one with fewer characters places higher. The character count stands for what an entry costs to run. So a perfect score is not the end: the next question is how few characters you can do it in.
