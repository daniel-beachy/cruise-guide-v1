"""What each place on the ship map is, plus search answers and quick picks. Ids match src/ship_plan.py.
Prices are menu copies and dated reports from late 2026 (see the note on the Ship page), before the 20% service charge
unless said otherwise. Nothing here is a schedule: the Navigator app has the times for this sailing."""

def v(name, what, when="", cost="", tip="", aka="", short=None):
    d = {"name": name, "what": what}
    for k, x in (("when", when), ("cost", cost), ("tip", tip), ("aka", aka), ("short", short)):
        if x:
            d[k] = x
    return d

APP = "Hours are in the Navigator app."
VENUES = {
    # Deck A
    "medical": v("Medical Center", "Doctor and nurses, next to the forward elevators on the deck below Deck 1.", cost="Visits are billed.", aka="doctor nurse sick seasick medicine hurt emergency hospital"),
    "tender-f": v("Forward tender platform", "One of the two places at the waterline where the small boats to Cabo load, with a door on each side of the ship.", "Cabo day. Go only when your group is called.", tip="The crew announces which platform is in use.", aka="tender boat cabo ashore", short="Tenders"),
    "tender-m": v("Midship tender platform", "One of the two places at the waterline where the small boats to Cabo load, with a door on each side of the ship.", "Cabo day. Go only when your group is called.", tip="The crew announces which platform is in use.", aka="tender boat cabo ashore", short="Tenders"),
    # Deck 1
    "stuyvesant": v("Stuyvesant Room", "Small meeting room. A possible card room when nothing is booked in it.", "Check the door or the app.", "Free", aka="meeting cards", short="Stuyvesant"),
    "halfmoon": v("Half Moon Room", "Meeting room. On past sea days it hosted mahjong.", "Check the door or the app.", "Free", aka="meeting mahjong cards games", short="Half Moon"),
    "hudson": v("Hudson Room", "The biggest meeting room. On past sea days it hosted bridge and church services.", "Check the door or the app.", "Free", aka="meeting bridge cards church service mass games", short="Hudson"),
    "gallery": v("Art Gallery", "Art for sale at the foot of the Atrium. Auctions are held elsewhere on the ship.", "Quiet most of the day.", "Free to look", aka="paintings auction", short="Art Gallery"),
    # Deck 2
    "stage": v("World Stage", "The main theater, with screens wrapped around the room: shows, talks, films and game shows. It fills Decks 2 and 3.", "On past sailings, shows ran at about 7:30 and 9 pm.", "Free", "Come about 20 minutes early. Afterward, the stairs up to Deck 3 clear faster than the elevators.", "theater show movie comedy magic dancers entertainment mainstage"),
    "library": v("Library", "Small reading room and the home of the ship's games and puzzles.", "Any quiet hour.", "Free", "The good games go early on sea days, so bring your own deck of cards.", "books read quiet puzzles board games"),
    "piano": v("Piano Bar", "Pianists playing requests. The daily program may still call it Billboard Onboard. It was opened up toward the Rolling Stone Lounge in 2026.", "On past sailings: trivia about 4 pm, music about 7:15 to 10:30 pm.", "Music free, drinks extra", "A six-person table makes a full trivia team.", "billboard onboard piano sing singalong music trivia bar"),
    "rolling": v("Rolling Stone Lounge", "The house rock and pop band, with a dance floor.", "On past sailings, about 8 pm to midnight.", "Music free, drinks extra", aka="rock room band dance dancing live music", short="Rolling Stone"),
    "notes": v("Notes", "Open seating between the Piano Bar and the Rolling Stone Lounge.", "Evenings, when both rooms have music.", "Free to sit", "You can watch either stage from here.", "whiskey whisky seats lounge"),
    "bbking": v("B.B. King's Blues Club", "Blues and soul band at night. By day it's used for trivia, bingo and dance lessons.", "On past sailings, the band played about 8:15 to 11:15 pm.", "Music free, drinks extra", "Get there before the first set. There aren't many seats.", "blues soul band dance dancing live music trivia bingo lincoln center", short="B.B. King's"),
    "merabella": v("Merabella", "Fine jewelry and watches.", "At sea. Shops normally close in port.", aka="jewelry watches rings shop"),
    "shops2": v("Shops", "Clothing, gifts, watches and small necessities, on Decks 2 and 3.", "At sea. Shops normally close in port.", aka="store gifts souvenirs sunscreen toothpaste sundries duty free"),
    "pinnacle": v("Pinnacle Grill", "The ship's steakhouse.", "Dinner, plus lunch on some sea days.", "Dinner $57, lunch $29 (Dec 2026), plus 20%", "Lunch is the cheaper way to try it. Book in the app.", "steak steakhouse dinner anniversary special specialty fancy"),
    "atrium": v("Atrium", "The open middle of the ship, three decks tall, with a steel sculpture shaped like the strings of a harp.", "Any time.", "Free", "The easiest place to meet up. Stairs here join Decks 2 and 3.", "meet meeting point center centre lobby sculpture"),
    "seldemer": v("Sel de Mer", "Seafood restaurant with a French and Mediterranean menu, next to the Atrium.", "Dinner.", "$55 (Dec 2026), plus 20%", aka="fish seafood french dinner specialty"),
    "ocean": v("Ocean Bar", "Cocktail bar on the Atrium with light live music.", "Before dinner.", "Cocktails $12 to $14, plus 20%", "Slot machines took over some of the seating in spring 2026. They were called temporary.", "cocktails drinks music martini"),
    "taste": v("Taste", "Small wine bar that also hosts tastings.", "Afternoon or before dinner.", "Drinks extra. Tastings were $35 to $49 in spring 2026.", "One of the emptier bars on the ship.", "wine tasting quiet bar"),
    "orange": v("Club Orange", "Private dining room for suite guests and Club Orange members.", "Breakfast and dinner.", "Membership upgrade, from about $25 per person per day", aka="priority suite dining"),
    "dining2": v("Dining Room", "The main sit-down restaurant, two decks tall at the stern, with windows over the wake.", "Dinner 5 to 9 pm, or your fixed time (5:00 or 7:30). Also breakfast, and afternoon tea on sea days.", "Included. A few steaks and lobster cost extra.", "Sea-day breakfast here is calmer than the Lido.", "main restaurant dinner breakfast tea afternoon tea brunch mdr included"),
    # Deck 3
    "stage3": v("World Stage, upper level", "The upper seats of the main theater.", "On past sailings, shows ran at about 7:30 and 9 pm.", "Free", "Enter from the forward end of Deck 3.", "theater show balcony", short="World Stage"),
    "casino": v("Casino", "Slots and tables. It was enlarged in 2026.", "At sea. It closes in port.", "Your own money. 18 and over.", "People playing may smoke here. For fresh air, walk past it on the outside deck.", "slots blackjack poker roulette gambling smoking"),
    "shops3": v("Shops", "Clothing, gifts, watches and small necessities, on Decks 2 and 3.", "At sea. Shops normally close in port.", aka="store gifts souvenirs sunscreen toothpaste sundries duty free"),
    "future": v("Future Cruises", "Desk for booking another cruise.", APP, "Free to ask", aka="book next cruise"),
    "guest": v("Guest Services", "The front desk: bill questions, lost and found, key cards, cabin problems.", "Go in the evening rather than the last morning, when everyone does.", "Free", aka="front desk help reception bill lost found key card money account pursers"),
    "grand": v("Grand Dutch Café", "Coffee bar with Dutch snacks: pancakes, pea soup and small plates.", "Snacks 11:30 am to 8 pm. Bitterballen 4:30 to 8 pm.", "Snacks included. Coffee $2.75 to $4, tea $3.25, beer $8.", "A good lunch when the Lido is packed.", "coffee latte espresso tea pancakes snack pastry bitterballen beer pea soup lunch cafe", short="Grand Dutch Café"),
    "photo": v("Portrait Studio and Photo Gallery", "Where the ship's photographers take and sell pictures.", "Evenings, especially dressy nights.", "Prints are extra", aka="pictures photos photographer portraits", short="Photo Gallery"),
    "dining3": v("Dining Room, upper level", "The upper floor of the main restaurant, over the wake.", "Dinner 5 to 9 pm, or your fixed time (5:00 or 7:30).", "Included. A few steaks and lobster cost extra.", aka="main restaurant dinner included", short="Dining Room"),
    # Cabin decks
    "neptune": v("Neptune Lounge", "Private lounge for guests in Neptune and Pinnacle suites.", APP, "Suite guests only", aka="suite concierge lounge"),
    "bridge": v("Bridge", "Where the officers steer the ship. Crew only.", aka="captain navigation wheelhouse"),
    # Deck 9
    "gym": v("Fitness Center", "Treadmills, bikes, weights and a class room, looking out over the bow.", "6 am to 9 pm. Age 16 and up.", "Free. Some classes are $20.", "Busiest early, above all on the first sea day. Try after 9 or 10 am, or at mealtimes.", "gym exercise treadmill weights yoga pilates workout spin", short="Gym"),
    "spa": v("Greenhouse Spa and Salon", "Massage, facials, hair and nails.", "8 am to 10 pm.", "Extra, plus 18%", "Ask about discounts on port days.", "massage facial haircut hair nails barber spa", short="Spa & Salon"),
    "hydro": v("Hydro Pool", "Big warm jet pool with heated loungers, steam and sauna nearby. 18 and over.", "Cool evenings.", "A paid pass. Ask the spa for this sailing's price.", aka="hot tub thermal suite sauna steam jacuzzi warm spa pool"),
    "lidopool": v("Lido Pool", "The main pool and hot tubs, under a glass roof that slides shut in bad weather. Films play on the big screen.", "Early for a quiet swim. On past sailings, films ran at about 8 pm.", "Free", "Loungers left empty for more than 30 minutes get cleared. Decks 10 and 11 have more.", "swim swimming hot tub jacuzzi movie film big screen pool"),
    "lidobar": v("Lido Bar", "Pool bar.", "Pool hours.", "Drinks extra", aka="drinks beer cocktail pool bar"),
    "gelato": v("Gelato and Juice Bar", "Gelato, milkshakes, cold brew and fresh juice.", "Afternoons.", "Extra. Shakes $5.75 to $7.75.", aka="ice cream gelato juice smoothie milkshake shake cold brew coffee", short="Gelato & Juice"),
    "divein": v("Dive-In", "Burgers, hot dogs and fries by the pool.", "Reported 11:30 am to 6 pm.", "Included", "Good for a late lunch after a port day.", "burger burgers fries hot dog grill quick lunch included"),
    "canaletto": v("Canaletto", "Small Italian restaurant beside the Lido Market.", "Dinner.", "$29 (Dec 2026), plus 20%", "The gentlest price of the specialty restaurants.", "italian pasta dinner specialty"),
    "lidomarket": v("Lido Market", "The buffet, with stations down both sides of the ship. Water, coffee, tea and lemonade are free here.", "Breakfast, lunch, dinner and a late snack. Quietest before 8 and after 9 am.", "Included", "The tables at the back and outside fill last.", "buffet breakfast lunch dinner coffee tea water food salad omelet late snack included bottle refill"),
    "seabar": v("Sea View Bar", "Bar by the pool at the stern. Part of it is the ship's outdoor smoking area.", "Sunset.", "Drinks extra", aka="smoking smoke drinks sunset wake bar"),
    "seapool": v("Sea View Pool", "Pool at the very back of the ship, over the wake. 18 and over.", "Early, or whenever the Lido Pool is loud.", "Free", aka="adults quiet pool wake swim sunset aft stern", short="Sea View Pool"),
    # Deck 10
    "sparooms": v("Spa treatment rooms", "Upstairs rooms of the spa, joined to Deck 9 by a spiral stair.", "By appointment.", "Extra, plus 18%", aka="massage", short="Spa rooms"),
    "deli": v("New York Deli & Pizza", "Pizza made to order, sandwiches and salads, looking down on the pool.", "Pizza 11:30 am to midnight. Deli until 8:30 pm.", "Included", "The best answer to hunger at 10 pm.", "pizza sandwich late night snack slice lunch bagel popcorn included", short="Deli & Pizza"),
    "panorama": v("Panorama Bar", "Bar looking down on the Lido Pool and its movie screen.", "Afternoons, and film nights.", "Drinks extra", aka="drinks pool view bar movie"),
    "kids": v("Kids Club", "Supervised play in three groups: 3 to 6, 7 to 11 and 12 to 17.", APP, "No fee found. No babysitting.", aka="children teens club hal family loft"),
    "sushi": v("Sushi Bar", "Sushi and small plates by chef Masaharu Morimoto. Older maps call it Nami.", "Dinner.", "By the plate: rolls $11 to $16", aka="nami morimoto japanese fish specialty"),
    "tamarind": v("Tamarind", "Restaurant with dishes from across Asia, high at the back of the ship.", "Dinner.", "$39 (Dec 2026), plus 20%", "Book early. It's a favorite for a group dinner.", "asian chinese thai japanese dinner specialty"),
    "tambar": v("Tamarind Bar", "Small cocktail bar with sea views.", "Before dinner.", "Drinks extra", aka="cocktails drinks quiet bar view sunset"),
    # Deck 11
    "dome": v("Pool roof", "The sliding glass roof over the Lido Pool. The jogging track runs around it.", aka="dome sliding roof"),
    "track": v("Jogging track", "A loop around the pool roof. About 12 laps make a mile.", "Before the sun gets high.", "Free", "Deck 3's outside walk is shadier: about 3 laps to a mile.", "run running walk walking laps exercise jog"),
    "court": v("Sport Court", "Pickleball and basketball.", "On past sailings, open play was about 8 am and 3 pm.", "Free", "Six people can rotate doubles.", "pickleball basketball tennis sports game"),
    "sundeck": v("Sun Deck", "Open deck and loungers, higher and quieter than the pool.", "Sunset, or after dark for stars.", "Free", "Lights stay on around the ship, so find a corner out of the glare.", "sun loungers sunset stars stargazing quiet outside tan"),
    # Deck 12
    "crow": v("Crow's Nest", "Glass-walled lounge across the whole front of the ship, with a café, a bar, games and puzzles.", "First light for whales. Early on sea days for a window seat.", "Free to sit. Coffee and drinks extra.", "The best indoor view aboard. Older guides call the café Explorations Café.", "view coffee latte cafe explorations quiet whales whale watching puzzles games bar lounge lookout bow front", short="Crow's Nest"),
    "gameroom": v("Game Room", "Tables for cards and board games.", "Claim a table before about 10 on sea days.", "Free", "Games also live in the Library on Deck 2.", "cards board games bridge puzzle table"),
    "shorex": v("Shore Excursions", "The tour desk.", "The day before a port.", "Tours extra", "Ask here about tender tickets and where tours meet.", "tours excursion port tickets tender maps shuttle"),
    "artstudio": v("Art Studio", "Hosted crafts: watercolor, origami, doodling, calligraphy.", "Sea days.", "Most sessions free. Some, like canvas painting, cost extra.", aka="crafts painting watercolor origami class art"),
    "retreat": v("The Retreat", "Open deck behind the Crow's Nest with cabanas to rent. Adults only.", "9 am to 5 pm.", "Extra. Ask aboard for the price.", aka="cabana cabanas shade private sun adults"),
}

# Search words that aren't a place on the plan: words, title, answer, places to offer.
ANSWERS = [
    ("laundry|laundromat|washing machine|washer|dryer|iron|dry cleaning", "There's no self-service laundry", "No Holland America ship has one. Use the bag in your cabin: about $30 to $35 a bag, or roughly $10.50 a day per cabin for unlimited (2025 and 2026 reports). In by 9 am, usually back the next day. Irons and steamers aren't allowed in cabins.", None),
    ("wifi|wi fi|internet", "Wi-Fi is a paid plan", "The Navigator app works on the ship's network without one: airplane mode on, ship Wi-Fi on.", None),
    ("smoking|smoke|cigarette|vape", "Where smoking is allowed", "Only the marked part of the Sea View Bar, and people playing in the casino. Not in cabins or on verandahs: the fee is $250 a day.", ["seabar"]),
    ("football|sports|game on tv|nfl|sports bar", "There's no sports bar on the plan", "Holland America doesn't promise games. Check the cabin TV first, then ask Guest Services on day one whether a big game will be shown and where.", ["guest", "lidopool"]),
    ("water|bottle|refill", "Free water", "The Lido Market drink stations have water, tea, coffee and lemonade. Plastic bottles of water can't be brought aboard, even from port.", ["lidomarket"]),
    ("whale|whales|dolphin|dolphins", "Best places to look for whales", "Outdoors: the covered walk around Deck 3, low and close to the water, on both sides. Indoors: the Crow's Nest. The Sun Deck is highest.", ["crow", "sundeck"]),
    ("star|stars|stargazing|milky way", "Best places for stars", "Try the Sun Deck, away from the lights. No deck is promised dark. The Night sky section on the Trip tab says when the moon is out of the way.", ["sundeck"]),
    ("promenade|outside walk|fresh air", "The Promenade", "The covered outside walk all the way around Deck 3. About 3 laps make a mile. It can close in high wind.", None),
    ("room service", "Room service", "Open 24 hours, and most of it is included. Free breakfast in your cabin from 6 to 11 am. Some dishes cost extra.", None),
    ("tender|tenders", "Tenders in Cabo", "The small boats load at the waterline on Deck A. Listen for which platform and which group is called.", ["shorex"]),
]

# Quick picks above the search results: name, then (place, why).
WANTS = [
    ("Coffee", [("grand", "coffee $2.75 to $4, free snacks"), ("crow", "café with the best view"), ("lidomarket", "free drip coffee and tea")]),
    ("Quick bite", [("deli", "pizza until midnight, free"), ("divein", "burgers by the pool, free"), ("grand", "Dutch snacks to 8 pm, free"), ("lidomarket", "the buffet, free")]),
    ("Quiet", [("library", "small reading room"), ("crow", "best early, with a view"), ("taste", "often empty by day"), ("hudson", "Deck 1 rooms, when unbooked"), ("sundeck", "open air, fewer people"), ("seapool", "adults only")]),
    ("Dinner", [("dining2", "included"), ("lidomarket", "buffet, included"), ("canaletto", "Italian, $29"), ("tamarind", "Asian, $39"), ("seldemer", "seafood, $55"), ("pinnacle", "steak, $57"), ("sushi", "by the plate")]),
    ("Pools", [("lidopool", "main pool, roof closes"), ("seapool", "adults only, over the wake"), ("hydro", "warm jets, paid pass")]),
    ("Gym", [("gym", "6 am to 9 pm"), ("track", "12 laps to a mile"), ("court", "pickleball and basketball")]),
    ("Music", [("piano", "piano requests"), ("rolling", "rock and pop"), ("bbking", "blues and soul"), ("ocean", "light music before dinner"), ("stage", "the main show")]),
    ("Games", [("gameroom", "tables for cards and boards"), ("library", "borrow games here"), ("crow", "puzzles with a view"), ("casino", "slots and tables")]),
    ("Views", [("crow", "over the bow, indoors"), ("sundeck", "highest open deck"), ("seapool", "over the wake"), ("retreat", "cabanas, extra")]),
    ("Help", [("guest", "front desk"), ("medical", "doctor and nurses"), ("shorex", "tours and tender questions")]),
]

# One line for each deck.
TIPS = {
    "A": "Only two things matter to guests here: the Medical Center and the doors to the Cabo tenders.",
    "1": "Cabins at both ends, meeting rooms and the Art Gallery in the middle.",
    "2": "The evening deck: music rooms forward, restaurants in the middle and at the stern.",
    "3": "The outside walk goes all the way around: about 3 laps to a mile.",
    "4": "Cabins only. The lifeboats hang just outside, so many verandahs look partly at a boat.",
    "5": "Cabins only. On past sailings the open bow was reached from the forward end here, only when announced.",
    "6": "Cabins only.", "7": "Cabins, and the Neptune Lounge for suite guests.", "8": "Cabins, with the bridge at the bow.",
    "9": "Pools, buffet, gym and spa.", "10": "Looks down on the pool. Pizza midship, Tamarind at the stern.",
    "11": "Cabins at the bow, then open deck. Only the starboard pair of the aft elevators comes up here.",
    "12": "The top: Crow's Nest in front, cabanas behind.",
}

# Cabin category on the official plan: what it is, map color, note.
TYPES = {
    "PS": ("Pinnacle Suite", "su", "1,290 sq ft with verandah"), "SQ": ("Neptune Spa Suite", "su", "465 to 502 sq ft with verandah"),
    **{k: ("Neptune Suite", "su", "465 to 502 sq ft with verandah") for k in ("SA", "SB", "SC")},
    **{k: ("Signature Suite", "su", "393 to 400 sq ft with verandah") for k in ("SS", "SY")},
    **{k: ("Vista Suite", "vi", "260 to 356 sq ft with verandah") for k in ("A", "AS", "B", "BC")},
    **{k: ("Verandah", "ve", "228 to 405 sq ft with verandah") for k in ("V", "VA", "VB", "VC", "VD", "VE", "VF", "VS")},
    "VH": ("Verandah, partly blocked view", "ve", "A lifeboat takes up part of the view"), "VQ": ("Spa Verandah", "ve", "228 to 405 sq ft with verandah"),
    "FA": ("Family Ocean-view", "ov", "222 to 231 sq ft, a window"), "FB": ("Family Ocean-view", "ov", "222 to 231 sq ft, a window"),
    **{k: ("Large Ocean-view", "ov", "175 to 282 sq ft, a window") for k in ("C", "D", "E", "F")},
    "OO": ("Single Ocean-view", "ov", "127 to 172 sq ft, for one"), "CQ": ("Spa Ocean-view", "ov", "175 to 282 sq ft, a window"),
    **{k: ("Interior", "in", "143 to 225 sq ft, no window") for k in ("I", "J", "K", "L", "N")}, "IQ": ("Spa Interior", "in", "143 to 225 sq ft, no window"),
}
