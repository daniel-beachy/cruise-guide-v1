"""Life on board: sea days, evenings, New Year's Eve, what's included, crowds, whales, stars, games and football.

Researched Dec 21, 2026 from Holland America's pages, menu copies and dated passenger reports. Nobody publishes this
sailing's daily program ahead, so times here are what past Koningsdam sailings did, and the text says so.
Rows are (heading, text, place on the ship map or "")."""

# ---------------------------------------------------------------- a sea day
SEA_DAY = [
    ("First light", "Coffee with the whole horizon in front of you. Whale blows show best before the wind gets up.", "crow"),
    ("7 to 9 am", "Walk the Promenade: three laps is about a mile. Free stretch and tai chi classes, and pickleball starts around 8.", "gym"),
    ("Breakfast", "The Dining Room is calmer than the Lido on a sea day. At the Lido, go before 8 or after 9, and head for the tables at the back.", "dining2"),
    ("10 am", "Claim a table for cards or a puzzle before the good ones go. Bridge, mahjong, talks and a pickleball tournament tend to start now.", "gameroom"),
    ("Around noon", "Bingo at 11, trivia at 12:30. For lunch, skip the buffet line and have Dutch pancakes or pea soup at the café, included.", "grand"),
    ("1 to 3 pm", "Game show, wine or whisky tasting (extra), a craft class. Or swim: the roof over the Lido Pool closes if it's cool.", "lidopool"),
    ("3 pm", "Afternoon tea in the Dining Room, included. Ping-pong on the balcony over the pool.", "dining2"),
    ("4 pm", "Team trivia by the pianos. Cornhole up top. Bitterballen come out at the café at 4:30.", "piano"),
    ("Sunset", "Sun Deck for the widest sky, or the stern for the wake. Look for the green flash as the last sliver goes.", "sundeck"),
]

EVENING = [
    ("Main show", "Past sailings ran it at 7:30 and 9 pm. Be there 20 minutes early for good seats.", "stage"),
    ("Blues band", "Sets from about 8:15 to 11:15 pm, with a dance floor. Few seats, so come before the first set.", "bbking"),
    ("Pianos and requests", "From about 7:15 pm. Easy to drop in on for ten minutes.", "piano"),
    ("Rock and pop, late", "The band plays from about 8 pm to midnight.", "rolling"),
    ("Film by the pool", "On the big screen at about 8 pm, under the roof. Bring a layer.", "lidopool"),
    ("A quiet drink", "The Tamarind Bar has sea views, and guests report it's quiet before dinner. Taste is another they call empty.", "tambar"),
    ("Late food", "Pizza until midnight on Deck 10, included. The Lido put out a late snack from 10:30 to 11:30 pm on an April sailing.", "deli"),
    ("Stars", "Saturn is up all evening and the moon rises later each night. The Night sky page says when it's darkest.", "sundeck"),
]

NYE_SURE = [
    "Holland America has announced parties around the ship, a champagne toast to 2027, and a ball on deck with a glass of sparkling wine included.",
    "The Pinnacle Grill has a special New Year's Eve menu. It costs extra and is worth booking early.",
    "The ship leaves Cabo at 2 pm, so the afternoon and evening are at sea.",
]
NYE_USUAL = [
    "The big countdown is usually by the Lido Pool, with party hats and the ship's bands. The Crow's Nest usually has a calmer party with the view.",
    "One past guest found the deck party chilly. Take a jacket.",
    "Holland America calls it a Dressy Night in one place and says the ball needs no formal wear in another. Dress up as much as you like.",
    "Mexico's tradition is 12 grapes at midnight, one a chime, with a wish each. Ask a waiter for grapes at dinner: fruit bought ashore may not be allowed on.",
    "For a quiet midnight, try the Promenade or your own balcony. The sky is dark until the moon rises at about 2 am.",
]
NYE_PLAN = [
    ("2:00 pm", "Sail past Land's End. Whales are often about, so stay outside for the first hour.", "crow"),
    ("5:50 pm", "The last sunset of 2026, off the port side. Tropic of Cancer about 20 minutes later.", "sundeck"),
    ("Early evening", "Eat early. Restaurants fill up, and you'll want the late evening free.", "dining2"),
    ("9 to 11 pm", "Music on Deck 2, then up to the Lido before the crowd does.", "bbking"),
    ("11:30 pm", "Pick your midnight: Lido Pool for the party, Crow's Nest for the view.", "lidopool"),
    ("Midnight", "2027. San Diego is still an hour behind you.", ""),
]

# ---------------------------------------------------------------- money
INCLUDED = [
    ("Meals", "Dining Room, Lido Market, Dive-In burgers, New York Deli & Pizza, and the snacks at the Grand Dutch Café.", "deli"),
    ("Room service", "Most dishes, with breakfast from 6 to 11 am. A few have a price. This comes from a suite menu, so yours may differ.", ""),
    ("Drinks", "Water, basic coffee and tea, iced tea, lemonade and milk.", "lidomarket"),
    ("Things to do", "Shows, bands, films, pools, gym, stretch and tai chi, trivia, pickleball with lessons, board games.", "court"),
    ("Navigator app", "The program, bookings and your account. It works on the ship's network with no internet plan.", ""),
]
EXTRA = [
    ("Pinnacle Grill, steak", "$57 dinner, $29 sea-day lunch"),
    ("Sel de Mer, seafood", "$55"),
    ("Tamarind, pan-Asian", "$39"),
    ("Canaletto, Italian", "$29"),
    ("Morimoto pop-up dinner", "$55"),
    ("Cocktail", "$12–14"),
    ("Beer or zero-proof drink", "$8"),
    ("Coffee drinks", "$2.75–4"),
    ("Soda", "$2.95"),
    ("Milkshake", "$5.75–7.75"),
    ("Wine or whisky tasting", "$35–49"),
    ("Yoga, cycling or Pilates class", "$20"),
    ("Bag of laundry, washed and folded", "$30–35"),
    ("Wine or champagne you bring aboard, 750 ml at most", "$20 a bottle"),
    ("Crew gratuity, per person per day", "$18, suites $20"),
]
EXTRA_NOTE = "From 2026 menus and passenger reports, so check on board. Drinks and extra-cost restaurants add 20%, the spa 18%. Thermal suite and cabana prices weren't published."

# ---------------------------------------------------------------- tips
CROWDS = [
    ("Boarding day", "Everyone heads for the Lido. Try pizza on Deck 10 or a burger at Dive-In.", "deli"),
    ("First night", "Extra-cost restaurants are usually quiet, so it's the easy night to get a table.", "canaletto"),
    ("Elevators", "Use the forward ones for the theater, spa and Crow's Nest, and the aft ones for the Dining Room and Tamarind. After a show, walk up to Deck 3 and get on there.", "stage3"),
    ("Pool loungers", "Staff clear any left for more than 30 minutes. Decks 10 and 11 are the overflow.", "sundeck"),
    ("Kid-free water", "The Sea View Pool at the stern is 18 and over.", "seapool"),
    ("Gym", "Packed early on the first sea day. It empties around 9 or 10 am and at mealtimes.", "gym"),
    ("Guest Services", "Go in the evening of a port day, not on the last morning.", "guest"),
    ("Cabo tenders", "On a 2026 sailing, tickets were handed out at B.B. King's. Go right at the start, or wait until the rush ends.", "bbking"),
    ("Quiet corners", "The Library, the Promenade, Taste by day, and the Deck 1 meeting rooms when nothing is on.", "library"),
]

WHALES = [
    ("Where to stand", "Promenade on Deck 3: outdoors, close to the water, both sides. For a warm seat with a forward view, the Crow's Nest.", "crow"),
    ("The bow", "It sometimes opens from Deck 5 forward, early on port mornings. Listen for the announcement.", ""),
    ("When", "The first two hours of light, before the wind makes whitecaps. Every blow is easier to see on flat water.", ""),
    ("Dec 27", "Gray whales off Baja, going your way to the lagoons. The coast is to port (left), 14 miles or more away most of the day.", ""),
    ("Dec 28", "Land's End at about 2 pm, then the mouth of the Sea of Cortez. Humpbacks and dolphins are the ones to look for.", ""),
    ("Dec 29", "Banderas Bay from first light, about 7:15, until docking at 8, and again on the way out, from 5 pm until dark. This is the best humpback water of the trip.", ""),
    ("Dec 31", "Cabo, from the tender and from the deck after sailing at 2 pm.", ""),
    ("How to look", "Scan slowly by eye for a puff or a splash, then raise the binoculars. Call it by the clock: the bow is 12.", ""),
]
STARS = [
    ("Where", "The Sun Deck on 11, away from the pool lights. Some of the ship stays lit all night, so shield your eyes with your hands.", "sundeck"),
    ("When", "After dinner early in the week, before the moon is up. By New Year's Eve the sky stays dark until about 2 am.", ""),
    ("First, get used to the dark", "Give it 15 minutes without a bright phone. The guide has a dark mode if your phone does.", ""),
    ("Look down too", "On a moonless night the wake can glow blue-green with plankton.", "seapool"),
]

GAMES6 = [
    ("Team trivia", "Around 4 pm by the pianos on past sailings. Ask how large a team can be.", "piano"),
    ("Pickleball round robin", "Doubles with two resting, swap every seven points. Paddles are free, lessons too.", "court"),
    ("Three pairs, three sports", "Ping-pong, cornhole and pickleball. Two points a win, losers buy the milkshakes.", "gelato"),
    ("Card night", "The Game Room, or a Deck 1 meeting room. Rules for good six-player games are under Play. Bring your own deck.", "gameroom"),
    ("Photo hunt", "One hour, two teams of three: a dolphin in art, the oldest-looking map, a Dutch word, someone's towel animal, the best sea view.", "atrium"),
    ("Whale bingo", "First to spot a blow, a dolphin, a frigatebird, a turtle and another ship. Tick them off under Play.", "crow"),
    ("Blind tasting", "Everyone brings one thing from the café or the deli to the table. Eyes shut, guess the dish.", "grand"),
    ("Guess the noon position", "Everyone writes down latitude and longitude, then checks a phone's compass app. Closest wins dessert first.", ""),
    ("Karaoke, or Deal or No Deal", "Both have been on recent programs. Watch the app for the time.", ""),
]

GOOD_TO_KNOW = [
    ("Dress", "In the evening, no shorts, swimwear, tank tops or ripped jeans in the sit-down restaurants. The Lido stays casual. A week usually has two Dressy Nights, probably about Dec 27 and Dec 31.", ""),
    ("Dinner", "Open seating from 5 to 9 pm, or a fixed time. Book in the app; the 6:30 to 7:30 slots go first.", "dining2"),
    ("Laundry", "There's no self-service laundry. A bag handed in by 9 am comes back the next day.", ""),
    ("Water bottles", "Plastic bottles of water can't be brought on, even in port. Bring a refillable one and fill it at the Lido drinks station.", "lidomarket"),
    ("Outlets", "U.S. and European sockets. No surge protectors, irons, steamers or kettles.", ""),
    ("Smoking", "Only in a marked part of the Sea View Bar and by people playing in the casino.", "seabar"),
    ("Seasick?", "Go low and central, look at the horizon, eat something plain. The Medical Center is on Deck A.", "medical"),
    ("Orange Party", "Common on Holland America. Not confirmed for this sailing, but an orange shirt takes no space.", ""),
]

# ---------------------------------------------------------------- football. Kickoffs in Eastern time; build.py turns them into ship time
CFP = [
    {"bowl": "Fiesta Bowl", "date": "2026-12-30", "et": "19:30", "a": ("2", "Utah"), "b": ("7", "Miami"), "tv": "TNT", "note": "Half an hour after leaving Mazatlán.", "sky": "Glendale, Arizona"},
    {"bowl": "Cotton Bowl", "date": "2027-01-01", "et": "12:00", "a": ("3", "Notre Dame"), "b": ("11", "Iowa"), "tv": "TNT", "note": "First of three on New Year's Day.", "sky": "Arlington, Texas"},
    {"bowl": "Peach Bowl", "date": "2027-01-01", "et": "16:00", "a": ("1", "Georgia"), "b": ("8", "BYU"), "tv": "ABC, ESPN", "note": "The top seed's first game.", "sky": "Atlanta"},
    {"bowl": "Rose Bowl", "date": "2027-01-01", "et": "20:00", "a": ("4", "Wake Forest"), "b": ("5", "Texas"), "tv": "ESPN", "note": "Sunset is about 6 pm, so step outside at the start.", "sky": "Pasadena, California"},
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
    ("Broncos", "No game while you're aboard. They host Buffalo on Christmas Day, then play at New England on the weekend of Jan 2. The NFL hadn't set the day when this was checked on Dec 21: it could be Saturday, Jan 2 at 1:30 pm or 5 pm in San Diego."),
    ("Seahawks", "No game while you're aboard. They host the Rams on Christmas Day, then play at Carolina on Sunday, Jan 3 at 10 am Pacific on FOX."),
]
WATCH = [
    "Try your cabin TV first, then the bars. Koningsdam has no sports bar, and Holland America doesn't promise any game.",
    "Ask Guest Services on the first day which games they'll show and where. Past guests have watched playoffs on the big screen over the Lido Pool on this class of ship.",
    "We couldn't confirm which channels the ship carries. ESPN is the likeliest, and at sea it can be an international version. The Fiesta and Cotton Bowls are on TNT. Don't count on anything that streams, such as Prime Video.",
    "The two semifinals are Jan 14 and 15, and the final is Jan 25, all after you're home.",
]
