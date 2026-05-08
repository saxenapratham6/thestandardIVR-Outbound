# The Standard IVR FastAPI Server

FastAPI mock server for The Standard restaurant and Club IVR flows in Nashville and Chicago. It mirrors the lightweight MBTA IVR project structure, but replaces transit data with restaurant reservations, club dues, events, hours, member history, live-agent transfer tools, and outbound campaign tools.

## Mock Members

| Phone | Name | Title | Preferred Location | Balance |
| --- | --- | --- | --- | --- |
| `+1 615 260 4768` | Jennifer Chichester | VP, Global Marketing | Nashville | `$425.50` |
| `785.543.1955` | Wyatt Conrad | Senior Sales Engineer | Chicago | `$185.00` |

Phone inputs are normalized, so `+1 615 260 4768`, `6152604768`, and `(615) 260-4768` all match Jennifer.

## Features

- Caller context lookup with `name`, `history`, and `account_balance`
- Restaurant reservation creation
- Upcoming event lookup
- Club dues status and payment from verified linked accounts
- General hours and location information
- Member history retrieval
- Live-agent transfer payloads with summaries
- Outbound campaign context, event briefing, dues request, reservation, payment, and disposition tools
- Speech-optimized `message_for_ivr` fields

## Tool Calling Patterns

Use the caller phone number from `{{from_number}}` directly for inbound calls. For outbound calls, use the member phone number selected for the campaign.

Inbound one tool call:

- Reservation: call `POST /reservations/create` with `Phone`, `location`, `date`, `time`, and `party_size`.
- Events: call `POST /events/upcoming`.
- Hours: call `POST /info/hours`.

Inbound two tool calls:

- Club dues: call `POST /club-dues/status`, confirm amount and linked account with the caller, then call `POST /club-dues/pay`.
- Escalation after context: call `POST /ivr/context`, then call `POST /transfer/live-agent` with the summary.

Optional automatic pre-call lookup:

- `POST /ivr/context` returns the variables used by the agent prompt: `name`, `Phone`, `history`, and `account_balance`.
- If the runtime does not know the phone number before the call, let the agent collect the member name or phone first, then call `POST /ivr/context` with `{"input":"Wyatt Conrad"}` or `{"input":"785-543-1955"}`.

Outbound one tool call:

- Event briefing: call `POST /outbound/events/briefing`.
- Reservation: call `POST /outbound/reservations/create`.
- Disposition: call `POST /outbound/disposition`.

Outbound two tool calls:

- Start outbound call: call `POST /outbound/call-context`, then use `POST /outbound/events/briefing` if the voice config needs the event list separately.
- Past-due dues: call `POST /outbound/dues/request`, confirm the linked account and amount, then call `POST /outbound/dues/pay`.
- Reservation follow-up: call `POST /outbound/reservations/create`, then call `POST /outbound/disposition`.

## Setup

```bash
pip install -r requirements.txt
python3 main.py
```

The server starts at `http://localhost:8000`.

API docs:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

Expose both inbound and outbound IVRs with one ngrok command:

```bash
ngrok http 8000
```

Use the same ngrok base URL for both configurations:

- Inbound tools: `https://your-ngrok-url.ngrok.io/ivr/context`, `/reservations/create`, `/club-dues/status`, and related shared endpoints
- Outbound tools: `https://your-ngrok-url.ngrok.io/outbound/call-context`, `/outbound/events/briefing`, `/outbound/dues/request`, and related outbound endpoints

## API Endpoints

### Caller Context

`POST /ivr/context`

```json
{
  "Phone": "+1 615 260 4768"
}
```

### Member Lookup

`POST /members/lookup`

```json
{
  "Phone": "785.543.1955"
}
```

### Club Dues Status

`POST /club-dues/status`

```json
{
  "Phone": "785.543.1955"
}
```

### Club Dues Payment

`POST /club-dues/pay`

```json
{
  "Phone": "785.543.1955",
  "amount": 185,
  "linked_account_id": "acct_wyatt_business_checking",
  "confirm": true
}
```

### Create Reservation

`POST /reservations/create`

```json
{
  "Phone": "+1 615 260 4768",
  "location": "Nashville",
  "date": "2026-05-12",
  "time": "8:00 PM",
  "party_size": 4,
  "seating_preference": "quiet table"
}
```

### Upcoming Events

`POST /events/upcoming`

```json
{
  "location": "Chicago",
  "limit": 3
}
```

### Hours

`POST /info/hours`

```json
{
  "location": "Nashville"
}
```

### Live Agent Transfer

`POST /transfer/live-agent`

```json
{
  "Phone": "785.543.1955",
  "reason": "Caller requested a representative",
  "verified": true,
  "summary": "Caller asked to speak with a person about account preferences.",
  "actions_taken": "Member lookup completed."
}
```

## Outbound API Endpoints

### Outbound Members

`POST /outbound/members`

```json
{
  "include_current": true
}
```

### Outbound Call Context

`POST /outbound/call-context`

```json
{
  "Phone": "+1 615 260 4768"
}
```

### Outbound Event Briefing

`POST /outbound/events/briefing`

```json
{}
```

### Outbound Dues Request

`POST /outbound/dues/request`

```json
{
  "Phone": "+1 615 260 4768"
}
```

### Outbound Dues Payment

`POST /outbound/dues/pay`

```json
{
  "Phone": "+1 615 260 4768",
  "amount": 425.5,
  "linked_account_id": "acct_jennifer_checking",
  "confirm": true
}
```

### Outbound Reservation

`POST /outbound/reservations/create`

```json
{
  "Phone": "785.543.1955",
  "location": "Chicago",
  "date": "2026-05-16",
  "time": "7:00 PM",
  "party_size": 2,
  "notes": "Interested in UFC Fight Night"
}
```

### Outbound Disposition

`POST /outbound/disposition`

```json
{
  "Phone": "785.543.1955",
  "outcome": "reservation_made",
  "interested_events": ["UFC Fight Night"],
  "reservation_id": "RSV-1002",
  "notes": "Member plans to attend the May 16 fight night."
}
```

## Docker

```bash
docker build -t thestandard-ivr .
docker run --rm -p 8000:8000 thestandard-ivr
```

## Test

Run endpoint smoke tests without starting a server:

```bash
python3 test_api.py
```
