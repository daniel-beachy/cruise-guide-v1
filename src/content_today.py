"""The Today page: what happens each day, by the ship's clock, and what's good to do at each hour.

Each event is (time, exact?, text, link). Times are ship time on that day. Times that depend on the ship's position are
this guide's estimates, so exact is 0 and the page shows "about".
2 means about that time by the ship's clock, whatever the clock correction says. A link is a page anchor ("#pv-plans") or a place on the
ship map ("map:crow")."""

DAYS = [
    {"date": "2026-12-26", "utc": -8, "title": "San Diego", "sub": "Boarding, then sail away at 5 pm", "port": "sd",
     "events": [
         ("12:00", 1, "Boarding starts. Go at the time on your boarding pass.", "#sd-sail"),
         ("15:30", 1, "Check-in closes, 90 minutes before sailing", "#sd-sail"),
         ("17:00", 1, "Sail away at dusk, with the city lights coming on", "map:sundeck"),
         ("18:10", 0, "Islas Coronado, then the lights of Baja on the left", ""),
         ("20:14", 0, "Moonrise, after two dark hours", "#today-sky"),
         ("20:45", 0, "The lights of Ensenada on the left, about 30 miles off", "")],
     "note": "Clocks probably go forward an hour tonight. The daily program will say."},
    {"date": "2026-12-27", "utc": -7, "title": "At sea", "sub": "Down the Pacific side of Baja", "sea": 1,
     "events": [
         ("07:35", 0, "Sunrise. The first hours of light are best for whales.", "map:crow"),
         ("11:30", 0, "Isla Cedros, a mountainous island, on the left", ""),
         ("15:20", 0, "Level with Ojo de Liebre lagoon, the biggest gray-whale nursery", "#w-gray"),
         ("17:54", 0, "Sunset over open ocean", "map:sundeck"),
         ("18:48", 0, "Possible rocket launch from California, any time until 10:48 pm. Look low to the northwest. Backup is tomorrow at about 6:34 pm.", ""),
         ("22:17", 0, "Moonrise, after about three dark hours", "#today-sky")],
     "note": "The first full sea day is the busiest one for the gym, the Lido breakfast and card tables."},
    {"date": "2026-12-28", "utc": -7, "title": "At sea", "sub": "Tropic of Cancer and Land's End", "sea": 1,
     "events": [
         ("04:10", 0, "Magdalena Bay, while you sleep", ""),
         ("07:05", 0, "Sunrise", "map:crow"),
         ("09:50", 0, "Cross the Tropic of Cancer. You're in the tropics.", ""),
         ("13:50", 0, "Pass Land's End and the arch at Cabo, about 6 miles off on the left", "map:crow"),
         ("17:37", 0, "Sunset at the mouth of the Sea of Cortez", "map:sundeck"),
         ("22:52", 0, "Moonrise, after about four dark hours", "#today-sky")],
     "note": "Clocks probably go forward another hour tonight, ready for Puerto Vallarta. It's also Mexico's April Fools' Day."},
    {"date": "2026-12-29", "utc": -6, "title": "Puerto Vallarta", "sub": "In port 8 am to 5 pm, docked", "port": "pv",
     "events": [
         ("07:15", 0, "First light in Banderas Bay. Watch for humpbacks until docking.", "#w-humpback"),
         ("08:00", 1, "Docked at the marina, 3 miles north of the old town", "#pv-around"),
         ("15:45", 1, "Be back at the gate", ""),
         ("16:30", 1, "All aboard, normally", ""),
         ("17:00", 1, "Sail. Stay outside for whales until dark.", "map:sundeck"),
         ("18:32", 0, "Sunset as you pass the Marietas", "map:sundeck")],
     "note": "Clocks probably go back an hour tonight, so you get an extra hour in bed."},
    {"date": "2026-12-30", "utc": -7, "title": "Mazatlán", "sub": "In port 8 am to 5 pm, docked", "port": "mz",
     "events": [
         ("00:00", 0, "Pass the Islas Marías, a prison colony until 2019", ""),
         ("08:00", 1, "Docked in the commercial port. A free tram runs to the gate.", "#mz-around"),
         ("15:45", 1, "Be back at the gate", ""),
         ("16:30", 1, "All aboard, normally", ""),
         ("17:00", 1, "Sail", "map:sundeck"),
         ("17:37", 0, "Sunset leaving Mazatlán", "map:sundeck")],
     "note": "Stay in the historic center and on the Malecón as far as Route 503."},
    {"date": "2026-12-31", "utc": -7, "title": "Cabo San Lucas", "sub": "At anchor 7 am to 2 pm, then New Year's Eve", "port": "cb",
     "events": [
         ("07:00", 1, "Anchored off the arch. Small boats run you to the marina.", "#cb-around"),
         ("12:30", 1, "Join the line for the boat back", ""),
         ("13:30", 1, "Last boat, normally. The daily program has the real time.", ""),
         ("14:00", 1, "Sail past Land's End", "map:crow"),
         ("17:52", 0, "The last sunset of 2026", "map:sundeck"),
         ("18:10", 0, "Cross the Tropic of Cancer, going north", ""),
         ("23:30", 0, "Magdalena Bay on the right, in the dark", ""),
         ("24:00", 1, "Happy New Year", "#on-evening")],
     "note": "Tender lines build near the end. Leave yourself an hour."},
    {"date": "2027-01-01", "utc": -7, "title": "At sea", "sub": "New Year's Day, heading north", "sea": 1,
     "events": [
         ("07:15", 0, "Level with San Ignacio lagoon at first light. Last good whale morning.", "map:crow"),
         ("11:30", 0, "Level with Ojo de Liebre lagoon", "#w-gray"),
         ("15:15", 0, "Isla Cedros, on the right", ""),
         ("17:57", 0, "Last sunset at sea", "map:sundeck"),
         ("21:00", 2, "Bags out in the corridor tonight, unless you're carrying your own off", "#sd-home")],
     "note": "Clocks go back to San Diego time by tomorrow morning, probably tonight."},
    {"date": "2027-01-02", "utc": -8, "title": "San Diego", "sub": "Home at 7 am", "port": "sd",
     "events": [
         ("05:50", 0, "Islas Coronado and the lights of San Diego", ""),
         ("07:00", 1, "Arrive in San Diego", "#sd-home"),
         ("07:30", 0, "People carrying their own bags usually leave first. Everyone is normally off within two to four hours.", "#sd-home"),
         ("09:00", 1, "The Zoo opens", "#sd-zoo")],
     "note": ""},
]

# Before you sail: things that need a connection. Ticks are saved on the phone.
PREP = [
    ("checkin", "Check in with Holland America and save your boarding pass", ""),
    ("navigator", "Install the Navigator app and log in while you're online", "#pack"),
    ("home", "Add this guide to your home screen, open it, then try it in airplane mode", "#pack-home"),
    ("cabin", "Type in your cabin number once you have it", "#cabins"),
    ("plans", "Pick a plan for each port, or save a few ideas", "#pv-plans"),
    ("book", "Book any boat trip now. The good ones that fit the ship's hours go early.", "#pv-ideas"),
    ("maps", "Download offline maps and Spanish", "#pack-offline"),
    ("phone", "Check what your phone plan does in Mexico", ""),
    ("advisory", "Look at travel.state.gov one last time", "#mx-safety"),
    ("bag", "Pack a bag for boarding day: swimsuit, medicine, passport, charger", "#pack"),
]

# What's good at this hour. (when, from, to, heading, text, link). when: a date, "sea" (sea days), "out" (ashore),
# "aboard" (port day, before going ashore or after sailing), "eve" (any night on the ship). Earlier rows win.
NOW = [
    ("2026-12-26", 11, 15, "Eat away from the Lido", "Everyone goes there first. Pizza on Deck 10 opens at 11:30.", "map:deli"),
    ("2026-12-26", 11, 16, "Learn the ship", "Find your cabin, the Crow's Nest and the Dining Room on the map.", "map:ship"),
    ("2026-12-26", 11, 17, "Ask about football", "Guest Services will know which games they plan to show.", "map:guest"),
    ("2026-12-26", 16, 18, "Get outside for sailaway", "Sun Deck or the stern, with the city behind you.", "map:sundeck"),
    ("2026-12-26", 17, 22, "Try a specialty dinner tonight", "The first night is usually the quietest one.", "map:canaletto"),
    ("2026-12-27", 13, 18, "Watch the left side", "Gray whales are heading for the lagoons there.", "#w-gray"),
    ("2026-12-28", 13, 15, "Land's End on the left", "The arch is about 6 miles off, so bring binoculars.", "map:crow"),
    ("2026-12-28", 15, 21, "Look over tomorrow's plans", "Follow one and this page will keep you on time.", "#pv-plans"),
    ("2026-12-29", 6.5, 8, "Humpbacks in the bay", "From first light, about 7:15, until docking. Promenade, either side.", "#w-humpback"),
    ("2026-12-29", 17, 19, "One more look for whales", "The ship crosses Banderas Bay again before dark.", "map:sundeck"),
    ("2026-12-29", 18, 24, "Look over Mazatlán", "Pick a plan tonight. Clocks go back an hour.", "#mz-plans"),
    ("2026-12-30", 17, 22, "Fiesta Bowl tonight", "Utah and Miami at 5:30 pm on TNT, if the ship shows it.", "#on-football"),
    ("2026-12-30", 18, 24, "Look over Cabo", "It's a short day with small boats, so decide tonight.", "#cb-plans"),
    ("2026-12-31", 14, 16, "Stay out for the sail past the arch", "Whales are often about in the first hour.", "map:crow"),
    ("2026-12-31", 14, 24, "Tonight's plan", "Where to be at midnight, and what to wear.", "#on-evening"),
    ("2026-12-31", 17, 20, "Eat early", "Then the late evening is free.", "map:dining2"),
    ("2026-12-31", 21, 24, "Party or view?", "Countdown by the Lido Pool, or the calmer Crow's Nest.", "map:lidopool"),
    ("2027-01-01", 6, 10, "Last whale morning", "The lagoons are to the right on the way north.", "map:crow"),
    ("2027-01-01", 9, 22, "Three playoff games today", "From 10 am, or 9 if the clocks already went back. Try your cabin TV first.", "#on-football"),
    ("2027-01-01", 16, 22, "Check your account and pack", "It's in the Navigator app. Better tonight than in tomorrow's line.", "map:guest"),
    ("2027-01-02", 5, 12, "Getting off", "What happens this morning, and when.", "#sd-home"),
    ("2027-01-02", 7, 16, "A day in San Diego", "The Zoo, La Jolla or the harbor.", "#sd-home"),
    ("out", 0, 11, "Pick a plan to follow", "Timed, with the way back built in.", "plans"),
    ("out", 0, 14, "Ideas near you", "Filter by beach, food, views and more.", "ideas"),
    ("out", 10, 15, "Where to eat", "Dishes to order, and places that do them well.", "food"),
    ("out", 0, 24, "Taxi fares and the way back", "What a ride should cost.", "around"),
    ("aboard", 5, 9, "Breakfast before you go", "The Lido is quicker than the Dining Room.", "map:lidomarket"),
    ("aboard", 5, 9, "Today's plans", "Look once more before you go ashore.", "plans"),
    ("aboard", 15, 18, "A late lunch", "Burgers at Dive-In, or snacks at the Dutch café.", "map:divein"),
    ("aboard", 16, 19, "Sail away outside", "Sun Deck, or the stern for the wake.", "map:sundeck"),
    ("sea", 5, 8, "First light in the Crow's Nest", "Coffee, and the best view on the ship.", "map:crow"),
    ("sea", 6, 10, "Walk the Promenade", "Three laps is about a mile. Look for blows as you go.", "#on-whales"),
    ("sea", 7, 10, "A calmer breakfast", "The Dining Room, while the Lido is busy.", "map:dining2"),
    ("sea", 9, 12, "Claim a card table", "The Game Room fills by mid-morning.", "map:gameroom"),
    ("sea", 9, 16, "Pickleball", "Free, with paddles to borrow and lessons most sea days.", "map:court"),
    ("sea", 11, 14, "Lunch at the Dutch café", "Pancakes and pea soup, included.", "map:grand"),
    ("sea", 12, 16, "Swim in any weather", "The Lido roof closes when it's cool.", "map:lidopool"),
    ("sea", 13, 17, "Trivia warm-up", "Practice here. Team trivia is often at 4 pm by the pianos.", "#play"),
    ("sea", 14, 16, "Afternoon tea", "Around 3 pm in the Dining Room, included.", "map:dining2"),
    ("sea", 16, 18, "Bitterballen", "At the Dutch café from 4:30 pm.", "map:grand"),
    ("sea", 16, 18, "Sunset from the Sun Deck", "Watch the last sliver for a green flash.", "map:sundeck"),
    ("eve", 19, 22, "Tonight's show", "Often at 7:30 and 9 pm. Check the app.", "map:stage"),
    ("eve", 19, 23, "Look at the stars", "See when it's darkest tonight.", "#today-sky"),
    ("eve", 20, 24, "Live music on Deck 2", "Blues, rock and pianos, a few steps apart.", "map:bbking"),
    ("eve", 21, 24, "Late pizza", "Made to order until midnight, included.", "map:deli"),
    ("eve", 0, 5, "Can't sleep?", "Room service, or a look at the stars.", "#today-sky"),
]

# Sunrise and sunset at the ship's estimated position, ship time (computed with ephem).
SUN = {"2026-12-26": ["6:49 am", "4:52 pm"], "2026-12-27": ["7:36 am", "5:54 pm"], "2026-12-28": ["7:07 am", "5:37 pm"], "2026-12-29": ["7:36 am", "6:32 pm"],
       "2026-12-30": ["6:45 am", "5:37 pm"], "2026-12-31": ["7:00 am", "5:52 pm"], "2027-01-01": ["7:22 am", "5:57 pm"], "2027-01-02": ["6:51 am", "4:54 pm"]}

# Written from data/forecast.json by hand: rewrite when the forecast is fetched again.
OUTLOOK = [
    "All three Mexican ports look dry and warm, 81 to 85°F, with rain chances under 5%.",
    "The first night and Dec 27 are breezy, with 6 to 8 foot waves from behind, the easier way to take them. Dec 28 is calmer.",
    "The trip home is likely the bumpier part. By the evening of Jan 1, waves could reach 9 to 13 feet from ahead. If you get seasick, keep something for it handy.",
    "Cabo needs small boats to get ashore. A 5 to 9 foot swell is forecast offshore on Dec 31. The bay faces away from it, but rides can be slow, and captains do sometimes skip Cabo.",
    "The sea is far warmer than usual: about 70°F at La Jolla, where 59 is normal, and 84°F at Puerto Vallarta, where 78 is.",
    "San Diego gets its rain while you're gone. Jan 2 has about a 1 in 6 chance.",
    "Evenings on deck are windy even when it's warm. A light jacket earns its place.",
]
