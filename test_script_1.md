# Test Script 1: Inbound Reservation + General Follow-Up

**Caller:** Jennifer Chichester  
**Phone:** +1 615 260 4768  
**Goal:** Make a restaurant reservation, then ask about events and hours.

## Expected Opening

"Thank you for calling The Standard. This is Josh, your virtual assistant. For quality and training, this call may be recorded. How can I help you today?"

## Core Caller Responses

1. "I'd like a reservation in Nashville."
2. "May 12 at 8 PM."
3. "Four people."
4. "A quiet table, please."
5. "Yes, that's correct."

## Core Expected Flow

Josh confirms the reservation details in short, natural language.

After the caller confirms, Josh makes one tool call:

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

## Expected IVR Response

"That's confirmed for Jennifer Chichester at The Standard Nashville, on 2026-05-12 at 8:00 PM, for 4 guests with quiet table seating. Your confirmation number is RSV-1001."

Then Josh asks:

"Is there anything else I can help you with today?"

## Optional Follow-Up: Nashville Events

Caller says:

"What events do you have coming up in Nashville?"

Josh should call:

`POST /events/upcoming`

```json
{
  "location": "Nashville",
  "limit": 3
}
```

Expected event information:

- Chef's Spring Supper on May 9, 2026 at 7:00 PM.
- Seasonal dinner featuring spring produce and paired wines.
- Courtyard Jazz Night on May 16, 2026 at 8:00 PM.
- Live jazz in the courtyard with cocktails and small plates.
- Courtyard Jazz Night is members only.

Josh should answer briefly:

"We have Chef's Spring Supper on May 9 at 7 PM. We also have Courtyard Jazz Night on May 16 at 8 PM. That one is members only."

Then Josh asks:

"Would you like more details or help reserving a spot?"

## Optional Follow-Up: Nashville Hours

Caller says:

"What are your Nashville hours this weekend?"

Josh should call:

`POST /info/hours`

```json
{
  "location": "Nashville"
}
```

Expected general information:

- Address: 167 Rosa L Parks Boulevard, Nashville, Tennessee.
- Restaurant is open Friday from 5 PM to 11 PM.
- Restaurant is open Saturday from 4 PM to 11 PM.
- Restaurant is open Sunday brunch from 10 AM to 2 PM.
- Club is open Friday from 9 AM to midnight.
- Club is open Saturday from 10 AM to midnight.
- Club is open Sunday from 10 AM to 4 PM.
- Holiday hours can vary.

Josh should answer briefly:

"In Nashville, the restaurant is open Friday 5 to 11, Saturday 4 to 11, and Sunday brunch 10 to 2. The club is open Friday and Saturday until midnight."

## Optional Follow-Up: Privacy Question

Caller says:

"How do you use my information?"

No tool call is required.

Josh should say:

"You can review The Standard's privacy policy at smithhousenashville.com/privacy."

Then Josh asks:

"Is there anything else I can help you with today?"
