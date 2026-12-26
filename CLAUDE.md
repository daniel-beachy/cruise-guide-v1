# Koningsdam cruise guide: instructions for agents

An offline, phone-first guide for the Holland America **ms Koningsdam** "7-Day Mexican Riviera
Holiday", **Dec 26, 2026 – Jan 2, 2027**, San Diego round trip (Puerto Vallarta Dec 29, Mazatlán
Dec 30, Cabo San Lucas Dec 31). It's for a group of six: Daniel & Taylor, Taylor's parents, and
Tyson & Malea.

Live at **https://daniel-beachy.github.io/cruise-guide-v1/** via GitHub Pages from
`main` / `docs/`. It has **no "More projects" link** (Daniel's call). The repo and site are public, so nothing
personal goes in the source: cabin numbers are typed in on each phone and saved in localStorage.

## How it's built

`src/build.py` generates everything from the content files. No framework.

| What | Where |
| --- | --- |
| Route calls and points of interest, ship specs and facts, Holland America facts, cabin-card labels, site URL | `src/content_trip.py` |
| Today page: each day's timeline, "good right now" rules, before-you-sail list, sun times, written outlook | `src/content_today.py` |
| The ship's own program for Dec 26 – Jan 1, read from a Navigator screen recording (Activities page; saved picks are keyed by date, start, title and place, so don't reword rows) | `src/content_activities.py` |
| Life on board (first afternoon, night before a port, sea days, evenings, New Year's Eve, costs, good to know) and football kickoffs | `src/content_onboard.py` |
| Whales and Stars pages: how-to, day-by-day and night-by-night cards (`app.js` opens today's), where to stand, what's unconfirmed | `src/content_watch.py` |
| Weather, waves and sea temperature along the route (fetched by `scripts/forecast.py`) | `data/forecast.json` |
| Ship map: hulls, rooms, corridors, stairs, elevators of every deck, drawn for this guide (units of 0.4 m, bow at the top) | `src/ship_plan.py`, cabins in `data/ship-cabins.json` |
| Ship map: what each place is, hours, prices, search answers, quick picks | `src/content_ship.py` |
| Ship map: data for the page; the map itself (canvas, search, directions, 3D view) | `src/ship_build.py`, `src/ship.js` |
| Ports (overview, stats, facts, history, getting around, snorkeling, food, phrases, safety), Zoo, Mexico briefing incl. advisory | `src/content_ports.py` |
| Port day plans, ideas, food, fares, what to skip | `src/content_ideas.py` |
| Port-day "vibes" (loose plans), San Diego embark/disembark, night-sky targets and tips | `src/content_vibes.py` |
| Wildlife, base trivia, packing list, downloads, small games | `src/content_play.py` |
| Extra trivia (no scoring, options shuffle in the app) | `src/content_trivia.py` |
| Card-game rules | `src/content_cards.py` |
| Night-sky computation (needs `ephem`) | `src/sky.py` |
| SVG charts, maps and diagrams | `src/build_svg.py` |
| Page script / styles | `src/app.js`, `src/styles.css` |
| Projected coastline + route data (generated once by `scripts/maps.mjs`) | `data/build-maps.json` |
| Wildlife photos (Wikimedia Commons; credits in `PHOTO_CREDITS` in `build.py`) | `photos/` |
| Pacific–North America plate boundary for the Sea of Cortez animation (Bird 2003, ODC-By; the credit is in the colophon). The animation is in `app.js`: Baja turned about the NUVEL-1A pole | `data/plate-boundary.json` |
| Embedded fonts (OFL) | `fonts/` |

```bash
pip install ephem pillow            # once
python3 src/build.py                # writes docs/ (the Pages site) and dist/ (single-file copies)
```

The first tab is **Today** (view id `trip`). Its card, "Up next" and "Good right now" follow the phone's clock and
the voyage model in `app.js` (`stateAt`); every clock label carries `data-t` (UTC ms) and `data-d` (day), so the
"clock on board different?" buttons can shift sea days by an hour. Today, Ship and each port have sub-tabs
(`.subnav` + `.ptab`), all shown at once without JavaScript. Kickoffs are written in Eastern and converted.

Refresh the forecast with `python3 scripts/forecast.py` (about a minute or two), then rewrite `OUTLOOK` in
`content_today.py` to match, and rebuild.

Kept on each phone under `kdg:` in localStorage: `cabins`, `plans`, `ideas`, `prep`, `packed2`, `spotted`, `clock`, `acts`.

`VERSION_DATE` in `build.py` shows at the bottom of the Pack page, so a phone can be checked. Change it with every update.

`docs/sw.js` gets a cache name derived from the page's hash, so phones pick up a new version the
next time they open the guide online.

The official deck-plan PDFs live in `TMP_PDFs/` (gitignored). They are Holland America's: check the drawing
against them, but never commit them or copy their artwork. `ship_build.py` prints one expected warning:
Deck A's midship tender platform is reached only by the midship elevators.

## Checks before pushing

```bash
pip install playwright              # if not present; uses an installed Chromium
CHROME_PATH=/path/to/chrome python3 scripts/functest.py        # slider, power lab, ticks, ship map and directions, trivia, offline reload; PORT=8792 if 8765 is taken
CHROME_PATH=/path/to/chrome python3 scripts/shoot.py "trip" "ports-mz" "play@#quiz"  # phone-width screenshots, light + dark
```

Look at the screenshots. The page must not scroll sideways at 390 px, and `errors: []` must be clean.

## Deploy

```bash
git add -A && git commit -m "<what changed>"
git push origin main                # Pages rebuilds from docs/ in a minute or two
```

Then open https://daniel-beachy.github.io/cruise-guide-v1/ and confirm the change is live.

## Content rules (from Daniel)

- **Keep it short** (Dec 21, 2026): facts, times, maps and plans, not advice. No paragraphs on things people already know,
  such as where to watch football. Safety notes stay, kept brief.
- Each port's first plan is an easy beach day for a group that stays together; then the most interesting sights.
- Write for anyone in the group. No "your family"/"the adventurous four" splits; port days use 2–3
  **vibes** (Easy, Active, Chill, etc.) with loose ideas, nothing presented as booked.
- No animal-welfare editorializing; captive encounters and horseback rides are fine to list.
- Trivia has **no scoring, scoreboard or answer key**. Heading is just "Trivia".
- Keep the "One fact at a time" shuffle.
- Mazatlán ideas stay inside the U.S. advisory's cruise-visitor zone (historic center + Malecón to
  Route 503), and the guide explains why Sinaloa is Level 4.
- Facts must be checked. Mark estimates as estimates.

## Pre-cruise fact check (Dec 23, 2026 scheduled run)

Re-verify and update, then rebuild, test and push:
- U.S. travel advisory for Mexico, Sinaloa, Jalisco, Baja California Sur; recent incidents in
  Mazatlán and Puerto Vallarta (`content_ports.py` safety lists and `MEXICO["advisory"]`).
- Port changes, closures or restrictions (e.g. Marietas Hidden Beach days, El Faro, tenders).
- Holland America notices for the Dec 26 sailing; Wi-Fi isn't used by the group, so skip it.
- San Diego Zoo hours, prices, parking and panda status (`ZOO` in `content_ports.py`).
- Weather: run `scripts/forecast.py`, then update `OUTLOOK` in `content_today.py`.
- Football and activities: add an Activities section with every CFP game and any Broncos or
  Seahawks game in ship time, plus prioritized Navigator app activities from screenshots Daniel
  drops in `navigator/` (gitignored, never committed). A local Claude Code scheduled task,
  `cruise-guide-pre-cruise-update`, runs this whole list at 8 am on Dec 23.
