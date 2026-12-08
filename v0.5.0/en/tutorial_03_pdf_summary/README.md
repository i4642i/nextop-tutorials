# Tutorial 3. Upload a PDF, get a one-page A4 summary by mail

Give the flow one PDF. The program sorts it into text, tables and figures and counts them, one worker (Morgan) boils the content down to one A4 page, and the summary PDF is mailed as an attachment. **The document's own tables and figures go on the summary page as they are.** The model only **chooses** which tables and figures matter; the program draws the table cells and the pictures from what the file server read (the model never retypes them). Every key point names the **paragraph** it came from (its address) with a quote: one sentence that says what that paragraph says, in the paper's words or Morgan's own. The addresses, the chosen tables and figures and "is it really one page" are checked by **the program**; whether each quote means what its paragraph says is checked by **one model call** that this tutorial codes itself in `checks.py` (nextop ships no quote check; see "The meaning check" below).

This is the English edition: the summary, the mail and the classification report are in English. The Korean edition (`../../ko/tutorial_03_pdf_summary`) makes a Korean summary of the same paper.

The example PDF is the paper **"Attention Is All You Need"**. The paper is not part of this tutorial; `python get_paper.py` downloads it. To try it without the internet, use the made-up report this tutorial draws (`python make_sample_pdf.py`).

> Paper: Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N. Gomez, Lukasz Kaiser, Illia Polosukhin, **"Attention Is All You Need"**, 2017. arXiv: <https://arxiv.org/abs/1706.03762> (PDF: <https://arxiv.org/pdf/1706.03762>)
>
> The first page of the paper says: "Provided proper attribution is provided, Google hereby grants permission to reproduce the tables and figures in this paper solely for use in journalistic or scholarly works." This tutorial does not upload or share the paper's PDF (`input/*.pdf` is in `.gitignore`) and shows only the summary page made from the downloaded PDF. Before you use a summary page for anything else (promotion, for example), check that permission (journalistic or scholarly use).

## What you will have at the end

Give the flow a PDF file and four blocks run in turn.

1. **Intake (program)**: puts the PDF on the file server (`pdf`). The file server reads its text layer, keeps the PDF as one record and cuts it into text, table and figure parts **in document order, with their pages**. A text part is cut again into paragraphs, and every paragraph gets an address (`fs://pdf/001#3.1`).
2. **Classify (program)**: counts the parts as text, tables and figures and makes the classification report. The report also holds the addresses of each text part's paragraphs, the table cells and the figure image files. No model.
3. **Summarize (Morgan, model)**: writes to a fixed shape (title, 3-5 key points, 0-2 tables and 0-2 figures for the page, conclusion). Every key point gets a paragraph address and a quote that says what that paragraph says; tables and figures are **chosen by address** (with the row numbers to show for a big table).
4. **Deliver (program)**: draws the summary as an A4 PDF. A chosen table is drawn as a table, cell by cell; a chosen figure is put in as it is, with its caption. The program counts that it is exactly one page, puts the classification report in the mail body and mails the PDF.

A table with many columns is drawn in a smaller font, and for a table with more than 14 rows only the rows Morgan chose are drawn, with "part of the table: M of N rows" on the page. A table with more than 10 columns cannot be drawn and is sent back. When the summary does not fit one page, the program says by how much, and Morgan chooses fewer tables or figures or writes shorter sentences. The program never cuts anything silently.

### A real run (the paper Attention Is All You Need)

Model: gpt-5.4-mini through the OpenAI API, run on 2026-12-07 with nextop 0.5.0 (installed by `setup.bat` in a fresh `.venv`). Input: the paper downloaded by `python get_paper.py` (15 pages). The sentences change with the model every time.

Subject: `[PDF summary TEST] attention_is_all_you_need.pdf on one A4 page (43 text parts, 4 tables, 2 figures)` (`[PDF summary TEST]` is there only in test mode, `MAIL_TEST_MODE=1`). Attached: `summary_attention_is_all_you_need.pdf`. The same two files are kept in `summaries/`.

**The mail body = the classification report the program made** (file: [`example_output/attention_is_all_you_need_report.txt`](example_output/attention_is_all_you_need_report.txt). Long lines are cut with `...` here, and only the first 8 text parts are shown.)

```
PDF classification: attention_is_all_you_need.pdf (15 pages)
43 text parts · 4 tables · 2 figures

[Text] 43
  1. Provided proper attribution is provided, Google hereby (page 1) · 173 characters
  2. Attention Is All You Need (page 1) · 397 characters
  3. Abstract (page 1) · 2214 characters
  4. 1 Introduction (page 2) · 1904 characters
  5. 2 Background (page 2) · 1811 characters
  6. 3 Model Architecture (page 2) · 512 characters
  7. 3 Model Architecture (page 3) · 260 characters
  8. 3.1 Encoder and Decoder Stacks (page 3) · 1316 characters
  ...

[Tables] 4
  1. Table 1: Maximum path lengths, per-layer complexity and minimum number of sequential operations for different layer typ... (page 6) · 6 rows × 4 columns · columns: Layer Type | Complexity per Layer | Sequential | Maximum Path Length
  2. Table 2: The Transformer achieves better BLEU scores than previous state-of-the-art models on the English-to-German and ... (page 8) · 13 rows × 5 columns · columns: col 1 | BLEU | col 3 | Training Cost (FLOPs) | col 5
  3. Table 3: Variations on the Transformer architecture. Unlisted values are identical to those of the base model. All metr... (page 9) · 26 rows × 13 columns · columns: col 1 | col 2 | ...
  4. Table 4: The Transformer generalizes well to English constituency parsing (Results are on Section 23 of WSJ) (page 10) · 13 rows × 3 columns · columns: Parser | Training | WSJ 23 F1

[Figures] 2
  1. Figure 1: The Transformer - model architecture. (page 3) · 911×1343 pixels
  2. Figure 2: (left) Scaled Dot-Product Attention. (right) Multi-Head Attention consists of several attention layers running in parallel. (page 4) · 1216×769 pixels
```

The reader part read the paper this way: the text parts carry the paper's real section titles (`1 Introduction`, `3.1 Encoder and Decoder Stacks`), Tables 1-4 are table parts with their captions although the paper's tables have no vertical rules, and Figures 1 and 2 are one figure part each, cut at their own resolution, with their whole captions. The first part (the Google permission note on page 1) is titled with its first words. Where a table's header is drawn on two lines, the reader does not find every column name: Table 2 and Table 3 have columns named `col 1`, `col 3` and so on, and in Table 1 the second header line ("Operations") becomes a row of its own (you can see it on the page below). Figures 3-5 of the paper are drawings made of vector lines and stay out (a figure here is a raster image).

**The attached one-page A4 summary** (as drawn: [`example_output/attention_is_all_you_need_summary.pdf`](example_output/attention_is_all_you_need_summary.pdf))

![A4 summary: Attention Is All You Need](example_output/attention_is_all_you_need_summary.png)

Morgan chose Table 1 (all its rows) and Figure 1. All Morgan wrote for the table is the address `fs://pdf/001#21` (and `fs://pdf/001#7` for the figure); the cells are the parsed table's. Morgan wrote four key points; each cites one paragraph (`fs://pdf/001#3.1`, `#4.4`, `#9.1`, `#3.2`) with a quote that says what the paragraph says, close to the paper's own words. The summary page prints "Source: page 1 · Abstract" from the part data, not from the model. I checked the page against the paper: every quote says what its paragraph says (the 28.4 and 41.8 BLEU of the Abstract, the twelve hours on eight P100 GPUs of the Introduction, the N = 6 encoder layers of 3.1), the table cells are Table 1's, and the figure is Figure 1.

**How the program checks**

In this run the checks sent Morgan's saves back twice before the third passed: first because the page was too long (with two tables and two figures), then for a quote:

```
The summary does not fit one A4 page: it runs to 2 pages and about 625 characters of text spill past page 1. Make it smaller by at least that much: choose fewer tables or figures, show fewer rows of a table, or shorten the sentences (key points, lines, conclusion).
```

The meaning check names the quote and says why it differs (the reason is written by the model). Here Morgan's quote of the encoder paragraph also described the decoder, which is in the next paragraph:

```
summary.key_points[2].quote does not say what its paragraph fs://pdf/001#9.1 says: The quote adds decoder details and an encoder-attention sub-layer that are not in the paragraph. Write it again so it says what that paragraph says.
```

The checks on the chosen tables say things like this:

```
summary.tables[0] (fs://pdf/001#3) has 39 columns, more than 10: it cannot be drawn on the page. Choose another table or none.
summary.tables[0] (fs://pdf/001#2) has 20 rows. Give the numbers of the rows to show (rows, 1 is the header; at most 14 including it), or choose another table.
```

**How Morgan read the paper** (from the run's `tools.jsonl`): 20 `get` calls with section addresses (`fs://pdf/001#3`, `#4`, `#43`, `#34`, ...), no `list`, `query` or `grep`. A section with its paragraphs under 8,000 characters comes back as `parts`, a list of `{"address": "fs://pdf/001#3.1", "text": ...}` (a paragraph and its address together); a section without sub-parts comes as one text with its title, page and `format`.

**Time and cost** (gpt-5.4-mini through the OpenAI API, 2026-12-07, nextop 0.5.0; it changes with the model and the internet):

| Work | Result |
|---|---|
| Morgan: 6 model calls (the limit is 20; opening 20 sections, 3 saves: past one page, a quote, passed) | 95,741 tokens |
| The meaning check: 2 calls of its own (not counted by the platform, see below) | - |
| Whole run | 22.0 s |

### A real run (the made-up report: tables drawn as they are)

The paper's summary has a table too, but the test report with ruled tables (`python make_sample_pdf.py`, 2 pages, 2 tables, 1 figure) shows tables and a figure together (`nextop run --flow pdf_summary --input input.sample.json`). Run on 2026-12-07 with nextop 0.5.0 and gpt-5.4-mini: Morgan chose both tables (all rows) and Figure 1 and passed at the first save. 2 model calls, 9,543 tokens, 7.1 s. (In an earlier run the same day the meaning check sent one quote back once: it named only the longer weekday hours where the paragraph also asks for one more class.) Every number on the page (12,400 visitors, the quarter and program tables, the monthly chart) is the report's own. Classification: [`example_output/sample_report_report.txt`](example_output/sample_report_report.txt), A4 summary: [`example_output/sample_report_summary.pdf`](example_output/sample_report_summary.pdf).

![A4 summary: made-up report](example_output/sample_report_summary.png)

**The page numbers and part names on the summary are put there by the program** from the file server's part data (they are not numbers the model wrote). The table cells, the figure files, the table and figure names (captions), the row and column counts, the figure sizes and the page count are the values the file server hands the function in the part tree (`parts`: a table's `columns` and `rows`, a figure's `image`, `width` and `height`, `caption`, `pages`, and `doc.pages`). The model cannot see the figures yet, so a figure's line says only what its caption says.

## Time and what you need

About an hour. You read a finished project, fill in the settings and run it.

- Python 3.11 to 3.13 and nextop 0.5.0 with the PDF reader: `setup.bat` in step 0 below installs everything (by hand: `pip install -r requirements.txt`). This tutorial was written for the file servers of nextop 0.5.0 (type folders, common tools, paragraph addresses). `requirements.txt` pins nextop 0.5.0 and `"nextop": ">=0.5,<0.6"` in `project.json` says which versions this project needs (with another version, `nextop check` tells you how to fix it). If another nextop is already installed, `setup.bat` installs 0.5.0 in its place and shows the installed version at the end.
- PDF reading and A4 drawing: `nextop[pdf]` and `reportlab` (both in `requirements.txt`)
- The internet to download the example paper (`python get_paper.py`, about 2 MB). Without it, use the made-up report
- A TrueType font: on Windows Segoe UI is already there and nothing needs doing. On Linux DejaVu Sans or Liberation Sans, on macOS Arial is found; otherwise put the path of a `.ttf` file in `PDF_FONT=` in `.env` (see "Settings"). No font file comes with this tutorial; the PDF holds only the letters it uses.
- An OpenAI API key (the default; any other OpenAI-compatible API works too, see Settings below)
- SMTP settings of a mail account (optional; without them each mail is saved as a `.eml` file in `outbox/` and the summary stays in `summaries/`)

Steps 1 to 3 need no model call. Without an API key the program does not run; that is normal.

## nextop features you learn here

- **A file server defined as type folders**: `file_servers/pdf/types/pages/type.json` (pdf, the official reader part `pdf_text`, the `paragraphs` splitter, figure parts sent to the `figures` type) and `types/figures/type.json` (an image type). One PDF becomes one record (`fs://pdf/001`), cut into text, table and figure parts that keep their order and pages (`#1`, `#2` ...), and every text part is cut again into paragraphs (`#3.1`, `#3.2` ...). A program reads it, not a model.
- **A splitter part** (`parts/splitter/paragraphs.py`, copied from the example part of nextop): it cuts at blank lines. A part with one paragraph is its own paragraph.
- A start function that uploads a file (`FILES_OUT`, `_uploads`) and a function that receives files (`FILES_IN`): intake uploads the PDF, classify receives the PDF's part tree as data (`parts`) and counts it
- A flow of one worker and program blocks (`intake`, `classify`, `deliver`). The model is used for the summary only
- A program check: every key point's address is a paragraph (or a table) of the report (`checks.py`)
- A check you code yourself: the meaning check in `checks.py` (helper `functions/_meaning.py`) reads each cited paragraph with `sources.text(address)` (the third parameter of `check`) and makes one model call for all quotes of a save. The platform gives only the `checks.py` slot; the check is this tutorial's own code
- Checks that measure: "can the chosen tables and figures be drawn" (at most 10 columns, row numbers for a big table) and "is it one A4 page". When it is too long, nothing is cut silently; the worker is told by how much and writes again. The check and the mail block use the same drawing code (`functions/_pdf.py`)
- The worker's output shape (schema): 3-5 key points (`minItems`, `maxItems`), 0-2 tables and 0-2 figures chosen by address, row numbers for a big table
- The document values a function gets (the `parts` of the PDF's row: table `columns` and `rows`, figure `image`, `caption`): the program, not the model, draws tables and figures on the page
- A PDF attachment and a test mode for the mail

## Step by step

Open PowerShell in this folder (`en/tutorial_03_pdf_summary`).

### 0. Install: run setup.bat

Double-click `setup.bat` in this folder, or run `.\setup.bat` in PowerShell. On the first run it installs everything this tutorial needs.

- It finds Python 3.11 to 3.13. If there is none, it installs Python 3.12 with winget (then open a new terminal and run `setup.bat` again)
- It makes a virtual environment `.venv` in this folder and installs `requirements.txt` (nextop[pdf], reportlab and the rest). Give it the path of a wheel file, like `setup.bat C:\downloads\nextop-0.5.0...whl` (or set the environment variable `NEXTOP_WHEEL`), and only nextop is installed from that file. The wheel must match your Python version (`cp311` means Python 3.11)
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
project.json              project settings (LLM connection)
get_paper.py              downloads the example paper (Attention Is All You Need) into input/
make_sample_pdf.py        draws a test PDF (a made-up library report, 2 pages, for use without the internet)
input.json                the run input: {"pdf_path": "input/attention_is_all_you_need.pdf"}
input.sample.json         the same for the made-up report: {"pdf_path": "samples/sample_report.pdf"}
workers/summarizer        Morgan: the A4 summary (mission.md, the output shape in worker.json, the checks in checks.py)
functions/intake.py       start block: puts the PDF on the file server
functions/classify.py     sorts text, tables and figures (no model)
functions/deliver.py      draws the A4 PDF (with the chosen tables and figures), checks one page, mails it
functions/_pdf.py         helpers: font, classification report, A4 drawing (tables and figures) and page count, mail
file_servers/pdf          the PDF store (new for every run): file_server.json + types/pages (pdf) + types/figures (figures)
parts/splitter/paragraphs.py   the splitter that cuts text parts into paragraphs
flows/pdf_summary.json    intake -> classify -> Morgan -> deliver
example_output/           the classification reports, summary PDFs and pictures of the real runs above
PLATFORM_ISSUES.md        nextop problems found while building this edition
```

### 2. Fill in the settings

```powershell
copy .env.example .env
```

(If you make `.env` in Notepad, save it as "UTF-8".) Then fill it in as described in "Settings" below.

### 3. Get the example PDF

```powershell
python get_paper.py
```

This downloads the paper "Attention Is All You Need" as `input/attention_is_all_you_need.pdf` (the source and the permission note are at the top of this page). Do not upload or share this PDF (it is in `.gitignore`).

To try it without the internet, draw the made-up report and use `input.sample.json` instead of `input.json` in step 5.

```powershell
python make_sample_pdf.py
```

This makes `samples/sample_report.pdf` (open it: a title, paragraphs, two tables and one bar chart). Step 7 shows how to use your own PDF.

### 4. Check the flow

```powershell
nextop check
```

It prints `OK: pdf summary (workers 1, tools 0, flows 1, file servers 1)`. Without the PDF reader installed, this step tells you to run `pip install "nextop[pdf]"`.

### 5. Run it

Without a key the run stops at the first model call with `API key missing: set LLM_API_KEY in the environment or .env`.

```powershell
nextop run --flow pdf_summary --input input.json
```

After about 30 seconds for the paper or 15 for the made-up report (it depends on the model) you see `run <id>: done`. Run the made-up report with `--input input.sample.json`. At first `MAIL_TEST_MODE=1`, so the mail goes only to `OFFICE_EMAIL`.

### 6. Look at the results

- the `OFFICE_EMAIL` inbox: a mail like the one above (subject starting with `[PDF summary TEST]`, the summary PDF attached)
- `summaries/attention_is_all_you_need_summary.pdf` and `..._report.txt`: the same content
- `runs/<run id>/`: the flow's record. Morgan's `blocks/summarizer/attempt-1/` has the model calls (`calls.jsonl`) and the tool calls (`tools.jsonl`): the parts and paragraphs Morgan opened (`get`) and the sentences the checks sent back (`save_output` lines with `refused_by: program`). `file_servers/pdf/` has the parts read in this run

### 7. Try your own PDF

Put the PDF anywhere and write its path in `pdf_path` in `input.json` (relative to this folder, or a full path).

```json
{"pdf_path": "C:/Documents/my_report.pdf"}
```

Then `nextop run --flow pdf_summary --input input.json` again. Only PDFs with a text layer (not scanned pictures) can be read. A very long PDF takes longer, because Morgan opens parts one by one. A table put in as a picture is a figure, not a table. Tables without vertical lines are found when a "Table N:" caption is above them. Tables without a caption, figures drawn from lines and two-column layouts are still weak spots.

## How it works

```
intake (program)  PDF path -> uploaded to the pdf file server
   |                      the file server's reader part (pdf_text) keeps the PDF as one record and stores its
   |                      text, table and figure parts in order and with pages (fs://pdf/001 = the PDF, #1 #2 ... = parts)
   |                      text parts are cut into paragraphs again (#3.1 #3.2 ... = paragraphs, the paragraphs part)
   |
   +--> classify (program)  counts the parts as text / table / figure -> classification report, with each text part's paragraph addresses
   |        table: caption, page, rows x columns, the cells   figure: caption, page, size, image file
   |
   +--> Morgan (summarizer)  <-- the report + the pdf file server (opens parts and paragraphs with get)
   |        summary: title / 3-5 key points / 0-2 chosen tables (+ row numbers) / 0-2 chosen figures / conclusion
   |        checks.py: the address is a paragraph (or table), the chosen tables and figures can be drawn,
   |                   English only, one A4 page when drawn (when not: by how much, choose or write again),
   |                   then one model call: each quote means what its paragraph says (the tutorial's own meaning check)
   |        v   summary
   +--> deliver (program)  draws the A4 PDF (the chosen tables' cells and figures from the report) -> checks one page
                           -> mails the report as the body and the PDF as the attachment
                              (and names any key point whose quote the meaning check could not judge)
```

- **Two ways to give the PDF; this tutorial takes the second.** One is to put PDFs in the file server's `documents/` folder and load them with `nextop index --file-server pdf`: a store that lasts, with a separate loading step. The other, used here, is to give a path when you run and let the start function (`intake`) upload it: one PDF at a time, a fresh store for every run so no earlier PDF gets mixed in, and one command. To collect PDFs and ask about them later, use `documents/` (see "Try next").
- The file server's reader part reads the PDF's text layer **with a program**. Short lines at least 1.2 times the body size (or bold lines of body size) are headings, ruled grids and aligned columns under a "Table N:" caption are tables, and pictures are figures. No model takes part in this step.
- The classify function only counts the PDF's part tree that it receives (`parts` in `FILES_IN`). Table and figure captions (`caption`) come from the file server's reader.
- Morgan opens text parts, paragraphs and tables with `get` and chooses the tables and figures for the page by address (the table's numbers are never retyped, so they cannot be copied wrong). Every key point gets the address of a paragraph (`source`, from `paragraphs` in the report) and one sentence that says what that paragraph says (`quote`), in the paper's words or its own. A part of at most 8,000 characters comes from `get` as its paragraphs, each with its address and text; a longer one comes as paragraph cards, so Morgan opens the paragraphs it needs by address. Morgan receives the PDF on the share line from `intake`, so its model gets the common read tools `get`, `list`, `query` and `grep`; the mission tells it to open parts with `get`.
- The one-page check: `checks.py` draws the summary, tables and figures included, and counts the pages. When it runs over, Morgan is told "how many pages and how many characters spill over" and chooses fewer tables or figures or writes shorter sentences. The mail block (`deliver`) draws it again with the same code and sends nothing that is not one page.
- **The meaning check** (`checks.py`, helper `functions/_meaning.py`; this tutorial's own code, the platform gives only the `checks.py` slot): when every program check has passed, `checks.py` reads each cited paragraph with `sources.text(address)` and makes **one** chat-completions call for all the quotes of that save (the worker's model from `worker.json`, `LLM_BASE_URL` and `LLM_API_KEY` from `.env`, temperature 0). For each (quote, paragraph) pair, in pair order, the model first writes its reason and then its verdict. There are three verdicts: same (`same`: the quote means what the paragraph says; meaning, not wording, and giving only one point of the paragraph is fine), differs (`differs`), and unreadable (`unreadable`: the part of the paragraph the quote rests on was broken when the PDF was read, for example a formula, so the text cannot show whether the quote is right). JSON `{"pairs": [{"reason": "...", "verdict": "same"}, ...]}`. Whether a paragraph is unreadable is the model's judgment from the text; the program keeps no list of symbols. Each differing quote goes back to Morgan as one sentence with its field (`summary.key_points[2].quote`) and the reason. An unreadable quote is not refused: it is recorded as not judged (`meaning_checks/`, one small file per address and quote; the newest verdict wins), and the mail block (`deliver`) names its key point on the console and in the mail body ("Key point 2: the meaning check did not judge its quote, because the text of the cited paragraph was broken when the PDF was read."). When the call fails (no key, an HTTP error, an answer that is not that JSON or does not give one of the three verdicts per pair), the check raises an error with a one-line reason; it never passes a quote it could not judge. The platform does not see this call, so its tokens are not in the run's records or model call counts. Tutorial 5 uses the same check.
- On the page, the quote follows "the paragraph, in short:" ("the table, in short:" for a table) without quotation marks: it is Morgan's sentence of what the paragraph says, not necessarily the paper's exact text.
- Page numbers and part names on the summary come from the report, read by the program. A page number the model copied is never used.

## Settings

### LLM (`project.json`, `workers/summarizer/worker.json`, `.env`)

The default is the OpenAI API: `LLM_BASE_URL` in `.env` is `https://api.openai.com/v1` (`project.json` reads it as `"base_url": "{env:LLM_BASE_URL}"`) and `"model"` in each `workers/*/worker.json` is `gpt-5.4-mini`. Put your OpenAI API key after `LLM_API_KEY=` in `.env`. Any other OpenAI-compatible API works too: change `LLM_BASE_URL` in `.env` and the model names.

When `nextop check` says `OK`, you are done.

### Mail (SMTP)

By default (`SMTP_HOST` empty) no mail is sent: the mail is saved, with the summary PDF attached, as `outbox/mail_<time>.eml` in this folder (next to `summaries/`), and the result of the mail block (`deliver`, output `mail`, field `note`; also in its `console.log` in the run's record) says "SMTP is not set, so the mail was saved to outbox/mail_<time>.eml". When the mail is really sent, it says "sent". Open the file with a mail program.

To send real mail, fill in `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER` and `SMTP_PASS` in `.env`. Port 587 uses STARTTLS and 465 uses SSL (any other port sends without encryption, so use it only for a test server on your own computer). The example host `smtp.example.com` counts as empty. The optional `MAIL_MODE=outbox` always saves and `MAIL_MODE=smtp` always sends; when it is empty, `SMTP_HOST` decides.

- `MAIL_TEST_MODE=1` (default): the mail goes only to `OFFICE_EMAIL` and the subject starts with `[PDF summary TEST]`. Keep it like this at first.
- For real use: set `MAIL_TEST_MODE=0` and fill in `MAIL_TO=a@example.com,b@example.com` (several, comma separated). The subject then starts with `[PDF summary]`.

Passwords and keys go only in `.env`. Never commit or share `.env` (it is in `.gitignore`).

### The font (`PDF_FONT` in `.env`)

The summary PDF and the test PDF are drawn with a TrueType font. The program looks in this order: `PDF_FONT` in `.env` (and the bold one, `PDF_FONT_BOLD`), Segoe UI on Windows, DejaVu Sans or Liberation Sans on Linux, Arial on macOS. When none is there it says `no TrueType font found ...`; install a font (.ttf) and put its path in `PDF_FONT=`. Use only fonts whose license allows it (this tutorial ships no font file). The font should have the usual symbols of papers (· — “ ” √ × ≈ →); the ones above do.

## Try next

- Collect and ask: set `"lifetime": "project"` in `file_servers/pdf/file_server.json`, put PDFs in `documents/` and load them with `nextop index --file-server pdf`; the store keeps several PDFs. Then use a `{"from": "documents", ...}` share line instead of the intake function
- Change the summary's shape: edit the output shape in `worker.json` and `mission.md` (for example add "risks") and the same kind of checks keep working. How the page is laid out and how tables and figures are drawn is in `render_summary` in `functions/_pdf.py`
- Many PDFs at once: a short script that runs the flow once per PDF of a folder (`nextop run` per PDF)
- A different summary per reader: let the mail function split by `MAIL_TO`
- Scanned PDFs: pages without a text layer are not read yet. When a reader part that reads letters from pictures (the `ocr` slot) exists, the same flow can use it
