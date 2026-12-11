# trmnl-screens

Custom e-ink dashboard screens for [TRMNL](https://usetrmnl.com) devices, served by a self-hosted [LaraPaper](https://github.com/usetrmnl/larapaper) instance. Each screen pairs a Liquid template with a Python collector that gathers its data and pushes it to a LaraPaper webhook. Every screen has a layout for the TRMNL X and one for the TRMNL OG, from the same template.

> **A personal project, shared as is.** These screens are built around one specific setup: its services, its devices and the questions it wanted answered at a glance. The whole project, code and docs, was vibe coded with [Claude Code](https://claude.com/claude-code). They're open source mostly as an example for anyone thinking about something similar: take the ideas, borrow the parts that fit, and build your own. Running it unchanged works, but expect to adapt it to your own needs.

| Screen | What it answers | Data from |
|---|---|---|
| [What to Watch](#what-to-watch) | What should I watch next? | Plex, Sonarr, Radarr, TMDB |
| [Calendar](#calendar) | What am I in now, and what's next? | An iOS Shortcut on the phone |
| [Game Time](#game-time) | Who plays today, and on which channel? | ESPN, nba.com, MLB Stats API |
| [F1](#f1) | When is each session this race weekend? | Jolpica, Open-Meteo |
| [How's It Outside?](#hows-it-outside) | What's it like out, and what do I bring? | Open-Meteo, NWS, Google Pollen |
| [Where's My Stuff?](#wheres-my-stuff) | Where are my deliveries? | Parcel |
| [Bull or Bear?](#bull-or-bear) | Did one of my stocks just make a big move? | Yahoo, Finnhub, Nasdaq |

## Why self-hosted

TRMNL's own plugins and its hosted platform cover a lot, but this project runs its screens on a self-hosted LaraPaper server instead, for two reasons:

1. **Data from the local network stays there.** Plex, Sonarr and Radarr, and other services on a home network, are reachable only from inside it. The collector runs next to them and pushes to LaraPaper on the same network, so nothing has to be exposed to the internet for a cloud service to reach it, and no tokens for those services leave the network.
2. **Most screens show up only when they matter.** A screen can take itself out of the playlist, so the device shows what's relevant now instead of cycling through everything:
   - **Bull or Bear?** appears only on a big move for that stock, its earnings day, or a dividend pay date, during market hours.
   - **Calendar** appears only while there are meetings left today.
   - **Game Time** appears only on days a followed team plays, **F1** only on race-weekend session days, and **Where's My Stuff?** only while there are deliveries to track.
   - **What to Watch** and **How's It Outside?** are always on.

   Each template makes that call itself, against the render time, so a screen appears and disappears on time even between collector runs. The rules behind it (a stock's own volatility, the phone's calendar, the league schedules) need custom code, and that wasn't possible with the off-the-shelf plugins or TRMNL's hosted setup.

## Screens

The images are mock-ups made from each screen's sample fixture, so every title, team and number in them is invented. The X is on the left (1872×1404, 16 grays) and the OG on the right (800×480, black and white). They are rendered in a desktop browser, not on a device, so fine detail can differ. Regenerate them with `uv run scripts/screenshots` (see [Development](#development)).

### What to Watch

<table><tr>
<td width="60%"><img src="docs/images/screens/media-x.png" alt="What to Watch on the TRMNL X: a row of six posters to continue watching, then Airing today, In theaters and Streaming"></td>
<td width="40%"><img src="docs/images/screens/media-og.png" alt="What to Watch on the TRMNL OG: the same four sections as text, without posters"></td>
</tr></table>

The Media screen, in `screens/media/`. Four sections:

- **Continue watching:** from Plex: titles in progress, the next episode of shows you're watching, and new arrivals such as a new season, with the longest untouched first. The X shows posters with a progress bar.
- **Airing today:** episodes of monitored Sonarr series that aired in the last 12 hours or air in the next 12, with season premieres and finales marked.
- **In theaters:** Radarr movies in their theater run in your country, dated from TMDB's public release pages (no TMDB account needed), until they're downloaded.
- **Streaming:** Radarr movies with a digital release today, until they're downloaded.

Collects every 15 minutes. Spec: [docs/specs/media-screen.md](docs/specs/media-screen.md).

### Calendar

<table><tr>
<td width="60%"><img src="docs/images/screens/calendar-x.png" alt="Calendar on the TRMNL X: 12 minutes left in the current meeting, the next meeting with a conflict, and the rest of the day with free blocks"></td>
<td width="40%"><img src="docs/images/screens/calendar-og.png" alt="Calendar on the TRMNL OG: the same countdown, Next card and agenda in a narrower column"></td>
</tr></table>

The meeting you're in and how long it has left (or how long until the next one), what's next, and the rest of today, with free blocks inside the workday and conflicts marked. An iOS Shortcut pushes the events from the phone's calendar, so it works with calendars no server can reach ([ADR-0007](docs/adr/0007-calendar-screen-fed-by-phone-kept-fresh-by-collector.md)). On a light day the X gives the whole screen to the current and next meeting. The screen leaves the playlist once no meetings are left today. There is also a `half_vertical` layout for LaraPaper mashups.

The collector refreshes the countdown every 15 minutes between phone syncs. Payload and Shortcut: [docs/calendar-sync.md](docs/calendar-sync.md).

### Game Time

<table><tr>
<td width="60%"><img src="docs/images/screens/game-time-x.png" alt="Game Time on the TRMNL X: today's games with logos, scores or start times and channels, a live game boxed, and tomorrow's game below"></td>
<td width="40%"><img src="docs/images/screens/game-time-og.png" alt="Game Time on the TRMNL OG: the same rows in black and white"></td>
</tr></table>

Today's and tomorrow's games for the teams you follow in the NBA, NFL, MLB, NHL and MLS: start time or live score, and the channels to watch on, including the team's local channel, which ESPN leaves out ([ADR-0008](docs/adr/0008-local-channels-from-league-sources.md)). A live game is highlighted. The screen leaves the playlist on days with no games.

Collects every hour, and every 5 minutes while a game is live or about to start. Free public sources only, no keys. Spec: [docs/specs/game-time-screen.md](docs/specs/game-time-screen.md).

### F1

<table><tr>
<td width="60%"><img src="docs/images/screens/f1-x.png" alt="F1 on the TRMNL X: the Grand Prix name, the circuit outline with a north arrow, the local time and weather, and five session tickets"></td>
<td width="40%"><img src="docs/images/screens/f1-og.png" alt="F1 on the TRMNL OG: the same poster in black and white"></td>
</tr></table>

The Grand Prix weekend as a poster: the circuit outline, turned to fill the space with a north arrow ([ADR-0011](docs/adr/0011-outlines-rotate-to-fit.md)), the session times in your time zone, finished sessions struck through, and the weather at the track for each session. It never shows a result, so it is safe for watching delayed. The screen is only in the playlist on session days.

Collects every hour. Free public sources only, no keys. Spec: [docs/specs/f1-screen.md](docs/specs/f1-screen.md).

### How's It Outside?

<table><tr>
<td width="60%"><img src="docs/images/screens/hows-it-outside-x.png" alt="How's It Outside? on the TRMNL X: a wind advisory banner, 48 degrees and light rain, Heavy jacket and Umbrella, an hourly outlook, pollen and air quality"></td>
<td width="40%"><img src="docs/images/screens/hows-it-outside-og.png" alt="How's It Outside? on the TRMNL OG: the same layout with fewer hours"></td>
</tr></table>

Current conditions, what to bring if you head out in the next 6 hours (which jacket, an umbrella, sunscreen), the hourly outlook, tree and grass pollen, air quality, sunrise and sunset, and any National Weather Service alert. In °F and mph, for one location. It stays in the playlist around the clock.

Collects every 15 minutes; pollen once a day ([ADR-0012](docs/adr/0012-pollen-from-google.md)). Needs a Google Maps Platform key with the Pollen API enabled. Spec: [docs/specs/hows-it-outside-screen.md](docs/specs/hows-it-outside-screen.md).

### Where's My Stuff?

<table><tr>
<td width="60%"><img src="docs/images/screens/wheres-my-stuff-x.png" alt="Where's My Stuff? on the TRMNL X: a headline of counts, then one ticket per delivery from Stuck through Not shipped yet"></td>
<td width="40%"><img src="docs/images/screens/wheres-my-stuff-og.png" alt="Where's My Stuff? on the TRMNL OG: the same deliveries as a two-column grid"></td>
</tr></table>

Deliveries tracked in [Parcel](https://parcelapp.net), in the order you'd act on them: stuck, out for delivery, delivered, ready for pickup, on the way, not shipped yet. A delivered package stays until you delete it in Parcel; the screen leaves the playlist once nothing is left.

Collects every 15 minutes. Needs a Parcel API key (Parcel Premium). Spec: [docs/specs/wheres-my-stuff-screen.md](docs/specs/wheres-my-stuff-screen.md).

### Bull or Bear?

<table><tr>
<td width="60%"><img src="docs/images/screens/bull-or-bear-x.png" alt="Bull or Bear? on the TRMNL X: an invented ticker down 7.9% today, its price, a one-year chart with the last 30 days hatched, and the previous close, 30-day and 1-year changes"></td>
<td width="40%"><img src="docs/images/screens/bull-or-bear-og.png" alt="Bull or Bear? on the TRMNL OG: the same poster in black and white"></td>
</tr></table>

One stock per screen, shown only when there's something to know: a big move for that stock (measured against its own volatility, not a fixed percentage), its earnings day, or a dividend pay date. It shows only during the market window (09:30 to 20:00 New York time on trading days) and is hidden otherwise. Each stock is its own plugin.

Collects every 15 minutes; outside the market window a run fetches nothing. Prices need no key ([ADR-0014](docs/adr/0014-prices-from-yahoo-chart-endpoint.md)); earnings dates need a free Finnhub key. Spec: [docs/specs/market-screens.md](docs/specs/market-screens.md).

## Setup

The collector ships as a Docker image, `ghcr.io/terrythomas/trmnl-screens`. On each screen's schedule it collects that screen's data and pushes it to that screen's LaraPaper plugin. The same image also uploads each screen's template to LaraPaper, so you don't need Python or a clone of this repo.

Each screen is opt-in: you only set up the ones you want.

### 1. Prerequisites

- A TRMNL device (an X, or an OG).
- Docker with the Compose plugin, on a machine that can reach LaraPaper and your screens' sources over the network.
- A LaraPaper instance. Step 2 covers setting it up. The screens were built and tested against LaraPaper 0.44.
- For each screen you want, its own sources:

| Screen | Needs |
|---|---|
| What to Watch | Plex, Sonarr and Radarr |
| Calendar | An iPhone with the Shortcuts app, and a Mac to sign the Shortcut |
| Game Time, F1 | Nothing: free public sources |
| How's It Outside? | A Google Maps Platform key with the Pollen API enabled |
| Where's My Stuff? | A Parcel Premium account and its API key |
| Bull or Bear? | Optional: a free Finnhub key, for earnings dates |

### 2. Set up LaraPaper

LaraPaper is the self-hosted server your TRMNL device gets its screens from. The collector pushes data to it, and LaraPaper renders the screen.

1. **Install LaraPaper.** Follow [its README](https://github.com/usetrmnl/larapaper). It runs as a Docker container.
2. **Connect your device.** In LaraPaper, open **Devices** and choose the button that permits auto join. Then point the device at LaraPaper's base URL in the device's Wi-Fi setup, as LaraPaper's README describes. The device appears under **Devices** once it checks in.
3. **Create an API token.** Open the user menu, then **API Tokens**. Enter a name, choose the token type **API**, and choose **Create token**. Copy the token now: LaraPaper shows it only once. It goes into `.env` in step 4.
4. **Leave the Liquid renderer on its default.** The alternative `trmnl-liquid` renderer refuses payloads over 128 KB, and What to Watch and Game Time carry their posters and logos in the payload, so theirs can be larger than that.
5. **Let LaraPaper reach the internet.** It loads the TRMNL framework's CSS from `trmnl.com` each time it renders a screen. If that load fails, the screen renders unstyled until the next refresh.

You don't create the plugins by hand. Step 6 creates them and uploads the templates for you.

### 3. Get the files

Create a folder for the collector and download the example files into it:

```sh
mkdir trmnl-screens && cd trmnl-screens
curl -fsSL -o docker-compose.yml https://raw.githubusercontent.com/terrythomas/trmnl-screens/main/docker-compose.example.yml
curl -fsSL -o .env https://raw.githubusercontent.com/terrythomas/trmnl-screens/main/.env.example
# Only for Game Time:
curl -fsSL -o game-time.env https://raw.githubusercontent.com/terrythomas/trmnl-screens/main/game-time.env.example
```

### 4. Fill in `.env`

Open `.env`, replace the placeholder values for the screens you want, and delete the lines of screens you don't want.

Every setup needs:

| Key | Value |
|---|---|
| `LARAPAPER_URL` | LaraPaper's address. |
| `LARAPAPER_API_TOKEN` | The API token from step 2. Keep the quotes: tokens contain `\|`. |
| `TZ` | Your time zone, e.g. `America/New_York`. It decides what "today" means and the time zone screens print times in. |

Then, per screen:

| Screen | Keys |
|---|---|
| What to Watch | `PLEX_URL` and `PLEX_TOKEN`: your Plex server's address, including the port, and an [authentication token](https://support.plex.tv/articles/204059436-finding-an-authentication-token-x-plex-token/). `SONARR_URL`, `SONARR_API_KEY`, `RADARR_URL`, `RADARR_API_KEY`: each app's address and the API key from **Settings → General → Security**. Optional: `NEW_AFTER_DAYS` (default 30), the days since a show was last watched before its next season counts as new. `RELEASE_COUNTRY` (default `US`, set in `docker-compose.yml`) is the two-letter country code whose theatrical dates **In theaters** uses. |
| Calendar | Nothing beyond its webhook (step 6); the events come from the phone. |
| Game Time | `GAME_TIME_TEAMS` in `game-time.env`: followed teams as `league:ESPN team abbreviation`, comma-separated, e.g. `nba:bos, nfl:chi`. Leagues: `nba`, `nfl`, `mlb`, `nhl`, `mls`. |
| F1 | Nothing beyond its webhook. |
| How's It Outside? | `HOWS_IT_OUTSIDE_LATITUDE` and `HOWS_IT_OUTSIDE_LONGITUDE` in decimal degrees (south and west negative), and `GOOGLE_POLLEN_API_KEY`. |
| Where's My Stuff? | `PARCEL_API_KEY`: your Parcel API key. |
| Bull or Bear? | `BULL_OR_BEAR_INSTANCES`: the stocks, comma-separated, e.g. `aapl,msft`. Each one is its own screen, named `bull-or-bear-<stock>`, with its own webhook and plugin keys (`BULL_OR_BEAR_AAPL_WEBHOOK_UUID`, …). Optional per stock: `BULL_OR_BEAR_AAPL_DAY_MULTIPLE` (default 1.5) and `_THIRTY_MULTIPLE` (default 3), how many times its usual move counts as big. `FINNHUB_API_KEY` for earnings dates; without it the screen runs without them. |

Leave each screen's `<SCREEN>_PLUGIN_ID` and `<SCREEN>_WEBHOOK_UUID` for now. Step 6 fills them in. The screen's name in a key is upper case with `_` for `-`, e.g. `GAME_TIME_WEBHOOK_UUID` and `HOWS_IT_OUTSIDE_PLUGIN_ID`.

Each screen collects on its own default schedule (see [Screens](#screens)). Set `<SCREEN>_INTERVAL_MINUTES`, e.g. `MEDIA_INTERVAL_MINUTES=30`, to change one screen, or `INTERVAL_MINUTES` to change every screen. An `INTERVAL_MINUTES` line left over from an older `.env` overrides every screen's default, so delete it unless you want that. In Docker, `STATE_DIR` is set by the compose file, so its value in `.env` is ignored.

### 5. Check the network

Every URL in `.env` is opened from inside the container, so:

- **Services on other machines:** use their LAN address or hostname. The default network reaches them.
- **Services in Docker on the same host:** join their Docker network (uncomment `networks:` in `docker-compose.yml` and set its name), then use container names, e.g. `http://larapaper:8080`.
- **Never use `localhost`:** inside the container it means the container itself. Use the host's LAN address instead, or set `network_mode: host`.

Game Time, F1, How's It Outside?, Where's My Stuff? and Bull or Bear? also need to reach the internet.

### 6. Create the plugins and deploy the templates

Do this once for each screen you want. The deploy command takes the screen's folder name: `media`, `calendar`, `game-time`, `f1`, `hows-it-outside`, `wheres-my-stuff`, or `bull-or-bear-<stock>` for each stock.

```sh
docker compose pull
docker compose run --rm collector python scripts/deploy media
```

The first run creates a plugin in LaraPaper and prints its ID. Then:

1. Add the printed ID to `.env` as `<SCREEN>_PLUGIN_ID`, e.g. `MEDIA_PLUGIN_ID`.
2. In LaraPaper, open **Plugins** and select the new plugin (for `media`, **What to Watch**). Its data strategy is already set to **Webhook**. The **Webhook URL** on its page ends in a UUID: copy that UUID into `.env` as `<SCREEN>_WEBHOOK_UUID`. This is a different value from the plugin ID, and sending data with the wrong one fails with HTTP 404.
3. On the same page, choose **Add to Playlist** and add the plugin to your device's playlist. If you have more than one device, do this for each one. The X and the OG use the same plugin, and each gets its own layout.
4. Run the deploy command again. It uploads the template and pushes the first data, and the screen fills in on the device's next refresh.

Each deploy replaces the template and clears the plugin's stored data, so the deploy command always pushes fresh data afterwards. Saving the plugin's page in LaraPaper can clear its data too; the next collector run refills it. Don't edit the template in LaraPaper's editor: the next deploy overwrites it.

### 7. Start the collector

```sh
docker compose up -d
docker compose logs -f
```

At startup the log shows each screen's schedule, e.g. `screen media: every 15 minutes`, and after each run `screen media: pushed`. The logs never include URLs, tokens or UUIDs.

The collector runs only the screens that have a `<SCREEN>_WEBHOOK_UUID` in `.env`. At startup it logs every other screen once as `off`.

If a source is down, the screen keeps showing that section's last good data, marks it stale, and shows an error banner. That data lives in the `state` volume, so it survives restarts. If you bind-mount a folder there instead, make it writable by user ID 10001: the container does not run as root.

### Calendar: the phone side

The Calendar screen's events come from an iOS Shortcut, not from the collector.

1. Deploy it as in step 6 (`scripts/deploy calendar`).
2. Sign `screens/calendar/shortcut/Calendar Sync.shortcut` on a Mac, AirDrop it to the phone and run it once: it asks for the webhook and which calendars to show. Then add its automations. See [docs/calendar-sync.md](docs/calendar-sync.md). The phone must be able to reach LaraPaper.
3. Set the workday in the plugin's settings in LaraPaper (default 9:00 to 17:00). Free blocks are only shown inside it.

With `CALENDAR_WEBHOOK_UUID` set, the collector refreshes the screen every 15 minutes without touching the events, so Now and Next stay current between syncs. A deploy clears the stored events, so run the Shortcut once afterwards.

### Updating

```sh
docker compose pull && docker compose up -d
docker compose run --rm collector python scripts/deploy media   # and each other screen you run
```

Deploy every screen you run again after each update, in case its template changed (and run the Calendar Shortcut once afterwards). `latest` follows the main branch. Releases are also tagged by version (e.g. `:0.1`) for pinning.

## Development

Python 3.12 and [uv](https://docs.astral.sh/uv/):

```sh
uv sync --all-extras   # dev tools and every screen's extra
uv run pytest
uv run python -m collector --once                    # one tick against the services in .env
uv run python -m collector --once --screen f1        # one screen only
uv run scripts/deploy media                          # deploy a template from your clone
docker build -t trmnl-screens:dev . && scripts/check-image trmnl-screens:dev
```

### Previews and mock-ups

`uv run scripts/screenshots [screen …]` renders each screen's sample fixture on both devices into `docs/images/screens/`, the images in this README. It needs Firefox and an internet connection (for the TRMNL framework's CSS), but no container. Run it after changing a template or its sample fixture, and commit the new images with the change.

For a closer check, [trmnlp](https://github.com/usetrmnl/trmnlp) serves a screen's template with live reload. Each screen's `fixtures/` folder holds sample payloads; `scripts/preview-data <screen> [fixture.json]` loads one into a running trmnlp. For the Media screen, `python screens/media/fixtures/variants.py` first writes a set of variants to `fixtures/variants/`. See the [Media spec's testing section](docs/specs/media-screen.md#testing). trmnlp is Ruby, LaraPaper is PHP, and their Liquid engines differ in places, so check a new template on LaraPaper too.

### Adding a screen

A screen is a folder under `screens/` with a `src/` folder (its Liquid templates and `settings.yml`) and a `collector` package whose `__init__.py` defines `collect()`, which returns the payload for the screen's LaraPaper webhook. It can also set `INTERVAL_MINUTES`, its default schedule.

To run sooner than that for a while, such as during a live event, it can define `next_run_minutes(payload)`: after each successful push the collector passes it the payload just pushed, and it returns the minutes until the screen's next run, or `None` to keep the interval. An answer later than the interval doesn't delay the run, one under a minute counts as a minute, and anything that isn't a positive number, or an error in the function, keeps the interval and is logged.

A screen that runs once per item, like Bull or Bear? once per stock, takes an `instance` argument in `collect()`. Listing instances in `<SCREEN>_INSTANCES` runs the screen once for each, as `<screen>-<instance>`, with its own webhook and plugin.

The collector finds screens by folder name and imports only the enabled ones, so a screen that isn't enabled never loads. Every screen needs a layout for both the X and the OG ([ADR-0005](docs/adr/0005-one-template-per-screen-across-devices.md)).

If a screen needs Python packages that the others don't, list them in `pyproject.toml` as an optional extra named after the screen, then run `uv lock`:

```toml
[project.optional-dependencies]
weather = ["some-package>=1.0"]
```

Running from source, install it with `uv sync --extra weather`. The Docker image installs every screen's extra.

## Docs

- [CONTEXT.md](CONTEXT.md): glossary of the project's terms
- Specs: [What to Watch](docs/specs/media-screen.md) · [Game Time](docs/specs/game-time-screen.md) · [F1](docs/specs/f1-screen.md) · [How's It Outside?](docs/specs/hows-it-outside-screen.md) · [Where's My Stuff?](docs/specs/wheres-my-stuff-screen.md) · [Bull or Bear?](docs/specs/market-screens.md)
- [docs/calendar-sync.md](docs/calendar-sync.md): Calendar screen payload and Shortcut
- [docs/research/larapaper-deploy.md](docs/research/larapaper-deploy.md): how `scripts/deploy` talks to LaraPaper
- [docs/adr/](docs/adr/): architecture decisions

## Secrets

The repo is public, so tokens, webhook UUIDs, IPs and hostnames live only in an untracked `.env` ([ADR-0003](docs/adr/0003-public-repo-secrets-policy.md)). The image never contains `.env`, tests, fixtures or recorded responses: `.dockerignore` is an allowlist, and CI runs `scripts/check-image` on every build. When working on the repo, install the gitleaks pre-commit hook:

```sh
pre-commit install
```

## License

See [LICENSE](LICENSE).
