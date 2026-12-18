"""Play a scripted outbound call against the real API, in-process.

    python demo/simulate_call.py            # prints the call
    python demo/simulate_call.py --json     # prints each turn with the tool call and response

Every agent line comes from the server's `message_for_ivr`, so this is also an
end-to-end check of the outbound dues-and-reservation flow.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import main  # noqa: E402

MEMBER = "6155550134"  # Morgan Ellis: Nashville member, dues past due


def run() -> list[dict]:
    c = TestClient(main.app)
    turns: list[dict] = []

    def tool(path: str, body: dict) -> dict:
        with contextlib.redirect_stdout(io.StringIO()):  # the app logs each tool call to stdout
            r = c.post(path, json=body)
        r.raise_for_status()
        return r.json()

    def say(who, text, call=None):
        turns.append({"who": who, "text": text, **({"tool": call[0], "request": call[1], "response": call[2]} if call else {})})

    ctx = tool("/outbound/call-context", {"Phone": MEMBER})
    say("system", f"Outbound call to {ctx['phone_spoken']}")
    say("agent", f"Hi {ctx['name'].split()[0]}, this is The Standard calling about your membership. Do you have a minute?",
        ("/outbound/call-context", {"Phone": MEMBER}, ctx))
    say("caller", "Sure, what's up?")
    due = tool("/outbound/dues/request", {"Phone": MEMBER})
    say("agent", due["message_for_ivr"], ("/outbound/dues/request", {"Phone": MEMBER}, due))
    say("caller", "Yes, go ahead.")
    body = {"Phone": MEMBER, "linked_account_id": "acct_morgan_checking", "confirm": True}
    paid = tool("/outbound/dues/pay", body)
    say("agent", paid["message_for_ivr"], ("/outbound/dues/pay", body, paid))
    say("caller", "Great. Can I get a table for four in Nashville on May 22 at 7:30?")
    body = {"Phone": MEMBER, "location": "Nashville", "date": "2026-05-22", "time": "7:30 PM", "party_size": 4}
    rsv = tool("/outbound/reservations/create", body)
    say("agent", rsv["message_for_ivr"], ("/outbound/reservations/create", body, rsv))
    body = {"Phone": MEMBER, "outcome": "paid_dues"}
    done = tool("/outbound/disposition", body)
    say("agent", done["message_for_ivr"], ("/outbound/disposition", body, done))
    return turns


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    turns = run()
    if ap.parse_args().json:
        print(json.dumps(turns, indent=2))
    else:
        for t in turns:
            tag = {"agent": "AGENT ", "caller": "MEMBER", "system": "  ... "}[t["who"]]
            print((f"        -> POST {t['tool']}\n" if "tool" in t else "") + f"{tag}  {t['text']}")
