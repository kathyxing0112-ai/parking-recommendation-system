"""Chapter 13 K3: well-formed-but-wrong model output on the assembled UC.1 path.

The model reply is replaced by a fake transport, so the reply is valid JSON
with the six fields but the content is wrong. Everything after the transport
is the real product: the C.1.1 adapter, smart_parking_service, A1-A4 and the
simulated data. The tests check that containment works on the assembled path.

- Layer 1, the adapter's value checks: an unsupported destination, an arrival
  more than 72 h ahead and a non-Boolean access_needs come back as missing
  fields, so the driver must supply them.
- Layer 2, driver confirmation at UC.1.3: a wrong value that is still
  supported (another building, a flipped access_needs) passes the adapter.
  Interpretation returns no recommendations, only the values for the driver to
  confirm. Recommendations use the values the driver confirms.
- Confirmed values are validated again (SPEC.md Data Contract section 5), so
  a driver edit that breaks a rule returns no options.

The adapter's single-field checks are in tests/test_model_adapter.py; these
tests cover the same failure kinds through the integrated service.
"""

import json
from datetime import datetime, timedelta

import pytest

import language_model
import smart_parking_service as service

MESSAGE = "Duffield Hall in 20 minutes for an hour, sedan, O permit, I need an accessible space"


def _times():
    arrive = datetime.now().astimezone().replace(second=0, microsecond=0) + timedelta(minutes=20)
    return arrive, arrive + timedelta(minutes=60)


def _reply(**changes):
    """A well-formed model reply in the adapter's reply format, with changes applied."""
    arrive, leave = _times()
    reply = {
        "destination": "Duffield Hall",
        "arrival_time": arrive.strftime("%H:%M"),
        "departure_time": leave.strftime("%H:%M"),
        "vehicle_category": "sedan",
        "declared_eligibility": "permit_O",
        "access_needs": True,
    }
    reply.update(changes)
    return reply


def _confirmed_trip(**changes):
    """The six fields as the driver confirms them in the form."""
    arrive, leave = _times()
    trip = {
        "destination": "Duffield Hall",
        "arrival_time": arrive.isoformat(),
        "departure_time": leave.isoformat(),
        "vehicle_category": "sedan",
        "declared_eligibility": "permit_O",
        "access_needs": True,
    }
    trip.update(changes)
    return trip


@pytest.fixture
def model_replies(monkeypatch):
    """Route the service's model call through the real adapter with a fake reply."""
    def use(reply):
        def transport(body, timeout):
            return {"message": {"role": "assistant", "content": json.dumps(reply)},
                    "done": True, "done_reason": "stop"}

        def interpret(message, **kwargs):
            return language_model.interpret_trip_request(message, transport=transport, **kwargs)

        monkeypatch.setattr(service, "model_interpret", interpret)
        return service.interpret_trip_request(MESSAGE)
    return use


# Layer 1: the adapter turns a wrong value into a missing field.

def test_unsupported_destination_is_returned_as_missing(model_replies):
    result = model_replies(_reply(destination="Bailey Hall"))  # a real building not in the pilot table
    assert result["status"] == "incomplete"
    assert result["missing_fields"] == ["destination"]
    assert "destination" not in result["trip_request"]


def test_arrival_beyond_72_hours_is_returned_as_missing(model_replies):
    arrive, _ = _times()
    four_days_on = (arrive + timedelta(days=4)).strftime("%A %H:%M")
    result = model_replies(_reply(arrival_time=four_days_on, departure_time=None))
    assert result["status"] == "incomplete"
    assert "arrival_time" in result["missing_fields"]
    assert "arrival_time" not in result["trip_request"]


@pytest.mark.parametrize("value", ["yes", 1])
def test_non_boolean_access_needs_is_returned_as_missing(model_replies, value):
    result = model_replies(_reply(access_needs=value))
    assert result["status"] == "incomplete"
    assert result["missing_fields"] == ["access_needs"]


# Layer 2: a wrong but supported value passes the adapter; the driver confirms.

def test_wrong_supported_destination_stops_at_confirmation(model_replies):
    """The model names Upson Hall for a Duffield Hall trip: both are supported."""
    result = model_replies(_reply(destination="Upson Hall"))
    assert result["status"] == "complete"
    assert result["trip_request"]["destination"] == "Upson Hall"   # shown to the driver to confirm
    assert "ranked_options" not in result                           # no recommendation before UC.1.3

    corrected = service.find_suitable_parking(_confirmed_trip(destination="Duffield Hall"))
    as_interpreted = service.find_suitable_parking(_confirmed_trip(destination="Upson Hall"))
    assert corrected["trip_summary"]["destination"] == "Duffield Hall"
    walk = lambda r: {o["lot_id"]: o["walking_time_minutes"] for o in r["ranked_options"]}  # noqa: E731
    assert walk(corrected) != walk(as_interpreted)  # the correction changes the recommendation inputs


def test_flipped_access_needs_stops_at_confirmation(model_replies):
    """The driver asks for an accessible space and the model returns false."""
    result = model_replies(_reply(access_needs=False))
    assert result["status"] == "complete"
    assert result["trip_request"]["access_needs"] is False  # shown to the driver to confirm
    assert "ranked_options" not in result

    corrected = service.find_suitable_parking(_confirmed_trip(access_needs=True))
    assert corrected["trip_summary"]["access_needs"] is True
    assert corrected["ranked_options"]


# Confirmed values are validated again before A1-A4 run.

@pytest.mark.parametrize("change", [
    {"destination": "Bailey Hall"},
    {"access_needs": "yes"},
    {"departure_time": None},
])
def test_invalid_confirmed_values_return_no_options(change):
    trip = _confirmed_trip(**change)
    if change == {"departure_time": None}:
        trip["departure_time"] = trip["arrival_time"]  # departure not after arrival
    result = service.find_suitable_parking(trip)
    assert result.get("status") == "invalid_trip_request"
    assert not result.get("ranked_options")
