"""Change or cancel a booking from what is recorded in fs://consult (no arguments). The program runs the identity check
(the recorded name and phone against every booking, read with the reception's rights), so only a booking of the
verified customer can be changed, whichever browser the chat comes from; then it checks the change items, the
customer's agreement (change_agree for a new time, cancel_agree for a cancel; the booking, the action, the new time
and designer must be recorded in an earlier customer message than this one, as the navigator requires) and the new
slot. It writes the booking
(a changed booking is pending again; a cancelled one keeps its row with status cancelled and frees the slot),
schedule.html and the designer's mail (with the customer's reason for a cancel, cancel_reason, when they gave one),
and finishes the purpose in consult. Before the check passes the result says
nothing about any booking. The sentences of the result come from checklists.json "texts" (change_*), in the
edition's language."""
from functions._approval import tell_designer
from functions._salon import (all_bookings, booking_line, change_draft, finish_purpose, question_start, records,
                              text, verified_bookings, view_rows, write_rows, write_schedule)

NAME = "change_booking"
DESC = ("Change or cancel the booking recorded in fs://consult (no arguments): change_booking (the booking id from the "
        "step notice), change_action (change or cancel), for a change change_time, optional change_designer and "
        "change_agree (the customer agreed to the new time), for a cancel optional cancel_reason (it goes into the "
        "designer's mail) and cancel_agree (the customer confirmed the cancel). Refused until the identity check "
        "matches the recorded name and phone, and while the booking, the action or the new time and designer were "
        "recorded in this same message (the customer has not seen them yet). A changed booking waits for the designer's approval again; a cancelled "
        "one frees the slot.")
GROUP = "salon"
SCHEMA = {"type": "object", "properties": {}}


def run(ctx, args):
    rec = records(view_rows(ctx, "consult"))
    every = all_bookings(ctx)
    ident = verified_bookings(rec, every)
    if ident["state"] == "none":
        return {"error": text("change_no_identity")}
    if ident["state"] != "ok":
        return {"error": text("change_identity_failed")}
    changed, problems = change_draft(rec, ident, ident["bookings"], every, question_start(ctx))
    if problems:
        return {"error": text("change_refused", problems="; ".join(problems))}
    old = next(b for b in ident["bookings"] if b["booking"] == changed["booking"])
    wrong = write_rows(ctx, "bookings", [changed])
    if wrong:
        return {"error": text("change_refused", problems=wrong)}
    write_schedule([b for b in every if b["booking"] != changed["booking"]] + [changed])
    reason = (rec.get("cancel_reason") or {}).get("words", "") if changed["status"] == "cancelled" else ""
    mail = tell_designer(old, changed, reason)
    out = {"changed": True, "line": booking_line(changed), "mail": mail}
    wrong = finish_purpose(ctx, "change", rec)
    if wrong:
        out["warning"] = wrong
    if changed["status"] == "cancelled":
        out["note"] = text("change_cancelled_note")
    else:
        out["note"] = text("change_held_note", designer=changed["designer_name"])
    return out
