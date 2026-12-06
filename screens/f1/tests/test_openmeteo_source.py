import importlib
from datetime import date

import httpx
import pytest

from collector.discovery import discover_screens

discover_screens()  # registers the screen packages so their submodules can be imported
openmeteo = importlib.import_module("trmnl_screens.f1.collector.sources.openmeteo")

LAT, LON = 12.3456789, -98.7654321  # invented

# An invented response across a spring clock change in Paris: 02:00 does not exist on 29 March 2026.
HOURS = {
    "utc_offset_seconds": 3600 * 5, "timezone": "Europe/Paris",  # deliberately wrong: request-time offset
    "hourly": {
        "time": ["2026-03-29T00:00", "2026-03-29T01:00", "2026-03-29T03:00", "2026-03-29T14:00", "2026-03-29T15:00"],
        "temperature_2m": [41.6, 40.2, None, 63.4, 64.0],
        "weather_code": [0, 2, 3, 61, 42],
        "is_day": [0, 0, 0, 1, 1],
    },
}


def source(handler):
    return openmeteo.OpenMeteoSource(transport=httpx.MockTransport(handler))


def test_hours_are_rows_with_epoch_offset_icon_and_whole_degrees():
    rows = source(lambda request: httpx.Response(200, json=HOURS)).hours(LAT, LON, date(2026, 3, 28), date(2026, 3, 30))
    assert rows == [
        {"s": 1774738800, "off": 3600, "icon": "moon", "temp": 42},  # clear at night
        {"s": 1774742400, "off": 3600, "icon": "partly", "temp": 40},
        # 03:00 has no temperature, so it is left out.
        {"s": 1774785600, "off": 7200, "icon": "rain", "temp": 63},  # the offset follows the clock change
        {"s": 1774789200, "off": 7200, "icon": "cloud", "temp": 64},  # an unknown code reads as cloudy
    ]


def test_asks_for_the_weekend_in_fahrenheit_at_the_circuits_time_zone():
    asked = []

    def handler(request):
        asked.append(dict(request.url.params))
        return httpx.Response(200, json=HOURS)

    source(handler).hours(LAT, LON, date(2026, 3, 28), date(2026, 3, 30))
    assert asked == [{"latitude": str(LAT), "longitude": str(LON), "hourly": "temperature_2m,weather_code,is_day",
                      "temperature_unit": "fahrenheit", "timezone": "auto",
                      "start_date": "2026-03-28", "end_date": "2026-03-30"}]


@pytest.mark.parametrize("response, message", [
    (httpx.Response(400, json={"reason": "out of range"}), "Open-Meteo returned HTTP 400"),
    (httpx.Response(200, json={"hourly": {}}), "Open-Meteo returned an unexpected response"),
    (httpx.Response(200, text="<html>"), "Open-Meteo returned an unexpected response"),
])
def test_failures_raise_without_the_url_or_location(response, message):
    with pytest.raises(openmeteo.OpenMeteoError) as e:
        source(lambda request: response).hours(LAT, LON, date(2026, 3, 28), date(2026, 3, 30))
    assert str(e.value) == message


def test_a_failed_request_hides_the_url():
    def handler(request):
        raise httpx.ConnectError(f"cannot reach {request.url}")

    with pytest.raises(openmeteo.OpenMeteoError) as e:
        source(handler).hours(LAT, LON, date(2026, 3, 28), date(2026, 3, 30))
    assert str(e.value) == "Open-Meteo request failed: ConnectError"
    assert e.value.__cause__ is None and e.value.__suppress_context__
