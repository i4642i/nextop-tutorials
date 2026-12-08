"""Shared helpers: settings (.env), the links of the run input, today in Seoul, the report folder and mail.

Plain program work (no model). Settings come from the environment or .env; nothing prints a key.
"""
import datetime
import os
import pathlib
import re
import smtplib
import ssl
import unicodedata
from email.message import EmailMessage

from nextop.adapters.openai_compat import read_env

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"              # the only folder the filesystem MCP server may touch (project.json)
MAX_LINKS = 3
SEOUL = datetime.timezone(datetime.timedelta(hours=9), "Asia/Seoul")     # Korea has no daylight saving time
# A model sometimes slips letters of another language into English text: Chinese characters, Japanese kana, Korean
# letters or a word in another script (Devanagari, Cyrillic, ...). ENGLISH_SCRIPTS names the writing systems an
# English text uses (Latin, Greek for symbols); every other letter is sent back.
ENGLISH_SCRIPTS = {"LATIN", "GREEK", "MODIFIER"}


def setting(name: str, default: str = "") -> str:
    env = ROOT / ".env"
    return os.environ.get(name) or (read_env(env) if env.exists() else {}).get(name) or default


def now_seoul() -> datetime.datetime:
    return datetime.datetime.now(SEOUL)


def today_seoul() -> str:
    return now_seoul().date().isoformat()


def parse_links(text: str) -> tuple[list[str], list[str]]:
    """The web addresses in the run input (one per line, or separated by spaces or commas) -> (links, problems)."""
    links, problems = [], []
    for word in re.split(r"[\s,]+", str(text or "").strip()):
        if not word:
            continue
        if not re.match(r"^https?://[^/\s]+", word):
            problems.append(f"not a web address (http:// or https://): {word}")
        elif word not in links:
            links.append(word)
    if not links and not problems:
        problems.append("give 1 to 3 web addresses, one per line")
    if len(links) > MAX_LINKS:
        problems.append(f"give at most {MAX_LINKS} web addresses; got {len(links)}")
    return links, problems


def script_of(letter: str) -> str:
    """The writing system of a letter, from its Unicode name: LATIN, HANGUL, CJK, HIRAGANA, DEVANAGARI, ... (width
    forms count as their script: FULLWIDTH LATIN -> LATIN, HALFWIDTH KATAKANA -> KATAKANA)."""
    words = unicodedata.name(letter, "UNKNOWN").split()
    if words[0] in ("FULLWIDTH", "HALFWIDTH") and len(words) > 1:
        words = words[1:]
    return words[0]


def english_errors(where: str, text: str) -> list[str]:
    """Letters of a text that should be English but belong to another writing system (Chinese, kana, Hangul, ...)."""
    found = sorted({c for c in text or "" if c.isalpha() and script_of(c) not in ENGLISH_SCRIPTS})
    return [f"{where} has letters that are not English ({''.join(found)}); write it in English only"] if found else []


def recipients() -> str:
    """Test mode (MAIL_TEST_MODE=1): everything goes to OFFICE_EMAIL. Otherwise to MAIL_TO."""
    if setting("MAIL_TEST_MODE", "1") == "1":
        return setting("OFFICE_EMAIL")
    return setting("MAIL_TO")


MAIL_KEYS = ("SMTP_HOST", "SMTP_PORT", "SMTP_USER", "SMTP_PASS")


MAIL_PLACEHOLDER_HOST = "smtp.example.com"       # the example value in .env.example: not a real server


def mail_mode() -> str:
    """"outbox" (save each mail as a .eml file in outbox/) or "smtp" (really send it). MAIL_MODE in .env decides;
    when it is empty, mail goes out only if SMTP_HOST is filled in."""
    mode = setting("MAIL_MODE").lower()
    if mode in ("outbox", "smtp"):
        return mode
    return "smtp" if setting("SMTP_HOST") not in ("", MAIL_PLACEHOLDER_HOST) else "outbox"


def save_outbox(msg: EmailMessage) -> tuple[bool, str]:
    """Outbox mode: write the finished mail (attachments included) to outbox/mail_<time>.eml; a mail program opens it."""
    folder = ROOT / "outbox"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"mail_{datetime.datetime.now():%Y%m%d-%H%M%S-%f}.eml"
    for header, fallback in (("From", "outbox@localhost"), ("To", "unknown@localhost")):
        if not str(msg[header] or "").strip():
            del msg[header]
            msg[header] = fallback
    path.write_bytes(bytes(msg))
    return True, f"SMTP is not set, so the mail was saved to outbox/{path.name}"


def mail_problems() -> list[str]:
    """What is missing for sending mail, one sentence per gap; an empty list means mail can be sent."""
    if mail_mode() == "outbox":
        return []                                      # the outbox needs no server and no address
    out = [f"{k} is empty. Put {k}=... in .env." for k in MAIL_KEYS if not setting(k)]
    if not recipients():
        name = "OFFICE_EMAIL" if setting("MAIL_TEST_MODE", "1") == "1" else "MAIL_TO"
        out.append(f"There is no recipient. Put {name}=... in .env.")
    return out


def send_mail(to: str, subject: str, body: str, attachments: list[tuple[str, str]] | None = None) -> tuple[bool, str]:
    """Send one mail with a plain text body and text attachments [(file name, text)]. Returns (ok, note); never raises."""
    cfg = {k: setting(k) for k in MAIL_KEYS}
    problems = mail_problems()
    if mail_mode() == "smtp" and (not to or problems):
        return False, "Mail is not set up: " + " ".join(problems)
    msg = EmailMessage()
    msg["Subject"], msg["From"], msg["To"] = subject, cfg["SMTP_USER"], to
    msg.set_content(body, cte="base64")                  # base64: safe for any mail server
    for name, text in attachments or []:
        msg.add_attachment(text, subtype="markdown", charset="utf-8", cte="base64", filename=name)
    if mail_mode() == "outbox":
        return save_outbox(msg)
    try:
        port = int(cfg["SMTP_PORT"])
        if port == 465:
            smtp = smtplib.SMTP_SSL(cfg["SMTP_HOST"], port, context=ssl.create_default_context(), timeout=30)
        else:
            smtp = smtplib.SMTP(cfg["SMTP_HOST"], port, timeout=30)
            if port == 587:                       # any other port: no encryption (a local test server only)
                smtp.starttls(context=ssl.create_default_context())
        with smtp:
            smtp.login(cfg["SMTP_USER"], cfg["SMTP_PASS"])
            smtp.send_message(msg)
        return True, "sent"
    except (OSError, smtplib.SMTPException, ValueError) as e:
        return False, f"SMTP server {cfg['SMTP_HOST']}:{cfg['SMTP_PORT']} could not send the mail ({type(e).__name__}: {e})"
