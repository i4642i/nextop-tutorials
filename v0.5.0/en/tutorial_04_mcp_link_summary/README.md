# Tutorial 4. A "link summary assistant" built from well-known MCP servers

Give it 1 to 3 web page addresses. It reads the pages, picks 3 key points from each, saves an English summary report (Markdown) in `reports/` and mails it. Two workers (reader, writer) do the work, and **every tool they use comes from official MCP reference servers**. Not one line of tool code was written, and no API key is needed for the tools.

This is the English edition: the report, the headline and the mail are in English. The Korean edition (`../../ko/tutorial_04_mcp_link_summary`) writes the same report in Korean.

## MCP in three lines

- MCP (Model Context Protocol) is an open standard for how AI programs use outside tools and data.
- An MCP server offers tools (for example: fetch a web page, write a file), and an MCP client such as nextop takes those tools and gives them to workers.
- So by writing one entry in `project.json` for a server that already exists, a worker gets its tools without any tool file.

## What this tutorial shows

- Connecting three existing MCP servers by name and start command only (`mcp_servers` in `project.json`)
  - `fetch`: fetches a web page and turns it into Markdown text (`mcp-server-fetch` 2026.11.4, Python, run with `uvx`)
  - `time`: tells today's date and weekday in a time zone (`mcp-server-time` 2026.11.4, Python, run with `uvx`)
  - `filesystem`: reads and writes files. In this tutorial it may write in **one folder only**, `reports/` (`@modelcontextprotocol/server-filesystem` 2.2.0, Node.js, run with `npx`)
- A server's tools are registered as `<server name>__<tool name>`: `fetch__fetch`, `time__get_current_time`, `filesystem__write_file` ... A worker gets them by listing those names in `tools` of its `worker.json`.
- A project note on a server's tool when its own description is not enough (`notes`): `write_file` of `filesystem` gets "write a bare file name" (see the Korean edition's first real run for why).
- Secret values as `{env:NAME}`: these servers need no key, but for a server that does, write only the name of the `.env` variable, as in `"env": {"API_KEY": "{env:MY_KEY}"}`. The value never shows in records, check messages or tool results.
- What a worker copies is checked by the program: the program reads the saved report file and checks that every address is there word for word, that today's date is there, and that it is English: only letters of the writing systems English uses (Latin, and Greek for symbols), so no Chinese characters, kana, Hangul, Devanagari, Cyrillic, ... (`workers/writer/checks.py`; the letter check is `english_errors` in `functions/_links.py`, which reads each letter's writing system from its Unicode name). No check is judged by a model.

## What you will have at the end

Avery (reader) fetches each address with `fetch__fetch` and writes its title and 3 key points. Pages are named by **number**, not by address (the program carries the addresses). Blake (writer) gets today's date with `time__get_current_time`, writes the report and saves it in `reports/` with `filesystem__write_file`. Finally the program (`mail_report`) **reads the saved file** and mails it as the body and as an attachment. A failed mail does not stop the flow: the reason is kept in the result, and the report stays in `reports/`.

### A real run (2026-12-07)

Model: gpt-5.4-mini through the OpenAI API, nextop 0.5.0 (installed by `setup.bat` in a fresh `.venv`; on the first run on a computer `uvx` and `npx` download the three MCP servers). Input: the two pages of `input.json` (the MCP introduction of the official docs and the English Wikipedia article on the Model Context Protocol). The sentences change with the model and the pages every time.

Mail subject: `[Link summary TEST] MCP links AI applications to external tools and data sources. (2 links)` (`[Link summary TEST]` is there only in test mode, `MAIL_TEST_MODE=1`). SMTP was not set, so the mail was saved as `outbox/mail_<time>.eml`. The attachment is this file exactly, `reports/links_20261207-114521.md`, and the body is the same text with one more line at the end that names the file in `reports/`:

```
# Link summary · 2026-12-07 (Mon)

## 1. What is the Model Context Protocol (MCP)?
URL: https://modelcontextprotocol.io/docs/getting-started/intro
- MCP is an open-source standard for connecting AI applications to external systems.
- It lets AI applications connect to data sources, tools, and workflows.
- The page compares MCP to a USB-C port for AI applications and lists example uses and broad ecosystem support.

## 2. Model Context Protocol - Wikipedia
URL: https://en.wikipedia.org/wiki/Model_Context_Protocol
- MCP is an open standard and open-source framework introduced by Anthropic in November 2024.
- It standardizes how AI systems integrate and share data with external tools, systems, and data sources.
- The page says MCP provides a standardized interface for reading files, executing functions, and handling contextual prompts.

## In one line
Both pages describe MCP as a standard that connects AI systems with external tools and data sources.
```

What I checked: the points say what the pages say (the open-source standard, the USB-C comparison, Anthropic and November 2024, reading files, executing functions and contextual prompts), both addresses are word for word the input's, and the date is the one the time server gave, 2026-12-07 (Monday). There are no letters of another language. The mail file has the report attached. Nothing was sent back by the program: Avery fetched each page once and saved the notes at the first try, and Blake wrote the bare file name at once (thanks to the `notes` on `write_file`).

**The reader should read at most the first 5,000 characters of a page.** Avery calls `fetch__fetch` once per page with `max_length` 5000, and the mission says not to page on with `start_index`, even when the result ends with the note that the content was cut. The mission is a request to the model, not a rule the program enforces: in an earlier run (2026-12-06) the model still fetched the second part of the Wikipedia article once (`start_index` 5000), which cost one more model call (6 calls, 15,319 tokens).

**Time and cost** (gpt-5.4-mini through the OpenAI API, 2026-12-07, nextop 0.5.0; it changes with the model and the internet):

| Work | Model calls | Tokens |
|---|---|---|
| Avery: fetching 2 pages + writing the key points | 2 | 5,191 |
| Blake: date + writing and saving the report + saving the result | 3 | 5,071 |
| Mail (saved to `outbox/`) | 0 | 0 |
| Whole flow (5 model calls; the limit is 14 per worker) | 5 | 10,262 (11.4 s; the whole command about 15 s) |

## Time and what you need

About 30 minutes. You read a finished project, fill in the settings and run it.

- Python 3.11 to 3.13 and nextop 0.5.0 with MCP: `setup.bat` in step 0 below installs everything (by hand: `pip install -r requirements.txt`). `requirements.txt` pins nextop 0.5.0 and `"nextop": ">=0.5,<0.6"` in `project.json` says which versions this project needs (with another version, `nextop check` tells you how to fix it). If another nextop is already installed, `setup.bat` installs 0.5.0 in its place and shows the installed version at the end.
- [uv](https://docs.astral.sh/uv/) (in `requirements.txt`, so `setup.bat` installs it): `uvx` downloads the Python MCP servers (fetch, time) and runs each in its own environment
- Node.js 24 or newer: `npx` downloads and runs the filesystem server
- An OpenAI API key (the default; any other OpenAI-compatible API that supports tool calls works too, see Settings below)
- SMTP settings of a mail account (optional; without them the mail is saved as a `.eml` file in `outbox/` instead of being sent, and the report stays in `reports/`)
- The internet the first time (`uvx` and `npx` download the servers); after that they come from the local cache.

You could also install the servers with `pip install mcp-server-fetch`, but they need `mcp` 2.3 or newer and would upgrade the `mcp` nextop itself uses. With `uvx` every server has its own environment and an exact version.

## nextop features you learn here

- `mcp_servers` in `project.json`: three stdio servers (command, arguments, time limit)
- The MCP tool name rule `<server>__<tool>` and a worker's `tools` list
- Project notes (`notes`): adding how to use a server's tool in this project to the server's own description
- Narrowing a server's rights: the filesystem server can write only in the folder given as its argument (`reports`)
- The flow check (`nextop check`) starts the servers, gets their tool lists and checks that every tool a worker names exists
- A program check (`checks.py`) that reads the file an MCP server wrote
- An end block (`mail_report`) whose failed mail does not stop the flow

## Step by step

Open PowerShell in this folder (`en/tutorial_04_mcp_link_summary`).

### 0. Install: run setup.bat

Double-click `setup.bat` in this folder, or run `.\setup.bat` in PowerShell. On the first run it installs everything this tutorial needs.

- It finds Python 3.11 to 3.13. If there is none, it installs Python 3.12 with winget (then open a new terminal and run `setup.bat` again)
- It makes a virtual environment `.venv` in this folder and installs `requirements.txt` (nextop[mcp] 0.5.0, uv and the rest). To try a nextop that is not on PyPI yet, give it the path of a wheel file, like `setup.bat C:\downloads\nextop-....whl` (or set the environment variable `NEXTOP_WHEEL`), and only nextop is installed from that file. The wheel must match your Python version (`cp311` means Python 3.11)
- When there is no `.env`, it copies `.env.example` to `.env` and lists the names to fill. You type the key values into `.env` yourself
- It ends with `Setup OK` and the installed nextop version

This tutorial also needs Node.js (the filesystem server runs with `npx`). `setup.bat` does not install Node.js: when `npx` is missing it tells you to run `winget install -e --id OpenJS.NodeJS.LTS` and stops. After installing, open a new terminal and run `setup.bat` again. The first run needs the internet, because `uvx` and `npx` download the servers.

You can run it again at any time (an existing `.venv` and `.env` are kept). Run the commands below with the virtual environment on:

```powershell
.venv\Scripts\activate
```

To install by hand instead:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

### 1. Look at the folders

```
project.json             project settings (LLM connection, three MCP servers)
input.json               the run input: {"links": "address1\naddress2"} (one address per line, 1 to 3)
workers/reader           Avery: fetching pages (fetch__fetch), 3 key points
workers/writer           Blake: the date (time__get_current_time), saving the report (filesystem__write_file)
functions/intake.py      start block: reads the addresses, numbers them and names the report file
functions/mail_report.py end block: reads the saved report and mails it (the flow goes on when the mail fails)
functions/_links.py      settings, reading addresses, the date in the time zone, mail (helpers)
flows/link_summary.json  intake -> Avery -> Blake -> mail_report
reports/                 where reports are saved (the only folder the filesystem server may write in)
```

There is no `tools/` folder. All tools come from the MCP servers.

### 2. Fill in the settings

`setup.bat` already made `.env` from `.env.example` (do not copy it again: that would overwrite what you filled in). Open it and fill in the values:

```powershell
notepad .env
```

(Save it as "UTF-8".) See "Settings" below.

### 3. Check the flow

```powershell
nextop check
```

You should see `OK: mcp link summary (workers 2, tools 20, flows 1, file servers 0)`. The 20 tools are 1 from fetch, 3 from time and 16 from filesystem (the workers get only 3 of them). When a server cannot start you see why, and what the server wrote to its standard error is in `runs/mcp/<server name>.log`.

### 4. Run it

```powershell
nextop run --flow link_summary --input input.json
```

After about 20 seconds (it depends on the model) you see `run <id>: done`. At first `MAIL_TEST_MODE=1`, so the mail goes only to `OFFICE_EMAIL`. To summarize other pages, change `links` in `input.json` (one address per line, separated by `\n`, at most 3).

### 5. Look at the results

- the `OFFICE_EMAIL` inbox: a mail whose subject starts with `[Link summary TEST]`; the body and the attachment (.md) are the report
- `reports/links_<date-time>.md`: the report
- `runs/<run id>/blocks/<block>/attempt-1/`: `inputs.md` (what the model got), `calls.jsonl` (model calls), `tools.jsonl` (MCP tool calls and results, and the sentences the checks sent back)
- `runs/<run id>/blocks/mail_report/attempt-1/output.json`: whether the mail really went out by SMTP (`sent`; in outbox mode it is false and `note` names the saved `.eml` file) and why (`note`)

### 6. Look at it in the studio

```powershell
nextop studio
```

Pick the flow `link_summary` in the browser to see intake → Avery → Blake → mail_report. The TOOLS tab lists the MCP tools with their server (`MCP server fetch` and so on) and each server's state (its number of tools, or why it cannot be used). A tool test run sends the server one call (for example `time__get_current_time` with `{"timezone": "Asia/Seoul"}`). Restart the studio after changing a server's settings (the studio keeps its connections while it runs).

## How it works

```
intake (program)   numbers the addresses (1, 2, 3) and names the report file
   |
   +--> Avery (reader)   <-- MCP: fetch__fetch (once per page)
   |        per page number: title and 3 key points (no addresses)
   |        checks.py: each page once, 3 key points, English only
   |        v   notes
   +--> Blake (writer)   <-- MCP: time__get_current_time (today's date), filesystem__write_file (saves in reports/)
   |        the report: date, per page the title, address, key points, one line for all
   |        checks.py: reads the saved file: every address, today's date, English only
   |        v   report (file name, one-line headline)
   +--> mail_report (program)  reads the file in reports/ and mails it; a failure only leaves the reason
```

- Avery names pages only by number. The addresses are in the list intake made, and Blake copies them from that list. Whether the copied addresses are right, letter for letter, the program checks in the saved file.
- The program (intake) names the report file. Blake saves it under that name, and the mail block reads the file of that name. What goes into the mail is the file saved on disk, not text a model put in its output.
- The filesystem server cannot read or write outside the `reports` folder it was given as an argument. The worker got only one of its tools, the write tool.
- **The time zone is Asia/Seoul**, as in the Korean edition (this edition changes only the language). To use your own, change it in three places that must agree: `--local-timezone` of the time server in `project.json`, `timezone` in `workers/writer/mission.md`, and `SEOUL` in `functions/_links.py` (the date the check expects).

## Settings

### LLM (`project.json`, `workers/*/worker.json`, `.env`)

The default is the OpenAI API: `LLM_BASE_URL` in `.env` is `https://api.openai.com/v1` (`project.json` reads it as `"base_url": "{env:LLM_BASE_URL}"`) and `"model"` in each `workers/*/worker.json` is `gpt-5.4-mini`. Put your OpenAI API key after `LLM_API_KEY=` in `.env`. Any other OpenAI-compatible API works too: change `LLM_BASE_URL` in `.env` and the model names.

### MCP servers (`mcp_servers` in `project.json`)

```json
"mcp_servers": {
  "fetch": {"transport": "stdio", "command": "uvx",
            "args": ["--from", "mcp-server-fetch==2026.11.4", "mcp-server-fetch"], "timeout": 120},
  "time": {"transport": "stdio", "command": "uvx",
           "args": ["--from", "mcp-server-time==2026.11.4", "mcp-server-time", "--local-timezone", "Asia/Seoul"],
           "timeout": 120},
  "filesystem": {"transport": "stdio", "command": "npx",
                 "args": ["-y", "@modelcontextprotocol/server-filesystem@2.2.0", "reports"], "timeout": 120,
                 "notes": {"write_file": "..."}}
}
```

- The versions are pinned exactly (`==2026.11.4`, `@2.2.0`). Without a pin, a new version may be downloaded one day and behave differently.
- `timeout` 120 seconds: room for downloading the server on the first run.
- The commands run in this folder (the default `cwd`), so `reports` is this folder's `reports/`.
- The fetch server follows each site's robots.txt by default and does not read addresses on this computer or a private network (127.0.0.1, 192.168.x.x).

### Mail (SMTP)

By default (`SMTP_HOST` empty) no mail is sent: the mail is saved, with the report attached, as `outbox/mail_<time>.eml` in this folder, and the result says "SMTP is not set, so the mail was saved to outbox/mail_<time>.eml". Open the file with a mail program.

To send real mail, fill in `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS` and `OFFICE_EMAIL` in `.env`. Port 587 uses STARTTLS and 465 uses SSL (any other port sends without encryption, so use it only for a test server on your own computer). The example host `smtp.example.com` counts as empty. The optional `MAIL_MODE=outbox` always saves and `MAIL_MODE=smtp` always sends; when it is empty, `SMTP_HOST` decides.

If mail is to go out by SMTP (`MAIL_MODE=smtp`, or `SMTP_HOST` filled in) but `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS` or the recipient is empty, the run stops at the first block (`intake`) before any model call, and the error names what to put in `.env`.

- `MAIL_TEST_MODE=1` (default): the mail goes only to `OFFICE_EMAIL` and the subject starts with `[Link summary TEST]`.
- For real use: set `MAIL_TEST_MODE=0` and fill in `MAIL_TO=a@example.com,b@example.com` (several, comma separated).

Passwords and keys go only in `.env`. Never commit or share `.env` (it is in `.gitignore`).

## Adding another MCP server

Most well-known MCP servers connect with one line of "start command + arguments". The steps are always the same.

1. In `mcp_servers` of `project.json`, write a name (lower-case letters, digits, `_`) and how to start it. Pin the version exactly.
2. Run `nextop check` to see the tool names (`<server name>__<tool name>`; the studio's TOOLS tab shows them too).
3. Write the name in `tools` of the `worker.json` of the worker that uses it, and say when to use it in that worker's `mission.md`. When the server's description does not say enough about how to use it, add `notes`.

Example 1. A stdio server that needs a key (the value in `.env`, only the variable name in `project.json`):

```json
"github": {"transport": "stdio", "command": "npx",
           "args": ["-y", "@modelcontextprotocol/server-github@<version>"],
           "env": {"GITHUB_PERSONAL_ACCESS_TOKEN": "{env:GITHUB_TOKEN}"}}
```

Example 2. Connecting over http (Streamable HTTP) to a server that already runs somewhere. If a place offers the same fetch tool over http (for example a company MCP gateway that wraps the fetch server):

```json
"fetch": {"transport": "http", "url": "https://<server host>/mcp",
          "headers": {"Authorization": "Bearer {env:FETCH_TOKEN}"}}
```

With the same server name the tool name (`fetch__fetch`) stays the same, so the workers need no change. nextop does not start an http server, it only connects (the server has to be running already).

## Try next

- Take search words instead of addresses: add a search MCP server (Brave Search, for example) and let Avery read the addresses it finds
- Get the same pages summed up every day: register `nextop run --flow link_summary --input input.json` in Windows Task Scheduler (or cron)
- Compare with earlier reports: give Blake `filesystem__read_text_file` and let it write what changed since yesterday's report in `reports/`
