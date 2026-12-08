# Tutorial 5. Give it a PDF, get a summary deck in a theme

Give the flow one PDF and a theme name. Two workers plan the slides and write the text, and the program makes **a themed .pptx file and a PNG preview of every slide**. A theme dresses the 8 layouts (Cover, Agenda, Section, Bullets, Figure and text, Table and text, Comparison, Takeaways) in colours, fonts, a background and accent shapes all at once; three themes come with it: Basic, Dark and Academic. The program sets the number of slides from the document's page count.

The models **only choose and write**. The planner (Harper) chooses a layout for each slide and the document parts it rests on, **by address**; the writer (Sage) writes the titles and short bullets **one slide at a time** and gives every sentence the address of the paragraph it came from and a quote: one sentence that says what that paragraph says, in the paper's words or Sage's own. Table cells, figures, captions, page numbers, the document title, the agenda and the slide numbers are put in by **the program** from what the file server read. Whether the layout names and addresses are right, whether the text fits its box and whether the text is English are checked by **the program**; whether each quote means what its paragraph says is checked by **one model call** that this tutorial codes itself in the writer's `checks.py` (see "The meaning check" below).

This is the English edition: the slides, the speaker notes, the layout and theme names and the mail are in English, drawn with fonts made for Latin text. The Korean edition (`../../ko/tutorial_05_pdf_to_ppt`) makes Korean slides from the same paper.

The example PDF is the same paper as tutorial 3, **"Attention Is All You Need"**. The paper is not part of this tutorial; `python get_paper.py` downloads it.

> Paper: Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N. Gomez, Lukasz Kaiser, Illia Polosukhin, **"Attention Is All You Need"**, 2017. arXiv: <https://arxiv.org/abs/1706.03762>
>
> The note on the paper's first page: "Provided proper attribution is provided, Google hereby grants permission to reproduce the tables and figures in this paper solely for use in journalistic or scholarly works." So with credit, its tables and figures may be used **in journalistic or scholarly works**. The example slides below hold the paper's Figures 1 and 2 and Tables 1, 2 and 4 (source: Vaswani et al., 2017). Before you use slides like these for anything else (promotion, for example), check that permission. This tutorial does not upload or share the paper's PDF (`input/*.pdf` is in `.gitignore`).

## What you will have at the end

Give the flow a PDF and a theme, and six blocks run in turn.

1. **Intake (program)**: puts the PDF on the file server (`pdf`) and sets the number of slides and sections from the page count (15 pages: 12 slides, 2 sections). It also measures, per layout, how many bullets go on a slide and how many characters fit in one bullet, and puts that in the request (brief).
2. **Classify (program)**: counts the text, table and figure parts the file server read and makes the classification report. The addresses of each text part's paragraphs, the table cells (each row under its row number, the number the planner gives to choose rows) and the figure files are in it too.
3. **Plan (Harper, model)**: per slide, one layout and the parts it rests on (text part addresses, a table or figure address, the table rows to show). The program checks the outline before anything goes on (for example that a table or figure slide rests on a text part that talks about that table or figure).
4. **Split (program)**: cuts the outline into one piece per slide (`slide`): the slide's number, layout, topic, the number of bullets and their length, the text parts and their paragraph addresses, and the table or figure the program will put in.
5. **Write (Sage, model, one slide at a time)**: Sage opens one conversation per piece and writes and saves **that one slide** (12 slides: 12 conversations, 4 at a time). It opens the parts and their paragraphs and writes the title and bullets. Each bullet is written in this order: the address of its source paragraph (like `fs://pdf/001#4.2`), a quote with the one point of that paragraph the bullet rests on, then the slide sentence, which says only what the quote says (the quote is not on the slide; it goes into the speaker notes). A slide the checks send back is written again on its own. Then gather puts the slides back in the outline's order.
6. **Deliver (program)**: builds the slides and saves `output/<name>_<theme>.pptx`, a PNG per slide and one picture of all slides together. When mail is set up it sends the .pptx (without mail, or when it fails, the flow still ends well).

### A real run (Attention Is All You Need, 15 pages → 12 slides)

> The pictures and numbers in this section are from the run of 2026-12-06, made before the quote check became the meaning check described below (quotes were then copied word for word, and the speaker notes showed them in quotation marks). The runs of 2026-12-07 with the meaning check are described in `PLATFORM_ISSUES.md`; the latest two (reason before verdict, the `unreadable` verdict) both passed: 12 slides, 29 and 31 model calls, about 37 s. The pictures were not replaced: in both, the paragraph `#14.1`, whose formula the PDF reader breaks, gave a quote saying "divides by d_k" (the paper divides by √d_k), on a slide in one run and in the speaker notes in the other.

Model: gpt-5.4-mini through the OpenAI API, run on 2026-12-06 with nextop 0.5.0 (installed by `setup.bat` in a fresh `.venv`). The flow ran once with the Basic theme, and the program (`render_deck.py`, no model) drew the same slides again in the Dark and Academic themes. SMTP was not set, so the mail (the `.pptx` and the overview picture attached) was saved in `outbox/`. The sentences change with the model every time.

**Basic** ([`example_output/attention_is_all_you_need_basic.pptx`](example_output/attention_is_all_you_need_basic.pptx), slide pictures in [`example_output/attention_is_all_you_need_basic/`](example_output/attention_is_all_you_need_basic/))

![Basic theme, 12 slides](example_output/attention_is_all_you_need_basic_overview.png)

**Dark** ([`.pptx`](example_output/attention_is_all_you_need_dark.pptx), [slide pictures](example_output/attention_is_all_you_need_dark/))

![Dark theme, 12 slides](example_output/attention_is_all_you_need_dark_overview.png)

**Academic** ([`.pptx`](example_output/attention_is_all_you_need_academic.pptx), [slide pictures](example_output/attention_is_all_you_need_academic/))

![Academic theme, 12 slides](example_output/attention_is_all_you_need_academic_overview.png)

Harper planned the 12 slides as cover, agenda, 2 sections, 2 figure slides (the paper's Figures 1 and 2), 2 table slides (all of Table 1, part of Table 2), 3 bullet slides and the takeaways. It did not choose the comparison layout this time, so 7 of the 8 layouts show. For Table 2 Harper wrote only the address `fs://pdf/001#31` and row numbers; the program always adds the header rows and drew "part of the table: 6 of 13 rows". The rows Harper chose are ByteNet, MoE and the base Transformer, so the slide's bullets about the big Transformer (28.4 and 41.0 BLEU) talk about a row the table does not show; the program checks addresses and sizes, not whether the rows fit the point. The cell values (`2.3 · 10^19` and so on) are the parsed table's. Figures 1 and 2 are the figure parts' pictures, and their captions are the paper's own.

What I saw reading every slide of this run: no text runs past its box or overlaps, and there are no Chinese, Japanese or Korean letters. The bullets I checked against the paper are in the paragraphs they cite (N = 6 layers, two linear transformations with a ReLU, 28.4 BLEU on English-to-German, 41.0 on English-to-French as the paper's section 6.1 says; its abstract and Table 2 say 41.8). Two things a person might still change: Table 2's header shows `col 1`, `col 3` and `col 5`, because the PDF reader found no names for the columns under the two-line headers, and the cover's subtitle is plain ("A new model for sequence tasks").

**Inside the .pptx**: the slide master holds exactly 8 layouts (`Cover`, `Agenda`, `Section`, `Bullets`, `Figure and text`, `Table and text`, `Comparison`, `Takeaways`), each with the theme's background and accent shapes. The theme's colour scheme and fonts are set too, so a new slide or shape added in PowerPoint comes in the same theme. All text is in editable text boxes, and the bullets are paragraphs of one box, so PowerPoint re-wraps them when you edit. Every slide's speaker notes have the source of each bullet (page, section title and the quote). In this run's deck the quote was the paper's sentence in quotation marks; now the notes show it after "the paragraph, in short:" without quotation marks, because it may be Sage's own words:

```
1. The encoder maps symbols to continuous representations.
   Source: page 2 · 3 Model Architecture — “Here, the encoder maps an input sequence of symbol representations (x_1, ..., x_n) to a sequence of continuous representations z = (z_1, ..., z_n).”
```


**This tutorial draws the PNG previews itself.** It does not use LibreOffice. Pillow draws them from the same layout data (box positions, line breaks, colours) used to write the .pptx, so neither LibreOffice nor PowerPoint is needed.

**How the program checks**

In this run Harper's save was sent back three times before it passed (4 model calls):

```
slides[11] must be closing (Takeaways), not table
slides[10].table fs://pdf/001#31 would show 9 rows; at most 8 fit (header included). Give the numbers of the most important rows in rows.
slides[10].table fs://pdf/001#31 with these rows is 233 points tall; at most 200 leave room for the bullets. Show fewer rows.
```

Sage wrote each slide in its own conversation. 10 of the 12 slides passed at the first save. Slide 8 was sent back once (a figure slide takes 2 to 3 bullets, it had 5). Slide 4 was sent back six times for one quote; the seventh save passed. Slide 4 took 10 model calls, the most of any slide (the limit is 20).

```
writing.bullets has 5; this slide is figure (Figure and text) and takes 2 to 3 bullets
```

Sage read the sections with `get` (24 calls over the 12 conversations, and one `grep`): a section under 8,000 characters comes back as `parts`, each paragraph with its own address and text, so one call shows the paragraphs a bullet may cite.

The program checks say sentences like these too:

```
slides[3].layout 'timeline' is not a layout; use one of: cover (Cover), agenda (Agenda), section (Section), bullets (Bullets), figure (Figure and text), table (Table and text), comparison (Comparison), closing (Takeaways)
slides[4].bullets[0].text "The new model looks at every word at onc" takes 6 lines, its box holds 3 (theme Basic). Shorten it by about 98 characters.
slides[3].bullets[0].text "Attention weights each value by ⟨q, k⟩" has characters the slide font cannot draw (⟨⟩); write them another way (with plain characters, or in words)
```

Whether text fits is measured **in all three themes** and the tightest result is reported, so slides that passed once fit in any theme when drawn again (that is how the Dark and Academic decks above were drawn).

**Time and cost** (gpt-5.4-mini through the OpenAI API, 2026-12-06, nextop 0.5.0; it changes with the model and the internet):

| Work | Time |
|---|---|
| Intake and reading into parts (15-page paper) | 5.9 s |
| Classify | 0.4 s |
| Harper: 4 model calls (4 saves: closing slide, table rows twice, passed) | 15.8 s (47,487 tokens) |
| Sage: 12 conversations, 4 at a time, 35 model calls in all (1 to 10 per slide) | 15.2 s (124,971 tokens) |
| Building the slides, saving the .pptx and 12 PNGs, mail | 2.5 s |
| Whole run | 40.1 s (39 model calls, 172,458 tokens) |
| Drawing again in another theme (`render_deck.py`, no model) | a few seconds per theme |

## Time and what you need

About an hour. You read a finished project, fill in the settings and run it.

- Python 3.11 to 3.13 and nextop 0.5.0 with the PDF reader: `setup.bat` in step 0 below installs everything (by hand: `pip install -r requirements.txt`). This tutorial was written for the file servers of nextop 0.5.0 (type folders, common tools, paragraph addresses). `requirements.txt` pins nextop 0.5.0 and `"nextop": ">=0.5,<0.6"` in `project.json` says which versions this project needs (with another version, `nextop check` tells you how to fix it). If another nextop is already installed, `setup.bat` installs 0.5.0 in its place and shows the installed version at the end.
- This tutorial's tools: python-pptx, lxml, Pillow, fonttools, reportlab (all in `requirements.txt`; reportlab only draws the sample PDF)
- The internet to download the example paper (`python get_paper.py`, about 2 MB)
- A TrueType font: on Windows Segoe UI (and Georgia for the Academic titles) are already there and nothing needs doing. On Linux DejaVu Sans / DejaVu Serif or Liberation, on macOS Arial and Georgia are found; otherwise put the path of a `.ttf` file in `SLIDE_FONT=` in `.env`. No font file comes with this tutorial.
- An OpenAI API key (the default; any other OpenAI-compatible API works too, see Settings below)
- SMTP settings of a mail account (optional; without them the slides are saved in `output/` and the mail is saved as a `.eml` file in `outbox/` instead of being sent)

Without an API key the program does not run; that is normal.

## nextop features you learn here

- **Two workers sharing the work**: the planner's output (`outline`) is the writer's input. Each worker gets one small output.
- **The program sets the amounts**: the number of slides and sections, and per layout the number of bullets and characters, are measured by the start function (`intake`) from the document's size and the font, and put in the request; the workers never count.
- **Choosing by address, values by the program**: tables by address and row numbers, figures by address, sources by text part address. Cells, pictures, captions and page numbers are the document values a function gets in the PDF's part tree (`parts`: a table's `columns` and `rows`, a figure's `image`, `caption`, `pages`, and `doc.pages`), put in by the program.
- **A file server defined as type folders** (`types/pages`: pdf, the reader part `pdf_text`, the `paragraphs` splitter, figures sent to `types/figures`), a start function that uploads files (`FILES_OUT`) and a function that receives them (`FILES_IN`): as in tutorial 3. The classification report holds the paragraph addresses of every text part (`paragraphs`).
- **Program checks**: that the source is a paragraph of the slide's parts, layouts and addresses, counts, a fit check that really measures the text boxes (and says how many characters to cut), characters the font lacks, English only
- **A check you code yourself**: the meaning check in the writer's `checks.py` (helper `functions/_meaning.py`) reads each cited paragraph with `sources.text(address)` (the third parameter of `check`) and makes one model call for all quotes of the slide, also those in `columns[].bullets[]`. The platform gives only the `checks.py` slot; the check is this tutorial's own code
- An output that the program can reuse: the saved deck (`output/<name>_deck.json`) drawn again in another theme without a model

## Step by step

Open PowerShell in this folder (`en/tutorial_05_pdf_to_ppt`).

### 0. Install: run setup.bat

Double-click `setup.bat` in this folder, or run `.\setup.bat` in PowerShell. On the first run it installs everything this tutorial needs.

- It finds Python 3.11 to 3.13. If there is none, it installs Python 3.12 with winget (then open a new terminal and run `setup.bat` again)
- It makes a virtual environment `.venv` in this folder and installs `requirements.txt` (nextop[pdf], python-pptx, Pillow, fonttools, reportlab and the rest). Give it the path of a wheel file, like `setup.bat C:\downloads\nextop-0.5.0...whl` (or set the environment variable `NEXTOP_WHEEL`), and only nextop is installed from that file. The wheel must match your Python version (`cp311` means Python 3.11)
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
requirements.txt          the tools this tutorial uses (python-pptx and others)
get_paper.py              downloads the example paper into input/
make_sample_pdf.py        draws a test PDF (a made-up library report, 2 pages)
render_deck.py            draws a saved deck again in another theme (no model)
input.json                the run input: {"pdf_path": "input/attention_is_all_you_need.pdf", "theme": "basic"}
input.sample.json         the same for the test report with the dark theme
workers/planner           Harper (deck planner): mission.md, the output shape in worker.json, the checks in checks.py
workers/writer            Sage (slide writer): the same parts. Writes one slide and checks that one slide
functions/intake.py       start block: uploads the PDF, sets the number of slides and sections
functions/classify.py     sorts text, tables and figures (no model); also finds the pieces of a section (pieces) and the
                          text parts that talk about a table or figure (text_parts)
functions/split_slides.py the split function: cuts the outline into one piece per slide
functions/deliver.py      builds the slides, saves the .pptx and PNGs, mail
functions/_deck.py        3 themes, 8 layouts, measuring and wrapping text, placing slides, the fit check
functions/_pptx.py        writes the .pptx (8 layouts in the slide master, theme colours and fonts)
functions/_preview.py     PNG previews and the overview picture (Pillow)
functions/_render.py      saving: the .pptx, the PNGs, the deck (JSON) and its pictures
functions/_common.py      settings, fonts, the classification report, the English-only check, mail
file_servers/pdf          the PDF store (new for every run): file_server.json + types/pages (pdf) + types/figures (figures)
parts/splitter/paragraphs.py   the splitter that cuts text parts into paragraphs
flows/pdf_to_ppt.json     intake -> classify -> Harper -> split -> Sage (per slide) -> gather -> deliver
example_output/           the 3 .pptx files and slide pictures of the real run above
PLATFORM_ISSUES.md        nextop problems found while building this edition
```

### 2. Fill in the settings

```powershell
copy .env.example .env
```

(If you make `.env` in Notepad, save it as "UTF-8".) See "Settings" below.

### 3. Get the example PDF

```powershell
python get_paper.py
```

To try it without the internet, draw the test report with `python make_sample_pdf.py` (`samples/sample_report.pdf`) and use `input.sample.json` in step 5 (2 pages, so 7 slides and 1 section).

### 4. Check the flow

```powershell
nextop check
```

It prints `OK: pdf to ppt (workers 2, tools 0, flows 1, file servers 1)`.

### 5. Run it

Without a key the run stops at the first model call with `API key missing: set LLM_API_KEY in the environment or .env`.

```powershell
nextop run --flow pdf_to_ppt --input input.json
```

Choose the theme with `theme` in `input.json`: `basic`, `dark` or `academic` (any case, so `Dark` works too). The paper takes about two minutes (it depends on the model).

### 6. Look at the results

- `output/attention_is_all_you_need_basic.pptx`: open it in PowerPoint or LibreOffice
- `output/attention_is_all_you_need_basic/slide_01.png` ...: a preview per slide; `output/attention_is_all_you_need_basic_overview.png`: all slides in one picture
- `output/attention_is_all_you_need_deck.json`: the deck (text, sources, table cells, picture locations), used in the next step
- with mail set up, the `OFFICE_EMAIL` inbox gets `[PDF deck TEST] attention_is_all_you_need.pdf as slides (12 slides, Basic theme)` with the .pptx and the overview picture
- `runs/<run id>/blocks/planner/`, `blocks/writer/`: the model calls (`calls.jsonl`), the tool calls and the sentences the checks sent back (`refused_by: program` in `tools.jsonl`)

### 7. Draw it again in another theme (no model)

```powershell
python render_deck.py output/attention_is_all_you_need_deck.json dark
python render_deck.py output/attention_is_all_you_need_deck.json academic
```

In a few seconds you have `output/attention_is_all_you_need_dark.pptx` and its previews. The text was measured in all three themes during the run, so nothing runs over.

### 8. Try your own PDF

Write the PDF's path in `pdf_path` in `input.json` and run again. Only PDFs with a text layer can be read. More pages give more slides (at most 17, 4 sections; a short document gets 1 section), and a document without tables is planned without table slides. A table with more than 7 columns is not put on a slide.

## How it works

```
intake (program)   PDF path, theme -> uploaded to the pdf file server; slides and sections from the page count (brief)
   |                  per layout the number of bullets and the characters of one bullet (measured with the font) go in the brief
   +--> classify (program)  counts text / table / figure parts -> report: table cells, figure files, captions, pages,
   |                         the pieces of a section cut into several parts (pieces), the text parts about a table or figure (text_parts)
   |
   +--> Harper (planner)  <-- brief + report
   |        outline: per slide layout, topic, parts (text part addresses), table + rows, figure
   |        checks.py: number and order of slides (cover, agenda, section, ..., closing), layout names, addresses in the report,
   |                   table columns and rows, a table leaves room for its bullets (measured in all three themes),
   |                   a table or figure slide's parts hold one of its text_parts
   |        (it must pass before anything goes on: Sage cannot change the outline, so outline mistakes are caught here)
   +--> split (the split function split_slides)  brief + report + outline -> one piece (slide) per slide
   |        |  slide: no/of, layout, topic, bullets (min, max), bullet_chars, title_chars,
   |        |         parts (address, title, pages, paragraph addresses), table (cells, caption), figure (caption), document
   |        +--> Sage@1 (writer)   <-- slide 1 + the pdf file server (opens the parts and paragraphs with get)
   |        +--> Sage@2 (writer)   <-- slide 2      ... 4 at a time
   |        +--> Sage@12 (writer)  <-- slide 12
   |                 writing: this slide's title, bullets[source, quote, text], columns for a comparison
   |                 checks.py: counts, the source is a paragraph of this slide's parts, English only, characters the
   |                            font lacks, every text fits its box (in all three themes; says how many characters to cut;
   |                            a section title is measured on the agenda too), the cover's subtitle is not the
   |                            document's title again, then one model call: each quote means
   |                            what its paragraph says (the tutorial's own meaning check).
   |                            When refused, only this slide is written again
   |        gather  the writings of Sage@1 ... Sage@12 as a list in piece order (gathered)
   +--> deliver (program)  report + outline + gathered -> the deck -> .pptx, PNGs, overview picture, mail

**Why one slide at a time?** Sage used to write all 12 slides and save them at once. Then one wrong slide sent all 12
back, and rewriting them all made new mistakes (a slide left out so the rest shifted by one, or 9 of 12 written again
and again). Now one conversation has one slide, the program sets the numbers and the order, and only a refused slide
is written again.
```

- **One set of layout data does three jobs.** `_deck.layout_slide` sets every box of a slide (position, size, text, colour); the same boxes write the .pptx (`_pptx.py`), draw the PNGs (`_preview.py`) and are measured by the fit check (Sage's `checks.py`). Text that passed the check does not run over in the previews either.
- **Text is measured, never shrunk.** Font sizes are fixed per layout (titles 28 pt, bullets 22 pt and so on), and the program measures every word with the real font file to break lines. When text runs over, it is not made smaller or cut silently; Sage is told "it needs this many lines, the box holds that many, cut about this many characters". Only text the program adds (captions, the footer) is shortened with `…` at its line limit.
- **Tables**: the program always adds the header rows (row 1 and the rows right under it with no number) in front of the rows Harper chose, and when rows were left out the caption says "part of the table: M of N rows". The caption shows its first sentence; the whole caption goes into the speaker notes.
- **Figures**: the figure part's picture is fitted into a card, keeping its proportions. The model cannot see figures yet, so Sage writes from the text near the figure.
- **The meaning check** (the writer's `checks.py`, helper `functions/_meaning.py`; this tutorial's own code, the platform gives only the `checks.py` slot): when every program check of the slide has passed, `checks.py` reads each cited paragraph with `sources.text(address)` and makes **one** chat-completions call for all the quotes of that slide (the writer's model from `worker.json`, `LLM_BASE_URL` and `LLM_API_KEY` from `.env`, temperature 0). For every (quote, paragraph) pair, in pair order, the model first writes its reason and then a verdict: `same` (the quote means what the paragraph says; meaning, not wording), `differs`, or `unreadable` (the part of the paragraph the quote rests on was broken when the PDF was read, for example a formula, so the text cannot show whether the quote is right). JSON `{"pairs": [{"reason": "...", "verdict": "same"}, ...]}`. The model decides `unreadable` from the text; the program keeps no list of signs. Each `differs` quote goes back to Sage as one sentence with its field (`writing.bullets[2].quote`) and the reason. An `unreadable` quote is not refused: it is recorded as not judged (one small file per address and quote in `meaning_checks/`, the newest verdict wins), its speaker notes get the line "Meaning not checked: the source paragraph's text was broken when the PDF was read, ...", and deliver prints how many quotes and which slides. When the call fails (no key, an HTTP error, an answer that is not that JSON or does not give one of the three verdicts per pair), the check raises an error with a one-line reason; it never passes a quote it could not judge. The platform does not see this call, so its tokens are not in the run's records or model call counts. **Limit:** `unreadable` helps only when the broken text looks broken. In paragraph `#14.1` the PDF reader drops the square root, so the paragraph reads "divide each by d_k", a normal sentence. In the gpt-5.4-mini run of 2026-12-08 the check judged the correct quote ("scales the dot products by the square root of d_k") `differs`, Sage rewrote it as "divides them by d_k", that was judged `same`, and the wrong fact reached slide 7. The check can only compare a quote with the text the reader gave it; check formulas on the slides against the PDF yourself.
- **Themes** are the colours, font roles and bullet marks in `THEMES` of `_deck.py` and the accent shapes in `decor()`. In the .pptx the accent shapes and backgrounds go into the slide master's layouts, and the slides hold only their content.

## Settings

### LLM (`project.json`, `workers/*/worker.json`, `.env`)

The default is the OpenAI API: `LLM_BASE_URL` in `.env` is `https://api.openai.com/v1` (`project.json` reads it as `"base_url": "{env:LLM_BASE_URL}"`) and `"model"` in each `workers/*/worker.json` is `gpt-5.4-mini`. Put your OpenAI API key after `LLM_API_KEY=` in `.env`. Any other OpenAI-compatible API works too: change `LLM_BASE_URL` in `.env` and the model names.

### Mail (optional)

By default (`SMTP_HOST` empty) no mail is sent: the mail is saved, with the .pptx and the overview picture attached, as `outbox/mail_<time>.eml` in this folder (next to `output/`), and the result says "SMTP is not set, so the mail was saved to outbox/mail_<time>.eml". Open the file with a mail program.

To send real mail, fill in `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS` and `OFFICE_EMAIL` in `.env`. The example host `smtp.example.com` counts as empty. The optional `MAIL_MODE=outbox` always saves and `MAIL_MODE=smtp` always sends; when it is empty, `SMTP_HOST` decides. With `MAIL_TEST_MODE=1` (default) the mail goes only to `OFFICE_EMAIL` and the subject starts with `[PDF deck TEST]`. For real use, `MAIL_TEST_MODE=0` and `MAIL_TO=a@example.com,b@example.com`. Passwords and keys go only in `.env`; never commit or share `.env`.

### Fonts (`SLIDE_FONT` in `.env`)

The program looks for `SLIDE_FONT` in `.env` (bold: `SLIDE_FONT_BOLD`), then Segoe UI on Windows, DejaVu Sans or Liberation Sans on Linux, Arial on macOS. The Academic titles use Georgia (Windows, macOS) or DejaVu Serif / Liberation Serif (Linux), and the body font when none is there. The .pptx holds only the font names, so on a computer without those fonts PowerPoint shows a similar font.

## Try next

- Add a theme: write one more set of colours and fonts in `THEMES` of `_deck.py` and its accent shapes in `decor()`, and all 8 layouts wear the new theme
- Change a layout: move the boxes in `layout_slide()` or change the sizes in `STYLES`; the fit check and the previews follow
- A talk script: one more worker that writes what to say for each slide from the sources in the speaker notes
- A company template: read the colours and fonts of your company's .pptx template (its slide master) and use them as a theme
