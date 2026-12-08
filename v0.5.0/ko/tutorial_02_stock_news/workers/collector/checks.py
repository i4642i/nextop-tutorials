# The rules and the sentences sent back are worker texts, so they are Korean like the mission.
RULES = [
    "수집 결과(coverage)에는 계획(brief)의 회사가 모두 한 번씩 들어 있습니다.",
]


def check(outputs, inputs, sources):
    """The articles and the status of each company are filled by the program (fill.py); only the company list is the
    worker's."""
    names = [c["name"] for c in inputs["brief"]["companies"]]
    got = [x["company"] for x in outputs["coverage"]["items"]]
    errors = []
    for n in names:
        if got.count(n) != 1:
            errors.append(f'회사 "{n}": coverage에 정확히 한 번 넣으세요(지금 {got.count(n)}번)')
    for g in got:
        if g not in names:
            errors.append(f'"{g}": 계획의 회사가 아닙니다. 다음 중 하나를 쓰세요: {", ".join(names)}')
    return errors
