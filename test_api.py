import json

from fastapi.testclient import TestClient

from main import app


client = TestClient(app)


def print_response(title, response):
    print(f"\n=== {title} ===")
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))


def test_health():
    response = client.get("/health")
    print_response("Health", response)
    assert response.status_code == 200


def test_jennifer_context():
    response = client.post("/ivr/context", json={"Phone": "+1 615 260 4768"})
    print_response("Jennifer Context", response)
    assert response.status_code == 200
    assert response.json()["name"] == "Jennifer Chichester"


def test_context_from_runtime_input_phone():
    response = client.post("/ivr/context", json={"input": "785-543-1955"})
    print_response("Context From Runtime Input Phone", response)
    assert response.status_code == 200
    assert response.json()["name"] == "Wyatt Conrad"


def test_context_from_runtime_input_name():
    response = client.post("/ivr/context", json={"input": "Wyatt Conrad"})
    print_response("Context From Runtime Input Name", response)
    assert response.status_code == 200
    assert response.json()["Phone"] == "7855431955"


def test_context_from_runtime_json_string():
    response = client.post("/ivr/context", json={"input": "{\"Phone\": \"785-543-1955\"}"})
    print_response("Context From Runtime JSON String", response)
    assert response.status_code == 200
    assert response.json()["name"] == "Wyatt Conrad"


def test_context_empty_body_does_not_422():
    response = client.post("/ivr/context")
    print_response("Context Empty Body", response)
    assert response.status_code == 200
    assert response.json()["registered"] is False


def test_wyatt_lookup():
    response = client.post("/members/lookup", json={"Phone": "785.543.1955"})
    print_response("Wyatt Lookup", response)
    assert response.status_code == 200
    assert response.json()["name"] == "Wyatt Conrad"


def test_dues_status():
    response = client.post("/club-dues/status", json={"Phone": "785.543.1955"})
    print_response("Wyatt Dues Status", response)
    assert response.status_code == 200
    assert response.json()["account_balance"] == 185.0


def test_dues_payment():
    response = client.post(
        "/club-dues/pay",
        json={
            "Phone": "785.543.1955",
            "amount": 185.0,
            "linked_account_id": "acct_wyatt_business_checking",
            "confirm": True,
        },
    )
    print_response("Wyatt Dues Payment", response)
    assert response.status_code == 200
    assert response.json()["success"] is True
    assert response.json()["new_balance"] == 0.0


def test_reservation_from_runtime_natural_input():
    response = client.post(
        "/reservations/create",
        json={
            "input": (
                "Create a reservation for Jennifer Chichester, phone 6152604768, "
                "membership ID STD-NAS-1001, Nashville location, May 12th at 8:00 PM, party size 4."
            )
        },
    )
    print_response("Reservation From Runtime Natural Input", response)
    assert response.status_code == 200
    assert response.json()["success"] is True
    assert response.json()["reservation"]["Phone"] == "6152604768"
    assert response.json()["reservation"]["date"] == "2026-05-12"


def test_reservation_retry_from_runtime_party_size_string_is_idempotent():
    response = client.post(
        "/reservations/create",
        json={
            "input": (
                "Create a reservation for Jennifer Chichester, membership ID STD-NAS-1001, "
                "phone 6152604768, location Nashville, date 2026-05-12, time 8:00 PM, party size 4."
            )
        },
    )
    print_response("Reservation Retry From Runtime Party Size String Is Idempotent", response)
    assert response.status_code == 200
    assert response.json()["success"] is True
    assert response.json()["duplicate"] is True
    assert response.json()["reservation"]["id"] == "RSV-1001"


def test_reservation_retry_is_idempotent():
    response = client.post(
        "/reservations/create",
        json={
            "input": (
                "{\"name\": \"Jennifer Chichester\", \"phone\": \"6152604768\", "
                "\"membership_id\": \"STD-NAS-1001\", \"location\": \"Nashville\", "
                "\"date\": \"2026-05-12\", \"time\": \"20:00\", \"party_size\": 4}"
            )
        },
    )
    print_response("Reservation Retry Is Idempotent", response)
    assert response.status_code == 200
    assert response.json()["success"] is True
    assert response.json()["duplicate"] is True
    assert response.json()["reservation"]["id"] == "RSV-1001"


def test_reservation():
    response = client.post(
        "/reservations/create",
        json={
            "Phone": "+1 615 260 4768",
            "location": "Nashville",
            "date": "2026-05-12",
            "time": "8:00 PM",
            "party_size": 4,
            "seating_preference": "quiet table",
        },
    )
    print_response("Jennifer Reservation", response)
    assert response.status_code == 200
    assert response.json()["success"] is True


def test_reservation_from_runtime_key_value_input():
    response = client.post(
        "/reservations/create",
        json={
            "input": (
                "location: Nashville, date: 2026-05-16, time: 8:00 PM, party_size: 2, "
                "name: Jennifer, event: Courtyard Jazz Night, phone: 6152604768, "
                "membership_id: STD-NAS-1001"
            )
        },
    )
    print_response("Reservation From Runtime Key Value Input", response)
    assert response.status_code == 200
    assert response.json()["success"] is True
    assert response.json()["reservation"]["date"] == "2026-05-16"
    assert response.json()["reservation"]["party_size"] == 2


def test_events():
    response = client.post("/events/upcoming", json={"location": "Chicago", "limit": 2})
    print_response("Chicago Events", response)
    assert response.status_code == 200
    assert response.json()["count"] >= 1


def test_hours():
    response = client.post("/info/hours", json={"location": "Nashville"})
    print_response("Nashville Hours", response)
    assert response.status_code == 200
    assert response.json()["success"] is True


def test_transfer():
    response = client.post(
        "/transfer/live-agent",
        json={
            "Phone": "785.543.1955",
            "reason": "Caller asked for a representative",
            "verified": True,
            "summary": "Caller wants a person to update contact preferences.",
            "actions_taken": "Member lookup completed.",
        },
    )
    print_response("Live Agent Transfer", response)
    assert response.status_code == 200
    assert response.json()["transfer"] is True


def test_transfer_from_runtime_input():
    response = client.post(
        "/transfer/live-agent",
        json={
            "input": (
                "Caller: Wyatt Conrad, Phone: 7855431955. Caller verified: No. "
                "Reason for call: system could not retrieve account."
            )
        },
    )
    print_response("Transfer From Runtime Input", response)
    assert response.status_code == 200
    assert response.json()["agent_summary"]["caller_name"] == "Wyatt Conrad"


def test_outbound_members():
    response = client.post("/outbound/members", json={"include_current": True})
    print_response("Outbound Members", response)
    assert response.status_code == 200
    assert response.json()["count"] == 2


def test_outbound_call_context():
    response = client.post("/outbound/call-context", json={"Phone": "+1 615 260 4768"})
    print_response("Outbound Jennifer Context", response)
    assert response.status_code == 200
    assert response.json()["call_direction"] == "outbound"
    assert response.json()["event_briefing"]["count"] >= 5


def test_outbound_event_briefing():
    response = client.post("/outbound/events/briefing", json={})
    print_response("Outbound Event Briefing", response)
    assert response.status_code == 200
    assert "Kentucky Derby" in response.json()["message_for_ivr"]


def test_outbound_dues_request():
    response = client.post("/outbound/dues/request", json={"Phone": "+1 615 260 4768"})
    print_response("Outbound Jennifer Dues Request", response)
    assert response.status_code == 200
    assert response.json()["should_request_payment"] is True


def test_outbound_reservation():
    response = client.post(
        "/outbound/reservations/create",
        json={
            "Phone": "785.543.1955",
            "location": "Chicago",
            "date": "2026-05-16",
            "time": "7:00 PM",
            "party_size": 2,
            "notes": "Interested in UFC Fight Night",
        },
    )
    print_response("Outbound Wyatt Reservation", response)
    assert response.status_code == 200
    assert response.json()["success"] is True


def test_outbound_disposition():
    response = client.post(
        "/outbound/disposition",
        json={
            "Phone": "785.543.1955",
            "outcome": "reservation_made",
            "interested_events": ["UFC Fight Night"],
            "reservation_id": "RSV-1002",
            "notes": "Member plans to attend the May 16 fight night.",
        },
    )
    print_response("Outbound Disposition", response)
    assert response.status_code == 200
    assert response.json()["success"] is True


def run_all_tests():
    print("=" * 60)
    print("THE STANDARD IVR API - TEST SUITE")
    print("=" * 60)
    test_health()
    test_jennifer_context()
    test_context_from_runtime_input_phone()
    test_context_from_runtime_input_name()
    test_context_from_runtime_json_string()
    test_context_empty_body_does_not_422()
    test_wyatt_lookup()
    test_dues_status()
    test_dues_payment()
    test_reservation_from_runtime_natural_input()
    test_reservation_retry_from_runtime_party_size_string_is_idempotent()
    test_reservation_retry_is_idempotent()
    test_reservation()
    test_reservation_from_runtime_key_value_input()
    test_events()
    test_hours()
    test_transfer()
    test_transfer_from_runtime_input()
    test_outbound_members()
    test_outbound_call_context()
    test_outbound_event_briefing()
    test_outbound_dues_request()
    test_outbound_reservation()
    test_outbound_disposition()
    print("\nAll tests passed.")


if __name__ == "__main__":
    run_all_tests()
