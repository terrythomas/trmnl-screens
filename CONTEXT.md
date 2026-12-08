# TRMNL Screens

Custom e-ink dashboard screens for TRMNL devices, served by a self-hosted LaraPaper server on a home network. Each screen pairs a template with a collector that gathers its data from home services.

## Platform

**Screen**:
One self-contained dashboard design: a template plus whatever feeds it data (a collector, or a calendar sync), e.g. the Media screen or the Calendar screen.
_Avoid_: Plugin (LaraPaper's term for the installed form of a screen), recipe, dashboard

**Collector**:
The process that gathers a screen's data from its sources and pushes it to LaraPaper on a schedule.
_Avoid_: Fetcher, poller, backend

**Source**:
A service a collector reads from (Plex, Sonarr, Radarr, TMDB, Parcel).
_Avoid_: Integration, provider

**Calendar sync**:
The phone pushing the day's events to the Calendar screen. Unlike a collector, it runs on the phone, not in this repo.
_Avoid_: Collector, companion

**Device**:
A physical TRMNL display: the **X** (large, 16 grays) or the **OG** (small, 1–2 bit). Every screen supports both. Each screen still picks its primary device, the one its design starts from; the Media screen targets the X, the Calendar, How's It Outside?, Bull or Bear?, Cha-Ching! and Payday screens the OG.

## Media screen

**Section**:
One of the content groups on the Media screen: Continue Watching, Airing, In Theaters, Streaming. A section with no items is removed entirely.

**Continue Watching**:
The items Plex's home-screen "Continue Watching" row holds for the configured account on the configured Plex server: in-progress items, next-up episodes, and newly available season premieres. Shown first on the screen, grouped by item state.
_Avoid_: On Deck, queue, playlist

**Item state**:
Where a Continue Watching item stands for the viewer. One of **New**, **In progress** or **Next**, shown in that order.

**New**:
An unstarted item that brings something new to the viewer: an unstarted movie, a show the viewer has never watched, or the first episode of a season of a show the viewer has not watched for 30 days or more.
_Avoid_: Unwatched, fresh

**In progress**:
An item the viewer has started and not finished. Shown with how much time is left.
_Avoid_: Partially watched, resume

**Next**:
Any other unstarted episode: the next episode of a show the viewer is watching, including the first episode of the following season when binge-watching.
_Avoid_: Up next, on deck

**Neglect order**:
Least-recently watched first, so the item left untouched the longest comes first. Applied within each item state, not across the whole of Continue Watching.

**Airing**:
Episodes of monitored Sonarr series whose air time falls within the airing window.
_Avoid_: Today's episodes, calendar

**Airing window**:
The 24-hour span from 12 hours before to 12 hours after the moment the collector runs.

**Also waiting**:
The Continue Watching items beyond the first six, listed as text below the posters.

**Milestone**:
An Airing row that opens or closes something: a series premiere, season premiere, midseason finale, season finale or series finale. A row that delivers a whole season at once, from its first episode to its finale, is an **entire season** instead.
_Avoid_: Special, event

**Grabbed**:
Whether the file for an episode or movie is already on the server.
_Avoid_: Downloaded, available, hasFile

**In Theaters**:
Monitored, not-grabbed Radarr movies that are in their **theater run** in the **release country**.
_Avoid_: Releasing today, upcoming movies, now playing

**Release country**:
The country whose release dates count for In Theaters (`RELEASE_COUNTRY`, default `US`). Radarr's own theatrical date is the earliest in any country, so the release country's dates come from TMDB.

**Wide release**:
The release country's "Theatrical" date on TMDB. Shown without a badge.
_Avoid_: Theatrical release, opening

**Limited release**:
A "Theatrical (limited)" date that comes before the wide release by at most 7 days, such as an early IMAX run. Other limited dates (re-releases, one-off screenings) are ignored. Shown with a "limited" badge and TMDB's note, until the wide release.

**Theater run**:
From the limited release (or the wide release when there is none) through the end of the Sunday on or after the wide release, in local time. A movie with no wide release in the release country has no run.
_Avoid_: Opening weekend, window

**Streaming**:
Monitored Radarr movies with a digital release today that aren't grabbed yet. Shown for that day only. Physical releases are ignored.
_Avoid_: Digital, releasing today, VOD

## Calendar screen

**Calendar**:
One of the calendars chosen for the calendar sync, e.g. work or personal. Every event shows which calendar it belongs to.

**Agenda**:
The events left today: anything not yet over, through midnight. Declined events are never shown. When no timed events are left, the Calendar screen leaves the playlist, unless the last calendar sync was before today.
_Avoid_: Schedule, timeline

**Now**:
The event in progress, shown as the hero. With none, the hero counts down to Next instead: time until the next meeting, then "starts in" for the last 15 minutes. An event hands the hero to Next 5 minutes before it ends.
_Avoid_: Current meeting

**Next**:
The first event starting after Now.
_Avoid_: Up next, upcoming

**Later**:
The agenda after Next, on one line, in the focus view.

**Focus view**:
The Calendar screen's layout on the X for a light day: Now and Next at full width, then Later. Used when the agenda would fill less than half its column; busier days keep the two columns.

**Reply**:
Your answer to an invitation. **Pending** (not answered yet) gets a prominent badge, **tentative** a light "maybe" mark, accepted none. Declined events are hidden. Events without attendees have no reply.
_Avoid_: RSVP, response, status

**All-day event**:
An event with no start time. Shown on one line above the agenda; never counted for conflicts or free blocks.

**Conflict**:
Two or more events, from any calendars, that overlap by any amount. Events awaiting a reply count; declined and all-day events do not.
_Avoid_: Clash, double-booking

**Workday**:
The hours free blocks are found in, 9:00 to 17:00 by default; both ends are plugin settings.

**Free block**:
A gap of more than 30 minutes with no events, between now and the end of the workday.
_Avoid_: Free time, gap, availability

## Game Time screen

**Followed team**:
A team the screen tracks, chosen in the collector's settings. Only games involving a followed team are shown.
_Avoid_: Favorite team, my team

**Game window**:
Today and tomorrow, each from midnight to midnight in local time. A game belongs to the day it starts. The screen shows a Today section and a Tomorrow section, hides whichever is empty, and leaves the playlist when both are. A game that starts before midnight and is still live after it stays in Today.
_Avoid_: Lookahead, range

**Game row**:
One game on the screen: the followed team first, then "vs" (home) or "@" (away) and the opponent, with the start time and channels. When two followed teams meet, the game gets one row, away team "@" home team.
_Avoid_: Matchup, card, fixture

**Featured game**:
A game shown large at the top of the screen on a quiet day (four games or fewer). One or two of today's games are featured: all of them if there are only one or two, otherwise the live ones, otherwise the next to start. A game tomorrow is never featured. On busier days every game is a game row.
_Avoid_: Hero, spotlight game

**Live**:
A game that has started and is not yet final. It stays on the screen with its score and current period (quarter, half, inning, period, overtime) until the league calls it final; there is no assumed end time.
_Avoid_: In progress, ongoing

**Final**:
A game the league has called finished. Today's finals stay in the Today section with the final score.
_Avoid_: Completed, result

**Postponed**:
A game in the game window that will not be played as scheduled. It stays in its section, marked postponed, with no channels.
_Avoid_: Cancelled, delayed, rained out

**Channel**:
Anything a game can be watched on: a TV network, a streaming service or an out-of-market package. A game shows its local channels, or national channels when it has no local ones, plus any streaming; the opponent's local channels and out-of-market packages appear only when nothing else would.
_Avoid_: Broadcast, network, station

**Local channel**:
A followed team's own channel, whichever side of the game the team is on. The other team's own channel is the opponent's local channel.
_Avoid_: Regional, home channel

**Out-of-market package**:
A subscription that carries games outside a team's own market and blacks them out inside it, such as NBA League Pass or MLB.TV. Never counted as streaming.
_Avoid_: Streaming, league pass

**Unknown channel**:
A channel the screen doesn't recognise. Shown by name, and recorded once so it can be added later. A channel the screen knows but deliberately shows as text (one with no usable icon) is not unknown.
_Avoid_: Missing logo

## F1 screen

**Grand Prix**:
One round of the Formula 1 championship and its weekend of sessions. The F1 screen shows one at a time: the one with a session starting that day. Pre-season testing is not a Grand Prix.
_Avoid_: Race weekend, event, round

**Session**:
One timed part of a Grand Prix: Practice 1–3, Sprint Qualifying, the Sprint, Qualifying or the Race. A conventional weekend has three practices; a sprint weekend has one practice plus Sprint Qualifying and the Sprint.
_Avoid_: Event, run

**Session end**:
A session's start plus a fixed length: 1 hour for every session except the race, which gets 2. Delays and red flags are ignored.

**Over**:
A session whose session end has passed. Over sessions stay on the schedule, struck through.
_Avoid_: Finished, completed, done

**Next session**:
The first session of the shown Grand Prix that is not over. There is none after the race.
_Avoid_: Up next, current session

**Session day**:
A local date on which at least one session starts. The F1 screen is in the playlist only on session days, for the whole day.
_Avoid_: Race week, race weekend

**Circuit outline**:
The line drawing of the track the shown Grand Prix runs on, turned by up to 90° when that draws it noticeably larger. Each device turns it on its own, so the X and the OG can show the same track at different angles.
_Avoid_: Track map, layout

**North arrow**:
The "N" and arrow beside the circuit outline, pointing to north. Shown on every Grand Prix, whether or not the outline is turned.
_Avoid_: Compass

**Spoiler**:
Anything that could reveal how a session went: results, positions, the grid, standings or live status. The F1 screen never shows one, because the household often watches delayed. Weather is not a spoiler, even for a session that is over.

**Track weather**:
The weather at the circuit, from the hourly forecast: the conditions now in the weather box, and each session's at the hour it starts. For a session that is over it is the weather it had; for the rest, the forecast.
_Avoid_: Forecast (it covers past hours too), local weather (that is How's It Outside?)

**Weather box**:
The current track weather beside the name block: the circuit's local time ("Now 2:15 PM local"), a conditions icon and the temperature. It sits right of the name block or under it, whichever slot lets the circuit outline be drawn larger on that device.
_Avoid_: Weather widget, current conditions

## Where's My Stuff? screen

**Where's My Stuff?**:
The screen showing what's on its way, as tracked in the Parcel app. Named for the question it answers, like the other screens' action-driven names.
_Avoid_: Parcels screen, package tracker

**Delivery**:
One tracked item in Parcel: a description, a carrier, a tracking number and its tracking history. A shipment split across tracking numbers is several deliveries.
_Avoid_: Package, parcel, shipment, order

**Status**:
Where a delivery stands, simplified from Parcel's own codes into one of: **Stuck**, **Delivered**, **Ready for pickup**, **Out for delivery**, **On the way** or **Not shipped yet**.
_Avoid_: State, stage, progress

**Stuck**:
A delivery that needs you to investigate: Parcel has frozen it, a delivery attempt failed, or the carrier reports an exception. Its ticket says which: "No update since Oct 24", "Missed delivery · Today" or "Carrier problem · Today". The only status shown with its tracking number, and its tab leads with a yield sign.
_Avoid_: Frozen, lost, exception, problem

**Not shipped yet**:
A delivery the carrier hasn't started moving: a label exists but the carrier doesn't have the item, or the carrier doesn't recognise the tracking number yet.
_Avoid_: Pending, info received, not found

**Delivered**:
A delivery the carrier reports as handed over. It stays on the screen until it is deleted in Parcel. Its ticket shows the delivery time, since its tab already says Delivered.
_Avoid_: Completed, arrived, done

**Headline**:
The line above the tickets that answers the screen's question in counts, in action order: each of Stuck, Out for delivery, Delivered and Ready for pickup ("to pick up") by name, then On the way and Not shipped yet together as "coming", e.g. "1 out for delivery · 1 delivered · 1 coming". Every group with deliveries is named, so there are at most five counts and none is hidden.
_Avoid_: Title, summary, banner

**Late**:
An Out for delivery, On the way or Not shipped yet delivery whose expected day has passed, such as yesterday's Out for delivery still shown while Parcel is down. Shown as "Late · was Mon" and ordered as if it were due today.
_Avoid_: Overdue, delayed

**Action order**:
The order deliveries are shown in, by what you'd do next: Stuck, Out for delivery, Delivered, Ready for pickup, On the way, Not shipped yet. Within a status, soonest expected first; no estimate goes last. The screen shows at most eight tickets (seven on the X while the error banner is up). The rest are counted in a "+N more" footer; because of action order, the furthest-out On the way and Not shipped yet deliveries go first, and another status is only hidden when more deliveries than that need you. With no deliveries left to show, the screen leaves the playlist.
_Avoid_: Priority, sort order

## How's It Outside? screen

**How's It Outside?**:
The screen answering how to head out: current conditions, what to bring, and the outlook ahead. Stays in the playlist around the clock.
_Avoid_: Weather screen, forecast

**Outlook**:
The span of time How's It Outside? forecasts: a **Day outlook** from 06:00 to 10:00, a **Rolling outlook** at every other time. The two meet at 10:00.
_Avoid_: Forecast window, horizon, range

**Day outlook**:
From now until 22:00 today, so the morning look covers the whole day ahead.

**Rolling outlook**:
From now until 12 hours from now.

**Alert**:
A National Weather Service watch, warning or advisory for the location that is in effect now or starts within 24 hours. Any severity counts. Each is shown as its own card across the top, naming the alert and when it ends or starts ("Tornado Warning until 4:15pm", "Flood Watch from 6pm"). Alerts in effect come first, as solid cards; alerts starting later follow as outlined cards. At most three cards show; the last counts the rest ("+1 more"). With no alerts there are no cards.
_Avoid_: Warning (one kind of alert), notice

**Verdict**:
A direct answer to "what do I bring?": a jacket grade, **Umbrella** and **Sunscreen**. Only a verdict that asks you to bring something is shown, large beside the current conditions with its reason under it ("Feels 39° at 10pm"); "no jacket", "no umbrella" and "no sunscreen" are never shown, so with nothing to bring the conditions fill the space. Verdicts read the **Heading-out window**, not the outlook: the jacket and umbrella look at its waking hours and the current hour; sunscreen at the whole window.
_Avoid_: Recommendation, advice, tip

**Heading-out window**:
The current hour through 6 hours from now: the hours the verdicts read, so they answer for heading out soon and not for the rest of the day.
_Avoid_: Outlook (that is the timeline's span)

**Waking hours**:
06:00 to 22:00. The jacket and umbrella verdicts look only at the waking hours of the heading-out window, plus the current hour, which always counts.

**Jacket grade**:
How much to wear against the cold, set by the coldest feels-like temperature the jacket verdict reads in the heading-out window: no jacket (65°F or above), light jacket (50–64°F), heavy jacket (35–49°F), heavy jacket with hat and gloves (below 35°F). Each step has its own icon.
_Avoid_: Layer, coat level

**Umbrella**:
The verdict when it will probably rain or snow: some hour the umbrella verdict reads in the heading-out window has a precipitation chance of 50% or more. When that hour is snow, the verdict reads **Snow** with a snow icon instead.
_Avoid_: Rain gear

**Sunscreen**:
The verdict when the UV index reaches 3 or more at any hour of the heading-out window. Shown with the current UV, and the peak when it is higher, e.g. "UV 2 now · peaks 5 at 1pm".

**Air quality**:
The US EPA AQI as a number with a mark for its level instead of a word: a check for Good (up to 50), a yield sign for Moderate (51–100), and a siren on black from "Unhealthy for sensitive groups" (101) up.
_Avoid_: Pollution, smog

**Pollen level**:
Tree, grass and weed pollen, each on Google's 0–5 index shown as a word. Only types above None are shown. The tree pollen highest that day is also named when tree pollen is above none. With no pollen at all, or only a previous day's, pollen is left off the screen entirely.
_Avoid_: Pollen count (a grain count, which this is not), allergy index

## Bull or Bear? screen

**Bull or Bear?**:
The screen showing one stock, and only when it has made a big move, it is the stock's earnings day, or it is a pay date. Each stock is its own screen. Named for the question it answers at a glance: up or down?
_Avoid_: Stock screen, ticker, stock tracker


**Trading day**:
A day the New York Stock Exchange holds a session. Weekends and market holidays are not trading days; early-close days are.
_Avoid_: Market day, business day, weekday

**Volatility**:
How much a stock's price typically moves, measured from its own daily closes over the past year. A stock that often swings 3% has higher volatility than one that rarely moves 1%.
_Avoid_: Risk, beta

**Big move**:
A price change larger than a multiple of the stock's own volatility for that span, up or down: 1.5× for the day (including after hours) and 3× over 30 days, each adjustable per stock. Big for one stock can be ordinary for another; there is no fixed percentage. The one-year change is shown for context but never makes a big move.
_Avoid_: Significant move, swing, spike

**After hours**:
Trading from the 16:00 close to 20:00 ET. Its move is measured against that day's close and counts toward the day's big move. Pre-market trading is ignored.
_Avoid_: Extended hours, post-market

**Earnings day**:
A trading day on which the company reports its quarterly results. The stock is shown that day whether or not it has made a big move.
_Avoid_: Earnings call, disclosure day

**Pay date**:
The day a dividend's cash is paid to shareholders. A pay date shows the stock even without a big move; a dividend whose pay date is still ahead is shown as information but does not show the stock by itself.
_Avoid_: Dividend date, payout day, ex-dividend date (the earlier day the price drops by the dividend)

**Market window**:
09:30 to 20:00 ET on a trading day: the regular session plus after hours. A stock is shown only inside the market window, and only on a big move, an earnings day or a pay date.
_Avoid_: Market hours, trading hours

## Cha-Ching! screen

**Cha-Ching!**:
The screen showing how one account did, and only inside the market window on a big move. Dividends count inside its moves but are never called out on it; they have their own screen, Payday. Each account is its own screen. Named for the question behind it: how much did I make today? Never shows dollar values.
_Avoid_: Portfolio screen, account dashboard

**Account**:
One brokerage account, shown on its own Cha-Ching! screen under a nickname. Accounts are kept separate because they serve different purposes.
_Avoid_: Portfolio (all accounts together), brokerage

**Holdings**:
The stocks and funds an account owns today, with their share counts. An account's move is how its holdings would have moved over the span, so deposits and withdrawals never look like gains or losses.
_Avoid_: Positions, portfolio

**Total return**:
A change in value that counts dividends as well as price. Cha-Ching! measures in total return; Bull or Bear? shows plain price change, as stock quotes do.
_Avoid_: Performance, yield

**Top contributors**:
The two or three holdings that did the most to the account's move (shares × price change), pushing the same way as the move. Listed under "Behind the drop" or "Behind the gain".
_Avoid_: Top movers, biggest movers (those are the largest % changes, which is not the same), leaders

**Balance-only account**:
An account whose holdings can't be read, only its balance. Its move is measured from balances recorded over time, so deposits, withdrawals and trades do count as moves; the 30-day move needs 30 days of recorded balances first.
_Avoid_: Manual account

## Payday screen

**Payday**:
The screen showing one account's dividends, and only inside the market window on a day a dividend is paid into it. Lists the dividends paid today and those coming in the next 7 days, and a year of monthly dividend income. Never shows dollar totals.
_Avoid_: Dividend screen, income screen

**Dividend payment**:
Cash from a dividend landing in an account, on its pay date. Shown per holding with its amount per share and its yield.
_Avoid_: Payout, distribution, income

**Upcoming dividend**:
A declared dividend for a holding whose pay date falls in the next 7 days.
_Avoid_: Expected dividend, scheduled payout

**Yield**:
A holding's yearly dividends as a percentage of its current price, e.g. 5.6%. Says how generous a dividend is without saying how much is held.
_Avoid_: Return, total return

**Dividend rhythm**:
Twelve monthly bars of an account's dividend income, drawn without amounts, so the months that pay more stand out but no sum is shown.
_Avoid_: Income chart, dividend history

## Health

**Stale**:
A section showing its last good data because its source failed on the most recent collector run.

**Error banner**:
The on-screen notice that names a failing source and since when; the only alerting channel for collector failures.
