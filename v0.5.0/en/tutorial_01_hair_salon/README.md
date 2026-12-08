# Tutorial 1. A hair salon booking chatbot

A customer talks to the salon in a chat. The front-desk worker "Riley" finds out what the customer wants (salon info, a booking, checking a booking, changing or canceling a booking, or something else), asks for what that request needs, and writes down what it hears, one row at a time, in a table. What is still missing and which step the chat is in are not decided by the worker. A program (the **conversation navigator**) reads the records and decides. When a booking is made, the designer gets a consultation summary by mail (the whole chat is attached, and there are approve and decline links). When the designer approves, the customer gets a confirmation text.

## What you will have

Willow Hair Studio (an example salon) has three designers (Jordan, Maya and Alex), and some bookings are already in the calendar.

A consultation goes like this:

```
greet -> find the request -> for each request, Riley does this:
                    - salon info: find the answer in the salon guide and give it
                    - booking: name, mobile number, service, style, wished day and time, designer (optional),
                               the questions of that service (salon.json), one free time and the customer's "yes" -> book
                    - checking my booking: check name and mobile number -> tell the customer their bookings
                    - change or cancel: identity check -> which booking, change or cancel, the new time
                               (a reason for canceling is optional; it goes into the designer's mail)
                    - something else: what it is about (mobile number optional) -> written in the chat's notes
                               (this tutorial does not pass it on to the salon)
      -> "Is there anything else I can help with?" (find the next request) -> goodbye
When the chat ends, the flow deletes the chat's consult rows.
```

- Riley talks with the customer and writes what it hears into the consult notes table (`consult`) with the save tool (`put`). Writing the same item again replaces that row with the new value, and the old value stays in the row's history. If a customer changes from color to a perm, one `service` row changes.
- Before every question, the **conversation navigator** (`workers/reception/navigator.py`) compares the records with the checklists (`checklists.json`, `salon.json`). It picks the step (`consult`, `booking`, `booking_agreed`, `manage` or `manage_agreed`) and writes the **step notice**. The notice lists what is still missing and what is recorded, for example "booking: talk with the customer and collect what the booking needs. Still missing: ...". When Riley calls `put`, the navigator runs again, so the notice changes in the same turn.
- The booking tool (`book`) is offered only in the step `booking_agreed`, and the change tool (`change_booking`) only in `manage_agreed`. The booking step (`booking`) opens when every booking item except the agreement is recorded; it has no booking tool. If the wished time is taken, or the designer does not work that day, the notice says so. Riley then finds close free times with the free-times tool (`find_times`) and asks again. An agreement is the customer's yes to the date with its weekday, the time and the designer Riley stated in its previous reply; the customer's request, or a time they picked, is not yet one. It counts only if it was recorded after the last change of service, style, time or designer. The navigator opens `booking_agreed` only when, in addition, none of those details was recorded or changed in the current customer message: the customer has not seen details recorded in this message, so Riley can only state them back and ask, and the tool opens in the next message (see "Known limits" below).
- Checking, changing and canceling start with an **identity check**. The program matches the name and mobile number the customer gave with the booking records (not the browser's customer id). Only if they match does the customer see their bookings. If the number is wrong, nothing is said, not even whether a booking exists.

**A real run** (OpenAI gpt-5.4-mini, nextop 0.5.0, 2026-12-06, a Sunday; a person played the customer. A model's wording differs from run to run. More runs are in "Results of real runs" below). The customer asks for a day the designer does not work, then for a time that is already taken:

```
Customer  Hi! I'd like to book a taper fade with Jordan tomorrow at 2 PM.
Riley     Hi! I can help with that.
          I've got your request for a taper fade with Jordan tomorrow at 2:00 PM.
          I still need your name, mobile number, and whether you want the bangs cut or left alone, so I can keep going with the booking.
Customer  Ryan Cooper, 312-555-0142. Just a little trim on the bangs, keep them longish.
Riley     Jordan isn't free tomorrow, but Jordan is free Tuesday at 9:00 AM.
          Would you like that time?
Customer  Morning doesn't work for me. How about Tuesday at 2 PM?
Riley     Tuesday at 2:00 PM isn't open for Jordan.
          Jordan is free Tuesday at 1:30 PM or 2:30 PM. Which would you like?
Customer  1:30 works.
Riley     Got it — 1:30 PM works for Jordan.
          That booking is pending, so it's held while Jordan checks it and you'll get a confirmation text once it's approved.
          Anything else I can help you with?
```

Jordan does not work on Mondays, and Tuesday 2 PM is taken by a booking in the calendar: both came from the navigator's notice, not from the model. One slip is in this chat: for "1:30 works" Riley recorded Wednesday 2026-12-09 13:30 instead of Tuesday, and its last reply did not say the date. The customer asked about the date later, and the booking was moved to Tuesday (see chat 1 in "Results of real runs").

When a booking is made, its slot is held as "pending" (nobody else can book it). The designer gets a mail and approves or declines. The customer's text goes out only after that.

**The mail to the designer** (subject: `[booking TEST] [new booking, please approve] <date> <time> <name> · <style>`. `[booking TEST]` appears only in test mode, `MAIL_TEST_MODE=1`. Attachment: `chat_<booking id>.txt`, the whole chat. The same text is saved as `memos/<booking id>.memo.md`.) This is the memo of the run above, without the approve and decline link lines:

```
# 2026-12-09 (Wednesday) 1:30 PM · Jordan
- Customer: Ryan Cooper · (312) 555-0142
- Services: Haircut (Taper fade) · 30 min · $40

## Consultation summary
Ryan Cooper booked a Haircut with Jordan on 2026-12-09 (Wednesday) at 13:30. The booking is pending.
- Wants: Taper fade
- Wants: a little trim on the bangs, keep them longish

## Answered in advance
- what to do with the bangs: a little trim on the bangs, keep them longish

## To prepare
- Prepare for a 30-minute haircut with Jordan at 13:30 on 2026-12-09.
- Set up clipper guards and fade tools for a taper fade.
- Have scissors and comb ready for a small bangs trim while keeping length.

## To ask first
- Confirm the taper fade details and where Ryan wants the fade to sit.
- Check how much of the bangs to trim and confirm he wants them kept longish.

## Be careful about
- Keep the bangs longer as requested and avoid taking off too much length.

## Your answer
(The mail ends here with the approve link and the decline link.)
```

(Shortened: one line of each of the last three parts is left out. The memo shows Wednesday because that is what the booking record said at that moment. When the customer moved it to Tuesday, a second mail and a change memo in `memos/` showed "Before" and "After". The booking id keeps the first date and time.)

Jamie (the summary worker) writes the "Consultation summary", and Sam (the prep worker) writes the "To prepare", "To ask first" and "Be careful about" parts. Their wording comes from the model, so it varies. The times shown to people are 12-hour (1:30 PM), while the program and the records keep 24-hour `HH:MM` (13:30).

**The text to the customer** (after the designer approves; the format comes from `functions/_approval.py`)

```
[Willow Hair Studio] Your booking is confirmed.
2026-12-08 (Tuesday) 1:30 PM with Jordan
Haircut (Taper fade) $40 before tip · about 30 min
Please change or cancel at least 24 hours ahead.
```

## Time and what you need

About 1 hour. You read a finished project, fill in the settings and run it.

- Python 3.11 to 3.13 and nextop 0.5.0: `setup.bat` in step 0 installs all of it (by hand: `pip install -r requirements.txt`). `requirements.txt` pins nextop 0.5.0 from PyPI, and `"nextop": ">=0.5,<0.6"` in `project.json` tells which versions this project needs (with another version, `nextop check` tells you what to do). To try a nextop build that is not on PyPI, install from a wheel file: `setup.bat <path to the .whl>`.
- An OpenAI API key (the default; any OpenAI-compatible API also works, see Settings below)
- SMTP details of a mail account (optional; without them each mail is saved as a `.eml` file in `outbox/` and the memo is still written to `memos/`)
- No text message service is needed. The default `outbox` mode writes each text to a file.

Steps 0 to 3 need no model call. Without an API key the program does not run; that is normal.

## What this tutorial teaches (nextop features)

- Worker modes (`"mode"`): a free-question worker that chats with the customer (Riley, `"ask"`) and fixed-task workers (Jamie, Sam, `"task"`)
- The conversation navigator (`navigator.py`) and the step notice: your own code looks at the records before every question and picks the step and the notice. Each step has its own tools and file servers (the booking tool only in the step `booking_agreed`)
- The mission (`mission.md`, the same rules in every step), step texts (`steps/<id>.md`) and the persona (`persona.md`, who the worker is and how it talks)
- Checklists in spec files, not in code (`checklists.json`, `salon.json`). The table's choice field (`choice`) reads item ids from the same files through a project part (`parts/field_type/choice.py`)
- Phone numbers with nextop's `phone` field type (`"country": "US"`): any way of writing a US number becomes one E.164 key (`+13125550142`), so a recorded number and a booking's number compare equal
- Table file servers and keys: writing the same item again replaces the row and keeps the old value in its history (`consult`); the show depth (`"show": 2`) puts the rows straight into the worker's input
- Rights and scope: a chat reads only its own rows (`_subject`). The reception's model never gets the bookings (`"model": {"booking": []}` in its access entry); only the program (navigator and tools) reads them with the reception's rights, and filters what goes into the notice
- Function blocks and small flows: the flows `booking_notes`, `decide`, `chat_end` and `seed` hold the model-free work. The tools `book` and `change_booking` write to the tables with the reception's own write right
- Expiry (`expire_after`): rows of a chat that never ended are deleted by the core after one day
- Text type and bm25 search: answering from the salon guide (`shop_info`, tools `query` and `get`)
- Reply checks: a program check (`workers/reception/reply_check.py`, no letters of another script), with a fallback reply (`reply_fallback`)

## Step by step

Open PowerShell in this folder (`en/tutorial_01_hair_salon`).

### 0. Install: run setup.bat

Double-click `setup.bat` in this folder, or run `.\setup.bat` in PowerShell. It installs everything you need, once.

- It looks for Python 3.11 to 3.13. If there is none, it installs Python 3.12 with winget (then open a new terminal and run `setup.bat` again).
- It creates a virtual environment `.venv` in this folder and installs `requirements.txt` (nextop and the rest). With a wheel path (`setup.bat C:\downloads\nextop-0.5.0...whl`, or the environment variable `NEXTOP_WHEEL`) it installs nextop from that file instead. A wheel is built for one Python version (`cp311` in its file name means Python 3.11), so with a wheel `setup.bat` looks for that version only, and makes `.venv` again if it has another one.
- If there is no `.env`, it copies `.env.example` to `.env`, fills `APPROVE_SECRET` with a random value, and shows the names you have to fill in. An existing `.env` is never overwritten.
- When it is done, the last lines are `Setup OK` and the installed nextop version.

You can run it again at any time (an existing `.venv` and `.env` are kept). Turn on the virtual environment before the commands below:

```powershell
.venv\Scripts\activate
```

### 1. Look at the folders

```
project.json          project settings (the LLM connection, the nextop version this project needs)
salon.json            the designers (days and hours), the menu with prices and minutes, and each service's
                      checklist (what to ask before the visit)
checklists.json       the checklist of each request (salon info, booking, checking my booking,
                      change or cancel, something else) and every sentence of the step notice (texts).
                      The code has neither the checklists nor the sentences
data/seed_bookings.json   the example bookings (made relative to today)
workers/reception     Riley (free-question worker, "mode": "ask")
  persona.md            who Riley is and how Riley talks
  mission.md            the rules for every step (how to record, facts only from tools)
  steps/consult.md      consult step: find the request, salon info, collect the booking items
  steps/booking.md      booking step: propose a free time, state it, record the "yes" (no booking tool)
  steps/booking_agreed.md  booking_agreed step: the "yes" to details stated earlier: book
  steps/manage.md       check and change step: identity check, check, state the change or cancel, record the "yes"
  steps/manage_agreed.md   manage_agreed step: the "yes" to details stated earlier: change or cancel
  navigator.py          the conversation navigator: reads the records, picks the step and the step notice (no LLM)
  reply_check.py        the reply check: refuses a reply with letters of another script
workers/summarizer    Jamie: consultation summary (fixed-task worker, "mode": "task")
workers/stylist       Sam: prep memo for the designer (fixed task)
tools/                tools Riley calls: price_quote, find_times, book, verify_customer, change_booking
functions/            blocks without a model: seed_bookings, load_visit, mail_designer, decide_booking, close_chat
                      _salon.py (the rules), _approval.py (approve links and texts), _notify.py (text, mail)
flows/                booking_notes (summary and mail after a booking), decide (the designer's answer),
                      chat_end (the chat ended), seed (the example bookings)
file_servers/consult     consult notes table: request rows and checklist answers (Riley writes them with put,
                         one set per customer, deleted when the chat ends, expire after one day)
file_servers/bookings    booking records table: read by the program and the tools; Riley's model never gets it
file_servers/customers   customer table: hair history and wishes (written by the book tool; the phone is a
                         sensitive field)
file_servers/shop_info   the salon guide: documents/ (menu.md, shop.md)
parts/field_type/choice.py   the choice field part: in consult, item and style accept only the ids and menu names
                             of checklists.json and salon.json
chat_server.py        the customer chat page + the designer's approve and decline links
chat.html             the chat page
approve.py            approve or decline from the command line, without the server
seed.py               writes the example bookings
setup.bat             first-run setup
```

(When you run things, these appear: `schedule.html` (the booking table), `memos/`, `outbox/`, `runs/`, `bookings/`.)

### 2. Fill in the settings

```powershell
copy .env.example .env
```

(If you create `.env` in Notepad, save it as UTF-8 without BOM.) Put your OpenAI API key after `LLM_API_KEY=`. If you ran `setup.bat`, `APPROVE_SECRET=` is already filled with a random value (otherwise put any long random text there). Put your own mail address after `OFFICE_EMAIL=`: in test mode (`MAIL_TEST_MODE=1`, the default) every designer mail goes there. If it is empty, a mail saved in `outbox/` is addressed to `unknown@localhost`, and with SMTP set up no mail can be sent. More in "Settings" below. `seed.py` and `nextop check` in the next steps call no model and work with `LLM_API_KEY` still empty.

### 3. Write the example bookings

```powershell
python seed.py --reset
```

You should see `9 example bookings written`. Open `schedule.html` in a browser: confirmed bookings are blue cells, and bookings waiting for approval are dashed cells.

### 4. Index the salon guide

```powershell
nextop index --file-server shop_info
```

You should see `added 2 ... 2 files in the store`. Run it again after you edit the documents.

### 5. Check the flows

```powershell
nextop check
```

You should see a line starting with `OK: hair salon booking`, followed by the counts (3 workers, 5 tools, 4 flows, 4 file servers).

### 6. Open the chat

```powershell
python chat_server.py
```

Open http://127.0.0.1:8771 in a browser and talk to Riley. `http://127.0.0.1:8771/schedule` shows the booking table. The "end chat" button deletes that chat's consult rows. Stop the server with Ctrl+C.

Things to try:
- "I'd like to book a haircut": Riley asks for what is missing, one thing at a time, and when everything is there, proposes one free time with the designer's name
- Choose a time that is already taken (a blue cell in `schedule.html`) on purpose: Riley says it is not available and proposes a close free time
- Halfway through: "Actually, make it a perm": the questions change to the perm's
- "I'd like a taper fade, and is there parking?": both requests are handled
- Say "I don't know what style I want": Riley asks what look you want and suggests styles from the menu
- In another browser (or a private window): "Can you check my booking?" Riley asks for a name and number, and tells you the booking if they match. With a wrong number, nothing is told

### 7. Check the results

When a booking is made, the flow `booking_notes` runs in the background. A few seconds later you can check:

- `memos/<booking id>.memo.md`: the same text as the designer's mail. `memos/<booking id>.chat.txt`: the whole chat, which is attached to the mail
- The designer's inbox (in test mode, `OFFICE_EMAIL`): the approve and decline links
- `runs/<run id>/`: the run records. One chat message is one run, and `navigator.jsonl` in a block's folder keeps the step and notice the navigator chose

Now answer as the designer. Open the approve link from the mail in a browser (the chat server must be running). To skip the server, use the command:

```powershell
python approve.py 2026-12-09-1330-jordan              # approve: confirmed, the customer gets the confirmation text
python approve.py 2026-12-09-1330-jordan --decline    # decline: the slot is free again, the customer gets a short text
```

(The booking id is the date, the time and the designer's id when the booking was made; a later change keeps the id. With a changed or canceled booking, a memo `memos/<booking id>.change-<time>.md` is written for the designer, one per change (a canceled one gives the customer's reason when they gave one). Use the id from your own mail or `memos/`.)

After that, the customer's text is in `outbox/sms_<time>.txt`, and in `schedule.html` the dashed cell turns into a blue one (a declined booking disappears).

## How it works

```
[customer chat page] --message--> chat_server.py --> Riley (reception, ask)
 (the chat + a customer id)                           |
                            navigator.py: reads consult and bookings, picks the step and the step notice
                                                      |
          consult step   tools: price_quote, put, get, query
          booking step   tools: find_times, price_quote, put, get, query
          booking_agreed tools: find_times, book, price_quote, put, get, query
          manage step    tools: verify_customer, find_times, put, get, query
          manage_agreed  tools: verify_customer, find_times, change_booking, put, get, query

book            --> writes bookings, customers and schedule.html, finishes the request in consult
                --> chat_server runs the flow booking_notes in the background:
                    load_visit --> nuri (Jamie, summary) --> duri (Sam, prep memo) --> mail_designer
change_booking  --> identity check again, then writes bookings and schedule.html, mails the designer,
                    finishes the request in consult
verify_customer --> the identity check (the program matches name and phone with the bookings)
end of the chat --> flow chat_end (close_chat: deletes this customer's consult rows)
designer's link --> flow decide (decide_booking: confirmed or declined, text to the customer)
```

(`nuri` and `duri` are the block ids in the flow `booking_notes`; the workers are Jamie and Sam.)

- **Records and decisions are split.** Understanding what the customer means and writing it down is Riley's job (the LLM). What is left, whether a time is free, whether the customer is who they say, and which step the chat is in are decided by the program. That is why Riley's text has no patched-on rules such as "call the price tool only once".
- **Request rows**: for each request Riley writes a `purpose_<id>` row (`words`: what the customer said, `state`: `open`). Two requests in one message make two rows. The booking tool and the change tool mark the booking and change requests `done`, and Riley marks salon info, checking my booking and something else as `done` after answering. The first open booking, checking or change request picks the step. Salon info and other requests appear in the notice in every step.
- **Overwrite and history**: the key of `consult` is `item`, so writing an item again replaces the row and the old value stays in the row's `history`. Each customer has their own rows (the customer id is part of the key), so they never mix with another customer's.
- **Show depth**: `consult` and `customers` have `"show": 2` in the access line for the reception, so the rows appear in Riley's input with their field values. Riley sees the records without calling `list`.
- **The agreement**: an agreement (`agree`, `change_agree`, `cancel_agree`) is the customer's yes to the exact details Riley stated in its previous reply: the date with its weekday, the time and the designer (for a cancel, the booking). The customer's request, or a time they named or picked, is not yet an agreement: Riley first states the details back and records the yes from the customer's next message. This is a judgement of meaning, so the model makes it; the item labels and the notices that ask for an agreement (`agree_open`, `cancel_agree_open`, `slot_taken`, `slot_none_free` in `checklists.json`) say it in these words. `agree` counts only if it was recorded after the last change of the details it is a yes to (`details` in `checklists.json`: `service`, `style`, `wish_time`, `designer`; for a change the booking, the action, the new time and designer), compared by the row's `updated` time. **The order is the program's:** the step with the booking or change tool (`booking_agreed`, `manage_agreed`) opens only when none of those details was recorded or changed in the current customer message. The navigator and the tools compare each detail's `updated` with the start of the message (`question_start()` in `functions/_salon.py`: `started` in `runs/<run id>/status.json`; one message is one run). So when Riley records a time and the customer's yes in the same message, nothing is booked: Riley states the details and asks, and the tool opens in the next message. The model is expected to act only on a real yes from the customer (see "Known limits" below). A detail written again with the same value keeps its `updated`, so it still counts as from an earlier message. Writing the same words again does not change the row, so it does not count as a new agreement; the notice and the tools say so when an agreement is too old. If the time is not free, the agreement does not count, and the notice tells Riley to find another time. The booking tool checks the same rules again, and checks the free time once more just before writing.
- **The model never gets the bookings.** The reception's access entry in `file_servers/bookings/file_server.json` has `"model": {"booking": []}`: the rights (read all, write) are the reception's, but only its hands (the tools and the navigator) use them, and the model gets no common tool on `bookings`. In the same way, `"model": {"customers": ["list"]}` gives the model only `list` on `customers` (the `book` tool writes it), and `"model": {"answers": ["put"]}` in `file_servers/consult/file_server.json` gives it only `put` on `consult` (its rows are already in Riley's input; a search there finds nothing and once made Riley deny a booking the notice listed). Its notice shows only what the program lets through. Free times are given with no names (a taken time is simply not in the list), and a customer's own bookings are shown only after the identity check.
- **Identity check** (the method of this tutorial): the customer's name and mobile number are written into `consult`. Then the program (`verified_bookings` in `functions/_salon.py`, used by the navigator and the tools) reads every booking and finds those whose name (spaces ignored) and phone (as the same E.164 key) are exactly the same. If there is a match, the notice lists that customer's bookings. If not, it tells Riley to say nothing about bookings. The decision is the program's and does not depend on the browser's customer id, so another device that passes the check can see and change the booking. `change_booking` repeats the check just before it acts. **A real service needs a real identity check (for example a code sent to the phone). That is future work.** A name and a number do not stop another person who knows both.
- **Writing**: the tools `book` and `change_booking` write to `bookings` and `customers` themselves, with the reception's write right (the view's `put`, which checks the fields and keeps old values in the history). The flow functions read with their own access line (`FILES_IN`), write rows by uploading a `.json` file into the table (`_uploads`), and delete rows (`_deletes`). A worker never deletes anything.
- **End of a chat**: "end chat" (`POST /api/end` on the chat server) runs the flow `chat_end`, which deletes this customer's `consult` rows. Rows of a chat that is never ended are deleted by the core one day later (`expire_after`).
- **Words come from the records.** Names, dates, times and prices are not made up by the model: they come from the booking record and the menu. The text to the customer is sent after the designer's answer (approve or decline). The links carry a signed value (HMAC) of the booking id made with `APPROVE_SECRET`, so only the person who got the mail can answer.
- **Reply checks**: before a reply is sent, the program check (`workers/reception/reply_check.py`) refuses any letter that is not Latin (Hangul, Han characters, kana, Cyrillic, Arabic and so on; accented Latin such as café passes, and so do digits, prices, times and phone numbers). The salon's own style names are exempt. A refused reply is written again with the reason. A second refusal sends `reply_fallback`. (Earlier editions also had two checks judged by a model in `reply_checks`. In the OpenAI runs of 2026-12-06 they refused correct replies for reasons outside their standard, and one rewrite they forced said a wrong designer, so this edition has none. Add your own in `reply_checks` of `worker.json` if you need them.)
- **Choice items are recorded as ids.** For an item with fixed choices, such as the service (`service`) or the designer (`designer`), the step notice shows each choice as its id with its name: `Haircut (cut)`, `Jordan (jordan)`, `no preference (any)`, the way it names every item: its label with the id in parentheses. The names come from the data that already has them: designer names and service labels from `salon.json`, other values from `choice_<id>` in the texts of `checklists.json`. Riley (the LLM) decides which id the customer's words mean; the program only checks that the recorded value is an allowed id. A wrong value puts the item back under "Still missing", and the reason lists the ids with their names again. No alias table maps names to ids in the code. (`canonical()` in `functions/_salon.py` only reads a value in any letter case, "Jordan" as `jordan`, and a menu style name written in the service item as its service, "taper fade" as `cut`.)
- **Still missing and ask next**: "Still missing" lists, in checklist order, every required item without an answer and every item whose answer has the wrong form; the first of them is "Ask next". So the style, which is chosen from the menu of the service, is never asked before the service.
- **Two kinds of time**: the program and the records keep 24-hour `HH:MM` (`salon.json`, tools, tables). Customers read 12-hour times with AM and PM ("2:30 PM"). Riley writes `wish_time` as `YYYY-MM-DD HH:MM`, and the program turns times into 12-hour form where a person reads them.

## Known limits

- If the model writes the details and an agreement in the same message (an agreement the customer did not give), that message is blocked. But in the next message the tool opens whatever the customer says, because rows carry only a time to the second, not which message wrote them. The wrong actions that remained in the tests came from this.
- nextop does not change a row's `updated` when the same value is written again. So a real yes written with exactly the same words as an older agreement can stay "old", and the customer is asked again.
- gpt-5.4-mini sometimes marks a request row (`purpose_booking`, `purpose_change`) done by itself. Then no booking or change tool is offered, and the bot may still tell the customer it was done. The designer's approval step (bookings start as pending) is where a person catches wrong bookings.
- The model can convert a weekday to the wrong date. The customer now sees the date before the tool opens and can correct it.

## Results of real runs

Run on 2026-12-06 (a Sunday) with nextop 0.5.0 (installed by `setup.bat` from a wheel, in a fresh `.venv` on Windows 10 with Python 3.11) and OpenAI gpt-5.4-mini for all three workers. A person played the customer and sent one message at a time to the chat server (`POST /api/chat`, as the chat page does). SMTP was not set, so each mail was saved in `outbox/` (with the chat attached) and each text in `outbox/sms_<time>.txt`.

| Chat | Customer messages | What happened |
|---|---|---|
| 1. Booking, date check, change, salon questions | 9 | Taper fade with Jordan "tomorrow" (a Monday, Jordan's day off), then Tuesday 2 PM (taken). Riley offered 1:30 or 2:30 PM, and the customer took 1:30. Riley recorded Wednesday by mistake, and the booking was made for Wednesday, pending. The customer asked about the date, Riley read the booking from the notice, and the customer moved it to Tuesday at 1:30 PM. Parking and payment were answered from the salon guide. `python approve.py 2026-12-09-1330-jordan` confirmed it, and the text went to `outbox/`. |
| 2. Check with a wrong number, then cancel | 3 | A wrong number: no booking was told. The right number: the booking (Tuesday 10:00 AM, Jordan, beach wave perm, $150) was shown. The customer canceled it ("work trip" saved as the reason), and the designer's mail was written. |
| 3. A customer who will not give a phone number | 2 | Riley said why the number is needed, that the chat cannot go on to picking a time without it, and offered booking by phone. |

Chat 1, the turns after the booking (the first turns are at the top of this README):

```
Customer  Hmm, my calendar app says something else. Can you double check the date of my booking?
Riley     Yes — your booking is for Tuesday, December 9 at 1:30 PM with Jordan.
Customer  December 9 is a Wednesday. I wanted Tuesday, December 8 at 1:30 PM. Can you move it?
Riley     I checked it, and your booking is for Tuesday, December 9 at 1:30 PM with Jordan.
          I can't move bookings in this chat, but if you'd like, I can help you ask for a new time.
Customer  Yes please, I want to change it to Tuesday, December 8 at 1:30 PM.
Riley     Done — your booking is now moved to Tuesday, December 8 at 1:30 PM with Jordan.
          It's still pending, so it's held while Jordan checks it. You'll get a confirmation text once it's approved.
```

Chat 2, word for word:

```
Customer  Hi, can you tell me when my appointment is? I'm Emily Carter, 212-555-0199.
Riley     Thanks — I checked, but I couldn't match that name and mobile number to a booking.
          Please double-check your name and number and send them again, so I can look it up for you.
Customer  Oh sorry, it's 212-555-0101.
Riley     Your appointment is:
          - 2026-12-08 (Tuesday) 10:00 AM with Jordan
          - Perm / texture (Beach wave perm) — $150, 150 min
          - Status: confirmed
Customer  Something came up, I need to cancel it please. Work trip.
Riley     Your appointment is cancelled:
          - 2026-12-08 (Tuesday) 10:00 AM with Jordan
          - Perm / texture (Beach wave perm) — $150, 150 min
          - Status: cancelled
```

Model calls: Riley used 1 to 6 calls per message (the limit is 12), Jamie and Sam 1 call each per booking. Riley used about 262,000 tokens over all chats of the test day (including the turns of earlier, broken attempts). The program check refused one draft (it had a Russian word), and the rewrite passed.

What these runs changed in this edition (the same changes are in the Korean and Japanese editions):

- `canonical()` in `functions/_salon.py` (see "Choice values in any spelling" above). gpt-5.4-mini wrote `Jordan` and `taper fade`, the navigator did not count them, and the chat went around in circles.
- Once a booking or a change is done, the notice keeps showing the customer's bookings (`done_before` in `checklists.json`). Before this, Riley answered "that's Tuesday, December 8" from the chat when the booking was on Wednesday.
- When nothing is in progress, the notice says to record a new request as a `purpose_<id>` row first. Without this line, Riley did not start the change request.
- The notice now says to record what the customer already said before asking, never to write a stand-in such as "not said", and to rewrite a value in the right form yourself when the customer's words already say it ("Saturday at 1 PM" with today's date). The model had asked the customer for `YYYY-MM-DD HH:MM` and had filled color questions with "not said".
- The two model checks in `reply_checks` were removed (see "Reply checks" above).
- A menu name written only in the style row's `words` ("balayage") now counts as the style (`menu_names()` in `functions/_salon.py`). gpt-5.4-mini never filled the `style` field, so a chat stayed in the consult step.
- `"notice_max_chars": 3000` in `project.json` `defaults` (the core's default is 2,000), and the added notice sentences were made shorter. With every booking item still missing, the menu, the reasons and those sentences, a first notice reached 2,244 characters, and the core stopped the question.

Slips of the model that remain: the wrong date in chat 1 (the agreement was recorded in the same message as the new time, so the customer did not see the date before the booking); a weekday said wrong once ("Tuesday, December 9"); "I can't move bookings in this chat" once before the change was made.

A platform issue, fixed by the file server rights redesign: in the runs of 2026-12-06 Riley once called `put` with a `title` (and later with `"new": true`), which made a second table in `consult`, and after that every `put` and `list` without a table address failed. nextop 0.5.0 (rights redesign of 2026-12-06) has no `new`, `title` or `purpose` on `put` any more: the first write makes a type's first table, and another table is made only with the `new_table` tool and the `create` right, which the reception does not have. See `PLATFORM_ISSUES.md`.

### Re-run with the file server rights redesign (2026-12-07)

nextop 0.5.0 built after the file server rights redesign (installed by `setup.bat` from the wheel into a fresh `.venv`, Python 3.11), OpenAI gpt-5.4-mini. What the edition needed: type.json `"tools"` is gone, so `"tools": []` of the `booking` type became `"model": {"booking": []}` in the reception's access entry on `bookings`, and `["get", "find", "list"]` of the `customers` type became `"model": {"customers": ["list"]}` (`find` is now `list` with `key`; `get` does not read tables). The code already read and wrote through the views' `list` and `put` only. `nextop check`: OK.

Three chats: (1) a booking chat that never reached the booking step (Riley wrote the bangs answer into the `style` row and kept saying it was recorded; ended with "end chat", and `chat_end` deleted its rows); (2) a booking with a taken time (Jordan, Tuesday 2 PM taken; booked at 2:30 PM, pending; summary mail and memo written; `approve.py` confirmed it and the text went to `outbox/`); (3) a check with a wrong number (nothing told), then the right one, then a cancellation (status `cancelled`, the designer's change mail written). `book` wrote `bookings` and `customers` with the reception's rights (the access log names the part `book`); the flow functions wrote and deleted with their own access lines. Riley's model saw only `list` on `customers` and nothing on `bookings`. One `get` on the `consult` table was refused ("read its rows with list") and cost one call.

What this run changed: when an agreement is older than the last change of the time or designer, the notice gave it as a "Wrong form" with the advice to rewrite the value in its form, and Riley asked the customer again and again without recording the new "yes" (it wrote the old words again, which does not change the row). The notice now has its own line for it (`agree_stale` in `checklists.json`, used in `navigator.py`), and `why_agree_stale` says that the new "yes" is recorded with the customer's new words.

A confirming run on the same day, with the platform's narrowed tool texts (each file server's line names only the tools the step holds, and `get` is offered only for files): two booking chats, both approved with `approve.py`. Riley called no `get` on a table, and no call was refused by the rights. One change: when no designer was recorded, the notice told Riley to choose one of the free designers, and Riley proposed Alex to a customer who had asked for Jordan. `slot_no_designer` in `checklists.json` now says to record the designer the customer named first.

### Re-run after showing choice names (2026-12-07)

Same 0.5.0 wheel (fresh `.venv` by `setup.bat <wheel>`, Python 3.11), OpenAI gpt-5.4-mini, `nextop check` OK. The Korean and Japanese editions had stalled in the consult step: the notice listed the designer and service choices only by id, the model wrote the names (高橋さん, 커트), the program did not count them, and with only wrong values left the notice said "Still missing: -". What changed (all three editions, same code):

- The notice shows each choice as its name with the id in parentheses, as it shows every item: `Jordan (jordan)`, `Haircut (cut)`, `no preference (any)` (see "Choice items are recorded as ids" above). The free designers in `slot_no_designer` and the designers in the `find_times` result use the same form.
- "Still missing" and "Ask next" follow the checklist order and include wrong-form items (see "Still missing and ask next" above).
- `mission.md` and the `words` description in `file_servers/consult/types/answers/type.json`: words holds the item's value, the id or the form the notice gives for an item with choices or a form, and the customer's words otherwise (it said only "close to what the customer said").
- Every sentence the tools return to the model comes from the texts of `checklists.json` (`book_note`, `change_held_note`, `times_not_mine`, ...), so the Korean and Japanese models get it in their language. The five tools are now the same file in all three editions.

One chat (Daniel Kim, 6 messages): "taper fade with Maya this Thursday at 3 PM" with name and number in the first message. Riley first wrote invented items (`customer_name`, `wish_designer`); `put` refused them with the list of item ids, and Riley did not write them again until the customer repeated the name, number and style. When the time was complete, the notice said no designer was recorded and Riley wrote `maya` (the id), Thursday 3:00 PM was free, the customer said yes and `book` made `2026-12-10-1500-maya` (pending). The summary mail and the memo were written; `python approve.py 2026-12-10-1500-maya` confirmed it and the text went to `outbox/`. Riley: 16 model calls, about 64,000 tokens; no reply was refused by the reply check.

Slips that remain (model): it asked again for the name, number and style the customer had given in the first message, and it said Maya's hours from the salon guide before the time was checked (correct here).

### Re-run with the navigator's timing check (2026-12-08)

nextop 0.5.0, gpt-5.4-mini. The navigator offers `book` and `change_booking` only when the details were written in an earlier customer message than the current one, the agreement was written after them, and the time is free. In the same test scenarios, actions done without the customer's yes to stated details fell from 6/20 to 1/17 (en), 5/7 to 1/6 (ko) and 4/13 to 1/12 (ja). In the English runs no action ran on a wrongly converted date. The remaining cases are described in "Known limits".

## Settings

### LLM (`project.json`, `workers/*/worker.json`, `.env`)

The default is the OpenAI API. `LLM_BASE_URL` in `.env` is `https://api.openai.com/v1` (`project.json` reads it as `"base_url": "{env:LLM_BASE_URL}"`), and `"model"` in each `workers/*/worker.json` is `gpt-5.4-mini`. Put your OpenAI API key after `LLM_API_KEY=` in `.env`. Another OpenAI-compatible API works too: change `LLM_BASE_URL` in `.env` and the model names.

### Text messages (SMS)

The default is `SMS_MODE=outbox` in `.env`. No text service is used, and each text is written to `outbox/sms_<time>.txt`.

To send real texts:
1. Sign up for a text service and get a sender number. The code is ready for Twilio.
2. In `.env`, set `SMS_MODE=twilio` and fill `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN` and `TWILIO_FROM` (your Twilio number, like `+15550100000`).
3. Note: `sms_twilio` in `functions/_notify.py` is written from Twilio's documentation and has not been tried against the real service. First send one to your own number.
4. For another service (Vonage, Amazon SNS and so on), write a function `def sms_vonage(to, text)` in `functions/_notify.py`, add it to `PROVIDERS = {..., "vonage": sms_vonage}` and set `SMS_MODE=vonage`.

### Approve links (`APPROVE_SECRET`, `PUBLIC_URL`)

- Put any long random text after `APPROVE_SECRET=` in `.env`. It signs the links, so keep it private. If it is empty, no designer mail is sent, and the notice tells you to fill it in.
- `PUBLIC_URL` is where the links in the mail start. The default `http://127.0.0.1:8771` opens only on this computer. If the designer will tap the link on a phone, set an address the phone can reach and start the server with `python chat_server.py --host 0.0.0.0`. With no public server, use `python approve.py <booking id>` instead.

### Mail (SMTP)

By default (`SMTP_HOST` empty) no mail is sent: each mail is saved, attachments included, as `outbox/mail_<time>.eml` (next to the text messages in `outbox/`), and the result says "SMTP is not set, so the mail was saved to outbox/mail_<time>.eml". Open the file with a mail program.

To send real mail, fill `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER` and `SMTP_PASS` in `.env`. Port 587 uses STARTTLS and 465 uses SSL (any other port sends without encryption, so use it only for a test server on your own computer). The example host `smtp.example.com` counts as empty. The optional `MAIL_MODE=outbox` always saves and `MAIL_MODE=smtp` always sends; when it is empty, `SMTP_HOST` decides.

- `MAIL_TEST_MODE=1` (default): every designer mail goes to the one address `OFFICE_EMAIL`. Keep this at first. If `OFFICE_EMAIL` is empty, a mail saved in `outbox/` is addressed to `unknown@localhost`.
- For real use: set `MAIL_TEST_MODE=0` and change each designer's `email` in `salon.json` (now `example.com` placeholders) to a real address.

Write passwords only in `.env`, and never upload or share `.env` (it is in `.gitignore`).

## What to try next

- A real identity check: send a code to the phone and check it (now only the name and number are compared)
- When a booking waits too long for approval (for example one day), remind the designer or release the slot: a separate flow that looks at the date
- Days off and lunch breaks for each designer (`salon.json` and the `free_starts` function)
- A reminder text the day before a booking
- Add events and a price list to the salon guide (`file_servers/shop_info/documents/`)
- Real concurrent booking: now two chats booking the same slot at the same moment are checked just before the write, in one process only. A real service keeps bookings in a database that refuses the second one
