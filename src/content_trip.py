# Trip-level, ship and line content for the Koningsdam guide.

TRIP = {
    "title": "Mexican Riviera Holiday",
    "ship": "ms Koningsdam",
    "dates": "Dec 26, 2026 – Jan 2, 2027",
    "depart_utc": "2026-12-27T01:00:00Z",   # Dec 26 5:00 pm PST
    "arrive_utc": "2027-01-02T15:00:00Z",   # Jan 2 7:00 am PST
}

# Port calls in UTC (for the route slider and live countdowns)
CALLS = [
    {"id": "sd", "name": "San Diego", "arr": None, "dep": "2026-12-27T01:00:00Z", "utc": -8},
    {"id": "pv", "name": "Puerto Vallarta", "arr": "2026-12-29T14:00:00Z", "dep": "2026-12-29T23:00:00Z", "utc": -6},
    {"id": "mz", "name": "Mazatlán", "arr": "2026-12-30T15:00:00Z", "dep": "2026-12-31T00:00:00Z", "utc": -7},
    {"id": "cb", "name": "Cabo San Lucas", "arr": "2026-12-31T14:00:00Z", "dep": "2026-12-31T21:00:00Z", "utc": -7},
    {"id": "sd2", "name": "San Diego", "arr": "2027-01-02T15:00:00Z", "dep": None, "utc": -8},
]

LEG_NAMES = {
    "sd_pv": ("San Diego", "Puerto Vallarta", 61),
    "pv_mz": ("Puerto Vallarta", "Mazatlán", 16),
    "mz_cb": ("Mazatlán", "Cabo San Lucas", 14),
    "cb_sd": ("Cabo San Lucas", "San Diego", 42),
}

# Things you pass. Along-track distance and timing are computed at build time from the route.
POIS = {
    "coronado": ("Islas Coronado", "Four small Mexican islands just south of the border, home to nesting seabirds. The ship passes within a few miles."),
    "ens": ("Ensenada", "Mexico's busiest cruise port in 2025, with 1.3 million passengers. The lights are off the port side heading south."),
    "cedros": ("Isla Cedros", "A big, mountainous island. Just inside it lies Bahía Sebastián Vizcaíno."),
    "ojo": ("Ojo de Liebre lagoon", "The biggest gray-whale nursery on Earth, beside the Guerrero Negro saltworks. Whales arrive from late December."),
    "sanig": ("San Ignacio lagoon", "Another gray-whale calving lagoon, famous for 'friendly' whales that approach small boats."),
    "mag": ("Magdalena Bay", "The southernmost gray-whale lagoon system, sheltered behind long barrier islands."),
    "cb": ("Land's End", "The granite tip of the Baja peninsula and El Arco, where the Pacific meets the Sea of Cortez."),
    "marias": ("Islas Marías", "A federal prison colony from 1905 until 2019. The islands are now a biosphere reserve."),
    "marietas": ("Islas Marietas", "Guano-white islets at the mouth of Banderas Bay. Blue-footed boobies and humpbacks."),
}

SHIP_SPECS = [
    ("Gross tonnage", "99,863 GT"),
    ("Length overall", "299.65 m · 983 ft"),
    ("Beam", "35.0 m · 115 ft"),
    ("Draft", "7.95 m · 26 ft"),
    ("Generators", "4 × MaK 12V43C"),
    ("Generating power", "50.4 MW · ~67,600 hp"),
    ("Propulsion", "2 × ABB Azipod, 14 MW each"),
    ("Speed", "18.0 kn service · 22.2 kn max"),
    ("Guests", "2,650 double occ."),
    ("Max aboard", "4,173 persons"),
    ("Guest cabins, as published", "1,331 (68.5% balcony)"),
    ("Crew cabins", "588"),
    ("Builder", "Fincantieri, Marghera (Venice)"),
    ("Delivered", "March 31, 2016"),
    ("Class / flag", "Pinnacle class · Netherlands"),
    ("IMO / call sign", "9692557 · PBGJ"),
]

SHIP_FACTS = [
    "The engines never turn a propeller. Four diesel generators feed one electrical grid that powers both the propulsion motors and the hotel: lights, galleys, air conditioning.",
    "There is no conventional rudder. Each Azipod is an electric motor in a pod under the hull that rotates 360°, so the ship steers by pointing its thrust.",
    "Each MaK 12V43C has 12 cylinders with a 43 cm bore and a 61 cm stroke. One cylinder sweeps about 89 liters, so a single cylinder is about 44 times a typical 2.0-liter car engine.",
    "Total generating power is 50.4 MW, about 67,600 hp, or roughly 66 Tesla Model S Plaids flat out.",
    "Propulsion power rises with the cube of speed. Going from 18 to 22 knots needs about 83% more propulsion power.",
    "Its hull, redesigned bulbous bow and local cooling let it use about 20% less power than Nieuw Amsterdam while carrying about 20% more guests.",
    "Fincantieri built it at Marghera in Venice. It was the yard's 15th ship for Holland America.",
    "Steel was cut on Feb 4, 2014. The keel was laid on Aug 22, 2014 with a 680-ton block. Delivery was March 31, 2016 and the maiden voyage followed on April 8.",
    "For luck, two gold coins showing King Willem-Alexander were welded into the hull at a coin ceremony in February 2015.",
    "Queen Máxima of the Netherlands christened the ship in Rotterdam on May 20, 2016.",
    "Koningsdam means King's dam. The name honors Willem-Alexander, the first Dutch king in more than a century.",
    "At delivery it was the largest ship Holland America had ever commissioned. Royal Caribbean's Icon class is about 2.5 times its gross tonnage.",
    "It is about 30 m longer than Titanic and has more than twice Titanic's enclosed volume.",
    "Six tenders built by Hatecke ferry guests ashore at anchor ports. One of them takes you into Cabo.",
    "The whole design is music-themed, down to the deck names: Beethoven, Gershwin, Mozart, Schubert.",
    "World Stage is a two-deck theater seating 667, with a 270° wall of LED screens.",
    "In March 2026 the ship spent two weeks in dry dock at Freeport, Bahamas. It came out with five new cabins, a bigger casino and an opened-up music lounge.",
    "It opened with BLEND, the first wine-blending room at sea, where ten guests at a time mixed their own bottle. The room is gone now.",
    "The Lido pool sits under a magrodome, a retractable glass roof, so it works in any weather.",
    "The ship's IT systems were supplied by Lufthansa Systems.",
    "It was designed to meet Safe Return to Port rules: redundant engine rooms and systems so it can sail home on its own after a fire or flooding in one zone.",
    "The Crow's Nest on Deck 12 forward has about 270° of view. It is the best whale-watching seat on the ship.",
    "Cabins have both U.S. 110 V and European 220 V outlets. Surge protectors are banned, so bring a plain multi-USB charger.",
    "In December 2021, a crew COVID outbreak stopped guests from going ashore in Puerto Vallarta. You'll get the day your predecessors missed.",
]

HAL_FACTS = [
    "Founded April 18, 1873 in Rotterdam as the Nederlandsch-Amerikaansche Stoomvaart Maatschappij, the Netherlands-America Steamship Company. The line still marks April 18.",
    "The first Rotterdam sailed from the Netherlands to New York in 1872 under the predecessor firm Plate, Reuchlin & Co.",
    "The public called it Holland America Line for years before the name became official in 1896.",
    "Its ships carried hundreds of thousands of European emigrants to America: people westbound, cargo eastbound.",
    "Regular Rotterdam–North America passenger service ended in 1971. The line ran its first standalone Atlantic crossing in 40 years in 2011.",
    "When Germany invaded in 1940, the company moved its seat to Curaçao. Nieuw Amsterdam (1938) then carried hundreds of thousands of Allied troops.",
    "Since the 1890s nearly every ship name ends in -dam, after Dutch places built around dams: Rotterdam, Amsterdam, Edam, Schiedam.",
    "The four Vista-class ships are named for the compass: Oosterdam, Westerdam, Noordam and Zuiderdam.",
    "The 2021 flagship is the seventh ship named Rotterdam. Rotterdam V (1959) is now a hotel in Rotterdam harbor.",
    "Part of Carnival Corporation since 1989, with headquarters in Seattle.",
    "The fleet is 11 mid-size ships of about 61,000–100,000 GT. P&O's Arcadia joins in 2029.",
    "In April 2026 the line announced Holland America Evolution: more than $500 million to refit six ships, starting with Oosterdam in fall 2027.",
    "It sails to nearly 400 ports in 114 countries.",
    "It has sailed Alaska for more than 75 years, longer than any other line.",
    "Its private island in the Bahamas, Half Moon Cay, is now RelaxAway, Half Moon Cay, shared with Carnival.",
    "The line turned 150 in 2023.",
    "Members of the Dutch royal family have christened its ships many times.",
    "Much of the crew is Indonesian and Filipino. The crew show, if your sailing has one, is often the best night of the week.",
    "In 1912, ice warnings from its ship Noordam were relayed to Titanic.",
    "B.B. King's Blues Club and Rolling Stone magazine lend their names to the music rooms aboard.",
    "It has no new ships on order. It is refitting its fleet and taking over Arcadia instead.",
]

SITE_URL = "daniel-beachy.github.io/cruise-guide-v1"

# Default labels for the cabin card. Numbers are typed in on each phone and saved locally.
CABINS = [{"who": "Dan & Tay"}, {"who": "Brent & Kirsten"}, {"who": "Tyson & Malea"}]
