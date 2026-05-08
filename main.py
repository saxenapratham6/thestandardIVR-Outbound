import json
import re
from datetime import datetime
from typing import Any, Dict, Optional

from fastapi import Body, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from standard_api import (
    build_dues_status,
    build_member_context,
    create_reservation,
    format_currency_for_speech,
    format_phone_for_speech,
    get_member_or_none,
    list_outbound_members,
    location_hours,
    normalize_phone,
    outbound_dues_request,
    outbound_event_briefing,
    process_dues_payment,
    record_outbound_disposition,
    resolve_member_phone,
    upcoming_events,
    build_outbound_call_context,
)


app = FastAPI(title="The Standard IVR API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_tool_requests(request, call_next):
    if request.url.path.startswith(
        (
            "/ivr/",
            "/members/",
            "/club-dues/",
            "/reservations/",
            "/events/",
            "/info/",
            "/outbound/",
            "/transfer/",
        )
    ):
        body = await request.body()
        print("=" * 80)
        print(f"THE STANDARD TOOL REQUEST: {request.method} {request.url.path}")
        print(f"Content-Type: {request.headers.get('content-type')}")
        print(f"Body: {body.decode('utf-8') if body else 'EMPTY'}")
        print("=" * 80)

        from starlette.requests import Request

        async def receive():
            return {"type": "http.request", "body": body}

        request = Request(request.scope, receive)

    return await call_next(request)


class PhoneLookupRequest(BaseModel):
    Phone: str = Field(..., description="Caller phone number. Use the from_number.")


class HistoryRequest(BaseModel):
    Phone: str = Field(..., description="Caller phone number. Use the from_number.")
    history_type: str = Field(..., description="call, reservation, or payment")
    limit: Optional[int] = Field(5, description="Maximum entries to return")


class ClubDuesPaymentRequest(BaseModel):
    Phone: str = Field(..., description="Caller phone number. Use the from_number.")
    amount: Optional[float] = Field(None, description="Amount to pay. Defaults to current payment amount.")
    linked_account_id: Optional[str] = Field(
        None,
        description="Linked account id returned by dues status. Optional when only one verified account exists.",
    )
    confirm: bool = Field(True, description="True only after caller confirms the payment.")


class ReservationRequest(BaseModel):
    Phone: str = Field(..., description="Caller phone number. Use the from_number.")
    location: str = Field(..., description="Nashville or Chicago")
    date: str = Field(..., description="Reservation date, as spoken or YYYY-MM-DD")
    time: str = Field(..., description="Reservation time, such as 8:00 PM")
    party_size: int = Field(..., ge=1, description="Number of guests")
    seating_preference: Optional[str] = Field(None, description="Optional seating preference")
    notes: Optional[str] = Field(None, description="Optional reservation notes")


class EventsRequest(BaseModel):
    location: Optional[str] = Field(None, description="Nashville or Chicago")
    limit: Optional[int] = Field(3, ge=1, le=10, description="Maximum events to return")


class HoursRequest(BaseModel):
    location: Optional[str] = Field(None, description="Nashville or Chicago")
    date: Optional[str] = Field(None, description="Optional date for holiday checks")


class TransferRequest(BaseModel):
    Phone: str = Field(..., description="Caller phone number. Use the from_number.")
    reason: str = Field(..., description="Reason the caller needs a specialist")
    verified: Optional[bool] = Field(False, description="Whether the caller was verified")
    summary: Optional[str] = Field(None, description="Short call summary for the live agent")
    actions_taken: Optional[str] = Field(None, description="Tool calls or actions already completed")


class OutboundMembersRequest(BaseModel):
    include_current: Optional[bool] = Field(
        True,
        description="Include members who are not past due but can be called for events.",
    )


class OutboundEventsRequest(BaseModel):
    limit: Optional[int] = Field(None, ge=1, le=10, description="Maximum campaign events to return")


class OutboundDispositionRequest(BaseModel):
    Phone: str = Field(..., description="Member phone number for the outbound call")
    outcome: str = Field(..., description="answered, voicemail, no_answer, reservation_made, payment_made, transferred")
    interested_events: Optional[list[str]] = Field(None, description="Event ids or names the member asked about")
    notes: Optional[str] = Field(None, description="Short notes for the campaign log")
    reservation_id: Optional[str] = Field(None, description="Reservation confirmation id when created")
    payment_confirmation_number: Optional[str] = Field(None, description="Payment confirmation number when paid")
    transfer_required: Optional[bool] = Field(False, description="Whether the call should transfer to a specialist")
    do_not_call_requested: Optional[bool] = Field(False, description="True when the member asks to stop calls")


def normalize_tool_payload(payload: Any) -> Dict[str, Any]:
    """Accept structured JSON, empty bodies, or the platform's single input field."""
    if payload is None:
        return {}

    if isinstance(payload, bytes):
        payload = payload.decode("utf-8")

    if isinstance(payload, str):
        text = payload.strip()
        if not text:
            return {}
        try:
            parsed = json.loads(text)
            if isinstance(parsed, dict):
                return normalize_tool_payload(parsed)
        except json.JSONDecodeError:
            pass
        return {"input": text}

    if not isinstance(payload, dict):
        return {"input": payload}

    data = dict(payload)
    input_value = data.get("input")
    if isinstance(input_value, str):
        text = input_value.strip()
        if text:
            try:
                parsed_input = json.loads(text)
                if isinstance(parsed_input, dict):
                    merged = {**data, **parsed_input}
                    merged.pop("input", None)
                    return normalize_tool_payload(merged)
            except json.JSONDecodeError:
                pass
            parsed_freeform = parse_freeform_input(text)
            if parsed_freeform:
                return {**parsed_freeform, **data}
    return data


def parse_freeform_input(text: str) -> Dict[str, Any]:
    """Extract common tool fields from the platform's single free-form input."""
    parsed: Dict[str, Any] = {}
    lowered = text.lower()

    phone_match = re.search(
        r"(?:phone|number|caller|member)?\s*:?\s*((?:\+?1[\s.-]?)?(?:\(?\d{3}\)?[\s.-]?)\d{3}[\s.-]?\d{4})",
        text,
        flags=re.IGNORECASE,
    )
    if phone_match:
        parsed["phone"] = phone_match.group(1)

    if "nashville" in lowered:
        parsed["location"] = "Nashville"
    elif "chicago" in lowered:
        parsed["location"] = "Chicago"

    key_value_matches = re.finditer(r"([A-Za-z_ ]+)\s*:\s*([^,]+)", text)
    for match in key_value_matches:
        raw_key = match.group(1).strip().lower().replace(" ", "_")
        value = match.group(2).strip().strip(".")
        if raw_key in {"phone", "member_phone", "from_number", "to_number"}:
            parsed["phone"] = value
        elif raw_key in {"name", "caller", "member"}:
            parsed["name"] = value
        elif raw_key in {"location"}:
            parsed["location"] = value
        elif raw_key in {"date"}:
            parsed["date"] = normalize_spoken_date(value)
        elif raw_key in {"time"}:
            parsed["time"] = normalize_reservation_time(value)
        elif raw_key in {"party_size", "party", "guests", "people"}:
            parsed["party_size"] = value
        elif raw_key in {"event", "notes"}:
            parsed["notes"] = value

    if "date" not in parsed:
        iso_date = re.search(r"\b(20\d{2}-\d{1,2}-\d{1,2})\b", text)
        if iso_date:
            parsed["date"] = normalize_spoken_date(iso_date.group(1))
        else:
            month_date = re.search(
                r"\b(january|february|march|april|may|june|july|august|september|october|november|december)"
                r"\s+(\d{1,2})(?:st|nd|rd|th)?(?:,?\s+(20\d{2}))?\b",
                text,
                flags=re.IGNORECASE,
            )
            if month_date:
                year = month_date.group(3) or str(datetime.now().year)
                parsed["date"] = normalize_spoken_date(f"{month_date.group(1)} {month_date.group(2)} {year}")

    if "time" not in parsed:
        time_match = re.search(r"\b(\d{1,2})(?::(\d{2}))?\s*(a\.?m\.?|p\.?m\.?)\b", text, flags=re.IGNORECASE)
        if time_match:
            parsed["time"] = normalize_reservation_time(time_match.group(0))
        else:
            hour_24 = re.search(r"\b([01]?\d|2[0-3]):([0-5]\d)\b", text)
            if hour_24:
                parsed["time"] = normalize_reservation_time(hour_24.group(0))

    if "party_size" not in parsed:
        party_match = re.search(
            r"\b(?:party(?:\s+(?:of|size))?|for|guests?|people)\s+(\d{1,2})\b|\b(\d{1,2})\s+(?:guests?|people)\b",
            text,
            flags=re.IGNORECASE,
        )
        if party_match:
            parsed["party_size"] = party_match.group(1) or party_match.group(2)

    if "name" not in parsed:
        under_match = re.search(r"\bunder\s+([A-Za-z][A-Za-z\s.'-]+?)(?:,|\.|$)", text, flags=re.IGNORECASE)
        if under_match:
            parsed["name"] = under_match.group(1).strip()

    return parsed


def normalize_spoken_date(value: Any) -> str:
    text = str(value).strip().replace(",", "")
    text = re.sub(r"(\d{1,2})(st|nd|rd|th)\b", r"\1", text, flags=re.IGNORECASE)

    for fmt in ("%Y-%m-%d", "%Y-%m-%d", "%B %d %Y", "%b %d %Y", "%B %d", "%b %d"):
        try:
            parsed = datetime.strptime(text, fmt)
            if fmt in {"%B %d", "%b %d"}:
                parsed = parsed.replace(year=datetime.now().year)
            return parsed.strftime("%Y-%m-%d")
        except ValueError:
            continue
    return text


def normalize_reservation_time(value: Any) -> str:
    text = str(value).strip().upper().replace(".", "")
    text = re.sub(r"\s+", " ", text)

    for fmt in ("%I:%M %p", "%I %p", "%H:%M"):
        try:
            parsed = datetime.strptime(text, fmt)
            return parsed.strftime("%I:%M %p").lstrip("0")
        except ValueError:
            continue
    return text


def payload_value(payload: Dict[str, Any], *keys: str, default: Any = None) -> Any:
    for key in keys:
        value = payload.get(key)
        if value not in (None, ""):
            return value
    return default


def payload_bool(payload: Dict[str, Any], *keys: str, default: bool = False) -> bool:
    value = payload_value(payload, *keys, default=default)
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in {"true", "yes", "y", "1", "verified"}
    return bool(value)


def payload_float(payload: Dict[str, Any], *keys: str) -> Optional[float]:
    value = payload_value(payload, *keys)
    if value in (None, ""):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def payload_int(payload: Dict[str, Any], *keys: str, default: Optional[int] = None) -> Optional[int]:
    value = payload_value(payload, *keys, default=default)
    if value in (None, ""):
        return default
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def payload_list(payload: Dict[str, Any], *keys: str) -> Optional[list[str]]:
    value = payload_value(payload, *keys)
    if value in (None, ""):
        return None
    if isinstance(value, list):
        return [str(item) for item in value]
    if isinstance(value, str):
        return [part.strip() for part in value.split(",") if part.strip()]
    return [str(value)]


def payload_phone(payload: Dict[str, Any]) -> str:
    reference = payload_value(
        payload,
        "Phone",
        "phone",
        "from_number",
        "to_number",
        "member_phone",
        "number",
        "name",
        "input",
        default="",
    )
    return resolve_member_phone(reference)


def missing_details_response(message: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "success": False,
        "needs_more_information": True,
        "received": payload,
        "message_for_ivr": message,
    }


@app.get("/")
def read_root() -> Dict[str, Any]:
    return {
        "service": "The Standard IVR API",
        "version": "1.0.0",
        "status": "operational",
        "opening": (
            "Thank you for calling The Standard. This is Josh, your virtual assistant. "
            "For quality and training, this call may be recorded. How can I help you today?"
        ),
        "outbound_opening": (
            "Hi, this is Josh from The Standard. I'm calling you today to update you on club activities."
        ),
        "endpoints": {
            "inbound_caller_context": {
                "context": "/ivr/context",
                "lookup": "/members/lookup",
                "history": "/members/history",
            },
            "outbound": {
                "members": "/outbound/members",
                "call_context": "/outbound/call-context",
                "events": "/outbound/events/briefing",
                "dues_request": "/outbound/dues/request",
                "pay_dues": "/outbound/dues/pay",
                "reservation": "/outbound/reservations/create",
                "disposition": "/outbound/disposition",
                "transfer": "/outbound/transfer/live-agent",
            },
            "reservations": {
                "create": "/reservations/create",
            },
            "events": {
                "upcoming": "/events/upcoming",
            },
            "club_dues": {
                "status": "/club-dues/status",
                "pay": "/club-dues/pay",
            },
            "general_info": {
                "hours": "/info/hours",
            },
            "escalation": {
                "transfer": "/transfer/live-agent",
            },
        },
    }


@app.post("/ivr/context")
def get_ivr_context(request: Any = Body(default=None)) -> Dict[str, Any]:
    """
    Retrieve caller variables for the voice agent.

    Use this as the automatic pre-call or first-call lookup:
    name, from_number, history, and account_balance.
    """
    payload = normalize_tool_payload(request)
    phone = payload_phone(payload)
    return build_member_context(phone)


@app.post("/members/lookup")
def lookup_member(request: Any = Body(default=None)) -> Dict[str, Any]:
    """
    Lookup a Standard member by phone number.
    """
    payload = normalize_tool_payload(request)
    phone = payload_phone(payload)
    return build_member_context(phone)


@app.post("/members/history")
def get_member_history(request: Any = Body(default=None)) -> Dict[str, Any]:
    """
    Return call, reservation, or payment history for the member.
    """
    payload = normalize_tool_payload(request)
    phone = payload_phone(payload)
    member = get_member_or_none(phone)
    if not member:
        raise HTTPException(status_code=404, detail="Phone number not found")

    history_type = str(payload_value(payload, "history_type", "type", default="call")).lower()
    key_by_type = {
        "call": "call_history",
        "reservation": "reservation_history",
        "payment": "payment_history",
    }
    if history_type not in key_by_type:
        raise HTTPException(status_code=400, detail="history_type must be call, reservation, or payment")

    entries = member["history"].get(key_by_type[history_type], [])
    limit = payload_int(payload, "limit", default=5)
    limited_entries = entries[:limit] if limit else entries

    spoken_history = []
    if history_type == "call":
        spoken_history = [
            f"On {entry['date']}, you called about {entry['reason']}, for {entry['duration']}."
            for entry in limited_entries
        ]
    elif history_type == "reservation":
        spoken_history = [
            (
                f"On {entry['date']}, you had a {entry['location']} reservation "
                f"at {entry['time']} for {entry['party_size']}."
            )
            for entry in limited_entries
        ]
    elif history_type == "payment":
        spoken_history = [
            (
                f"On {entry['date']}, you paid "
                f"{format_currency_for_speech(float(entry['amount']))} for {entry['description']}."
            )
            for entry in limited_entries
        ]

    return {
        "Phone": phone,
        "phone_spoken": format_phone_for_speech(phone),
        "name": member["name"],
        "history_type": history_type,
        "count": len(limited_entries),
        "history": limited_entries,
        "spoken_history": spoken_history,
        "message_for_ivr": (
            " ".join(spoken_history[:3])
            if spoken_history
            else f"I do not see any recent {history_type} history."
        ),
    }


@app.post("/club-dues/status")
def get_club_dues_status(request: Any = Body(default=None)) -> Dict[str, Any]:
    """
    Provide current balance, next payment date, payment amount, and linked accounts.
    """
    payload = normalize_tool_payload(request)
    return build_dues_status(payload_phone(payload))


@app.post("/club-dues/pay")
def pay_club_dues(request: Any = Body(default=None)) -> Dict[str, Any]:
    """
    Process club dues from a verified linked account.
    """
    payload = normalize_tool_payload(request)
    return process_dues_payment(
        phone=payload_phone(payload),
        amount=payload_float(payload, "amount", "payment_amount"),
        linked_account_id=payload_value(payload, "linked_account_id", "payment_method_id"),
        confirm=payload_bool(payload, "confirm", default=True),
    )


@app.post("/reservations/create")
def create_restaurant_reservation(request: Any = Body(default=None)) -> Dict[str, Any]:
    """
    Create a mock restaurant reservation in Nashville or Chicago.
    """
    payload = normalize_tool_payload(request)
    location = payload_value(payload, "location")
    date = normalize_spoken_date(payload_value(payload, "date")) if payload_value(payload, "date") else None
    time = normalize_reservation_time(payload_value(payload, "time")) if payload_value(payload, "time") else None
    party_size = payload_int(payload, "party_size", "party", "guests")
    if not location or not date or not time or party_size is None:
        return missing_details_response(
            "I can make that reservation. I need the location, date, time, and party size.",
            payload,
        )

    return create_reservation(
        phone=payload_phone(payload),
        location=location,
        date=date,
        time=time,
        party_size=party_size,
        seating_preference=payload_value(payload, "seating_preference"),
        notes=payload_value(payload, "notes", "input"),
    )


@app.post("/events/upcoming")
def get_upcoming_events(request: Any = Body(default=None)) -> Dict[str, Any]:
    """
    Convey upcoming events for one location or all locations.
    """
    payload = normalize_tool_payload(request)
    return upcoming_events(
        location=payload_value(payload, "location", "input"),
        limit=payload_int(payload, "limit", default=3) or 3,
    )


@app.post("/info/hours")
def get_hours(request: Any = Body(default=None)) -> Dict[str, Any]:
    """
    Provide hours and high-level location information.
    """
    payload = normalize_tool_payload(request)
    return location_hours(
        location=payload_value(payload, "location", "input"),
        date=payload_value(payload, "date"),
    )


@app.post("/transfer/live-agent")
def transfer_to_live_agent(request: Any = Body(default=None)) -> Dict[str, Any]:
    """
    Create a live-agent transfer payload with a call summary.
    """
    payload = normalize_tool_payload(request)
    phone = payload_phone(payload)
    context = build_member_context(phone)
    reason = payload_value(payload, "reason", default="Caller requested live assistance.")
    summary = payload_value(payload, "summary", "input", default=reason)
    transfer_summary = {
        "caller_verified": "Y" if payload_bool(payload, "verified") else "N",
        "caller_name": context.get("name"),
        "from_number": phone,
        "reason_for_call": reason,
        "actions_taken": payload_value(payload, "actions_taken", default="No actions recorded."),
        "summary": summary,
    }
    return {
        "transfer": True,
        "queue": "The Standard Member Services",
        "message_for_ivr": "I'll connect you to a specialist who can help. Please hold for just a moment.",
        "agent_summary": transfer_summary,
    }


@app.post("/outbound/members")
def get_outbound_members(request: Any = Body(default=None)) -> Dict[str, Any]:
    """
    List mock members available for outbound event and dues campaigns.
    """
    payload = normalize_tool_payload(request)
    return list_outbound_members(include_current=payload_bool(payload, "include_current", default=True))


@app.post("/outbound/call-context")
def get_outbound_call_context(request: Any = Body(default=None)) -> Dict[str, Any]:
    """
    Build outbound call context, opening, event briefing, and dues prompt.
    """
    payload = normalize_tool_payload(request)
    return build_outbound_call_context(payload_phone(payload))


@app.post("/outbound/events/briefing")
def get_outbound_event_briefing(request: Any = Body(default=None)) -> Dict[str, Any]:
    """
    Return the campaign event list Josh should mention on outbound calls.
    """
    payload = normalize_tool_payload(request)
    return outbound_event_briefing(limit=payload_int(payload, "limit"))


@app.post("/outbound/dues/request")
def get_outbound_dues_request(request: Any = Body(default=None)) -> Dict[str, Any]:
    """
    Build outbound wording for requesting payment from a past-due member.
    """
    payload = normalize_tool_payload(request)
    return outbound_dues_request(payload_phone(payload))


@app.post("/outbound/dues/pay")
def pay_outbound_club_dues(request: Any = Body(default=None)) -> Dict[str, Any]:
    """
    Process club dues during an outbound call from a verified linked account.
    """
    payload = normalize_tool_payload(request)
    return process_dues_payment(
        phone=payload_phone(payload),
        amount=payload_float(payload, "amount", "payment_amount"),
        linked_account_id=payload_value(payload, "linked_account_id", "payment_method_id"),
        confirm=payload_bool(payload, "confirm", default=True),
    )


@app.post("/outbound/reservations/create")
def create_outbound_reservation(request: Any = Body(default=None)) -> Dict[str, Any]:
    """
    Create a reservation requested during an outbound call.
    """
    payload = normalize_tool_payload(request)
    location = payload_value(payload, "location")
    date = normalize_spoken_date(payload_value(payload, "date")) if payload_value(payload, "date") else None
    time = normalize_reservation_time(payload_value(payload, "time")) if payload_value(payload, "time") else None
    party_size = payload_int(payload, "party_size", "party", "guests")
    if not location or not date or not time or party_size is None:
        return missing_details_response(
            "I can make that reservation. I need the location, date, time, and party size.",
            payload,
        )

    return create_reservation(
        phone=payload_phone(payload),
        location=location,
        date=date,
        time=time,
        party_size=party_size,
        seating_preference=payload_value(payload, "seating_preference"),
        notes=payload_value(payload, "notes", "input"),
    )


@app.post("/outbound/disposition")
def record_outbound_call_result(request: Any = Body(default=None)) -> Dict[str, Any]:
    """
    Record the result of an outbound campaign call.
    """
    payload = normalize_tool_payload(request)
    return record_outbound_disposition(
        phone=payload_phone(payload),
        outcome=payload_value(payload, "outcome", default="answered"),
        interested_events=payload_list(payload, "interested_events"),
        notes=payload_value(payload, "notes", "input"),
        reservation_id=payload_value(payload, "reservation_id"),
        payment_confirmation_number=payload_value(payload, "payment_confirmation_number"),
        transfer_required=payload_bool(payload, "transfer_required"),
        do_not_call_requested=payload_bool(payload, "do_not_call_requested"),
    )


@app.post("/outbound/transfer/live-agent")
def transfer_outbound_to_live_agent(request: Any = Body(default=None)) -> Dict[str, Any]:
    """
    Create a live-agent transfer payload for outbound calls.
    """
    payload = normalize_tool_payload(request)
    phone = payload_phone(payload)
    context = build_member_context(phone)
    reason = payload_value(payload, "reason", default="Member requested live assistance.")
    summary = payload_value(payload, "summary", "input", default=reason)
    transfer_summary = {
        "caller_verified": "Y" if payload_bool(payload, "verified") else "N",
        "caller_name": context.get("name"),
        "from_number": phone,
        "call_direction": "outbound",
        "reason_for_call": reason,
        "actions_taken": payload_value(payload, "actions_taken", default="No actions recorded."),
        "summary": summary,
    }
    return {
        "transfer": True,
        "queue": "The Standard Member Services",
        "message_for_ivr": "I'll connect you to a specialist who can help. Please hold for just a moment.",
        "agent_summary": transfer_summary,
    }


@app.get("/health")
def health_check() -> Dict[str, str]:
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
