"""Life on board: sea days, evenings, New Year's Eve, prices, whales, good-to-know lines and football times.

Researched Dec 21, 2026 from Holland America's pages, menu copies and dated passenger reports. Times for
events were checked on Dec 26 against this sailing's program in the Navigator app (content_activities.py).
Kept short on purpose (Daniel, Dec 21): facts, times and places, not advice.
Rows are (heading, text, place on the ship map or "")."""

FIRST_DAY = [
    ("Safety check", "Do this before anything else. Everyone has to before the ship sails. Watch the safety video, then walk to your muster station: it's on the card behind the cabin door. The Navigator app and the announcements say how to check in.", ""),
    ("Lunch", "Pizza or the Dutch café, while everyone else is in the Lido.", "deli"),
    ("Book in the app", "Join the ship's Wi-Fi. You don't need the paid plan. Reserve dinners first.", ""),
    ("Ask three questions", "Is there a naturalist or a whale talk? Which open deck is darkest at night? Will the bow open for Land's End?", "guest"),
    ("Walk the lookouts", "Go once around the Promenade on Deck 3, then up to the Sun Deck and the Crow's Nest. You'll know where to run when someone shouts whale.", "crow"),
    ("By 4:45 pm", "Be outside. The sun sets at 4:52 and the ship sails at 5.", "sundeck"),
]

PORT_EVE = [
    ("Check the clock", "The Navigator app lists 2 am changes: forward an hour on Dec 27 and again on Dec 28, then back an hour on Dec 30. One more hour back comes before San Diego, probably on the last night. The printed daily program has the last word.", ""),
    ("Set the phone", "In airplane mode it won't change by itself. Settings, General, Date & Time, turn off Set Automatically, then change only the time zone. Phoenix is right for Dec 27, Mazatlán, Cabo and Jan 1. Mexico City is right for Dec 28 and Puerto Vallarta. Leave the time itself alone, or this guide and Sky Guide will both be wrong.", ""),
    ("Pick a plan", "Follow one under Ports, and the Today page counts down to each step.", ""),
    ("Pack a small bag", "Key card, photo ID, a bank card, small pesos, sunscreen, water and a charged phone.", ""),
    ("Copy two things from the daily program", "The all-aboard time, and the phone number of the ship's agent in port if it's listed. Take a photo of the page.", ""),
]

SEA_DAY = [
    ("First light", "Coffee over the bow, and the best hour for whales.", "crow"),
    ("9 am", "Pickleball lesson, free (Dec 27 and 28). A stretch class at 9:30 every sea day.", "court"),
    ("10 to noon", "A dance class at 10, a craft in the Art Studio, a talk, and bingo at 11.", "bbking"),
    ("Lunch", "Dutch pancakes and pea soup, included, without the buffet line.", "grand"),
    ("Afternoon", "Swim: the roof closes if it's cool. Trivia at 1 and 4.", "lidopool"),
    ("3 pm", "Afternoon tea, included. Deck 3 dining room.", "dining3"),
    ("Sunset", "The widest sky on the ship.", "sundeck"),
]

EVENING = [
    ("Main show", "7:30 and 9 pm, every night.", "stage"),
    ("Blues band", "8:30, 9:30 and 10:30 pm on Dec 26 to 28. From 8 on Dec 30, by the pool on Dec 31, from 7:30 on Jan 1, off on Dec 29. Few seats.", "bbking"),
    ("Piano", "Three sets most nights, from about 7 pm. The last is usually all requests.", "piano"),
    ("Rock and pop", "7:45, 9:15 and 10:45 pm on Dec 26, Dec 29 and Jan 1.", "rolling"),
    ("Film by the pool", "8 pm on Dec 26 and Jan 1, and 4 pm on Dec 28, 29, 30 and Jan 1. Bring a layer.", "lidopool"),
    ("Late pizza", "Until midnight, included.", "deli"),
]

NYE = [
    ("2 pm", "Sail past Land's End. Whales are often about.", "crow"),
    ("5:52 pm", "The last sunset of 2026, off the port side.", "sundeck"),
    ("Dinner", "Eat early. The Pinnacle Grill has a special menu at extra cost.", "dining2"),
    ("7 to 9:30 pm", "Pre-party by the Lido Pool. The show, Fosse and Verdon, is at 7:30 and 9. The dress is festive.", "lidopool"),
    ("9:30 to midnight", "The party by the Lido Pool, with the B.B. King's band. Bring a jacket.", "lidopool"),
    ("Midnight", "The countdown by the Lido Pool, or with the pianists in the Piano Bar. The Crow's Nest is usually calmer.", "crow"),
    ("12:30 am", "DJ by the pool for another hour.", "lidopool"),
]

EXTRA = [
    ("Pinnacle Grill, steak", "$57 dinner, $29 sea-day lunch"),
    ("Sel de Mer, seafood", "$55"),
    ("Tamarind, pan-Asian", "$39"),
    ("Canaletto, Italian", "$29"),
    ("Cocktail", "$12–14"),
    ("Beer or zero-proof drink", "$8"),
    ("Coffee drinks", "$2.75–4"),
    ("Soda", "$2.95"),
    ("Milkshake", "$5.75–7.75"),
    ("Yoga, cycling or Pilates class", "$20"),
    ("Bag of laundry, back next day", "$30–35"),
    ("Your own wine, per 750 ml bottle", "$20"),
    ("Crew gratuity, per person per day", "$18, suites $20"),
]
EXTRA_NOTE = "From 2026 menus and passenger reports. Drinks and these restaurants add 20%. The Dining Room, Lido, burgers, pizza and Dutch café snacks are included, and so are water, basic coffee, tea and lemonade."

GOOD_TO_KNOW = [
    ("Dress", "No shorts, swimwear or tank tops in the sit-down restaurants at dinner. The app lists dressy for Dec 27, casual in orange for Dec 29, festive for Dec 31, and casual for the rest.", ""),
    ("Dinner", "Open seating 5 to 9 pm, or a fixed time. Book in the app; 6:30 to 7:30 goes first.", "dining2"),
    ("Quiet times", "Gym after 9. Lido before 8 or after 9. Specialty restaurants on the first night.", ""),
    ("Water bottles", "Plastic bottles of water can't be brought on. Fill a refillable one at the Lido.", "lidomarket"),
    ("Outlets", "U.S. and European sockets. No surge protectors or irons.", ""),
    ("Phones", "Airplane mode at sea, with Wi-Fi on for the Navigator app. It needs no paid plan. GPS still works.", ""),
    ("Seasick?", "Go low and central, and look at the horizon. The Medical Center is on Deck A.", "medical"),
]

# ---------------------------------------------------------------- football. Kickoffs in Eastern time; build.py turns them into ship time
CFP = [
    {"bowl": "Fiesta Bowl", "date": "2026-12-30", "et": "19:30", "a": ("2", "Utah"), "b": ("7", "Miami"), "tv": "TNT", "sky": "Glendale, Arizona"},
    {"bowl": "Cotton Bowl", "date": "2027-01-01", "et": "12:00", "a": ("3", "Notre Dame"), "b": ("11", "Iowa"), "tv": "TNT", "sky": "Arlington, Texas"},
    {"bowl": "Peach Bowl", "date": "2027-01-01", "et": "16:00", "a": ("1", "Georgia"), "b": ("8", "BYU"), "tv": "ABC, ESPN", "sky": "Atlanta"},
    {"bowl": "Rose Bowl", "date": "2027-01-01", "et": "20:00", "a": ("4", "Wake Forest"), "b": ("5", "Texas"), "tv": "ESPN", "sky": "Pasadena, California"},
]
BOWLS = [
    ("2026-12-26", "15:30", "Duke's Mayo", "Illinois – North Carolina", "ABC"),
    ("2026-12-28", "17:00", "Holiday", "Duke – No. 16 Arizona", "CW"),
    ("2026-12-29", "17:30", "Pop-Tarts", "Oklahoma State – Clemson", "ESPN"),
    ("2026-12-29", "21:00", "Alamo", "No. 18 Houston – No. 17 Oregon", "ESPN"),
    ("2026-12-30", "15:00", "Music City", "Penn State – No. 24 Kentucky", "ESPN"),
    ("2026-12-31", "12:00", "ReliaQuest", "No. 19 Florida – Nebraska", "ESPN"),
    ("2026-12-31", "14:00", "Sun", "SMU – No. 15 UCLA", "CBS"),
    ("2026-12-31", "15:45", "Las Vegas", "No. 12 USC – No. 21 Ole Miss", "ESPN"),
    ("2026-12-31", "19:30", "Texas", "Baylor – Missouri", "ESPN"),
]
NFL = [
    ("2026-12-26", "16:30", "", "Bengals at Colts", "NFL Network"),
    ("2026-12-26", "20:00", "", "Commanders at Vikings", "NFL Network"),
    ("2026-12-27", "13:00", "", "Six games, on two channels", "CBS, FOX"),
    ("2026-12-27", "16:25", "", "49ers at Chiefs", "CBS"),
    ("2026-12-27", "20:20", "", "Jaguars at Cowboys", "NBC"),
    ("2026-12-28", "20:15", "", "Giants at Lions", "ESPN, ABC"),
    ("2026-12-31", "20:15", "", "Ravens at Bengals", "Prime Video"),
]
MY_TEAMS = [
    ("Broncos", "At New England on Sunday, Jan 3 at 5:20 pm Pacific, NBC."),
    ("Seahawks", "At Carolina on Sunday, Jan 3 at 10 am Pacific, CBS."),
]
