"""The conversation navigator of the reception: which step this question is in, and what the step notice says.

The platform calls navigate(ctx) before every question and again after every tool round, so the notice already shows
what a put or a tool just recorded. It reads through the reception's views ctx["file_servers"], with the reception's
rights: consult (this chat's purposes and checklist answers) and bookings (every booking: read all). The notice is the
reception's model input, so it filters: free or taken times only (never whose), and bookings only of the customer the
identity check verified (the recorded name and phone match), nothing at all before that. It compares the records with
checklists.json and salon.json (functions/_salon.py holds the rules, shared with the tools and flow functions). Every
sentence comes from checklists.json "texts"; this file writes nothing and uses no LLM.

Steps: consult (find the purposes, shop questions, collect booking items), booking (every booking item but the
agreement is recorded: propose a free time, state it, record the customer's yes; no booking tool), booking_agreed (the
booking tool), manage (see, change or cancel a booking: identity check first; no change tool), manage_agreed (the change
tool). The first open booking, my_booking or change purpose picks the step; shop questions and other purposes are named
in the notice in any step.

The step with the booking or change tool is chosen only on a fact: the details the agreement is a yes to (checklists.json
"details": service, style, time, designer; for a change the booking, the action, the new time and designer) were last
changed in an EARLIER customer message than this one, the agreement was recorded after them, and the time is free.
Details recorded or changed in this message have not been seen by the customer, so the step offers no tool to act on
them: the model can only state them back and ask. Whether the customer's words are a yes stays the model's judgement.
The tools check the same fact (checklist_state with the message start), so it holds however a tool is reached.
"""
from functions._salon import (all_bookings, booking_line, checklist_state, choice_entry, choice_list, day_label, now,
                              purposes, question_start, records, salon, text, verified_bookings, view_rows, when_label)

CONSULT, BOOKING, MANAGE = "consult", "booking", "manage"
BOOKING_AGREED, MANAGE_AGREED = "booking_agreed", "manage_agreed"
STEP_OF = {BOOKING_AGREED: BOOKING, MANAGE_AGREED: MANAGE}   # a step with the action tool -> the step of its purpose
TIME_ITEMS = {"booking": ("wish_time", "designer", "agree"), "change": ("change_time", "change_designer", "change_agree")}
AGREEMENTS = ("change_agree", "cancel_agree")      # the change purpose's agreements: asked for last


def describe(item: dict, full: bool = True) -> str:
    """One item as the notice names it: the label, the id to record it under, and its form (its choices with their
    names, the menus of the chosen services, ...). full=False: label and id only, where the same notice gives the form
    elsewhere (the item asked next, or a wrong answer whose reason names the form)."""
    if not full:
        return text("item", label=item["label"], id=item["id"])
    if item.get("menu"):
        if not item.get("menus"):
            return text("item_style_later", label=item["label"], id=item["id"])
        return text("item_style", label=item["label"], id=item["id"], field=item.get("field", "words"),
                    menus=item["menus"], recommend=salon()["recommend"])
    if item.get("choices"):
        return text("item_choices", label=item["label"], id=item["id"], choices=choice_list(item["choices"]),
                    many=text("item_many") if item.get("many") else "")
    if item.get("format") == "phone":
        return text("item_phone", label=item["label"], id=item["id"])
    if item.get("format") == "name":
        return text("item_name", label=item["label"], id=item["id"])
    if item.get("format") == "datetime":
        return text("item_datetime", label=item["label"], id=item["id"])
    return text("item", label=item["label"], id=item["id"])


def wrong_form(item: dict) -> bool:
    """Whether the "Wrong form" line describes the item in full: only a style whose reason does not list the menus
    (every other reason names the form or the choices itself)."""
    return bool(item.get("menu")) and item.get("menus", "") not in item["why"]


def collect_lines(label: str, st: dict, skip: tuple = ()) -> list[str]:
    """What is still to collect, what must be asked again, what is optional, and what is recorded. Still missing
    lists, in checklist order, every required item not yet answered and every item whose answer has the wrong form;
    the first of them is asked next (so the service comes before the style that is chosen from its menu)."""
    items = [i for i in st["items"] if not i.get("computed") and i["id"] not in skip]
    remaining = [i for i in items if i.get("why") or (i.get("required") and not i["done"])]
    redo = [i for i in items if i.get("why")]
    optional = [i for i in items if not i.get("required") and not i["done"] and not i.get("why")]
    done = [i for i in items if i["done"]]
    first = remaining[0] if remaining else None
    # the form of each item once: the item asked next in "Ask next", a wrong answer in the "Wrong form" line
    lines = [text("collect", label=label, items=", ".join(describe(i, i is not first and not i.get("why"))
                                                          for i in remaining),
                  next=describe(first, not first.get("why")))] if first else [text("collect_done", label=label)]
    needed = [i for i in remaining if i.get("required") and i.get("need")]
    if needed:                                 # why each missing item is needed (checklists.json "need")
        lines.append(text("need", items=" ".join(text("need_item", label=i["label"], id=i["id"], need=i["need"])
                                                 for i in needed)))
    if redo:
        lines.append(text("redo", items="; ".join(f"{describe(i, wrong_form(i))}: {i['why']}" for i in redo)))
    if optional:
        lines.append(text("optional", items=", ".join(describe(i) for i in optional)))
    if done:
        lines.append(text("recorded", items=", ".join(text("item_value", label=i["label"], words=i["words"])
                                                       for i in done)))
    return lines


def fresh_line(key: str, st: dict, **values) -> str:
    """The details recorded or changed in this message (st["fresh"]): name them, and say to state them and ask."""
    labels = {i["id"]: i["label"] for i in st["items"]}
    return text(key, items=", ".join(text("item", label=labels.get(x, x), id=x) for x in st["fresh"]), **values)


def slot_lines(purpose: str, st: dict) -> tuple[list[str], bool]:
    """The recorded time against the calendar, and what to do about the agreement; True when the action may be done
    now (the time is free and the agreement counts: given after details from an earlier message)."""
    time_id, who_id, agree_id = TIME_ITEMS[purpose]
    slot = st["slot"]
    if slot is None:
        return [], False
    when = when_label(slot["when"])
    designers = salon()["designers"]
    if slot["free"]:
        lines = [text("slot_free", when=when, designer=designers[slot["designer"]]["name"])]
        if st["fresh"]:                        # the customer has not seen these details yet: state them and ask
            return lines + [fresh_line("details_fresh", st, agree_id=agree_id)], False
        agree = next(i for i in st["items"] if i["id"] == agree_id)
        if agree.get("why"):                   # an agreement that no longer counts says why (not a wrong form)
            lines.append(text("agree_stale", item=describe(agree), why=agree["why"]))
        if agree["done"]:
            return lines + [text("book_now" if purpose == "booking" else "change_now")], True
        return lines + [text("agree_open", agree_id=agree_id)], False
    if slot["designer"]:
        return [text("slot_taken", when=when, designer=designers[slot["designer"]]["name"], why=slot["why"],
                     time_id=time_id, who_id=who_id)], False
    if slot["free_designers"]:
        return [text("slot_no_designer", when=when, who_id=who_id,
                     free=", ".join(choice_entry(d) for d in slot["free_designers"]))], False
    return [text("slot_none_free", when=when, time_id=time_id, who_id=who_id)], False


def mine_lines(ident: dict) -> str:
    """The verified customer's bookings, one line each ("-" when there is none or nobody is verified)."""
    return "; ".join(booking_line(b) for b in ident["bookings"]) or "-"


def manage_lines(purpose: dict, rec: dict, ident: dict, schedule: list[dict], since: str) -> tuple[list[str], bool]:
    """The manage notice; True when the change or cancel may be done now (manage_agreed)."""
    st = checklist_state(purpose["id"], rec, ident, schedule, since)
    if ident["state"] != "ok":                 # nothing about any booking before the identity check passes
        who = {**st, "items": [i for i in st["items"] if i["id"] in ("name", "phone")]}
        missing = any(i.get("required") and not i["done"] for i in who["items"])
        key = "verify_failed" if ident["state"] == "failed" else "verify_first"
        return (collect_lines(purpose["label"], who) if missing else []) + [text(key)], False
    lines = [text("verified", lines=mine_lines(ident))]
    if purpose["id"] == "my_booking":
        return lines + [text("my_booking_now")], False
    lines += collect_lines(purpose["label"], st, skip=AGREEMENTS)
    if [i for i in st["open"] if i not in AGREEMENTS]:
        return lines, False
    if (rec.get("change_action") or {}).get("words") != "cancel":
        more, ready = slot_lines("change", st)
        return lines + more, ready
    chosen = next(b for b in ident["bookings"] if b["booking"] == rec["change_booking"]["words"])
    if st["fresh"]:                            # the booking to cancel was chosen in this message: state it and ask
        return lines + [fresh_line("cancel_fresh", st, line=booking_line(chosen))], False
    agree = next(i for i in st["items"] if i["id"] == "cancel_agree")
    if agree.get("why"):
        lines.append(text("redo", items=f"{describe(agree)}: {agree['why']}"))
    if agree["done"]:
        return lines + [text("change_now")], True
    return lines + [text("cancel_agree_open", line=booking_line(chosen))], False


def side_lines(p: dict) -> str:
    if p["id"] == "info":
        return text("info_open", words=p["words"])
    if p["id"] == "other":
        return text("other_open", words=p["words"])
    return text("next_purposes", list=f"{p['label']}(purpose_{p['id']})")


def navigate(ctx):
    since = question_start(ctx)                    # rows changed at or after this were changed in this message
    rec = records(view_rows(ctx, "consult"))
    schedule = all_bookings(ctx)                   # every booking: only free times and the identity check use it
    ident = verified_bookings(rec, schedule)
    lines = [text("today", day=day_label(now().date()))]
    ps = purposes(rec)
    if ps:
        lines.append(text("purposes", list=", ".join(
            text("purpose_entry", label=p["label"], id=p["id"], words=p["words"], state=text(f"state_{p['state']}"))
            for p in ps)))
    open_ps = [p for p in ps if p["state"] == "open"]
    # a purpose the program finished in this question (book, change_booking): the step switch left its tool result
    # behind, so the notice says what was just done, with this customer's bookings as they are now
    entered = {STEP_OF.get(s, s) for s in ctx.get("entered") or []}
    done = [p for p in ps if p["state"] == "done" and p["step"] != CONSULT]
    for p in done:
        if p["step"] in entered:
            lines.append(text("just_done", label=p["label"], id=p["id"], lines=mine_lines(ident)))
    # a booking or change finished in an earlier question of this chat: the bookings stay in the notice, so a later
    # question about them ("that's Tuesday, right?") is answered from the records, not from the chat
    if done and not any(p["step"] in entered for p in done) and ident["state"] == "ok":
        lines.append(text("done_before", lines=mine_lines(ident)))
    main = next((p for p in open_ps if p["step"] in (BOOKING, MANAGE)), None)
    step = CONSULT
    if not ps:
        lines.append(text("no_purpose"))
    elif not open_ps:
        lines.append(text("all_done"))
    elif main is not None and main["id"] == "booking":
        st = checklist_state("booking", rec, None, schedule, since)
        before_agreement = [i for i in st["open"] if i != TIME_ITEMS["booking"][2]]
        lines += collect_lines(main["label"], st, skip=(TIME_ITEMS["booking"][2],))
        if not before_agreement:
            more, ready = slot_lines("booking", st)
            step = BOOKING_AGREED if ready else BOOKING
            lines += more
    elif main is not None:
        more, ready = manage_lines(main, rec, ident, schedule, since)
        step = MANAGE_AGREED if ready else MANAGE
        lines += more
    lines += [side_lines(p) for p in open_ps if p is not main]
    # a step entered before in this message (for example back from booking_agreed to booking when the customer changes
    # the time after the tool was offered): the platform refuses it and would keep the old notice, so stay in the
    # current step with this notice; book and change_booking refuse details of this message by themselves
    current = ctx.get("step")
    if current and step != current and step in (ctx.get("entered") or []):
        step = current
    return {"step": step, "notice": "\n".join(lines)}
