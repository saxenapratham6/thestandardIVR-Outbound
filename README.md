# The Standard IVR: inbound and outbound voice agent backend

A FastAPI tool server for a voice agent that answers and places calls for a members' club and restaurant in Nashville and Chicago. The agent looks up who is calling, collects past-due club dues from a verified linked account, books tables, briefs members on upcoming events, and hands off to a person with a written summary when it should.

![An outbound call: the agent calls a member about past-due dues, takes the payment, books a table and logs the outcome](docs/assets/demo-call.gif)

*Every line the agent says above comes from this API's `message_for_ivr` field. The GIF is built from `python demo/simulate_call.py --json`, so it is a real run of the server, not a mockup. All members, phone numbers, balances and accounts are fictional.*

## Why this exists

Voice agents are only as good as their tools. Raw JSON makes them read out things like "425.5" or "2026-05-22", and multi-step tasks like taking a payment fall apart if the agent has to stitch three responses together. This server is built for the voice layer:

- **Speech-ready answers.** Every response carries a `message_for_ivr` the agent can say as is, plus spoken versions of amounts, dates and phone numbers ("425 dollars and 50 cents", "615, 555, 0134").
- **One or two tool calls per task.** A reservation is one call. A dues payment is two: read the balance and linked account, confirm with the member, then pay.
- **Inbound and outbound from one server.** The same base URL serves the answering agent (`/ivr/...`, `/reservations/...`, `/club-dues/...`) and the calling campaign (`/outbound/...`).
- **Safe payments.** Payments only go to the member's verified linked accounts and need `confirm: true`, which the agent sets only after the member says yes.
- **Clean hand-offs.** `/transfer/live-agent` returns a summary of what was asked and what was already done, so the person who picks up doesn't start over.

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python main.py                      # http://localhost:8000, docs at /docs
```

Play the outbound call from the GIF in your terminal, no server or phone needed:

```bash
python demo/simulate_call.py
```

Run the tests:

```bash
pip install pytest
python -m pytest -q
```

Or with Docker:

```bash
docker build -t thestandard-ivr .
docker run --rm -p 8000:8000 thestandard-ivr
```

To connect a real voice platform, expose the server (for example `ngrok http 8000`) and register the tools in [`docs/standard-ivr-tools.jsx`](docs/standard-ivr-tools.jsx). The step-by-step guide is in [`docs/SETUP.md`](docs/SETUP.md).

## How a call flows

```mermaid
flowchart LR
    subgraph Inbound
      A[Member calls] --> B["/ivr/context"]
      B --> C{What do they need?}
      C -->|table| D["/reservations/create"]
      C -->|dues| E["/club-dues/status"] --> F["/club-dues/pay"]
      C -->|events or hours| G["/events/upcoming, /info/hours"]
      C -->|a person| H["/transfer/live-agent"]
    end
    subgraph Outbound
      O[Campaign dials member] --> P["/outbound/call-context"]
      P --> Q["/outbound/dues/request"] --> R["/outbound/dues/pay"]
      P --> S["/outbound/events/briefing"]
      P --> T["/outbound/reservations/create"]
      R & S & T --> U["/outbound/disposition"]
    end
```

## Endpoints

| Endpoint | What it does |
| --- | --- |
| `POST /ivr/context` | Who is calling: name, history, dues balance, linked accounts. Takes a phone or a name. |
| `POST /members/lookup`, `/members/history` | Member profile and past calls, visits and payments |
| `POST /club-dues/status` | Balance, next due date and the linked account to pay from |
| `POST /club-dues/pay` | Pays dues from a verified linked account (`confirm: true` required) |
| `POST /reservations/create` | Books a table in Nashville or Chicago |
| `POST /events/upcoming` | Upcoming club events, optionally by location |
| `POST /info/hours` | Hours and address |
| `POST /transfer/live-agent` | Hand-off payload with a summary for the person picking up |
| `POST /outbound/members` | The campaign's call list |
| `POST /outbound/call-context` | Opening line and context for an outbound call |
| `POST /outbound/events/briefing` | Event pitch for the member's preferred location |
| `POST /outbound/dues/request`, `/outbound/dues/pay` | Past-due dues ask and payment |
| `POST /outbound/reservations/create` | Books a table during an outbound call |
| `POST /outbound/disposition` | Logs how the call ended, with any events or booking the member was interested in |
| `POST /outbound/transfer/live-agent` | Hand-off during an outbound call |
| `GET /health` | Health check |

Request and response examples for each are in Swagger at `/docs` once the server is running.

## Test members

| Phone | Name | Location | Dues |
| --- | --- | --- | --- |
| `615 555 0134` | Morgan Ellis | Nashville | `$425.50` past due |
| `312 555 0188` | Riley Brooks | Chicago | `$185.00` |

Phone input is normalized, so `+1 615 555 0134`, `6155550134` and `(615) 555-0134` all find Morgan.

## Project layout

```
main.py                 FastAPI app and routes
standard_api.py         Mock member data and the business logic behind each tool
demo/simulate_call.py   Scripted outbound call, runs in-process
tests/                  Endpoint tests (pytest)
docs/SETUP.md           Full setup, ngrok and voice platform wiring
docs/agent-prompts/     System prompts for the inbound and outbound agents
docs/test-scripts/      Call scripts for manual testing on a real phone line
docs/standard-ivr-tools.jsx   Tool definitions to register with a voice platform
```

## Limits

Data lives in memory and resets when the server restarts. Payments are simulated. To run this for real you would swap `standard_api.py` for a database and a payment provider, and add authentication in front of the tool endpoints.

## License

MIT, see [LICENSE](LICENSE).
