"""Open-Meteo source adapter: hourly track weather at a circuit, free and keyless (spec: Track weather)."""

from datetime import date, datetime
from zoneinfo import ZoneInfo

import httpx

# WMO weather code → icon, as on How's It Outside? (its collector/rules.py); clear skies read as the moon at night.
ICONS = {0: "sun", 1: "sun", 2: "partly", 3: "cloud", 45: "fog", 48: "fog",
         51: "rain", 53: "rain", 55: "rain", 56: "rain", 57: "rain", 61: "rain", 63: "rain", 65: "rain",
         66: "rain", 67: "rain", 80: "rain", 81: "rain", 82: "rain",
         71: "snow", 73: "snow", 75: "snow", 77: "snow", 85: "snow", 86: "snow",
         95: "storm", 96: "storm", 99: "storm"}
NIGHT = {0: "moon", 1: "moon"}


class OpenMeteoError(Exception):
    """A failed Open-Meteo request. The message never contains the URL or the location (ADR-0003)."""


class OpenMeteoSource:
    def __init__(self, transport: httpx.BaseTransport | None = None):
        self._client = httpx.Client(base_url="https://api.open-meteo.com/v1", timeout=30, transport=transport)

    def hours(self, lat: float, lon: float, first: date, last: date) -> list[dict]:
        """Hourly rows at the point from the first to the last date (local to the point), past hours included:
        the hour's start as an epoch, the point's UTC offset at that hour, the icon and whole °F."""
        try:
            response = self._client.get("/forecast", params={
                "latitude": lat, "longitude": lon, "hourly": "temperature_2m,weather_code,is_day",
                "temperature_unit": "fahrenheit", "timezone": "auto",
                "start_date": first.isoformat(), "end_date": last.isoformat()})
            response.raise_for_status()
            body = response.json()
            # Open-Meteo's utc_offset_seconds is the offset when asked, wrong across a clock change: use the zone.
            zone, hourly = ZoneInfo(body["timezone"]), body["hourly"]
            rows, seen = [], set()
            for i, local in enumerate(hourly["time"]):
                temp = hourly["temperature_2m"][i]
                if temp is None:
                    continue
                at = datetime.fromisoformat(local).replace(tzinfo=zone)
                s = int(at.timestamp())
                if s in seen:  # the hour repeated when the clocks go back
                    continue
                seen.add(s)
                code, day = hourly["weather_code"][i], hourly["is_day"][i]
                rows.append({"s": s, "off": int(at.utcoffset().total_seconds()),
                             "icon": (not day and NIGHT.get(code)) or ICONS.get(code, "cloud"), "temp": round(temp)})
            return rows
        except httpx.HTTPStatusError as e:
            raise OpenMeteoError(f"Open-Meteo returned HTTP {e.response.status_code}") from None
        except httpx.HTTPError as e:
            # httpx messages and chained causes can include the URL, and so the circuit's location.
            raise OpenMeteoError(f"Open-Meteo request failed: {type(e).__name__}") from None
        except (ValueError, KeyError, TypeError, IndexError):
            raise OpenMeteoError("Open-Meteo returned an unexpected response") from None
