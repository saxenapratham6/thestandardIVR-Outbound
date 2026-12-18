// ============================================================================
// The Standard IVR - AI Tool Definitions
// These tools are intended for HTTP/function calling from a voice assistant.
// Base URL should be your local server or ngrok URL.
// Always use the caller's {{from_number}} for the Phone field.
// ============================================================================

export const STANDARD_IVR_TOOLS = [
  {
    name: "get_standard_caller_context",
    description:
      "Retrieve caller context for The Standard IVR, including name, phone, history, club dues balance, next payment date, payment amount, and verified linked accounts. Use at the start of a call or as the automatic pre-call lookup.",
    endpoint: "/ivr/context",
    method: "POST",
    input_schema: {
      type: "object",
      properties: {
        Phone: {
          type: "string",
          description: "Caller phone number. Use {{from_number}} directly.",
        },
      },
      required: ["Phone"],
    },
  },
  {
    name: "create_standard_reservation",
    description:
      "Create a restaurant reservation for The Standard in Nashville or Chicago after confirming location, date, time, and party size with the caller. This can be a one-tool-call flow once details are known.",
    endpoint: "/reservations/create",
    method: "POST",
    input_schema: {
      type: "object",
      properties: {
        Phone: {
          type: "string",
          description: "Caller phone number. Use {{from_number}} directly.",
        },
        location: {
          type: "string",
          description: "Nashville or Chicago.",
        },
        date: {
          type: "string",
          description: "Reservation date as spoken or in YYYY-MM-DD format.",
        },
        time: {
          type: "string",
          description: "Reservation time, such as 8:00 PM.",
        },
        party_size: {
          type: "integer",
          description: "Number of guests.",
        },
        seating_preference: {
          type: "string",
          description: "Optional seating preference.",
        },
        notes: {
          type: "string",
          description: "Optional notes for the host.",
        },
      },
      required: ["Phone", "location", "date", "time", "party_size"],
    },
  },
  {
    name: "get_standard_dues_status",
    description:
      "Get the caller's current club dues balance, next payment date, payment amount, and available verified linked accounts. Use this before taking a club dues payment.",
    endpoint: "/club-dues/status",
    method: "POST",
    input_schema: {
      type: "object",
      properties: {
        Phone: {
          type: "string",
          description: "Caller phone number. Use {{from_number}} directly.",
        },
      },
      required: ["Phone"],
    },
  },
  {
    name: "pay_standard_club_dues",
    description:
      "Process club dues from a verified linked account after the caller confirms the payment. This is usually the second call after get_standard_dues_status.",
    endpoint: "/club-dues/pay",
    method: "POST",
    input_schema: {
      type: "object",
      properties: {
        Phone: {
          type: "string",
          description: "Caller phone number. Use {{from_number}} directly.",
        },
        amount: {
          type: "number",
          description: "Amount to pay. Optional; defaults to current payment amount.",
        },
        linked_account_id: {
          type: "string",
          description:
            "Linked account id returned by dues status. Optional when only one verified account exists.",
        },
        confirm: {
          type: "boolean",
          description: "True only after the caller confirms the payment.",
        },
      },
      required: ["Phone", "confirm"],
    },
  },
  {
    name: "get_standard_events",
    description:
      "Return upcoming events for The Standard. Use this for caller questions about events in Nashville or Chicago.",
    endpoint: "/events/upcoming",
    method: "POST",
    input_schema: {
      type: "object",
      properties: {
        location: {
          type: "string",
          description: "Optional. Nashville or Chicago.",
        },
        limit: {
          type: "integer",
          description: "Optional maximum events to return.",
        },
      },
      required: [],
    },
  },
  {
    name: "get_standard_hours",
    description:
      "Return restaurant and club hours for The Standard in Nashville or Chicago. Use this for general information and hours.",
    endpoint: "/info/hours",
    method: "POST",
    input_schema: {
      type: "object",
      properties: {
        location: {
          type: "string",
          description: "Optional. Nashville or Chicago.",
        },
        date: {
          type: "string",
          description: "Optional date for holiday schedule checks.",
        },
      },
      required: [],
    },
  },
  {
    name: "transfer_standard_live_agent",
    description:
      "Transfer the caller to a live agent with a concise summary. Use immediately for human requests, fraud, unauthorized transactions, distress, hardship, disputes, complaints, account closure, stop-contact requests, or repeated misunderstanding.",
    endpoint: "/transfer/live-agent",
    method: "POST",
    input_schema: {
      type: "object",
      properties: {
        Phone: {
          type: "string",
          description: "Caller phone number. Use {{from_number}} directly.",
        },
        reason: {
          type: "string",
          description: "Reason for transfer.",
        },
        verified: {
          type: "boolean",
          description: "Whether the caller was verified.",
        },
        summary: {
          type: "string",
          description: "Short call summary for the live agent.",
        },
        actions_taken: {
          type: "string",
          description: "Tool calls or actions already completed.",
        },
      },
      required: ["Phone", "reason"],
    },
  },
];

export const STANDARD_OUTBOUND_IVR_TOOLS = [
  {
    name: "list_standard_outbound_members",
    description:
      "List The Standard members available for outbound calls. Use this before launching the outbound campaign or when selecting the next member to call.",
    endpoint: "/outbound/members",
    method: "POST",
    input_schema: {
      type: "object",
      properties: {
        include_current: {
          type: "boolean",
          description:
            "Include members who are not past due but can still be called for event outreach.",
        },
      },
      required: [],
    },
  },
  {
    name: "get_standard_outbound_call_context",
    description:
      "Retrieve member context for an outbound call, including opening text, campaign events, member history, balance, dues status, and linked accounts. Use this before or at the start of an outbound call.",
    endpoint: "/outbound/call-context",
    method: "POST",
    input_schema: {
      type: "object",
      properties: {
        Phone: {
          type: "string",
          description: "Member phone number being called.",
        },
      },
      required: ["Phone"],
    },
  },
  {
    name: "get_standard_outbound_events",
    description:
      "Return the outbound campaign event briefing Josh should list after opening the call: Kentucky Derby, PGA Championships, NBA Playoffs, UFC Fight Night, and Rousey versus Carano.",
    endpoint: "/outbound/events/briefing",
    method: "POST",
    input_schema: {
      type: "object",
      properties: {
        limit: {
          type: "integer",
          description: "Optional maximum number of campaign events to return.",
        },
      },
      required: [],
    },
  },
  {
    name: "get_standard_outbound_dues_request",
    description:
      "Build outbound payment-request wording for a member who is behind on club dues. Returns balance, next payment date, payment amount, and linked accounts.",
    endpoint: "/outbound/dues/request",
    method: "POST",
    input_schema: {
      type: "object",
      properties: {
        Phone: {
          type: "string",
          description: "Member phone number being called.",
        },
      },
      required: ["Phone"],
    },
  },
  {
    name: "pay_standard_outbound_dues",
    description:
      "Process club dues during an outbound call after the member confirms payment from a verified linked account.",
    endpoint: "/outbound/dues/pay",
    method: "POST",
    input_schema: {
      type: "object",
      properties: {
        Phone: {
          type: "string",
          description: "Member phone number being called.",
        },
        amount: {
          type: "number",
          description: "Payment amount. Optional; defaults to current payment amount.",
        },
        linked_account_id: {
          type: "string",
          description: "Linked account id returned by the dues request.",
        },
        confirm: {
          type: "boolean",
          description: "True only after the member confirms the payment.",
        },
      },
      required: ["Phone", "confirm"],
    },
  },
  {
    name: "create_standard_outbound_reservation",
    description:
      "Create a restaurant or club reservation requested during an outbound call after confirming location, date, time, and party size.",
    endpoint: "/outbound/reservations/create",
    method: "POST",
    input_schema: {
      type: "object",
      properties: {
        Phone: {
          type: "string",
          description: "Member phone number being called.",
        },
        location: {
          type: "string",
          description: "Nashville or Chicago.",
        },
        date: {
          type: "string",
          description: "Reservation date as spoken or in YYYY-MM-DD format.",
        },
        time: {
          type: "string",
          description: "Reservation time, such as 8:00 PM.",
        },
        party_size: {
          type: "integer",
          description: "Number of guests.",
        },
        seating_preference: {
          type: "string",
          description: "Optional seating preference.",
        },
        notes: {
          type: "string",
          description: "Optional host notes.",
        },
      },
      required: ["Phone", "location", "date", "time", "party_size"],
    },
  },
  {
    name: "record_standard_outbound_disposition",
    description:
      "Record the outcome of an outbound call, including interested events, reservation confirmation, payment confirmation, transfer need, or do-not-call request.",
    endpoint: "/outbound/disposition",
    method: "POST",
    input_schema: {
      type: "object",
      properties: {
        Phone: {
          type: "string",
          description: "Member phone number called.",
        },
        outcome: {
          type: "string",
          description:
            "answered, voicemail, no_answer, reservation_made, payment_made, transferred, or do_not_call.",
        },
        interested_events: {
          type: "array",
          items: { type: "string" },
          description: "Event ids or names the member asked about.",
        },
        notes: {
          type: "string",
          description: "Short campaign notes.",
        },
        reservation_id: {
          type: "string",
          description: "Reservation confirmation id when created.",
        },
        payment_confirmation_number: {
          type: "string",
          description: "Payment confirmation number when payment was processed.",
        },
        transfer_required: {
          type: "boolean",
          description: "Whether the call should transfer to a specialist.",
        },
        do_not_call_requested: {
          type: "boolean",
          description: "True when the member asks to stop calls.",
        },
      },
      required: ["Phone", "outcome"],
    },
  },
  {
    name: "transfer_standard_outbound_live_agent",
    description:
      "Transfer an outbound call to a live agent with a concise summary. Use immediately for human requests, fraud, distress, hardship, disputes, complaints, account closure, stop-contact requests, or repeated misunderstanding.",
    endpoint: "/outbound/transfer/live-agent",
    method: "POST",
    input_schema: {
      type: "object",
      properties: {
        Phone: {
          type: "string",
          description: "Member phone number being called.",
        },
        reason: {
          type: "string",
          description: "Reason for transfer.",
        },
        verified: {
          type: "boolean",
          description: "Whether the member was verified.",
        },
        summary: {
          type: "string",
          description: "Short call summary for the live agent.",
        },
        actions_taken: {
          type: "string",
          description: "Tool calls or actions already completed.",
        },
      },
      required: ["Phone", "reason"],
    },
  },
];

export const STANDARD_ALL_IVR_TOOLS = [
  ...STANDARD_IVR_TOOLS,
  ...STANDARD_OUTBOUND_IVR_TOOLS,
];

export const TOOL_CALLING_PATTERNS = {
  inboundOneToolCall: [
    "create_standard_reservation",
    "get_standard_events",
    "get_standard_hours",
  ],
  inboundTwoToolCalls: [
    ["get_standard_dues_status", "pay_standard_club_dues"],
    ["get_standard_caller_context", "transfer_standard_live_agent"],
  ],
  outboundOneToolCall: [
    "get_standard_outbound_events",
    "create_standard_outbound_reservation",
    "record_standard_outbound_disposition",
  ],
  outboundTwoToolCalls: [
    ["get_standard_outbound_call_context", "get_standard_outbound_events"],
    ["get_standard_outbound_dues_request", "pay_standard_outbound_dues"],
    ["create_standard_outbound_reservation", "record_standard_outbound_disposition"],
  ],
};
