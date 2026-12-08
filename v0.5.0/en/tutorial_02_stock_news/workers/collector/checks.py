RULES = [
    "coverage holds every company of the brief exactly once.",
]


def check(outputs, inputs, sources):
    """The articles and the status of each company are filled by the program (fill.py); only the company list is the
    worker's."""
    names = [c["name"] for c in inputs["brief"]["companies"]]
    got = [x["company"] for x in outputs["coverage"]["items"]]
    errors = []
    for n in names:
        if got.count(n) != 1:
            errors.append(f'coverage must hold "{n}" exactly once; it holds it {got.count(n)} times')
    for g in got:
        if g not in names:
            errors.append(f'"{g}" is not a company of the brief; use one of: {", ".join(names)}')
    return errors
