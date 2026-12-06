"""F1 screen collector: builds the payload described in docs/specs/f1-screen.md."""

import json
import logging
import os
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

from collector.sections import Section, collect_sections

from .outlines import OutlineStore
from .sources.jolpica import JolpicaError, JolpicaSource
from .sources.openmeteo import OpenMeteoError, OpenMeteoSource

log = logging.getLogger(__name__)

# Default minutes between runs; F1_INTERVAL_MINUTES or INTERVAL_MINUTES override it.
INTERVAL_MINUTES = 60

# The Grands Prix pushed, so a stopped collector still covers a triple-header (spec: Payload contract).
SHOWN = 3

# Track weather is fetched for Grands Prix whose first session day is this close: the forecast's reach.
WEATHER_REACH = timedelta(days=15)

NAMES = {
    "practice_1": "Practice 1", "practice_2": "Practice 2", "practice_3": "Practice 3",
    "sprint_qualifying": "Sprint Qualifying", "sprint": "Sprint", "qualifying": "Qualifying", "race": "Race",
}


def collect(now: datetime | None = None) -> dict[str, Any]:
    now = now or datetime.now().astimezone()
    state_dir = Path(os.environ.get("STATE_DIR") or "state") / "f1"
    today = now.date().isoformat()
    sections = {"schedule": Section("schedule", lambda: _schedule(JolpicaSource(), today))}
    payload = collect_sections(sections, state_dir / "schedule.json", now)
    # A stale schedule is filtered by today too, so it moves on to later Grands Prix.
    shown = _upcoming(payload.get("schedule", {}).get("grands_prix", []), today)[:SHOWN]
    store = OutlineStore(state_dir / "outlines")
    drawn = {gp["circuit"]: store.outline(gp["circuit"], gp["lat"], gp["lon"], gp["season"], gp["name"], gp["location"], now)
             for gp in shown}
    weather = _weather(shown, now, state_dir / "weather.json")
    return {
        "updated_at": now.isoformat(timespec="seconds"),
        "grands_prix": [{**{k: v for k, v in gp.items() if k not in ("season", "lat", "lon")},
                         **({"weather": weather[_key(gp)]} if weather.get(_key(gp)) else {})} for gp in shown],
        "outlines": {circuit: outline for circuit, outline in drawn.items() if outline},
        "errors": payload["errors"],
    }


def _weather(shown, now, cache_path):
    """Hourly track weather per Grand Prix within the forecast's reach, over its session days in TZ, midnight to
    midnight. A failed request only logs and keeps that Grand Prix's last good rows (spec: Failure behaviour)."""
    try:
        cache = json.loads(cache_path.read_text())
    except (OSError, ValueError):
        cache = {}
    source, found = OpenMeteoSource(), {}
    for gp in shown:
        start = _midnight(gp["sessions"][0]["local_date"])
        end = _midnight(gp["sessions"][-1]["local_date"], days=1)
        if start > now + WEATHER_REACH:
            continue
        key = _key(gp)
        try:
            # The circuit's own dates can be a day either side of TZ's; end is already the day after the last.
            rows = source.hours(gp["lat"], gp["lon"], (start - timedelta(days=1)).date(),
                                min(end, now + WEATHER_REACH).date())
            cache[key] = [r for r in rows if r["s"] + 3600 > start.timestamp() and r["s"] < end.timestamp()]
        except OpenMeteoError as e:
            log.warning("weather for %s skipped: %s", gp["circuit"], e)
        if cache.get(key):
            found[key] = cache[key]
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps({key: cache[key] for key in map(_key, shown) if key in cache}))
    return found


def _key(gp):
    return f"{gp['season']}-{gp['round']}"


def _midnight(local_date, days=0):
    """Midnight in TZ at the start of the date, or of the date `days` later. Days are added to the date, not to
    the time, so a clock change between them can't move midnight to 11 pm."""
    day = date.fromisoformat(local_date) + timedelta(days=days)
    return datetime.combine(day, datetime.min.time()).astimezone()


def _schedule(source, today):
    """Jolpica's current season, and the next one when fewer than SHOWN Grands Prix are left.
    Each is kept with its season and coordinates for finding its outline."""
    season, found = source.season()
    grands_prix = [_grand_prix(gp) for gp in found]
    if len(_upcoming(grands_prix, today)) < SHOWN:
        try:
            grands_prix += [_grand_prix(gp) for gp in source.season(season + 1)[1]]
        except JolpicaError as e:
            # Only fills in the last weeks of a season, so it never marks the schedule stale.
            log.warning("next season skipped: %s", e)
    return {"grands_prix": grands_prix}


def _upcoming(grands_prix, today):
    return [gp for gp in grands_prix if gp["sessions"][-1]["local_date"] >= today]


def _grand_prix(gp):
    return {"season": gp.season, "round": gp.round, "name": gp.name, "location": gp.location, "circuit": gp.circuit,
            "circuit_name": gp.circuit_name,
            "lat": gp.lat, "lon": gp.lon, "sessions": [_session(kind, start) for kind, start in gp.sessions]}


def _session(kind, start):
    start = start.astimezone()  # TZ, with each session's own UTC offset
    end = start + timedelta(hours=2 if kind == "race" else 1)
    return {"kind": kind, "name": NAMES[kind], "start": start.isoformat(), "end": end.isoformat(),
            "local_date": start.date().isoformat()}
