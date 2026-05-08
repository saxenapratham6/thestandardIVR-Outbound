# Quick Setup Guide

## Step 1: Install Dependencies

```bash
cd /Users/prathamsaxena/thestandardIVR-Outbound
python3 -m pip install -r requirements.txt
```

## Step 2: Start the Server

```bash
python3 main.py
```

You should see Uvicorn running on `http://0.0.0.0:8000`.

## Step 3: Test the Server

```bash
python3 test_api.py
```

Manual health check:

```bash
curl http://localhost:8000/health
```

## Step 4: Expose with ngrok

```bash
ngrok http 8000
```

Use this one HTTPS forwarding URL for both IVR configs:

- Inbound base URL: `https://your-ngrok-url.ngrok.io`
- Outbound base URL: `https://your-ngrok-url.ngrok.io`

The route path determines which IVR tool set is used.

## Runtime Phone Lookup

If the platform does not know the caller/member phone number before the call, do not bind `{{history}}` or `{{account_balance}}` as pre-call variables. Let the agent collect the member name or phone number during the conversation, then call `get_standard_caller_context`.

The API accepts both structured and runtime input bodies:

```json
{
  "Phone": "785-543-1955"
}
```

```json
{
  "input": "Wyatt Conrad"
}
```

```json
{
  "input": "785-543-1955"
}
```

It also accepts the platform's JSON-string style:

```json
{
  "input": "{\"Phone\": \"785-543-1955\"}"
}
```

## Suggested Tool Configuration

### Tool 1: Get Caller Context

- Name: `get_standard_caller_context`
- URL: `https://your-ngrok-url.ngrok.io/ivr/context`
- Method: `POST`
- Body schema:

```json
{
  "Phone": "string"
}
```

### Tool 2: Create Reservation

- Name: `create_standard_reservation`
- URL: `https://your-ngrok-url.ngrok.io/reservations/create`
- Method: `POST`
- Body schema:

```json
{
  "Phone": "string",
  "location": "string",
  "date": "string",
  "time": "string",
  "party_size": "number",
  "seating_preference": "string optional",
  "notes": "string optional"
}
```

### Tool 3: Get Club Dues Status

- Name: `get_standard_dues_status`
- URL: `https://your-ngrok-url.ngrok.io/club-dues/status`
- Method: `POST`
- Body schema:

```json
{
  "Phone": "string"
}
```

### Tool 4: Pay Club Dues

- Name: `pay_standard_club_dues`
- URL: `https://your-ngrok-url.ngrok.io/club-dues/pay`
- Method: `POST`
- Body schema:

```json
{
  "Phone": "string",
  "amount": "number optional",
  "linked_account_id": "string optional",
  "confirm": "boolean"
}
```

### Tool 5: Get Upcoming Events

- Name: `get_standard_events`
- URL: `https://your-ngrok-url.ngrok.io/events/upcoming`
- Method: `POST`
- Body schema:

```json
{
  "location": "string optional",
  "limit": "number optional"
}
```

### Tool 6: Get Hours

- Name: `get_standard_hours`
- URL: `https://your-ngrok-url.ngrok.io/info/hours`
- Method: `POST`
- Body schema:

```json
{
  "location": "string optional",
  "date": "string optional"
}
```

### Tool 7: Transfer to Live Agent

- Name: `transfer_standard_live_agent`
- URL: `https://your-ngrok-url.ngrok.io/transfer/live-agent`
- Method: `POST`
- Body schema:

```json
{
  "Phone": "string",
  "reason": "string",
  "verified": "boolean optional",
  "summary": "string optional",
  "actions_taken": "string optional"
}
```

## Suggested Outbound Tool Configuration

### Tool 1: List Outbound Members

- Name: `list_standard_outbound_members`
- URL: `https://your-ngrok-url.ngrok.io/outbound/members`
- Method: `POST`
- Body schema:

```json
{
  "include_current": "boolean optional"
}
```

### Tool 2: Get Outbound Call Context

- Name: `get_standard_outbound_call_context`
- URL: `https://your-ngrok-url.ngrok.io/outbound/call-context`
- Method: `POST`
- Body schema:

```json
{
  "Phone": "string"
}
```

### Tool 3: Get Outbound Event Briefing

- Name: `get_standard_outbound_events`
- URL: `https://your-ngrok-url.ngrok.io/outbound/events/briefing`
- Method: `POST`
- Body schema:

```json
{
  "limit": "number optional"
}
```

### Tool 4: Get Outbound Dues Request

- Name: `get_standard_outbound_dues_request`
- URL: `https://your-ngrok-url.ngrok.io/outbound/dues/request`
- Method: `POST`
- Body schema:

```json
{
  "Phone": "string"
}
```

### Tool 5: Pay Outbound Club Dues

- Name: `pay_standard_outbound_dues`
- URL: `https://your-ngrok-url.ngrok.io/outbound/dues/pay`
- Method: `POST`
- Body schema:

```json
{
  "Phone": "string",
  "amount": "number optional",
  "linked_account_id": "string optional",
  "confirm": "boolean"
}
```

### Tool 6: Create Outbound Reservation

- Name: `create_standard_outbound_reservation`
- URL: `https://your-ngrok-url.ngrok.io/outbound/reservations/create`
- Method: `POST`
- Body schema:

```json
{
  "Phone": "string",
  "location": "string",
  "date": "string",
  "time": "string",
  "party_size": "number",
  "seating_preference": "string optional",
  "notes": "string optional"
}
```

### Tool 7: Record Outbound Disposition

- Name: `record_standard_outbound_disposition`
- URL: `https://your-ngrok-url.ngrok.io/outbound/disposition`
- Method: `POST`
- Body schema:

```json
{
  "Phone": "string",
  "outcome": "string",
  "interested_events": "array optional",
  "notes": "string optional",
  "reservation_id": "string optional",
  "payment_confirmation_number": "string optional",
  "transfer_required": "boolean optional",
  "do_not_call_requested": "boolean optional"
}
```

### Tool 8: Transfer Outbound Call

- Name: `transfer_standard_outbound_live_agent`
- URL: `https://your-ngrok-url.ngrok.io/outbound/transfer/live-agent`
- Method: `POST`
- Body schema:

```json
{
  "Phone": "string",
  "reason": "string",
  "verified": "boolean optional",
  "summary": "string optional",
  "actions_taken": "string optional"
}
```

## Troubleshooting

If port `8000` is already used, start the app on another port:

```bash
python3 -m uvicorn main:app --host 0.0.0.0 --port 8001
```

If the assistant cannot reach the server, confirm:

- The FastAPI server is running locally.
- The ngrok tunnel is online.
- The assistant uses the HTTPS ngrok URL.
- The endpoint body includes `Phone` where required.
