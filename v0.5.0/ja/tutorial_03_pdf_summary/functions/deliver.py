"""End of the flow: draws the one-page A4 summary, checks by program that it is one page, and mails it.

The mail body is the classification report; the summary PDF is attached. The PDF is also saved in summaries/.
Key points whose quote the meaning check could not judge (the cited paragraph's text was broken in the PDF) are
named in the mail and on the console.
"""
from functions._meaning import not_judged
from functions._pdf import data_dir, page_count, recipients, render_summary, report_text, send_mail, setting

NAME = "deliver"
DESC = "Draw the A4 summary, check it is one page and mail it with the classification report"
OUTPUTS = [{"name": "mail", "schema": {
    "type": "object",
    "properties": {"note": {"type": "string"}},
    "required": ["note"]}}]


def run(ctx, inputs):
    brief, report, summary = inputs["intake/brief"], inputs["classify/report"], inputs["summarizer/summary"]
    pdf = render_summary(summary, report, brief["today"])
    pages = page_count(pdf)
    if pages != 1:                                    # the worker's check refuses this earlier; this is the last guard
        return {"error": f"the summary is {pages} pages, not one A4 page; it was not mailed"}
    stem = brief["file"].rsplit(".", 1)[0]
    folder = data_dir() / "summaries"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{stem}_summary.pdf").write_bytes(pdf)
    body = report_text(report)
    (folder / f"{stem}_report.txt").write_text(body, encoding="utf-8")
    c = report["counts"]
    nums = ", ".join(str(n) for n, k in enumerate(summary["key_points"], 1) if not_judged(k["source"], k["quote"]))
    unchecked = ""
    if nums:                                          # passed, but not compared: the paragraph's text was broken
        unchecked = f"要点 {nums}: PDF から読んだ元の段落の文字が崩れていたため、意味の検査はその引用を判定していません。"
        print(unchecked)
        unchecked += "\n"
    prefix = "[PDF要約・テスト] " if setting("MAIL_TEST_MODE", "1") == "1" else "[PDF要約] "
    subject = f"{prefix}{brief['file']} の A4 要約（本文 {c['text']}、表 {c['table']}、図 {c['figure']}）"
    text = f"{summary['title']}\nA4 一枚の要約を添付しました。\n{unchecked}\n{body}"
    ok, note = send_mail(recipients(), subject, text, [(f"要約_{stem}.pdf", pdf)])
    if not ok:
        return {"error": f"the summary mail was not sent ({note}); the summary is in summaries/{stem}_summary.pdf"}
    print(note)                                       # "sent", or where the mail was saved (outbox mode)
    return {"mail": {"note": note}}
