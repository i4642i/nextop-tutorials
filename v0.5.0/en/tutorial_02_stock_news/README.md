# Tutorial 2. A "tomorrow's stock outlook" mail every morning

> **Not investment advice · an outlook made from the news**

The flow collects the latest articles about NVIDIA, Apple, Micron and SpaceX from US financial news sites, writes for each company a direction for the next trading day (up, flat, down) and the reasons, each reason backed by a paragraph of an article, and sends it all in one mail. Two workers do the work (collect, analyze); the program writes the mail.

This is the US edition: four US stocks, English articles from US news sites only, English mail, and US colors (green up, red down). The Korean edition (`../../ko/tutorial_02_stock_news`) covers Samsung Electronics, SK hynix, NVIDIA and SpaceX in Korean.

## What you will have at the end

Quinn (news collector) searches the news once per company, keeps only real articles and uploads them to the file server `news` (tagged with the company name; an article whose address is already stored is never uploaded again). Which stored articles each company has, and its status (ok, thin, none), **the program** writes from those tags (`workers/collector/fill.py`), counting the articles of earlier runs too; Quinn never types an address. Dana (stock outlook analyst) talks about one company at a time (besides the plan, its input holds only that company: its article cards and its scan entry with the collection status), writes the direction and the reasons, and gives every reason the address of the article paragraph that shows it (for example `fs://news/003#1.2`). The paragraph text in the mail is copied from the article by **the program, not a model** (a model cannot change a letter while copying). The program also checks that the address is a body paragraph of an article Dana may read; when it is not, Dana gets it back. Two reasons may cite the same paragraph; the mail then prints it once and says "the same paragraph as reason 1". The program writes the mail: titles, dates and addresses come from the stored article files (it never trusts an address a model typed).

SpaceX listed on Nasdaq in June 2026 (SPCX). If you add a company that is not listed, the mail says it has no share price and writes the direction as news mood only (mostly good news, mixed or quiet, mostly bad news).

**A real run (model: gpt-5.4-mini through the OpenAI API, nextop 0.5.0).** This mail came from a real Tavily search and a real model on 2026-12-07 (a Monday, so the next trading day is Tuesday, Dec 8), on an empty article store. It changes with the articles and the model every time.

Subject: `[Stock outlook TEST] 2026-12-08 (Tue) NVIDIA Down, Apple Down, Micron Up, SpaceX Flat` (`[Stock outlook TEST]` is there only in test mode, `MAIL_TEST_MODE=1`. The mail goes as plain text and HTML, and the same content is saved as `outlooks/2026-12-08.txt` and `.html`.)

```
* Not investment advice · an outlook made from the news

Stock outlook for 2026-12-08 (Tue) (news collected 2026-12-07 (Mon))

▼ NVIDIA: Down
▼ Apple: Down
▲ Micron: Up
▶ SpaceX: Flat

## NVIDIA (NVDA (Nasdaq)) · Down
In the news: Recent articles center on NVIDIA's stock drop, analyst support, record revenue, and leadership and regulatory concerns.
1. The latest article says NVDA stock fell sharply and that regulatory issues and the congressional interview of Jensen Huang could weigh on the shares in the short term.
   Article: Nvidia Stock (NVDA) Dives over 7% Despite Praise from Goldman Sachs (2026-12-04)
   https://finance.yahoo.com/markets/stocks/articles/nvidia-stock-nvda-dives-over-225209736.html
   Cited paragraph: "[...] While Schneider has a bullish rating and price target for Nvidia, he did note some concerns in his note. That includes ongoing regulatory issues affecting the company, as wel ..."
2. The earlier article says the stock was down 7.6% even after a Buy rating, which shows the negative price action is currently overriding the positive analyst view.
   Article: Nvidia Stock (NVDA) Dives over 7% Despite Praise from Goldman Sachs (2026-12-04)
   https://finance.yahoo.com/markets/stocks/articles/nvidia-stock-nvda-dives-over-225209736.html
   Cited paragraph: "Nvidia (NVDA) stock was down 7.6% on Friday, despite praise from a top Wall Street analyst. Goldman Sachs analyst James Schneider reiterated his support for Nvidia in a note to cli ..."
3. The newer article points to a shaky market backdrop and AI spending concerns that are hurting chipmakers, which can keep pressure on NVIDIA.
   Article: NVIDIA (NVDA): Record Revenue, Leadership Turmoil, and a Falling Entry Price (2026-12-06)
   https://finance.yahoo.com/markets/stocks/articles/nvidia-nvda-record-revenue-leadership-155149758.html
   Cited paragraph: "[...] The filing comes at a shaky moment. The Nasdaq Composite plummeted 5.52% on November 5, its largest daily drop in nearly 19 months, and entered correction territory as concer ..."

## Apple (AAPL (Nasdaq)) · Down
In the news: Recent articles focus on Apple needing to update iOS for the AI era and possibly building an App Store for AI agents.
1. The article says Apple is at risk of losing the AI agent war with its outdated development playbook, which could hurt sentiment around its AI strategy.
   Article: Apple Needs to Reinvent iOS for AI, Not Replace the iPhone - Bloomberg.com (2026-12-06)
   https://www.bloomberg.com/news/newsletters/2026-12-06/apple-discusses-ai-agent-app-store-exploring-leather-like-techwoven-replacement
   Cited paragraph: "# Apple Needs to Reinvent iOS for AI, Not Replace the iPhone. The company discusses building an App Store for AI agents. This article is for subscribers only. Apple needs to rethin ..."
2. It also says Apple needs to rethink the iPhone's software for the AI era, which suggests its current approach is not enough to satisfy investors looking for clear AI progress.
   Article: Apple Needs to Reinvent iOS for AI, Not Replace the iPhone - Bloomberg.com (2026-12-06)
   https://www.bloomberg.com/news/newsletters/2026-12-06/apple-discusses-ai-agent-app-store-exploring-leather-like-techwoven-replacement
   Cited paragraph: the same paragraph as reason 1

## Micron (MU (Nasdaq)) · Up
In the news: Recent articles focus on Micron's AI memory demand, tighter supply outlook, and a sharp stock pullback that may be creating a buying opportunity.
1. The article says Micron expects memory supply to get tighter over the next couple of years, which supports better pricing and sentiment for the stock.
   Article: Micron Technology Has Incredible News for Investors. Is This a Signal to Buy the Stock Hand Over Fist? (2026-12-06)
   https://finance.yahoo.com/markets/stocks/articles/micron-technology-incredible-news-investors-144402098.html
   Cited paragraph: "Moreover, manufacturing HBM requires a higher wafer count and occupies more cleanroom space compared to conventional dynamic random-access memory (DRAM). According to Micron's esti ..."
2. The article says AI demand is not slowing and that the sell-off has created a buying opportunity in a key AI memory choke point, which can lift buying interest in Micron.
   Article: Market Sell-Off: 2 AI Memory Stocks to Buy Hand Over Fist (2026-12-06)
   https://finance.yahoo.com/markets/stocks/articles/market-sell-off-2-ai-141502118.html
   Cited paragraph: "Micron makes DRAM, the working memory in servers, including HBM (high bandwidth memory) that sits next to AI chips. The stock has fallen about 42% from its June high, though it's s ..."
3. The article notes that Micron has fallen sharply from recent highs, so any sign of improving fundamentals could spark a rebound after the pullback.
   Article: Micron Technology Has Incredible News for Investors. Is This a Signal to Buy the Stock Hand Over Fist? (2026-12-06)
   https://finance.yahoo.com/markets/stocks/articles/micron-technology-incredible-news-investors-144402098.html
   Cited paragraph: "Micron Technology (NASDAQ:MU) stock has witnessed a significant correction lately, losing 25% of its value over the past three months amid concerns that the memory boom isn't susta ..."

## SpaceX (SPCX (Nasdaq)) · Flat
In the news: Recent articles focus on SpaceX's Starlink profit driver, investor worries about spending, and pressure on the stock after its debut.
1. The article says SpaceX stock has stumbled since its launch and now trades just under its IPO price, which points to weak near-term momentum.
   Article: Is This Bad News for SpaceX’s Profit Driver Starlink? (2026-11-30)
   https://finance.yahoo.com/technology/articles/bad-news-spacex-profit-driver-172502934.html
   Cited paragraph: "Space Exploration Technologies (NASDAQ:SPCX) is one of this year's hottest new technology bets. The stock launched in June, at the time the world's biggest initial public offering, ..."
2. It also says investors have worried about the high spending needed for SpaceX to reach its goals, which can keep sentiment cautious.
   Article: Is This Bad News for SpaceX’s Profit Driver Starlink? (2026-11-30)
   https://finance.yahoo.com/technology/articles/bad-news-spacex-profit-driver-172502934.html
   Cited paragraph: "Investors have worried about the high levels of spending needed for SpaceX to reach its goals -- this and general caution regarding artificial intelligence (AI) stocks have weighed ..."

* Not investment advice · an outlook made from the news. The cited paragraphs are the article paragraphs the worker chose, copied word for word by the program.
```

(Each cited paragraph is cut after about 180 characters here; the mail has it whole, and the program copies it from the article.)

What I checked in this mail: every cited paragraph is the stored article's own text (the program copied it by address), every address, title and date comes from the article file, and the reasons say what the cited paragraphs say. Every cited article is from the news sites of `stocks.json` (Yahoo Finance, Bloomberg). No sentence has Chinese, Japanese or Korean letters. Apple's two reasons cite one paragraph, so the second shows `the same paragraph as reason 1`. What a person may not like: Apple had only one article (a subscriber newsletter whose stored text is its teaser), so both of its reasons rest on one paragraph; some cited paragraphs carry page furniture of the news site (`[...]`, the article's own title line at the end of a Micron paragraph) because the search text has it; NVIDIA's first reason calls its article "the latest" although the third reason's article is newer.

Articles are cut into paragraphs by the splitter part (`parts/splitter/paragraphs.py`, the example part of nextop). The search text often has no blank lines, so a block over 800 characters is cut at sentence ends into paragraphs of about 400 characters (a sentence is never cut), and a "#" line over 200 characters counts as text. So a cited paragraph is a few sentences, not a whole article. A paragraph never holds a blank line, because the analyst check refuses a cited part with one inside as a whole article or section; so a short block between blank lines, such as one figure of a market-data page ("24.46%"), is a paragraph of its own.

**What Dana does with the tools** (from the run's `tools.jsonl`): the 15 model calls of the analyst gave 13 `get` calls and 3 `query` calls (each with an article address and a question). `get` on an article answered its paragraphs with their addresses and text together (`fs://news/005#1.2`, ...). In the SpaceX conversation the model first tried to save the items of all four companies, and the program refused it (`This conversation is only about SpaceX; save only its share. ...`), so no conversation overwrote another's items; the next save of that conversation held only its company. The final result has 4 items (NVIDIA 3 reasons, Apple 2, Micron 3, SpaceX 2).

**What Quinn does with the tools.** Quinn's model holds only `upload` on the news file server (the access table in `file_servers/news/file_server.json`, see "How it works"): it searches, uploads the articles it chose with the company's name as the tag, and writes one `note` per company in `coverage`. Each company's `articles` and `status` are auto fields (`"auto": "fill"` in `workers/collector/worker.json`): Quinn's model does not see them, and after each save `workers/collector/fill.py` lists the stored articles tagged with the company's name (the ones uploaded now and the ones from earlier runs) and sets the status from their count (ok for 2 or more, thin for 1, none for 0). An article uploaded in this run without the name of a company of the plan as its tag is sent back to Quinn (uploading the same file again with the same title adds the tag), because the program could not count it. An article Quinn chose but forgot to upload is not stored, so it is never counted.

**How the program checks a cited paragraph.** When a reason cites a whole article instead of one of its paragraphs, the check sends back a sentence like this:

```
NVIDIA: source "fs://news/001" is a whole article; cite one of its paragraphs (an address like fs://news/003#1.2 from a query or get result)
```

The check also sends back reason counts that do not fit the collection status, and sentences with Chinese, Japanese or Korean letters in them (a model sometimes slips them into English): `NVIDIA: point "The unit's 单独 value rises...." has Chinese, Japanese or Korean letters (单独); write it again in English only`.

**Time and cost** (gpt-5.4-mini through the OpenAI API and Tavily, 2026-12-07, nextop 0.5.0, empty article store; it changes a lot with the model and the internet):

| Work | Result |
|---|---|
| Quinn: 4 searches + choosing articles + uploading 6 of them (3 model calls) | 8,519 tokens |
| Dana: scan + one outlook per company (15 model calls; at most 6 in one company's conversation, the limit is 14) | 52,003 tokens |
| Whole run (18 model calls) | 48.4 s, 60,522 tokens |

## Time and what you need

About an hour. You read a finished project, fill in the settings and run it.

- Python 3.11 to 3.13 and nextop 0.5.0: `setup.bat` in step 0 below installs everything (by hand: `pip install -r requirements.txt`). This tutorial was written for the file servers of nextop 0.5.0 (type folders, common tools). `requirements.txt` pins nextop 0.5.0 and `"nextop": ">=0.5,<0.6"` in `project.json` says which versions this project needs (with another version, `nextop check` tells you how to fix it). If another nextop is already installed, `setup.bat` installs 0.5.0 in its place and shows the installed version at the end.
- An OpenAI API key (the default; any other OpenAI-compatible API works too, see Settings below)
- A web search key: `TAVILY_API_KEY` from [Tavily](https://tavily.com) (4 searches per run)
- SMTP settings of a mail account (optional; without them each mail is saved as a `.eml` file in `outbox/` and the outlook stays in `outlooks/`)

Steps 1 and 2 need no model call and no search key. This tutorial needs two keys: your OpenAI API key (`LLM_API_KEY`) and a Tavily search key (`TAVILY_API_KEY`). Without them the program does not run; that is normal.

## nextop features you learn here

- A flow that mixes two workers (Quinn, Dana) and program blocks (`plan`, `mail_outlook`)
- Getting things from outside with a tool: the web search is a project tool (`news_search`), not a file server, and the worker only uploads the articles it chose
- A file server that lasts (`lifetime: project`) with tags and expiry (`expire_after`): articles are kept 7 days and get the company name as a tag
- Steps and `for_each`: Dana first scans the news of every company (scan), then talks about each company separately (judge). One conversation's input holds only that company's article cards and scan entry; it does not receive `coverage`, which lists every company's articles (its read tools still reach every article Dana may read)
- A file server as a type folder (`types/articles/type.json`: md articles, the `paragraphs` splitter from `parts/splitter/paragraphs.py`, a first-sentence map) and the common tools
- An access table (`access` in `file_server.json`): who may read and write the news file server, and which tools a worker's model gets (`model`). Quinn's model holds only `upload`, while Quinn's search tool still reads which page addresses are stored; Dana (`get`, `list`, `query`, `grep`) and the mail function only read
- Citing one paragraph by its address (`fs://news/003#1.2`): the program checks the address (`checks.py`) and copies the paragraph into the mail
- Auto fields (`"auto": "fill"`, `fill.py`): the program writes the values it knows (each company's stored articles and status, and the status again in Dana's scan), and the model writes only what needs judgement
- A function that receives files (`FILES_IN`): the mail function reads the article files itself to get titles and addresses
- Never storing the same article twice (dedupe by page address)

## Step by step

Open PowerShell in this folder (`en/tutorial_02_stock_news`).

### 0. Install: run setup.bat

Double-click `setup.bat` in this folder, or run `.\setup.bat` in PowerShell. On the first run it installs everything this tutorial needs.

- It finds Python 3.11 to 3.13. If there is none, it installs Python 3.12 with winget (then open a new terminal and run `setup.bat` again)
- It makes a virtual environment `.venv` in this folder and installs `requirements.txt` (nextop and the rest). Give it the path of a wheel file, like `setup.bat C:\downloads\nextop-0.5.0...whl` (or set the environment variable `NEXTOP_WHEEL`), and only nextop is installed from that file. The wheel must match your Python version (`cp311` means Python 3.11)
- When there is no `.env`, it copies `.env.example` to `.env` and lists the names to fill. You type the key values into `.env` yourself
- It ends with `Setup OK` and the installed nextop version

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
project.json          project settings (LLM connection)
stocks.json           the four companies (name, ticker, listed or not, search words) and the search settings
workers/collector     Quinn: news search, choosing articles, uploading (fill.py: each company's stored articles and status)
workers/analyst       Dana: direction and reasons per company (with the paragraph check; fill.py: each company's status in scan)
tools/news_search.py  web search tool (Tavily); saves only new articles as files and lists them
functions/plan.py     start block: which day the outlook is for (Monday after a weekend) and the companies
functions/mail_outlook.py   end block: builds the mail (plain text + HTML) and sends it
functions/_news.py    settings, search, mail (helpers)
file_servers/news     the article store (kept 7 days): file_server.json (who may do what) + types/articles/type.json
parts/splitter/paragraphs.py   the splitter that cuts each article into paragraphs (an example part of this project)
flows/daily_outlook.json    plan -> Quinn -> Dana -> mail
```

### 2. Fill in the settings

```powershell
copy .env.example .env
```

(If you make `.env` in Notepad, save it as "UTF-8".) Then fill it in as described in "Settings" below.

### 3. Check the flow

```powershell
nextop check
```

It prints `OK: stock news outlook (workers 2, tools 1, flows 1, file servers 1)`.

### 4. Run it

Without a key the run stops at the first model call with `API key missing: set LLM_API_KEY in the environment or .env`.

```powershell
nextop run --flow daily_outlook
```

After a minute or two you see `run <id>: done`. At first `MAIL_TEST_MODE=1`, so the mail goes only to `OFFICE_EMAIL`.

### 5. Look at the results

- the `OFFICE_EMAIL` inbox: a mail like the one above (the subject starts with `[Stock outlook TEST]`)
- `outlooks/<date>.txt` and `.html`: the same content, named by the day the outlook is for (a second run for the same day replaces them; every mail stays in the mailbox or in `outbox/`)
- `file_servers/news/store/`: the stored articles (`items/` are the records, `files/` the article texts), tagged with the company name
- `runs/<run id>/`: the flow's record. Every block has `inputs.md` (what the model got), `calls.jsonl` (model calls) and `tools.jsonl` (tool calls and the sentences the checks sent back). What the paragraph check sent back is in the `save_output` lines of `tools.jsonl` with `refused_by: program`

Run it once more. Articles whose address is already stored are left out by the tool (`skipped_known`), and only new ones are uploaded. Quinn's input now lists the stored articles' cards (title, address, tag); Quinn does not upload them again (its model cannot open them: it holds only `upload`), and the program counts them with each company's articles by their tag. Each run makes 4 searches (one per company). In the second run of 2026-12-07 (6 articles stored) the tool left out 3 stored articles (`skipped_known` 2 for NVIDIA, 1 for Apple), Quinn uploaded 11 new ones, every stored article was counted with its company (NVIDIA 5, Apple 1, Micron 5, SpaceX 4) and no article was stored twice. Two of the 11 were NVIDIA articles the Apple search had found, uploaded with no tag, so no company counted them; the program now sends such an upload back (see "What Quinn does with the tools"). A third run (17 stored) left out 16 (`skipped_known` 5, 3, 5, 3), uploaded 2 and counted every tagged article again (NVIDIA 6, Apple 1, Micron 5, SpaceX 5).

### 6. Change it yourself

- Change or add companies in `stocks.json` (name, ticker, listed, search words) and Quinn and Dana cover them; the tool and the workers stay the same
- Change the news sites in `stocks.json` `search.include_domains` (the search keeps to them, and the tool drops any page from another site)
- Change Dana's rules (what makes up versus flat) in `workers/analyst/mission.md`

## How it works

```
plan (program)  today, the next trading day (Monday after a weekend), the companies
   |
   +--> Quinn (collector)  <-- tool: news_search (Tavily, once per company, US news sites only, new articles saved as files)
   |        uploads only real articles to the news file server (tag: company name)
   |        fill.py (program): each company's stored articles by tag, and ok / thin / none from their count
   |        v   coverage: note (Quinn) + article addresses + status (program) per company
   +--> Dana (analyst)     <-- the articles Quinn uploaded (news)
   |        step 1 scan: the main thread of each company's news (fill.py copies each company's status from coverage)
   |        step 2 judge (for_each): one conversation per company, besides the plan its input holds only that company (article cards, scan entry; no coverage)
   |             asks each article with query, then writes direction + reasons (the address of one paragraph per reason)
   |             checks.py: each source is one body paragraph (fs://news/003#1.2), reason count, English only
   |        v   outlook
   +--> mail_outlook (program)  reads titles, dates and addresses from the article files, writes the mail --> sends it
```

- Quinn gives the tool only the company name. The search words and the news sites are in `stocks.json`; Quinn only reads the results and chooses.
- The tool writes the article files (title, date, address, text). Quinn uploads them unchanged. Any title over 120 characters (a long headline, or a page that gives its whole text as its title) is cut at a word end and ends with "..."; a page with no title gets its address as the title.
- The tool leaves out a page with less than 200 characters of text (a blocked or error page such as "Access Denied": it has no paragraph to cite).
- The tool filters out addresses already stored. It does not open the store folder; it asks the file server through its view (`ctx["file_servers"]["news"].sources()`). The same article under another spelling of its address is one address when only tracking parameters (`utm_...`, `fbclid`, `gclid`), a `#...` part or a trailing `/` differ. Any other query parameter can name another page on some sites, so the tool keeps it: the same article under an address with another parameter (`?eafs_enabled=false`, for example) is stored a second time.
- Who may do what is the access table of `file_servers/news/file_server.json`: Quinn reads all and writes, with `"model": ["upload"]`, so Quinn's model gets only `upload` while Quinn's tool (its hands) reads with Quinn's full read right; Dana and `mail_outlook` read all. Without the `model` list Quinn's model would also get `get`, and in a second run it opened the stored articles and uploaded its own typed copies of them (2026-12-07). The share line `collector -> analyst, mail_outlook` stays for the flow's order; with an access table it gives no rights.
- The program writes each company's stored article addresses and status in `coverage` (`workers/collector/fill.py`, auto fields): the articles tagged with the company's name, from this run and earlier runs. They are facts of the store, so no model types or picks them; Quinn's tags are its only reference, and an upload of this run whose tag names no company of the plan is sent back.
- Dana gives every reason the address of one body paragraph. The program checks that the address is such a paragraph of an article Dana may read (not a whole article, not the date and URL lines) and sends it back when it is not; then it copies that paragraph from the article into the mail, so no model ever retypes a quote. Two reasons of a company may cite the same paragraph (whether a paragraph shows a reason is the model's judgement, and a rule against it made the model cite a paragraph that did not show its reason); the mail then names the earlier reason instead of printing the paragraph again. There is no check that a model judges.
- The article titles, dates and addresses in the mail are read from the article files by the program. Addresses a model typed are never used.
- In one run the model's input holds one company at a time (`for_each`), so the input stays small. nextop narrows the article card list (by tag) and the scan report (by company); a line input is not narrowed, so the judge step does not receive `coverage` (`"inputs": ["brief"]` in `workers/analyst/worker.json`), and the status it needs is copied into each scan entry by `workers/analyst/fill.py`. Dana's read tools still reach the other companies' articles (a read range per conversation comes in a later nextop version).

## Settings

### LLM (`project.json`, `workers/*/worker.json`, `.env`)

The default is the OpenAI API: `LLM_BASE_URL` in `.env` is `https://api.openai.com/v1` (`project.json` reads it as `"base_url": "{env:LLM_BASE_URL}"`) and `"model"` in each `workers/*/worker.json` is `gpt-5.4-mini`. Put your OpenAI API key after `LLM_API_KEY=` in `.env`. Any other OpenAI-compatible API works too: change `LLM_BASE_URL` in `.env` and the model names.

When `nextop check` says `OK`, you are done.

### Web search (Tavily)

Put your key after `TAVILY_API_KEY=` in `.env`. Each run makes 4 searches, so check the key's remaining credit now and then. The search settings (how many recent days, results per company, the news sites to keep to and the sites to leave out) are in `search` in `stocks.json`.

### Mail (SMTP)

By default (`SMTP_HOST` empty) no mail is sent: the mail is saved, with its HTML version, as `outbox/mail_<time>.eml` in this folder (next to `outlooks/`), and the result says "SMTP is not set, so the mail was saved to outbox/mail_<time>.eml". Open the file with a mail program.

To send real mail, fill in `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER` and `SMTP_PASS` in `.env`. Port 587 uses STARTTLS and 465 uses SSL (any other port sends without encryption, so use it only for a test server on your own computer). The example host `smtp.example.com` counts as empty. The optional `MAIL_MODE=outbox` always saves and `MAIL_MODE=smtp` always sends; when it is empty, `SMTP_HOST` decides.

- `MAIL_TEST_MODE=1` (default): the mail goes only to `OFFICE_EMAIL` and the subject starts with `[Stock outlook TEST]`. Keep it like this at first.
- For real use: set `MAIL_TEST_MODE=0` and fill in `MAIL_TO=a@example.com,b@example.com` (several, comma separated). The subject then starts with `[Stock outlook]`.

Passwords and keys go only in `.env`. Never commit or share `.env` (it is in `.gitignore`).

### Companies (`stocks.json`)

- `listed`: with `false` the mail says the company has no share price and writes the direction as "Mostly good news / Mixed or quiet / Mostly bad news". SpaceX listed in June 2026, so it is `listed: true`, `SPCX (Nasdaq)`. Use `listed: false` for a company that is not listed.
- The next trading day skips weekends only. It does not know US market holidays (Thanksgiving, for example).

## Try next

- Get it every day at the same time: register `nextop run --flow daily_outlook` in Windows Task Scheduler (or cron) for a time after the US market close
- Add companies (`stocks.json`): the same flow runs unchanged
- Compare yesterday's outlook with today's moves: a separate flow that reads `outlooks/` and the real price changes
- Read whole articles: a tool that fetches the full article text gives more paragraphs to cite (check each site's terms)
- Send each reader only their companies: let the mail function split by `MAIL_TO`
