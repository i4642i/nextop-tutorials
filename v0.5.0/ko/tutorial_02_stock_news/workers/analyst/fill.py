"""Auto field of scan: each company's collection status, copied from the collector's coverage.

The judge step (one conversation per company, for_each) does not receive coverage: coverage lists every company's
article addresses, and a conversation that saw them read and saved every company. The conversation sees its own scan
entry (the report is narrowed to its company) and the article cards tagged with its company, so the program carries
the status it needs (how many reasons to write) into the scan entry. The status is a fact of the collection, not a
judgement, so the model never types it.
"""


def fill(outputs, inputs, ctx):
    scan = outputs.get("scan")
    if not scan:
        return outputs
    status = {c["company"]: c["status"] for c in inputs["coverage"]["items"]}
    for entry in scan.get("companies") or []:
        if entry.get("company") in status:
            entry["status"] = status[entry["company"]]
        else:                                 # not a company of the plan: the scan check sends the name back
            entry.pop("status", None)
    return outputs
