# Platform issues found while building tutorial 1 (US edition)

This edition is a port of the Korean edition's navigator design (`../../ko/tutorial_01_hair_salon`). The issues found while that design was built, and how each was fixed or left, are in `../../ko/tutorial_01_hair_salon/PLATFORM_ISSUES.md` (T1-T6 for nextop 0.4.0). This file lists only what the port itself showed.

## nextop 0.4.0 from PyPI (2026-11-28)

Checked with nextop 0.4.0 installed from PyPI by `setup.bat` into a fresh `.venv` (no platform checkout on the path). `nextop check`: OK; offline tests: 45 passed. Real chats: 4 chats (booking with a style and a taken time, two requests in one message, see / change / cancel with a wrong phone first, a refused phone). Nothing was worked around by changing the platform.

### Fixed since earlier editions
- The `country` setting of the `phone` field type (0.3.1) is accepted in a type folder's `type.json`: the bookings and customers phone fields use `"country": "US"`, and the edition no longer ejects its own phone part.

### Notes (model, not platform)
- No reply mixed another language. The English-only reply check refused 0 drafts; the reply LLM checker refused 2 and the rewrites passed (an invented "no charge for canceling"; a phone explanation that did not say the booking cannot go on without it).
- The model sometimes offered two or three times where the step asks for one, and once suggested a morning time before the designer's start.

## nextop 0.5.0 (v0.5.0 edition, 2026-12-06)

Checked with the 0.5.0 build: `nextop check` OK. What changed for this tutorial:

- `max_calls` of `project.json` `defaults` is now applied (0.4.0 gave every worker 40 calls). This tutorial's limit is 12; the real runs stayed within it.
- A value read from `{env:NAME}` and listed in `"secrets"` is shown as `<hidden>` in records and the console; an `{env:}` value that is not hidden gives a `nextop check` warning naming the field.
- `nextop run` prints a `records: <run folder>` line after `run <id>: done` (and after a failed start).
- The LLM address is read from `.env`: `"base_url": "{env:LLM_BASE_URL}"` in `project.json` and `LLM_BASE_URL=https://api.openai.com/v1` in `.env.example`, as in a new project made by nextop 0.5.0.
- Real run with OpenAI gpt-5.4-mini (2026-12-06, fresh `.venv`, 0.5.0 wheel built from the platform commit 8d4bd92): 3 chats (booking, change, approve with `approve.py`; check with a wrong number, then cancel; a refused phone), every result checked in `memos/` and `outbox/` (designer mails with the chat attached, change and cancel mails, the confirmation text). Riley used at most 6 calls per message, Jamie and Sam 1 each. The tutorial fixes those runs needed are listed in the README ("Results of real runs").

### A `put` with a title split a one-table file server (platform; partly fixed)
- In one chat Riley called `put` on `fs://consult` with `title` and `purpose`. The core made a second table unit (`fs://consult/038`) next to `fs://consult/001`. Since then every `put` without a table address answers "Several tables take put: give one of fs://consult/001, fs://consult/038. Or give title (and purpose) to make a new table.", and a `list` without one gets the same kind of error (`table_for` in the core finds two tables).
- The navigator reads `consult` with `view.list()`, so for every customer (not only that chat) it saw no rows and said "No request is recorded yet"; no chat could book any more. The extra (empty) table stays until a person deletes it.
- Seen in runs `20261206-154824-63b1` (the `put` with the title), `20261206-154935-3d23` (the next customer's `put`: "Several tables take put") and `20261206-154954-58f6` (the notice without records).
- Not worked around in the tutorial. Possible platform fixes: refuse a new table in a file server whose type folder has one keyed table type, or let `list`/`find` without an address read every table the worker may see.
- Rerun on 2026-12-06 with the wheel that has platform commits 47991ed (a new table only with `"new": true`) (and 71045cf): titled puts now go to the one table. Still open: when the customer asked for "a brand-new table titled ...", Riley sent `"new": true, "title": ..., "purpose": ...`, the core made `fs://consult/029`, and the next `put` without an address failed again ("Several tables take put: give one of fs://consult/001, fs://consult/029."), with the navigator seeing no records (runs `20261206-165416-899a`, `20261206-165449-2ed2`). Removed by hand with `nextop delete fs://consult/029 --as person:owner`. A file server whose type folder has one keyed table type could refuse `"new": true`, or `list` could read every table.
- Fixed by the file server rights redesign (2026-12-06, see below): `put` has no `new`, `title` or `purpose` any more, the first write makes a type's first table, and another table needs `new_table` and the `create` right, which the reception does not hold.

## nextop 0.5.0 with the file server rights redesign (2026-12-07)

Checked with the 0.5.0 wheel built from the platform commit ed2a7ea (branch naw-fixes-0.4.1), fresh `.venv` by `setup.bat <wheel>`, Python 3.11. Before the edit, `nextop check` gave two errors: type.json `"tools"` was removed, in `bookings` (type `booking`) and `customers` (type `customers`).

- `"tools": []` of `booking` moved to the reception's access entry on `bookings` as `"model": {"booking": []}`; `["get", "find", "list"]` of `customers` moved as `"model": {"customers": ["list"]}` (`find` is `list` with `key` now, and `get` does not read tables). The run deployed exactly that: `bookings` reception `[]`, `customers` reception `["list"]` (runs/<id>/file_servers/*/tools.json).
- The code needed no change: the tools and the navigator use only the views' `list` and `put`, and the flow functions use `_uploads` and `_deletes`. No `view.find`, `view.mark` or `get` on rows.
- Real run with OpenAI gpt-5.4-mini: 3 chats (see the README, "Re-run with the file server rights redesign"). Bookings, customers, the designer's answer (an upload with `to` changes the existing row) and the chat end (delete) all worked with the rights as written. No write was refused by the rights.

### Platform text found in this run (not worked around; all three fixed in the platform)
- `nextop/prompts/en.json:202` `file_server_shown_depth` (the line under a file server shown with `"show": 2`): "open anything deeper with get(address)". Since the get / list split, `get` refuses a table or row address, so for a table the sentence points to the wrong tool. In run `20261207-022136-e421` Riley called `get` on `fs://consult/001` and was refused ("read its rows with list"). Suggested fix: name `list` for tables and `get` for files in that sentence (ko / ja packs too).
  - Fixed: the sentence now only says how deep the shown nodes go (`file_server_shown_depth`, checked at platform commit 7135f7c), and the step's tool texts say `get` opens files and parts only.
- `nextop/file_server/__init__.py:2066` `section()` (`tools = self.fs.tool_names(name)`): the line "Your tools for this file server: upload, put, get, list, query, grep" is not narrowed by the step's `"tools"`. In the consult step the model has only `put`, `get` and `query`, and the refusal above names `list`, which it does not have there. Suggested fix: list only the tools the worker has in the current step.
  - Fixed: `section()` is narrowed to the tools the step holds (`narrow`, called with the step's tools, platform commit 7135f7c). In the consult step the line is now "Your tools for this file server: put, query" for `consult` and "get, query" for `shop_info`.
- `nextop/validate/precheck.py:955`: the conversion example for type.json `"tools"` keeps `get` for a table type (for `customers` it suggests `["get", "list"]`). `get` always refuses on a table, so the example could leave it out for table types.
  - Fixed: the example leaves out tools a type cannot have (no `get` for a table type, `find` becomes `list`, `mark` dropped; `precheck.py:953`).

### Confirming run (2026-12-07, wheel from the platform commit 7135f7c)
Fresh `.venv` by `setup.bat <wheel>`, Python 3.11, OpenAI gpt-5.4-mini, `nextop check` OK. Two booking chats (Jordan, Tuesday 2 PM taken; booked at 2:30 PM and 3:00 PM, pending; summary mails and memos written; both approved with `approve.py`, the texts went to `outbox/`; the second chat ended with "end chat" and `chat_end` deleted its rows). 17 `put`, 4 `query`, 4 `find_times`, 4 `book`, 1 `price_quote`: no `get` on a table or row, no call refused by the rights. The two `book` refusals were the tutorial's own agreement check (a taken time; an agreement older than the new time), and the next `book` went through.
- Tutorial fix from this run: when no designer was recorded, the notice (`slot_no_designer` in `checklists.json`) told Riley to choose one of the free designers. In the first chat the customer had asked for Jordan in the first message, Riley had not recorded it, and it proposed Alex. The sentence now says to record the designer the customer named first; in the second chat Riley recorded Jordan and looked for Jordan's free times.

## The consult-step stall in the Korean and Japanese editions (fixed in the tutorial, 2026-12-07)

Same wheel (branch naw-fixes-0.4.1, code 9a84ff8), fresh `.venv` by `setup.bat <wheel>`, Python 3.11, OpenAI gpt-5.4-mini. Not a platform problem: the tutorial's own notice and tools. The fix is the same code in all three editions.

- **What happened** (ko and ja runs of 2026-12-07): the notice showed a choice item only by its ids ("designer: takahashi, nakamura, kobayashi, any"), the model recorded the names the customer used (高橋さん, カット, 민호 실장님, 커트), the program did not count them, and the chat stayed in the consult step. With only wrong-form items left the notice said "Still missing: -", and a style waiting for its service was "Ask next" before the service.
- **Fix**: the notice shows each choice as its name with the id in parentheses, the way it names every item (`Jordan (jordan)`, `高橋（takahashi）`, `민호 실장(minho)`, `no preference (any)`). The names come from the data that has them: designer names and service labels from `salon.json`, other values from `choice_<id>` in the texts of `checklists.json` (`choice_entry`, `choice_name` and `choice_list` in `functions/_salon.py`). The model decides which id the customer's words mean; `canonical()` is unchanged (no alias table), and a wrong value lists the choices with their names again. "Still missing" lists every required item without an answer and every wrong-form item, in checklist order, and the first of them is "Ask next" (`collect_lines` in `navigator.py`). Each item's form is given once per notice (the item asked next, or the "Wrong form" line).
- A first try showed the choices as `id (name)`. In the Korean run the model kept writing the names: every item in the notice is "label (id)", so the part in parentheses read as the name. With `name (id)` the parenthesized part is the id everywhere.
- The mission and the `words` field description of `consult` said "words: close to what the customer said", which contradicted "write the id". Both now say: for an item with choices or a form, the id or the form the notice gives; otherwise close to the customer's words.
- Every sentence a tool returns to the model now comes from the texts of `checklists.json` (`book`, `change_booking`, `find_times`, `price_quote`, `verify_customer`; before, `book` gave the Korean and Japanese models an English note). The five tools are the same file in all three editions; `find_times` also reads its designer list from `salon.json` in every edition.
- Runs: en 1 chat (taper fade with Maya, booked, approved, text in `outbox/`); ko 3 chats (1: stalled with `id(name)` choices, ended; 2: stalled the same way, ended; 3 after the name(id) and words fixes: booked with Minho, approved); ja 2 chats (both booked with a named designer and approved). See the README.
- What remains (model): a value is often written once and not rewritten when the notice says it has the wrong form; the model rewrote it when a tool result named the problem (a `book` refusal, a `put` refusal of an unknown item). The notice is in the system prompt and the `put` result says only that the row was written. A field type part cannot refuse `words` for a choice item at `put`, because its check gets the field and the value, not the row's `item` (platform improvement candidate, not a bug).
