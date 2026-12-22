# Loose ways to spend the last day in San Diego. Port days live in content_ideas.py. Nothing here is booked.
# Each vibe: name, one-line pitch, effort level, what to bring, and loose blocks (when, idea, detail).

VIBES = {
    "sd": [
        {"name": "Zoo morning", "effort": "Moderate", "pitch": "Pandas at opening, then lunch in the park.",
         "bring": ["Zoo tickets bought ahead", "Walking shoes"],
         "blocks": [("7–8:30", "Walk off and get to the car", "Self-assist walk-off gets you off first if you carry your own bags."),
                    ("9:00", "San Diego Zoo opens", "Check the Zoo app for when the panda line opens, then follow the route on this page. Parking is $16."),
                    ("Afternoon", "Optional: La Jolla Cove", "Sea lions and seals from the seawall, then fish tacos.")]},
        {"name": "Coast & sea lions", "effort": "Easy", "pitch": "The coast north of the city with sea lions and cliffs.",
         "bring": ["Layers (cool morning)", "Binoculars"],
         "blocks": [("Morning", "La Jolla Cove", "Sea lions and harbor seals from the seawall."),
                    ("Midday", "Birch Aquarium or Torrey Pines", "The aquarium takes 1.5–2 h; the clifftop trails are a good gray-whale lookout."),
                    ("Afternoon", "Beach towns heading north", "Encinitas, Carlsbad or the Oceanside pier.")]},
        {"name": "Quick & easy", "effort": "Chill", "pitch": "One good stop near the pier, then on the road.",
         "bring": ["Snacks for the drive"],
         "blocks": [("Morning", "USS Midway Museum", "Beside the cruise terminal; allow 2–3 h. The engineering spaces are the draw."),
                    ("Midday", "Fish tacos or a California burrito", "Oscar's, Mariscos German, Lolita's or Lucha Libre."),
                    ("Afternoon", "On the road", "LA is 2.5–3.5 h on a holiday weekend.")]},
    ],
}

SD_EMBARK = [
    "The ship is at the B Street Cruise Terminal, 1140 N. Harbor Drive. Boarding starts at noon and everyone must be checked in by 3:30 pm. Go at the arrival time on your boarding pass.",
    "Expect crowds: Norwegian Star is swapping passengers at the same terminal that day, and again on Jan 2.",
    "There's no cruise parking at the terminal. Nearby private lots advertise about $15 to $30 a day. Reserve one before you leave home.",
    "Drop people and bags at the curb first, then park. You need ID and that day's cruise document to drive onto the pier.",
    "Tip porters about $2 a bag, and tie on your luggage tags before you hand bags over.",
    "Carry on passports, medicine, swimsuits and chargers. Checked bags may not reach the cabin until evening.",
    "Very high tides, about 8 feet, are forecast through Dec 26. Low spots along the waterfront can flood in the morning.",
]

SD_DISEMBARK = [
    "Self-assist walk-off: carry all your own bags and leave first. The ship arrives at 7; getting off usually starts a while after that.",
    "Tagged luggage: put bags out the night before, leave later in the morning by your assigned group, and collect them in the terminal.",
    "Have passports ready for customs. Each person can bring back $800 of goods and 1 liter of alcohol duty-free if they're 21 or over. Don't bring fresh fruit or meat ashore.",
    "The Zoo is about 2.5 miles from the pier, roughly 10 minutes by car. Keep luggage out of sight in the trunk anywhere you park.",
    "There's no luggage storage at the pier, so your car or a storage shop downtown has to hold the bags.",
]

SKY_TARGETS = [
    ("Saturn", "Evening, high in the south", "A steady, pale-gold point high in the south after sunset. It sets between midnight and 1 am. You need a telescope to see the rings."),
    ("Jupiter and Regulus", "Rises between 8:45 and 10 pm, in the east", "The brightest thing in the late-night sky, sitting about 3.5° (two finger-widths) from Regulus, the heart of Leo. Brace binoculars on the rail and look for up to four moons in a line."),
    ("Mars", "Rises about an hour after Jupiter", "Orange-red, about 10° from Jupiter. It's brightening toward opposition in February 2027."),
    ("Venus", "Before dawn, low in the southeast", "The 'morning star', far brighter than anything else in the sky. It rises between 3 and 4 am."),
    ("Canopus", "Around midnight, low in the south", "The second-brightest star in the night sky. It never rises north of about 37° N and barely clears San Diego's horizon, but off Mexico it climbs to about 15°."),
    ("Orion and Sirius", "Evening onward, east to south", "Orion is high by midnight; follow his belt down-left to Sirius, the brightest star."),
    ("Polaris drops", "Due north, all night", "Polaris sits at an altitude equal to your latitude: about 32° in San Diego and about 23° off Mazatlán. A fist at arm's length is roughly 10°."),
    ("Southern Cross (long shot)", "Just before dawn, due south", "On Dec 29–30 its top star, Gacrux, reaches about 10° in twilight. The rest of the cross stays too low to see."),
    ("Green flash", "The moment the sun sets", "A clear sea horizon is the best place to catch a brief green flash on the sun's last sliver. Look right at the last moment, not before."),
    ("Glowing wake", "On a dark night, looking down", "Bioluminescent plankton can sparkle blue-green in the ship's wake. Look straight down from an open deck aft or along the side."),
]

SKY_TIPS = [
    "Find the darkest open deck you can, away from the pool lights. The Sun Deck on 11 is the best bet; parts of the ship stay lit all night.",
    "Give your eyes 15–20 minutes. Turn your phone to red night mode (Sky Guide has one) and dim the screen.",
    "Your phone's GPS works with no signal, so Sky Guide places the stars correctly at sea. Its support pages say it needs no internet.",
    "At 12× magnification the view shakes on a moving ship. Brace your elbows on the rail, or lean against a wall.",
]

SKY_APPS = [
    ("Sky Guide", "Works fully offline. Point it at the sky to name stars and planets; it also shows stars below the horizon."),
    ("Stellarium Mobile", "Free, with a deeper catalog. Good as a backup and for planning by setting any date and place."),
    ("SkyView Lite", "Free and the simplest point-and-identify app."),
]
