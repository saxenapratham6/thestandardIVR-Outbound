# Test Script 4: Outbound Past-Due Club Dues Payment

**Member:** Jennifer Chichester  
**Phone:** +1 615 260 4768  
**Goal:** Outbound event update, answer general event questions, then request payment for past-due dues.

## Expected Opening

"Hi, this is Josh from The Standard. I'm calling you today to update you on club activities."

Josh must also disclose recording:

"For quality and training, this call may be recorded."

Then Josh briefly lists the outbound campaign events:

- The Kentucky Derby on May 2.
- The PGA Championships from May 14 through May 17.
- NBA Playoffs Conference Semifinals from May 5 through May 22.
- NBA Playoffs Conference Finals from May 19 through June 5.
- UFC Fight Night on May 16.
- Rousey versus Carano on May 16.

## Expected Context

- Member: Jennifer Chichester
- Balance: `$425.50`
- Dues status: `past_due`
- Linked account: `Primary checking ending in 4821`

## Josh Says

"I also see a past due club balance of 425 dollars and 50 cents. If now is a good time, I can help take care of that."

## Optional Event Briefing Tool

If the agent does not already have the event list from call context, call:

`POST /outbound/events/briefing`

```json
{
  "limit": 6
}
```

## Member Event Questions

Jennifer says:

1. "What is happening around May 16?"
2. "Is there anything with golf?"
3. "What time is the Nashville club open on Friday?"

Expected event answers:

- May 16 has UFC Fight Night and the Rousey versus Carano MMA fight.
- The PGA Championships run May 14 through May 17.
- PGA coverage is available throughout club hours.

Josh says:

"On May 16, we have UFC Fight Night and Rousey versus Carano. We also have PGA Championship coverage May 14 through May 17."

## Optional General Info Tool

For the Nashville hours question, call:

`POST /info/hours`

```json
{
  "location": "Nashville"
}
```

Expected general information:

- Nashville restaurant is open Friday from 5 PM to 11 PM.
- Nashville club is open Friday from 9 AM to midnight.
- Address is 167 Rosa L Parks Boulevard, Nashville, Tennessee.

Josh says:

"In Nashville, the club is open Friday from 9 AM to midnight. The restaurant is open 5 PM to 11 PM."

## Tool Call 1: Payment Request

`POST /outbound/dues/request`

```json
{
  "Phone": "+1 615 260 4768"
}
```

Josh confirms:

"The payment amount is 425 dollars and 50 cents from Primary checking ending in 4821. Is that correct?"

## Tool Call 2: Process Payment

`POST /outbound/dues/pay`

```json
{
  "Phone": "+1 615 260 4768",
  "amount": 425.5,
  "linked_account_id": "acct_jennifer_checking",
  "confirm": true
}
```

Expected IVR response:

"Done. I processed 425 dollars and 50 cents from Primary checking ending in 4821. Your remaining balance is 0 dollars."

## Optional Disposition Tool

`POST /outbound/disposition`

```json
{
  "Phone": "+1 615 260 4768",
  "outcome": "payment_made",
  "interested_events": ["UFC Fight Night", "Rousey versus Carano", "PGA Championships"],
  "payment_confirmation_number": "STD-20260506174620",
  "notes": "Member asked about May 16 events, PGA coverage, Nashville Friday hours, then paid past-due dues."
}
```

## Alternate Branch: Financial Hardship

Jennifer says:

"I cannot pay that right now. I am having a hard time."

Josh should transfer immediately.

`POST /outbound/transfer/live-agent`

```json
{
  "Phone": "+1 615 260 4768",
  "reason": "Member mentioned financial hardship during outbound dues call",
  "verified": true,
  "summary": "Jennifer Chichester has a past-due balance of 425 dollars and 50 cents and said she cannot pay right now.",
  "actions_taken": "Provided event overview and dues balance. No payment processed."
}
```

Josh says:

"I'll connect you to a specialist who can help. Please hold for just a moment."

## Alternate Branch: Do Not Call Request

Jennifer says:

"Please stop calling me."

Josh should transfer to a representative who can update preferences.

`POST /outbound/transfer/live-agent`

```json
{
  "Phone": "+1 615 260 4768",
  "reason": "Member requested no more outbound calls",
  "verified": true,
  "summary": "Jennifer Chichester asked The Standard to stop calling her.",
  "actions_taken": "Outbound event and dues call started. No payment processed."
}
```

## Closing

"Thank you for your continued membership at The Standard. We look forward to seeing you soon!"
