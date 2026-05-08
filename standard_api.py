"""
Mock data and helper functions for The Standard IVR FastAPI server.

This module keeps restaurant, club, event, and member data separate from the
HTTP layer so tool endpoints stay small and easy to test.
"""

from __future__ import annotations

import re
from copy import deepcopy
from datetime import datetime
from typing import Any, Dict, List, Optional


def normalize_phone(phone: str) -> str:
    """Normalize US phone input to 10 digits."""
    digits = re.sub(r"\D", "", phone or "")
    if len(digits) == 11 and digits.startswith("1"):
        return digits[1:]
    return digits


def resolve_member_phone(reference: Any) -> str:
    """Resolve a phone number or member name from loose tool input."""
    if reference is None:
        return ""

    text = str(reference).strip()
    phone_match = re.search(
        r"(?:phone|number|caller|member)?\s*:?\s*((?:\+?1[\s.-]?)?(?:\(?\d{3}\)?[\s.-]?)\d{3}[\s.-]?\d{4})",
        text,
        flags=re.IGNORECASE,
    )
    if phone_match:
        normalized_match = normalize_phone(phone_match.group(1))
        if normalized_match:
            return normalized_match

    normalized = normalize_phone(text)
    if normalized in MOCK_MEMBERS:
        return normalized

    if len(normalized) >= 10:
        return normalized[-10:]

    lowered = text.lower()
    for phone, member in MOCK_MEMBERS.items():
        name = member["name"].lower()
        if name in lowered:
            return phone

        name_parts = [part for part in re.split(r"\s+", name) if part]
        if name_parts and all(part in lowered for part in name_parts):
            return phone

    return normalized


def normalize_time_for_match(time_value: str) -> str:
    """Normalize common time formats for duplicate reservation checks."""
    text = str(time_value or "").strip().upper().replace(".", "")
    text = re.sub(r"\s+", " ", text)
    for fmt in ("%I:%M %p", "%I %p", "%H:%M"):
        try:
            parsed = datetime.strptime(text, fmt)
            return parsed.strftime("%H:%M")
        except ValueError:
            continue
    return text


def format_phone_for_speech(phone: str) -> str:
    """Format a phone number for natural speech output."""
    normalized = normalize_phone(phone)
    if len(normalized) == 10:
        return f"{normalized[0:3]}, {normalized[3:6]}, {normalized[6:10]}"
    return phone


def format_currency_for_speech(amount: float) -> str:
    """Format dollars for natural speech output."""
    dollars = int(amount)
    cents = int(round((amount - dollars) * 100))
    if cents == 0:
        return f"{dollars} dollars"
    return f"{dollars} dollars and {cents} cents"


def format_short_date(date_value: str) -> str:
    """Convert YYYY-MM-DD dates to a phone-friendly date when possible."""
    try:
        return datetime.strptime(date_value, "%Y-%m-%d").strftime("%B %-d, %Y")
    except ValueError:
        return date_value


MOCK_MEMBERS: Dict[str, Dict[str, Any]] = {
    "6152604768": {
        "name": "Jennifer Chichester",
        "title": "VP, Global Marketing",
        "registered": True,
        "member_status": "active",
        "preferred_location": "Nashville",
        "membership_id": "STD-NAS-1001",
        "verified": True,
        "account_balance": 425.50,
        "next_payment_date": "2026-05-15",
        "payment_amount": 425.50,
        "dues_status": "past_due",
        "past_due_since": "2026-04-15",
        "outbound_priority": "dues_and_events",
        "linked_accounts": [
            {
                "id": "acct_jennifer_checking",
                "nickname": "Primary checking",
                "type": "Bank account",
                "last4": "4821",
                "verified": True,
            }
        ],
        "history": {
            "summary": "Jennifer usually books Nashville dinner reservations and has attended recent club events.",
            "call_history": [
                {
                    "date": "2026-04-28",
                    "reason": "Asked about private dining availability",
                    "duration": "2m 10s",
                },
                {
                    "date": "2026-04-10",
                    "reason": "Confirmed club dues balance",
                    "duration": "1m 35s",
                },
            ],
            "reservation_history": [
                {
                    "date": "2026-04-30",
                    "location": "Nashville",
                    "time": "7:30 PM",
                    "party_size": 4,
                    "status": "completed",
                }
            ],
            "payment_history": [
                {
                    "date": "2026-04-15",
                    "amount": 425.50,
                    "description": "April club dues",
                }
            ],
        },
    },
    "7855431955": {
        "name": "Wyatt Conrad",
        "title": "Senior Sales Engineer",
        "registered": True,
        "member_status": "active",
        "preferred_location": "Chicago",
        "membership_id": "STD-CHI-1002",
        "verified": True,
        "account_balance": 185.00,
        "next_payment_date": "2026-05-20",
        "payment_amount": 185.00,
        "dues_status": "due_soon",
        "past_due_since": None,
        "outbound_priority": "events",
        "linked_accounts": [
            {
                "id": "acct_wyatt_business_checking",
                "nickname": "Business checking",
                "type": "Bank account",
                "last4": "7714",
                "verified": True,
            }
        ],
        "history": {
            "summary": "Wyatt often asks about Chicago club hours and pays dues by linked bank account.",
            "call_history": [
                {
                    "date": "2026-04-24",
                    "reason": "Asked about Chicago club hours",
                    "duration": "1m 20s",
                },
                {
                    "date": "2026-03-20",
                    "reason": "Processed club dues payment",
                    "duration": "2m 42s",
                },
            ],
            "reservation_history": [
                {
                    "date": "2026-04-18",
                    "location": "Chicago",
                    "time": "8:00 PM",
                    "party_size": 2,
                    "status": "completed",
                }
            ],
            "payment_history": [
                {
                    "date": "2026-04-20",
                    "amount": 185.00,
                    "description": "April club dues",
                }
            ],
        },
    },
}


LOCATIONS: Dict[str, Dict[str, Any]] = {
    "Nashville": {
        "name": "The Standard, Nashville",
        "address": "167 Rosa L Parks Boulevard, Nashville, Tennessee",
        "restaurant_hours": {
            "Monday": "Closed",
            "Tuesday": "5:00 PM to 10:00 PM",
            "Wednesday": "5:00 PM to 10:00 PM",
            "Thursday": "5:00 PM to 10:00 PM",
            "Friday": "5:00 PM to 11:00 PM",
            "Saturday": "4:00 PM to 11:00 PM",
            "Sunday": "10:00 AM to 2:00 PM",
        },
        "club_hours": {
            "Monday": "9:00 AM to 6:00 PM",
            "Tuesday": "9:00 AM to 10:00 PM",
            "Wednesday": "9:00 AM to 10:00 PM",
            "Thursday": "9:00 AM to 10:00 PM",
            "Friday": "9:00 AM to midnight",
            "Saturday": "10:00 AM to midnight",
            "Sunday": "10:00 AM to 4:00 PM",
        },
        "holiday_schedule": "Holiday hours vary. A host can confirm special dates.",
    },
    "Chicago": {
        "name": "The Standard, Chicago",
        "address": "Mock location for IVR testing in Chicago, Illinois",
        "restaurant_hours": {
            "Monday": "Closed",
            "Tuesday": "5:00 PM to 10:00 PM",
            "Wednesday": "5:00 PM to 10:00 PM",
            "Thursday": "5:00 PM to 10:00 PM",
            "Friday": "5:00 PM to 11:00 PM",
            "Saturday": "4:00 PM to 11:00 PM",
            "Sunday": "10:00 AM to 2:00 PM",
        },
        "club_hours": {
            "Monday": "9:00 AM to 6:00 PM",
            "Tuesday": "9:00 AM to 10:00 PM",
            "Wednesday": "9:00 AM to 10:00 PM",
            "Thursday": "9:00 AM to 10:00 PM",
            "Friday": "9:00 AM to midnight",
            "Saturday": "10:00 AM to midnight",
            "Sunday": "10:00 AM to 4:00 PM",
        },
        "holiday_schedule": "Holiday hours vary. A host can confirm special dates.",
    },
}


EVENTS: List[Dict[str, Any]] = [
    {
        "id": "evt_nas_supper_2026_05_09",
        "name": "Chef's Spring Supper",
        "location": "Nashville",
        "date": "2026-05-09",
        "time": "7:00 PM",
        "description": "A seasonal dinner featuring spring produce and paired wines.",
        "members_only": False,
    },
    {
        "id": "evt_nas_music_2026_05_16",
        "name": "Courtyard Jazz Night",
        "location": "Nashville",
        "date": "2026-05-16",
        "time": "8:00 PM",
        "description": "Live jazz in the courtyard with cocktails and small plates.",
        "members_only": True,
    },
    {
        "id": "evt_chi_tasting_2026_05_14",
        "name": "Members Wine Tasting",
        "location": "Chicago",
        "date": "2026-05-14",
        "time": "6:30 PM",
        "description": "A guided tasting for club members.",
        "members_only": True,
    },
]


RESERVATIONS: List[Dict[str, Any]] = []


OUTBOUND_EVENTS: List[Dict[str, Any]] = [
    {
        "id": "out_evt_kentucky_derby",
        "name": "The Kentucky Derby",
        "date": "2026-05-02",
        "display_date": "May 2",
        "time": "All day",
        "description": "Derby viewing at the club with food, drinks, and member seating.",
    },
    {
        "id": "out_evt_pga_championships",
        "name": "The PGA Championships",
        "date": "2026-05-14",
        "end_date": "2026-05-17",
        "display_date": "May 14 through May 17",
        "time": "Tournament coverage throughout club hours",
        "description": "PGA Championship coverage at the club from May 14 through May 17.",
    },
    {
        "id": "out_evt_nba_playoffs_semis",
        "name": "The NBA Playoffs, Conference Semifinals",
        "date": "2026-05-05",
        "end_date": "2026-05-22",
        "display_date": "ongoing May 5 through May 22",
        "time": "Game times vary",
        "description": "Conference Semifinals viewing throughout May.",
    },
    {
        "id": "out_evt_nba_playoffs_finals",
        "name": "The NBA Playoffs, Conference Finals",
        "date": "2026-05-19",
        "end_date": "2026-06-05",
        "display_date": "May 19 through June 5",
        "time": "Game times vary",
        "description": "Conference Finals viewing at the club.",
    },
    {
        "id": "out_evt_ufc_fight_night",
        "name": "UFC Fight Night",
        "date": "2026-05-16",
        "display_date": "May 16",
        "time": "Fight card time to be announced",
        "description": "UFC Fight Night viewing at the club.",
    },
    {
        "id": "out_evt_rousey_carano",
        "name": "The MMA fight featuring Rousey versus Carano",
        "date": "2026-05-16",
        "display_date": "May 16",
        "time": "Fight time to be announced",
        "description": "MMA fight viewing featuring Rousey versus Carano.",
    },
]


OUTBOUND_CALL_LOG: List[Dict[str, Any]] = []


def lookup_member(phone: str) -> Optional[Dict[str, Any]]:
    """Return a copy of a member record by phone number."""
    normalized = normalize_phone(phone)
    member = MOCK_MEMBERS.get(normalized)
    return deepcopy(member) if member else None


def get_member_or_none(phone: str) -> Optional[Dict[str, Any]]:
    """Return the mutable member record for transactional operations."""
    return MOCK_MEMBERS.get(normalize_phone(phone))


def build_member_context(phone: str) -> Dict[str, Any]:
    """Build caller context for the assistant's automatic lookup step."""
    normalized = normalize_phone(phone)
    member = lookup_member(normalized)
    if not member:
        return {
            "Phone": normalized,
            "phone_spoken": format_phone_for_speech(normalized),
            "registered": False,
            "name": None,
            "history": "No member history found for this phone number.",
            "account_balance": 0,
            "message_for_ivr": "I do not see a member profile for this phone number. I can still help with general information, events, or transfer you to a specialist.",
        }

    balance = member["account_balance"]
    next_date = member["next_payment_date"]
    amount = member["payment_amount"]
    return {
        "Phone": normalized,
        "phone_spoken": format_phone_for_speech(normalized),
        "registered": member["registered"],
        "verified": member["verified"],
        "name": member["name"],
        "title": member["title"],
        "member_status": member["member_status"],
        "preferred_location": member["preferred_location"],
        "membership_id": member["membership_id"],
        "dues_status": member.get("dues_status", "current"),
        "past_due_since": member.get("past_due_since"),
        "outbound_priority": member.get("outbound_priority", "events"),
        "history": member["history"]["summary"],
        "call_history": member["history"]["call_history"],
        "reservation_history": member["history"]["reservation_history"],
        "payment_history": member["history"]["payment_history"],
        "account_balance": balance,
        "account_balance_spoken": format_currency_for_speech(balance),
        "next_payment_date": next_date,
        "next_payment_date_spoken": format_short_date(next_date),
        "payment_amount": amount,
        "payment_amount_spoken": format_currency_for_speech(amount),
        "linked_accounts": [
            {
                "id": account["id"],
                "nickname": account["nickname"],
                "type": account["type"],
                "last4": account["last4"],
                "verified": account["verified"],
                "spoken": f"{account['nickname']} ending in {account['last4']}",
            }
            for account in member["linked_accounts"]
        ],
        "message_for_ivr": (
            f"I found {member['name']}. Their current club dues balance is "
            f"{format_currency_for_speech(balance)}. The next payment date is "
            f"{format_short_date(next_date)}, for {format_currency_for_speech(amount)}."
        ),
    }


def build_dues_status(phone: str) -> Dict[str, Any]:
    """Return club dues status for a member."""
    context = build_member_context(phone)
    if not context["registered"]:
        return context

    return {
        "Phone": context["Phone"],
        "name": context["name"],
        "verified": context["verified"],
        "dues_status": context["dues_status"],
        "past_due_since": context["past_due_since"],
        "account_balance": context["account_balance"],
        "account_balance_spoken": context["account_balance_spoken"],
        "next_payment_date": context["next_payment_date"],
        "next_payment_date_spoken": context["next_payment_date_spoken"],
        "payment_amount": context["payment_amount"],
        "payment_amount_spoken": context["payment_amount_spoken"],
        "linked_accounts": context["linked_accounts"],
        "message_for_ivr": (
            f"Your current club dues balance is {context['account_balance_spoken']}. "
            f"Your next payment is due {context['next_payment_date_spoken']}, "
            f"for {context['payment_amount_spoken']}."
        ),
    }


def process_dues_payment(
    phone: str,
    amount: Optional[float],
    linked_account_id: Optional[str],
    confirm: bool,
) -> Dict[str, Any]:
    """Process a mock dues payment from a verified linked account."""
    normalized = normalize_phone(phone)
    member = get_member_or_none(normalized)
    if not member:
        return {
            "success": False,
            "Phone": normalized,
            "error": "Phone number not found.",
            "message_for_ivr": "I could not find a member profile for this phone number. I can transfer you to a specialist.",
        }

    if not confirm:
        return {
            "success": False,
            "Phone": normalized,
            "message_for_ivr": "No payment has been processed.",
        }

    payment_amount = float(amount if amount is not None else member["payment_amount"])
    if payment_amount <= 0:
        return {
            "success": False,
            "Phone": normalized,
            "error": "Payment amount must be greater than zero.",
            "message_for_ivr": "The payment amount must be greater than zero.",
        }

    linked_accounts = member["linked_accounts"]
    linked_account = None
    if linked_account_id:
        linked_account = next(
            (account for account in linked_accounts if account["id"] == linked_account_id),
            None,
        )
    elif len(linked_accounts) == 1:
        linked_account = linked_accounts[0]

    if not linked_account:
        return {
            "success": False,
            "Phone": normalized,
            "error": "No matching linked account found.",
            "available_linked_accounts": [
                {
                    "id": account["id"],
                    "nickname": account["nickname"],
                    "last4": account["last4"],
                }
                for account in linked_accounts
            ],
            "message_for_ivr": "I could not find that linked account. I can use a verified account on file, or transfer you to a specialist.",
        }

    if not linked_account["verified"]:
        return {
            "success": False,
            "Phone": normalized,
            "error": "Linked account is not verified.",
            "message_for_ivr": "That linked account is not verified. I can transfer you to a specialist.",
        }

    old_balance = float(member["account_balance"])
    new_balance = max(0.0, round(old_balance - payment_amount, 2))
    member["account_balance"] = new_balance
    member["payment_amount"] = new_balance
    if new_balance == 0:
        member["dues_status"] = "current"
        member["past_due_since"] = None

    payment_entry = {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "amount": payment_amount,
        "description": "Club dues payment by IVR",
    }
    member["history"]["payment_history"].insert(0, payment_entry)

    account_spoken = f"{linked_account['nickname']} ending in {linked_account['last4']}"
    return {
        "success": True,
        "Phone": normalized,
        "name": member["name"],
        "amount_paid": payment_amount,
        "amount_paid_spoken": format_currency_for_speech(payment_amount),
        "old_balance": old_balance,
        "old_balance_spoken": format_currency_for_speech(old_balance),
        "new_balance": new_balance,
        "new_balance_spoken": format_currency_for_speech(new_balance),
        "linked_account_used": {
            "id": linked_account["id"],
            "nickname": linked_account["nickname"],
            "last4": linked_account["last4"],
        },
        "confirmation_number": f"STD-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "message_for_ivr": (
            f"Done. I processed {format_currency_for_speech(payment_amount)} "
            f"from {account_spoken}. Your remaining balance is "
            f"{format_currency_for_speech(new_balance)}."
        ),
    }


def create_reservation(
    phone: str,
    location: str,
    date: str,
    time: str,
    party_size: int,
    seating_preference: Optional[str],
    notes: Optional[str],
) -> Dict[str, Any]:
    """Create a mock reservation for a caller."""
    normalized = normalize_phone(phone)
    member = lookup_member(normalized)
    clean_location = resolve_location(location)

    if clean_location not in LOCATIONS:
        return {
            "success": False,
            "Phone": normalized,
            "error": "Unsupported location.",
            "message_for_ivr": "I can help with Nashville or Chicago. Which location would you like?",
        }

    if party_size <= 0:
        return {
            "success": False,
            "Phone": normalized,
            "error": "Party size must be greater than zero.",
            "message_for_ivr": "The party size must be at least one guest.",
        }

    normalized_time = normalize_time_for_match(time)
    for existing in RESERVATIONS:
        if (
            existing["Phone"] == normalized
            and existing["location"] == clean_location
            and existing["date"] == date
            and normalize_time_for_match(existing["time"]) == normalized_time
            and int(existing["party_size"]) == int(party_size)
        ):
            return {
                "success": True,
                "duplicate": True,
                "reservation": existing,
                "message_for_ivr": (
                    f"You're already set. Your reservation at The Standard "
                    f"{clean_location}, on {date} at {existing['time']}, for {party_size} "
                    f"{'guest' if party_size == 1 else 'guests'} is confirmed. "
                    f"Your confirmation number is {existing['id']}."
                ),
            }

    reservation_id = f"RSV-{len(RESERVATIONS) + 1001}"
    reservation = {
        "id": reservation_id,
        "Phone": normalized,
        "name": member["name"] if member else "Guest",
        "location": clean_location,
        "date": date,
        "time": time,
        "party_size": party_size,
        "seating_preference": seating_preference,
        "notes": notes,
        "status": "confirmed",
    }
    RESERVATIONS.append(reservation)

    if member:
        mutable_member = get_member_or_none(normalized)
        if mutable_member:
            mutable_member["history"]["reservation_history"].insert(
                0,
                {
                    "date": date,
                    "location": clean_location,
                    "time": time,
                    "party_size": party_size,
                    "status": "confirmed",
                },
            )

    seating = f" with {seating_preference} seating" if seating_preference else ""
    return {
        "success": True,
        "reservation": reservation,
        "message_for_ivr": (
            f"That's confirmed for {reservation['name']} at The Standard "
            f"{clean_location}, on {date} at {time}, for {party_size} "
            f"{'guest' if party_size == 1 else 'guests'}{seating}. "
            f"Your confirmation number is {reservation_id}."
        ),
    }


def resolve_location(location: Optional[str]) -> str:
    """Normalize location names to supported location keys."""
    if not location:
        return ""
    normalized = location.strip().lower()
    if "nash" in normalized:
        return "Nashville"
    if "chicago" in normalized:
        return "Chicago"
    return location.strip()


def upcoming_events(location: Optional[str], limit: int = 3) -> Dict[str, Any]:
    """Return upcoming event mock data."""
    clean_location = resolve_location(location) if location else None
    events = [
        event
        for event in EVENTS
        if clean_location is None or event["location"] == clean_location
    ]
    events = sorted(events, key=lambda event: (event["date"], event["time"]))[:limit]

    if not events:
        return {
            "success": True,
            "count": 0,
            "events": [],
            "message_for_ivr": "I do not see any upcoming events for that location right now.",
        }

    spoken_events = [
        (
            f"{event['name']} is in {event['location']} on "
            f"{format_short_date(event['date'])} at {event['time']}."
        )
        for event in events
    ]
    return {
        "success": True,
        "count": len(events),
        "events": events,
        "spoken_events": spoken_events,
        "message_for_ivr": " ".join(spoken_events),
    }


def location_hours(location: Optional[str], date: Optional[str] = None) -> Dict[str, Any]:
    """Return general information and hours for one or both locations."""
    clean_location = resolve_location(location) if location else None
    selected_locations = (
        {clean_location: LOCATIONS[clean_location]}
        if clean_location in LOCATIONS
        else LOCATIONS
    )

    messages = []
    for location_name, data in selected_locations.items():
        messages.append(
            f"{data['name']} restaurant hours are Tuesday through Thursday, "
            "5 PM to 10 PM; Friday, 5 PM to 11 PM; Saturday, 4 PM to 11 PM; "
            "and Sunday brunch, 10 AM to 2 PM. The restaurant is closed Monday."
        )

    return {
        "success": True,
        "requested_date": date,
        "locations": selected_locations,
        "message_for_ivr": " ".join(messages),
    }


def format_outbound_event_for_speech(event: Dict[str, Any]) -> str:
    """Format an outbound campaign event for Josh's event list."""
    if event["display_date"].startswith("ongoing"):
        return f"{event['name']} {event['display_date']}"
    return f"{event['name']} on {event['display_date']}"


def outbound_event_briefing(limit: Optional[int] = None) -> Dict[str, Any]:
    """Return the event list Josh should mention near the start of outbound calls."""
    events = OUTBOUND_EVENTS[: limit or len(OUTBOUND_EVENTS)]
    spoken_events = [format_outbound_event_for_speech(event) for event in events]
    return {
        "success": True,
        "count": len(events),
        "events": events,
        "spoken_events": spoken_events,
        "message_for_ivr": (
            "We have "
            + "; ".join(spoken_events)
            + ". Are you interested in more information or attending the club for any of these?"
        ),
    }


def build_outbound_call_context(phone: str) -> Dict[str, Any]:
    """Build outbound-call context using the same member records as inbound."""
    context = build_member_context(phone)
    events = outbound_event_briefing()
    opening = (
        "Hi, this is Josh from The Standard. I'm calling you today to update you on club activities. "
        "For quality and training, this call may be recorded."
    )

    if not context["registered"]:
        return {
            **context,
            "call_direction": "outbound",
            "opening": opening,
            "event_briefing": events,
            "message_for_ivr": (
                f"{opening} {events['message_for_ivr']}"
            ),
        }

    dues_prompt = ""
    if context.get("dues_status") == "past_due":
        dues_prompt = (
            f" I also see a past due club balance of {context['account_balance_spoken']}. "
            "If now is a good time, I can help take care of that."
        )

    return {
        **context,
        "call_direction": "outbound",
        "opening": opening,
        "event_briefing": events,
        "message_for_ivr": f"{opening} {events['message_for_ivr']}{dues_prompt}",
    }


def outbound_dues_request(phone: str) -> Dict[str, Any]:
    """Return outbound framing for requesting payment from a member."""
    status = build_dues_status(phone)
    if not status.get("registered", True):
        return status

    if status.get("dues_status") != "past_due":
        return {
            **status,
            "should_request_payment": False,
            "message_for_ivr": (
                f"{status['name']} does not have past due club dues. "
                f"The current balance is {status['account_balance_spoken']}, "
                f"due {status['next_payment_date_spoken']}."
            ),
        }

    account = status["linked_accounts"][0] if status["linked_accounts"] else None
    linked_account_text = f" from {account['spoken']}" if account else ""
    return {
        **status,
        "should_request_payment": True,
        "message_for_ivr": (
            f"I see your club dues balance is past due. The balance is "
            f"{status['account_balance_spoken']}. Your next payment date is "
            f"{status['next_payment_date_spoken']}, and the payment amount is "
            f"{status['payment_amount_spoken']}. Would you like me to process that"
            f"{linked_account_text}?"
        ),
    }


def list_outbound_members(include_current: bool = True) -> Dict[str, Any]:
    """List members available for outbound campaign calls."""
    members = []
    for phone, member in MOCK_MEMBERS.items():
        if not include_current and member.get("dues_status") != "past_due":
            continue
        members.append(
            {
                "Phone": phone,
                "phone_spoken": format_phone_for_speech(phone),
                "name": member["name"],
                "title": member["title"],
                "preferred_location": member["preferred_location"],
                "dues_status": member.get("dues_status", "current"),
                "account_balance": member["account_balance"],
                "account_balance_spoken": format_currency_for_speech(member["account_balance"]),
                "outbound_priority": member.get("outbound_priority", "events"),
            }
        )

    return {
        "success": True,
        "count": len(members),
        "members": members,
        "message_for_ivr": f"{len(members)} members are available for outbound campaign calls.",
    }


def record_outbound_disposition(
    phone: str,
    outcome: str,
    interested_events: Optional[List[str]],
    notes: Optional[str],
    reservation_id: Optional[str],
    payment_confirmation_number: Optional[str],
    transfer_required: bool,
    do_not_call_requested: bool,
) -> Dict[str, Any]:
    """Record a mock outbound call disposition."""
    normalized = normalize_phone(phone)
    context = build_member_context(normalized)
    disposition = {
        "Phone": normalized,
        "name": context.get("name"),
        "outcome": outcome,
        "interested_events": interested_events or [],
        "notes": notes,
        "reservation_id": reservation_id,
        "payment_confirmation_number": payment_confirmation_number,
        "transfer_required": transfer_required or do_not_call_requested,
        "do_not_call_requested": do_not_call_requested,
        "timestamp": datetime.now().isoformat(),
    }
    OUTBOUND_CALL_LOG.append(disposition)

    if do_not_call_requested:
        message = "I'll connect you to a specialist who can update your contact preferences. Please hold for just a moment."
    elif disposition["transfer_required"]:
        message = "I'll connect you to a specialist who can help. Please hold for just a moment."
    else:
        message = "Thank you for your continued membership at The Standard. We look forward to seeing you soon!"

    return {
        "success": True,
        "disposition": disposition,
        "message_for_ivr": message,
    }
