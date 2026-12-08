RULES = [
    "coverage には計画のすべての会社がちょうど一回ずつ入っています。",
]


def check(outputs, inputs, sources):
    """The articles and the status of each company are filled by the program (fill.py); only the company list is the
    worker's."""
    names = [c["name"] for c in inputs["brief"]["companies"]]
    got = [x["company"] for x in outputs["coverage"]["items"]]
    errors = []
    for n in names:
        if got.count(n) != 1:
            errors.append(f"coverage には「{n}」をちょうど一回入れてください（今は {got.count(n)} 回です）")
    for g in got:
        if g not in names:
            errors.append(f"「{g}」は計画の会社ではありません。次のどれかを使ってください: {', '.join(names)}")
    return errors
