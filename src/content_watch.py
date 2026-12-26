"""How to watch for whales and stars from the ship, day by day and night by night.

Written Dec 24, 2026 for two first-timers with binoculars, so this part is allowed to be longer than the rest.
Times are ship time. Distances, sides and star positions are calculated for the guide's estimated track (src/sky.py and
ephem), so the page calls them estimates. Whale habits come from the National Park Service (Cabrillo, Point Reyes), NOAA
Stellwagen Bank and ORCA. No naturalist, talk, meeting place or dark deck could be confirmed for this sailing: keep saying so
unless that changes.
Rows are (heading, text, place on the ship map or "")."""

# ---------------------------------------------------------------- whales
WHALE_DO = [
    "Best chances: Dec 28 from 1:30 to 4 pm, Dec 29 from 7:15 to 8 am and 5 to 6:45 pm, and Dec 31 from 2 to 4 pm.",
    "Stand outside on the Deck 3 Promenade, on the side listed for that day.",
    "Scan with your eyes, not the binoculars. Look for a puff of white mist that hangs for a few seconds, then fades.",
    "Keep your eyes on that spot and lift the binoculars to them. Expect another blow within a minute.",
    "Give it 30 to 45 minutes. Most of whale watching is looking at empty water.",
]

# date, title, best line, conditions, [(time, side, text)]
WHALE_DAYS = [
    ("2026-12-27", "Down the coast of Baja", "Best 11 am to 5 pm, left side", "Fair chance of gray whales, good chance of dolphins",
     [("7:35–10 am", "Either side", "The coast is 35 miles away or more. Dolphins are likelier than whales, and they often race in to ride the waves the ship makes."),
      ("11 am–12:30", "Left", "Isla Cedros is 3 to 9 miles off, the closest land all day."),
      ("1–5 pm", "Left", "The coast is 12 to 17 miles off and the sun is behind you, so blows show up white. Grays are swimming south to the lagoons, mostly closer to land than the ship.")],
     "Swells of 6 to 8 feet from behind, but the wind should drop by midday, which helps."),
    ("2026-12-28", "Past Land's End", "Best 1:30 to 4 pm, left side", "Good chance of humpbacks",
     [("8–11 am", "Left", "The coast is 25 to 30 miles off, and the sun is nearly straight ahead. Look to the side, away from the glare."),
      ("1:30–4 pm", "Left", "The coast comes within 6 to 8 miles, and the arch at Cabo passes at about 2:50. Humpbacks gather off this corner."),
      ("4 pm–sunset", "Either side", "Open water at the mouth of the Sea of Cortez. Watch for big, splashy groups of dolphins, and tall, thin blows from fin whales.")],
     "The calmest sea day in the forecast. These times are for the ship's clock after its second hour forward."),
    ("2026-12-29", "Banderas Bay, twice", "Best 7:15 to 8 am, and 5 to 6:45 pm", "The best odds of the trip, for humpbacks",
     [("7:15–8 am", "Either side", "From first light until docking. The ship is inside the bay and slowing down, so a whale stays in view longer."),
      ("5–6:45 pm", "Right first", "The right side has the sun behind you. The left looks across more of the bay, but into the glare until sunset at about 6:30."),
      ("Ashore", "", "A whale trip beats the ship by a long way: the boats go to the whales. The noon trip is under Ideas for Puerto Vallarta.")],
     "Light wind and almost flat water in the forecast. The season runs December to March and is busiest in January and February."),
    ("2026-12-30", "Mazatlán", "A quick look, 7 to 8 am and 5 to 5:40 pm", "Lower odds",
     [("7–8 am", "Left", "Sunrise is on the right side, so the left has the better light."),
      ("5–5:40 pm", "Either side", "You sail into the sunset. Look to the sides rather than straight ahead.")],
     "Humpbacks pass here too, but there is only a little daylight at sea."),
    ("2026-12-31", "Cabo and the Pacific", "Best 2 to 4 pm, right side", "Good chance of humpbacks",
     [("6:35–7 am", "Either side", "First light as the ship comes in to anchor."),
      ("The tender ride", "", "You're close to the water. Sea lions are nearly certain at the rocks by the arch."),
      ("2–4 pm", "Right", "Around Land's End, then the coast 8 to 17 miles off with the sun behind you. The first hour is the best."),
      ("4 pm–sunset", "Right", "The coast drops away to about 30 miles. Dolphins are still likely.")],
     "Waves of 5 to 7 feet, and wind picking up by late afternoon."),
    ("2027-01-01", "Up the coast of Baja", "Try 7:15 to 11 am, right side", "Fair chance of gray whales, but rough water",
     [("7:15–11 am", "Right", "Sun behind you, and the lightest wind of the day. The coast is 20 to 35 miles off."),
      ("11 am–3 pm", "Right", "The coast is 11 to 20 miles off, but the wind should be building."),
      ("3–4:30 pm", "Right", "Close past Isla Cedros, about a mile or two off on this estimate.")],
     "Forecast waves of 8 to 9 feet with wind building all day, so there will be plenty of whitecaps. The Crow's Nest will be more comfortable. The Promenade may close."),
]

WHALE_HOW = [
    ("Before you start", [
        "Put on polarized sunglasses if you have them. They cut the glare.",
        "Set up the binoculars once. Fold them until you see one round picture. Close your right eye and turn the middle wheel until something far off is sharp. Then close your left eye and turn the ring on the right eyepiece until it matches. After that, use only the middle wheel.",
        "Focus on the horizon before you start, so they're ready when you need them.",
        "The ship covers a mile every three minutes or so. Watch the water ahead of you and off to the side, not behind.",
    ]),
    ("Scan", [
        "Start a few hundred yards from the ship and work outward to the horizon, then start again further along. Go slowly.",
        "Don't stare at the horizon. Plenty of animals come up close to the ship.",
        "Look for what doesn't match: a puff of mist, a dark shape, a splash with no wave near it, or a wave moving a different way from the others.",
        "Birds circling and diving in one place mean fish, and often dolphins.",
    ]),
    ("Blow or whitecap?", [
        "A blow goes straight up, stands taller than the waves, and hangs for up to 5 seconds. Then it drifts off as mist.",
        "A whitecap tumbles sideways along the top of a wave and leaves foam on the water.",
        "The test is whether it happens again in the same area. Whales blow several times. Whitecaps are everywhere at once.",
        "It's easiest in calm water. In more than about 10 knots of wind there are whitecaps all over, and height is the best clue.",
    ]),
    ("When you see one", [
        "Don't look away. Point at the spot, and say where it is by the clock: the bow is 12, straight out to the right is 3.",
        "Now lift the binoculars without moving your eyes. Rest your elbows on the rail or against your chest: 10× and 12× magnify every shake.",
        "Gray whales blow 3 to 5 times, about 30 to 50 seconds apart, then dive for 3 to 6 minutes.",
        "Humpbacks dive for longer, often 10 to 15 minutes. A tail lifted straight up means a deep dive, so that may be your last look from a moving ship.",
        "Look for the footprint, a smooth oval of flat water where the whale went down.",
        "For a picture, take video. It's hard to time a photo.",
        "After a deep dive, start scanning ahead again. The ship will be a mile or more away before that whale is back.",
    ]),
]

WHALE_WHERE = [
    ("Deck 3 Promenade", "The best place outdoors. It goes all the way around, so you can switch sides, and it's low and sheltered. The lifeboats block part of the view, so find a gap between them. It can close in high wind.", ""),
    ("Crow's Nest", "The best place indoors, looking over the bow. You see far ahead, through glass, so blows are harder to spot. Good for first light and rough days.", "crow"),
    ("Sun Deck", "Higher, so you see further, but whales look smaller and it's windier.", "sundeck"),
    ("The bow", "Past sailings sometimes opened it, from the forward end of Deck 5. Not confirmed for this one. Listen for an announcement on Dec 28 and 31.", ""),
]

WHALE_MEET = [
    "No naturalist, whale talk or meeting place is confirmed for this sailing. None was listed anywhere public as of Dec 24.",
    "On the first night, search the Navigator app for “whale”, “wildlife” and “naturalist”, and ask at Guest Services whether anyone is giving a talk.",
    "Ask, too, whether the bridge announces sightings and where you can hear it. Captains often do, and it may not be piped into cabins.",
    "Without a set place, look for people with binoculars at the front windows of the Crow's Nest, and along the Promenade rail near Land's End.",
]

# ---------------------------------------------------------------- stars
SKY_DO = [
    "Best nights: Dec 28 and Dec 30. Clear and calm in the forecast, and dark for hours before the moon rises.",
    "Go out an hour and a half after sunset, once the last glow has gone.",
    "Head for the Sun Deck on 11. Find a spot in shadow, with the lights behind you.",
    "Put your phone away for 20 to 30 minutes. One look at a bright screen starts the clock again.",
    "Look without binoculars first. Then use them on the Pleiades, the Orion Nebula and Jupiter.",
]

# date, best line, which way the ship points, [(time, what, text)], after-midnight clock change in hours
SKY_NIGHTS = [
    ("2026-12-26", "Two dark hours after sailaway", "South: south is ahead, east is to the left, west is to the right.",
     [("6:30 pm", "Saturn", "The steady, pale-gold point high in the south-southwest, nearly 6 fists up."),
      ("7 pm", "Pleiades", "A tiny cluster high in the east, 6 fists up. Orion is rising below it."),
      ("7:30 pm", "Andromeda Galaxy", "Very high in the northwest. Binoculars show a soft oval smudge."),
      ("10 pm", "Moon and Jupiter", "Low in the east, side by side. Jupiter is the bright one below the moon.")],
     "Skyglow from San Diego, Tijuana and Ensenada will wash out the left side for the first few hours. A following wind should make the deck calmer than usual.", 1),
    ("2026-12-27", "Three dark hours", "Southeast: south is ahead and to the right, east is ahead and to the left.",
     [("6:50 pm", "Maybe a rocket", "A launch from California is possible until 10:48 pm. Look low in the northwest, almost straight behind the ship."),
      ("7:30 pm", "Saturn and the Pleiades", "Saturn is high in the south. The Pleiades are high in the east."),
      ("8:30 pm", "Orion", "In the east-southeast, 3 fists up. Try the nebula in his sword."),
      ("Midnight", "Moon, Mars and Jupiter", "All together in the east, 2 to 3 fists up. Mars is the orange one near the moon, and Jupiter is the brightest, above."),
      ("12:30 am", "Canopus", "Due south, 1 fist up, far below Sirius and slightly right.")],
     "Far from any city, so this is the first really dark night. The clocks go forward at 2 am.", 1),
    ("2026-12-28", "Four dark hours, far from city lights", "East-southeast: south is to the right, east is ahead.",
     [("8:15 pm", "Saturn", "Nearly 7 fists up in the south-southwest."),
      ("9 pm", "Pleiades and Orion", "The Pleiades are 7 fists up in the east. Orion is in the southeast, 3 fists up."),
      ("10 pm", "The Orion Nebula", "Nearly 5 fists up, and high enough to be sharp."),
      ("11 pm", "Canopus and Jupiter", "Canopus is in the south-southeast, 1 fist up. Jupiter is 1 fist up in the east."),
      ("6 am", "The Southern Cross", "Almost due south and nearly upright, about 1 fist up, with all of it clear of the horizon. Venus blazes in the southeast.")],
     "The furthest south you'll be at night, so the southern stars are at their highest.", 0),
    ("2026-12-29", "Nearly five dark hours", "Northwest: south is behind and to the left, east is to the right.",
     [("8 pm", "Saturn", "High in the southwest, 6 to 7 fists up."),
      ("9 pm", "Andromeda Galaxy", "6 fists up in the northwest."),
      ("10 pm", "Orion and Sirius", "Orion is high in the southeast, with Sirius below and to the left."),
      ("Midnight", "Canopus and Jupiter", "Canopus is due south, 1½ fists up. Jupiter is 2½ fists up in the east, with Mars below it."),
      ("5:30 am, new clock", "The Southern Cross", "Due south, 1 fist up at the top. The bottom star is just above the horizon.")],
     "Lights along the coast on the right for the first two hours. The clocks go back at 2 am: 5:30 am new time is 6:30 am old time.", -1),
    ("2026-12-30", "Nearly six dark hours", "West: south is to the left, north is to the right, east is behind.",
     [("8 pm", "Saturn and the Pleiades", "Saturn is 5 to 6 fists up in the southwest. The Pleiades are nearly overhead."),
      ("9 pm", "The bright winter stars", "Orion, Sirius below, and Capella high in the northeast. This is the richest part of the sky."),
      ("10 pm", "Beehive Cluster", "3 fists up in the east, about 2 fists above Jupiter. A hazy patch to the eye, dozens of stars in binoculars."),
      ("Midnight", "Everything at once", "Canopus due south, Orion high, Jupiter and Mars in the east, and still no moon."),
      ("5:30 am", "The Southern Cross", "Due south, nearly 1 fist up. Your last good chance.")],
     "The best night to stay up late.", 0),
    ("2026-12-31", "Dark until 2 am", "Northwest: south is behind and to the left, east is behind and to the right.",
     [("7:30 pm", "Saturn", "High in the southwest, 6 fists up."),
      ("10 pm", "Orion and Sirius", "Orion is high in the southeast, with Sirius below him."),
      ("Midnight", "The sky at New Year", "Orion is high in the south, with Sirius below and to the left. Canopus is due south, just over 1 fist up. Jupiter is in the east, nearly 4 fists up.")],
     "The ship sails into the wind tonight, so the open deck could feel like 35 to 40 mph. Look for shelter behind something solid, and dress for it.", 0),
    ("2027-01-01", "Dark most of the night, but cloudy", "North-northwest: south is behind, east is to the right, west is to the left.",
     [("7:30 pm", "Saturn", "6 fists up in the south-southwest, if there's a gap in the cloud."),
      ("9 pm", "Orion", "4 fists up in the southeast.")],
     "The forecast is mostly cloud and strong wind, so don't save anything for tonight.", -1),
]

SKY_BINOS = [
    ("Pleiades", "Six or seven stars to the eye, dozens in binoculars. The whole cluster fits in one view. The best first target."),
    ("Orion Nebula", "Find the three stars of the belt, then the short line hanging from it. The fuzzy middle one is a cloud where stars are forming."),
    ("Jupiter's moons", "Up to four tiny points in a line on either side. Lean on something solid. They change places every night, so look twice."),
    ("Andromeda Galaxy", "Find Cassiopeia, a big W in the north. The deeper point of the W aims at it, about a fist and a half away. It's 2.5 million light-years off."),
    ("Hyades", "The V of stars around orange Aldebaran, between Orion and the Pleiades. It fills the view."),
    ("Double Cluster", "Two knots of stars side by side, between Cassiopeia and Perseus."),
    ("Beehive Cluster", "Late evening, above Jupiter on the way to Gemini."),
    ("The moon", "Look along the line between light and dark, where the craters throw shadows. Do it last: it ruins your night vision."),
]
SKY_BINOS_NOTE = "Binoculars won't show Saturn's rings. That takes a telescope."

SKY_HOW = [
    ("Measuring the sky", [
        "A fist at arm's length covers about 10°. Straight up is 9 fists from the horizon.",
        "The view in 10× or 12× binoculars is about half a fist wide.",
        "Planets shine steadily. Stars twinkle, most of all near the horizon.",
    ]),
    ("Finding your way", [
        "Work out which way the ship is pointing first. Each night card says which.",
        "Sky Guide works offline. The steel of the ship can throw off the phone's compass, so line the app up on something obvious, like Jupiter or Orion.",
        "Turn the screen red: Settings, Accessibility, Display & Text Size, Color Filters, Color Tint, then slide the hue to red. Set it up before you sail.",
        "If you change the phone's time by hand, change the time zone, not the clock. The app needs both to be right.",
    ]),
    ("On a moving ship", [
        "Lie back on a lounger. It steadies the binoculars and saves your neck.",
        "Bring a jacket or a blanket. The ship makes a wind of about 20 mph, even on a still night.",
        "If the deck is bright, cup your hands around your eyes, or stand where something solid blocks the lamps.",
    ]),
]

SKY_WHERE = [
    ("Sun Deck", "The highest open deck on Holland America's plan, and the best guess for dark. How much of it stays lit isn't published.", "sundeck"),
    ("Deck 9, by the stern pool", "The backup, away from the main pool. Good for looking south on the way home.", "seapool"),
    ("Above the Crow's Nest", "One unofficial deck plan shows a small open platform, reached by stairs from inside. Holland America's own plan doesn't, so look for it on the first day.", "crow"),
    ("Not the Lido Pool", "Films and lights there most evenings.", ""),
]
SKY_WHERE_NOTE = "Ask Guest Services which open deck is darkest, and whether the ship is holding a stargazing night. None is confirmed."

SKY_SOUTH = [
    ("North Star", "It sinks as you go south: 3 fists up at San Diego, 2 fists up on Dec 28. Its height in degrees is your latitude."),
    ("Canopus", "The second-brightest star in the night sky. It barely clears the horizon off San Diego, and climbs to 16° on Dec 28 and 29."),
    ("Southern Cross", "It never rises in San Diego. South of about 25° latitude the whole cross comes up. At this time of year that's just before dawn, so try the mornings of Dec 29, 30 and 31."),
]

SKY_ALSO = [
    ("Venus", "The brightest thing in the sky before dawn, in the southeast. It rises between about 3 and 4:30 am."),
    ("Milky Way", "The winter part is faint. Look for a pale band running past Orion and up through Cassiopeia, on a dark night after your eyes adjust."),
    ("Glowing wake", "Look down at the water on a dark night. Plankton sometimes sparkle blue-green."),
    ("Green flash", "Sometimes seen on the last sliver of the sun, over a clear sea horizon. Look only at the final moment."),
]
