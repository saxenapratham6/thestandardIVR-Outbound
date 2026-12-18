# Test Script 2: Inbound Club Dues Payment + General Questions

**Caller:** Riley Brooks  
**Phone:** 312.555.0188  
**Goal:** Check and pay club dues, then ask about Chicago events and hours.

## Expected Opening

"Thank you for calling The Standard. This is Josh, your virtual assistant. For quality and training, this call may be recorded. How can I help you today?"

## Core Caller Responses

1. "Can you tell me what I owe for club dues?"
2. "Yes, please pay that from my linked account."
3. "Yes, I confirm."

## Expected Flow

Josh checks the balance first, then confirms the payment with the caller.

### Tool Call 1

`POST /club-dues/status`

```json
{
  "Phone": "312.555.0188"
}
```

Expected data:

- Current balance: `$185.00`
- Next payment date: `2026-05-20`
- Payment amount: `$185.00`
- Linked account: `Business checking ending in 7714`

Josh says:

"Your current club dues balance is 185 dollars. Your next payment is due May 20, 2026, for 185 dollars. Would you like me to pay that from your Business checking ending in 7714?"

### Tool Call 2

`POST /club-dues/pay`

```json
{
  "Phone": "312.555.0188",
  "amount": 185.0,
  "linked_account_id": "acct_riley_business_checking",
  "confirm": true
}
```

Expected IVR response:

"Done. I processed 185 dollars from Business checking ending in 7714. Your remaining balance is 0 dollars."

Then Josh asks:

"Is there anything else I can help you with today?"

## Optional Follow-Up: Chicago Event Information

Caller says:

"Do you have any member events in Chicago?"

Josh should call:

`POST /events/upcoming`

```json
{
  "location": "Chicago",
  "limit": 3
}
```

Expected event information:

- Members Wine Tasting.
- Chicago location.
- May 14, 2026 at 6:30 PM.
- Guided tasting for club members.
- Members only.

Josh should answer:

"Yes. Chicago has Members Wine Tasting on May 14 at 6:30 PM. It is a guided tasting for club members."

Then Josh asks:

"Would you like help with a reservation for that?"

## Optional Follow-Up: Chicago Hours

Caller says:

"What time is the Chicago club open Friday?"

Josh should call:

`POST /info/hours`

```json
{
  "location": "Chicago"
}
```

Expected general information:

- Restaurant is open Friday from 5 PM to 11 PM.
- Club is open Friday from 9 AM to midnight.
- Saturday club hours are 10 AM to midnight.
- Sunday club hours are 10 AM to 4 PM.
- The restaurant is closed Monday.

Josh should answer:

"The Chicago club is open Friday from 9 AM to midnight. The restaurant is open Friday from 5 PM to 11 PM."

## Optional Follow-Up: Stop Contacting Me

Caller says:

"Please stop calling me about events."

Josh should transfer to a representative who can update contact preferences.

`POST /transfer/live-agent`

```json
{
  "Phone": "312.555.0188",
  "reason": "Caller asked to stop event calls",
  "verified": true,
  "summary": "Riley Brooks paid club dues, then asked to stop event outreach calls.",
  "actions_taken": "Checked dues status and processed payment from Business checking ending in 7714."
}
```

Josh says:

"I'll connect you to a specialist who can help. Please hold for just a moment."
