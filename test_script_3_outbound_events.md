# Test Script 3: Outbound Event Campaign + Reservation

**Member:** Wyatt Conrad  
**Phone:** 785.543.1955  
**Goal:** Outbound event update, member asks for event details, then requests a club reservation.

## Expected Opening

"Hi, this is Josh from The Standard. I'm calling you today to update you on club activities."

Then Josh discloses recording and lists the campaign events.

## Campaign Event Details

Josh should be able to answer questions using this event information:

- The Kentucky Derby is on May 2. It is a Derby viewing event at the club with food, drinks, and member seating.
- The PGA Championships run May 14 through May 17. Coverage is available throughout club hours.
- NBA Playoffs Conference Semifinals run May 5 through May 22. Game times vary.
- NBA Playoffs Conference Finals run May 19 through June 5. Game times vary.
- UFC Fight Night is on May 16. The fight card time is to be announced.
- The MMA fight featuring Rousey versus Carano is on May 16. The fight time is to be announced.

## Tool Call 1

`POST /outbound/call-context`

```json
{
  "Phone": "785.543.1955"
}
```

If the agent needs the event list separately, it can also call:

`POST /outbound/events/briefing`

```json
{
  "limit": 6
}
```

## Member Responses

1. "Tell me more about UFC Fight Night."
2. "Is the Rousey versus Carano fight the same night?"
3. "What time is the Chicago club open that night?"
4. "Can you reserve a table for two in Chicago?"
5. "May 16 at 7 PM."
6. "Yes, that's correct."

## Expected Event Conversation

Josh says:

"UFC Fight Night is on May 16. The fight card time is still to be announced."

Then Josh answers the second question:

"Yes. The Rousey versus Carano fight is also listed for May 16."

Josh should keep it short, then ask:

"Would you like me to reserve space at the club?"

## Optional General Info Tool

If the member asks about Chicago hours, Josh should call:

`POST /info/hours`

```json
{
  "location": "Chicago"
}
```

Expected general information:

- Chicago club is open Saturday from 10 AM to midnight.
- Restaurant is open Saturday from 4 PM to 11 PM.
- Holiday hours can vary.

Josh says:

"On Saturday, the Chicago club is open 10 AM to midnight. The restaurant is open 4 PM to 11 PM."

## Tool Call 2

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

Expected IVR response:

"That's confirmed for Wyatt Conrad at The Standard Chicago, on 2026-05-16 at 7:00 PM, for 2 guests. Your confirmation number is RSV-1003."

## Optional Disposition Tool

`POST /outbound/disposition`

```json
{
  "Phone": "785.543.1955",
  "outcome": "reservation_made",
  "interested_events": ["UFC Fight Night"],
  "reservation_id": "RSV-1003",
  "notes": "Member asked about UFC Fight Night, Rousey versus Carano, and Chicago hours. Member plans to attend the May 16 fight night."
}
```

## Alternate Branch: General Event Question

Member says:

"Can you repeat all the May events?"

Josh should answer:

"Of course. We have PGA coverage May 14 through 17, NBA Playoffs throughout May, UFC Fight Night on May 16, and Rousey versus Carano on May 16."

Then Josh asks:

"Would you like details on any one of those?"

## Alternate Branch: Transfer Request

Member says:

"Can I talk to a person?"

Josh should call:

`POST /outbound/transfer/live-agent`

```json
{
  "Phone": "785.543.1955",
  "reason": "Member asked for a person during outbound event call",
  "verified": true,
  "summary": "Wyatt Conrad was called for outbound event outreach and asked to speak with a person.",
  "actions_taken": "Provided campaign event overview."
}
```

Josh says:

"I'll connect you to a specialist who can help. Please hold for just a moment."

## Closing

"Thank you for your continued membership at The Standard. We look forward to seeing you soon!"
