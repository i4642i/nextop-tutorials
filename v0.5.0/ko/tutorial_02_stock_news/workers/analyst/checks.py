import re

from nextop.file_server import normalize_address

HAN = re.compile("[㐀-䶿一-鿿]")          # Chinese characters: a model sometimes slips them into Korean text
HEADING = re.compile(r"^#{1,6}\s+\S")  # a Markdown heading line, as parts/splitter/paragraphs.py finds it
HEADING_CHARS = 200  # a longer "#" line is text (parts/splitter/paragraphs.py HEADING_CHARS)
BLANK_LINE = re.compile(r"\n\s*\n")          # paragraphs are cut at blank lines (\r\n ones too): a paragraph has none

# The rules and the sentences sent back are worker texts, so they are Korean like the mission.
RULES = {
    "scan": ["훑기 결과(scan)에는 계획(brief)의 회사가 모두 한 번씩 들어 있습니다.",
             "흐름 문장(focus)에는 한자가 없습니다."],
    "judge": [
        "이유마다 근거(source)는 이 직원이 읽을 수 있는 기사의 본문 문단 하나의 주소(fs://news/003#1.2)입니다. "
        "기사 전체, 여러 문단이 든 부분, 날짜·주소 줄은 근거가 아닙니다.",
        "이유 문장(point)에는 한자가 없습니다(근거 문단의 원문에는 있어도 됩니다).",
        "이유 개수: 회사의 상태(status)가 ok이면 2~3개, thin이면 1~2개, none이면 0개입니다(이때 방향(direction)은 flat).",
    ],
}
NEEDED = {"ok": (2, 3), "thin": (1, 2), "none": (0, 0)}


def check_scan(report, inputs):
    names = [c["name"] for c in inputs["brief"]["companies"]]
    got = [c["company"] for c in report["scan"]["companies"]]
    errors = [f'회사 "{n}": scan.companies에 정확히 한 번 넣으세요' for n in names if got.count(n) != 1]
    errors += [f'"{g}": 계획의 회사가 아닙니다. 다음 중 하나를 쓰세요: {", ".join(names)}' for g in got if g not in names]
    for c in report["scan"]["companies"]:
        errors += han_errors(c["company"], "focus", c["focus"])
    return errors


def han_errors(company, field, text):
    found = "".join(dict.fromkeys(HAN.findall(text)))
    return [f'{company}: {field} "{text[:40]}..." 안에 한자가 있습니다({found}). 한국어로만 다시 쓰세요'] if found else []


def check_judge(report, inputs, sources):
    status = {c["company"]: c["status"] for c in inputs["coverage"]["items"]}
    errors = []
    for item in report["outlook"]["items"]:
        low, high = NEEDED.get(status.get(item["company"], "ok"), (1, 3))
        n = len(item["reasons"])
        if not low <= n <= high:
            errors.append(f'{item["company"]}: 이유가 {n}개입니다. 뉴스 상태(status)가 '
                          f'{status.get(item["company"])}일 때는 {low}~{high}개를 씁니다')
        for r in item["reasons"]:
            errors += han_errors(item["company"], "point", r["point"])
            errors += paragraph_errors(item["company"], r["source"], sources)
        if status.get(item["company"]) == "none" and item["direction"] != "flat":
            errors.append(f'{item["company"]}: 모은 기사가 없어서 direction은 "flat"입니다')
    return errors


def paragraph_errors(company, source, sources):
    """The program attaches the cited paragraph to the mail, so the address must be one body paragraph: a part address
    (with #) whose text, without its heading line, has no blank line inside (the paragraphs splitter cuts
    at blank lines)."""
    address = normalize_address(source)
    if "#" not in str(address):
        return [f'{company}: source "{source}": 기사 전체의 주소입니다. 그 기사의 문단 하나를 쓰세요(query나 get 결과에 '
                f'있는 fs://news/003#1.2 같은 주소)']
    text = sources.text(address)
    if text is None:
        return [f'{company}: source "{source}": 읽을 수 있는 기사의 문단이 아닙니다. query나 get 결과에 있는 '
                f'fs://news/003#1.2 같은 문단 주소를 그대로 옮기세요']
    body = without_heading(text)
    if not body:
        return [f'{company}: source "{source}": 본문 없이 제목만 있는 부분입니다. 기사의 본문 문단을 쓰세요']
    if BLANK_LINE.search(body):
        return [f'{company}: source "{source}": 기사 전체나 여러 문단이 든 부분입니다. 문단 하나를 쓰세요(get으로 '
                f'열면 문단 주소가 보입니다)']
    if body.startswith(("날짜:", "주소:")):
        return [f'{company}: source "{source}": 날짜·주소 줄입니다. 기사의 본문 문단을 쓰세요']
    return []


def without_heading(text):
    """The text of a part without its heading line. The paragraphs splitter gives a section of one paragraph no
    children: that section is the paragraph, and its text starts with the heading line (the section's title, not a
    paragraph). A heading is a "#" line of at most HEADING_CHARS characters, as the splitter counts it."""
    first, _, rest = text.strip().partition("\n")
    if HEADING.match(first) and len(first.rstrip()) <= HEADING_CHARS:
        return rest.strip()
    return text.strip()


def check(outputs):
    return []
