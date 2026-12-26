"""Port days: ideas to filter, day plans that fit the hours, what to skip, fares and food.

Researched Dec 21, 2026 from operators' pages, local press and port guides. `sure` says how solid the prices and
times are: "checked" (a current source states it), "estimate" (worked out) or "varies" (sources disagree, or it
depends on the day). Nothing here is booked.
Beach plans come first, at about $100 a person or less (Daniel, Dec 21). Keep entries to a line or two. Pesos are converted at about 20 to the dollar."""

WANTS = ["Beach", "Snorkel", "Food", "Views", "History", "Wildlife", "Active", "Shopping", "Free", "Easy"]


def I(name, wants, what, time, effort, cost, how="", book="", know="", sure="checked", link=None):
    ws = wants.split()
    assert all(w in WANTS for w in ws), wants
    assert effort in ("Easy", "Moderate", "Active"), effort
    return {"name": name, "wants": ws, "what": what, "time": time, "effort": effort, "cost": cost, "how": how,
            "book": book, "know": know, "sure": sure, "link": link}


def P(name, effort, pitch, cost, steps, late, bring=(), swap=""):
    return {"name": name, "effort": effort, "pitch": pitch, "cost": cost, "steps": steps, "late": late, "bring": bring, "swap": swap}


FIRST, IDEAS, PLANS, SKIP, FARES, PLACES, LANDED = {}, {}, {}, {}, {}, {}, []

# ---------------------------------------------------------------- Puerto Vallarta
FIRST["pv"] = [
    ("Rough surf this week", "On Dec 22, Los Muertos had a yellow flag (swim with care). Seven other beaches were red, no swimming, including Playa de Oro and Conchas Chinas. Officials said high surf could return Dec 24. Look at the flag that morning; loungers, beach restaurants and pools work either way."),
    ("It's a Tuesday", "Hidden Beach on the Marietas is closed. The city's free walking tour is listed for 9:00 and 12:00, not confirmed for Dec 29."),
    ("Go south", "Roadworks by the airport jam the roads north. The old town and the beaches are the other way."),
]

IDEAS["pv"] = [
    I("La Palapa beach club", "Beach Food Easy", "Lounger and umbrella on Los Muertos beach. What you pay comes back as food and drink.",
      "3–5 h", "Easy", "500 pesos ($25), all credited", "Púlpito 105, Zona Romántica. Taxi 15–25 min.", "Reserve for the holiday week. 8:30 to 4.", "No pool.", link=("lapalapapv.com", "https://lapalapapv.com")),
    I("A beach club with a pool", "Beach Easy", "Sapphire Ocean Club, also on Los Muertos: pool, lounger, umbrella and towel. The one to pick under a red flag.",
      "3–5 h", "Easy", "300 pesos ($15), food extra", "Malecón 1, Zona Romántica.", "Ask about Dec 29 first. Normally 9 to 6.", "October price. The holiday price may be higher.", sure="varies"),
    I("Los Muertos Beach and pier", "Beach Food Easy Free", "The town's main beach: restaurants on the sand and a pier shaped like a sail.",
      "2–3 h", "Easy", "Free", "Taxi 15–25 min.", know="Real surf. Swim only under a green or yellow flag."),
    I("Playa de Oro, by the ship", "Beach Free Easy", "The closest sand, less than a kilometer from the ship.",
      "1–2 h", "Easy", "Free", "Walk west from the terminal gate.", know="Red flag, no swimming, on Dec 22."),
    I("Walk the Malecón", "Free Easy Views History", "A flat, car-free mile of seafront and bronze sculptures, ending at the church and the Zona Romántica.",
      "1–1½ h", "Easy", "Free", "Taxi to Hotel Rosita, at the north end."),
    I("The crowned church and main plaza", "Free Easy History", "Our Lady of Guadalupe, the brick church with a crown on its tower.",
      "30 min", "Easy", "Free", "On the Malecón."),
    I("Gringo Gulch and the love bridge", "Free History Views", "Lanes where Hollywood settled in the 1960s. A bridge over the street joined Richard Burton's and Elizabeth Taylor's houses.",
      "45 min", "Moderate", "Free", "Up the steps from Isla Cuale. Steep cobbles."),
    I("The city's free walking tour", "Free History Easy", "Two hours around the old center with a certified guide.",
      "2–3 h", "Easy", "Free, tip 50–100 pesos", "Tourist office in City Hall, opposite the church.", "Listed for Tuesdays at 9:00 and 12:00, not confirmed for Dec 29. +52 322 222 0923."),
    I("Tequila tasting on Isla Cuale", "Food Easy Free Shopping", "A river island of craft stalls, with free tastings at Oscar's distillery area. The longer tasting is paid.",
      "45 min", "Easy", "Free", "Five minutes from the Malecón.", "From 11:00."),
    I("Downtown food tour", "Food History Easy", "Eight tastings around the old town on foot.",
      "3½ h", "Easy", "$59 plus fee and tip", "Lázaro Cárdenas Park, Zona Romántica.", "Vallarta Food Tours, 10:30 start.", sure="varies"),
    I("Noon whale trip", "Wildlife Views", "Three hours with the humpbacks, and an underwater microphone to hear them sing.",
      "12:00–3:00", "Easy", "About $99–110, plus $3 cash", "Eco Explorer, Proa 22, Marina Vallarta. 15–20 min on foot.", "Get the 12:00 time in writing. Check in by 11:30 with photo ID.", "Boats may not run under red flags.", sure="varies"),
    I("Private boat to Los Arcos", "Snorkel Wildlife Views", "Your own boat, captain and gear at the granite arches.",
      "3 h", "Moderate", "$347–421 for up to 7", "Vikingo Charters, by Los Muertos pier.", "Book the 10:00.", "Boats may not run under red flags.", sure="varies"),
    I("Boat to Las Ánimas beach", "Beach Food Views", "A long beach with no road and grilled fish under palm roofs.",
      "5–5½ h", "Easy", "About $30–40 with lunch and taxi", "Taxi 40–50 min to Boca de Tomatlán, then a shared boat.", know="Cash only. Be on a boat back by 1:45."),
    I("The coast trail", "Active Beach Views Free", "Jungle headlands and small coves from Boca de Tomatlán to Las Ánimas, 4.7 km, then a boat back. The first cove, Colomitos, is 40 minutes in.",
      "6–6½ h", "Active", "About $30–50 with transport and lunch", "Taxi to the bridge in Boca.", know="Steep, with narrow ledges. Two liters of water each. Check that boats are running first."),
    I("Mirador de la Cruz", "Free Views Active", "A white cross high over town with the widest view of the bay.",
      "1 h", "Active", "Free", "Up Calle Abasolo: steep streets, then steps. About 350 ft up."),
    I("Zip lines by speedboat", "Active Views", "Nineteen zip lines in the jungle, river pools and a tequila tasting.",
      "5 h", "Active", "$120 plus $2", "The operator says its boat leaves from the cruise terminal.", "Los Veranos, 9:00 only.", sure="varies", link=("losveranoscanopy.com", "https://www.losveranoscanopy.com")),
    I("Vallarta Botanical Garden", "Wildlife Views", "Orchids, hummingbirds and jungle paths in the hills.",
      "5–6 h", "Moderate", "300 pesos ($15)", "65–75 min each way by taxi.", know="Open 9 to 6. Leave by 1:00."),
]

# Phones remember a followed plan by its place in this list, so never reorder or remove one: add at the end and set the
# order on the page in PLAN_ORDER. "The city on foot" is the group's main plan (Dec 25, 2026), with its two backups last here.
PLAN_ORDER = {"pv": [("The main plan", [1]), ("Two backups", [4, 5]), ("Other plans", [0, 2, 3])]}
PLANS["pv"] = [
    P("Beach day, then the old town", "Easy", "Loungers on Los Muertos, lunch on the sand, and a walk along the seafront.", "About $40–60 each",
      [("08:40", "Taxi or Uber to Los Muertos", "15–25 minutes."),
       ("09:15", "Loungers at La Palapa", "500 pesos each, back as food and drink."),
       ("12:00", "Lunch on the sand", ""),
       ("13:15", "Pier, then walk to the church", "About 15 minutes."),
       ("13:45", "Malecón sculptures", ""),
       ("14:30", "Ride back", "25–40 minutes with traffic."),
       ("15:15", "At the terminal", "")],
      "Skip the Malecón. Leave by 2:45 whatever happens.", ["Swimsuit", "Towel", "Sunscreen", "Small peso notes"],
      "Red flag? Sapphire Ocean Club has a pool on the same beach."),
    P("The city on foot", "Moderate", "The seafront, a steep climb to the best view, the church, a tequila tasting, then lunch and the beach. Two taxis, the rest on foot.", "About $35 each",
      [("08:30", "Taxi to Hotel Rosita", "10–20 minutes, to the north end of the Malecón."),
       ("09:00", "Walk the Malecón south", ""),
       ("09:15", "Up Calle Abasolo to the Mirador de la Cruz", "White steps and the view over the bay. Steep, about 350 ft up, an hour round trip. Free. Come down the same way."),
       ("10:15", "The rest of the Malecón", ""),
       ("10:45", "Main plaza and the crowned church", ""),
       ("11:15", "Isla Cuale", "Free tequila tasting at Oscar's distillery area."),
       ("12:00", "Los Muertos: lunch and beach", "10–15 minutes on foot from Isla Cuale. La Palapa is on the sand."),
       ("14:30", "Ride back", "25–40 minutes with traffic. Leave by 2:45 at the latest."),
       ("15:15", "At the terminal", "")],
      "Not at Calle Abasolo by 9:45? Skip the climb. Leave by 2:45 whatever happens.", ["Good shoes", "Water", "Hat", "Swimsuit", "Small peso notes"],
      "Red flag, or too hot? See the second backup."),
    P("Whales at noon", "Easy", "A slow morning by the ship, then three hours with the humpbacks.", "About $125–135 each",
      [("09:15", "Playa de Oro", "The beach by the ship."),
       ("10:15", "Marina boardwalk", "An early light lunch."),
       ("11:30", "Check in at Proa 22", "Photo ID and $3 cash."),
       ("12:00", "Whale trip", "Three hours."),
       ("15:00", "Walk back", "Taxi if you land after 3:20."),
       ("15:30", "At the terminal", "")],
      "If the boat hasn't left by 12:20, cancel.", ["Photo ID", "Motion-sickness pills", "Light jacket", "Binoculars"]),
    P("Jungle trail to a beach with no road", "Active", "The coast trail, a swim on the way, lunch at Las Ánimas and a boat back.", "About $30–50 each",
      [("08:20", "Among the first off", ""),
       ("08:40", "Taxi to Boca de Tomatlán", "40–50 minutes. Ask for the bridge."),
       ("09:30", "Trail to Colomitos", "40–45 minutes, the steepest part."),
       ("10:15", "Swim at the cove", ""),
       ("10:35", "On to Las Ánimas", "70–80 minutes."),
       ("11:55", "Swim and lunch", ""),
       ("13:15", "Shared boat to Boca", "About hourly. Ask when you arrive."),
       ("14:00", "Taxi back", "45–60 minutes."),
       ("15:00", "At the terminal", "")],
      "Not at Colomitos by 10:30? Swim there and walk back. Be on a boat by 1:45.", ["Closed shoes", "2 liters of water each", "Swimsuit", "Cash"]),
    P("Free walking tour instead of the climb", "Easy", "The city's guided tour of the old center, then the Malecón and the beach.", "About $35 each, plus a tip",
      [("08:20", "Taxi straight to the church", "15–20 minutes. Be off the ship promptly."),
       ("09:00", "Walking tour", "About 2 hours, from the tourist office at City Hall, opposite the church."),
       ("11:00", "The Malecón, out and back from the plaza", ""),
       ("12:00", "Los Muertos: lunch and beach", "About 17 minutes on foot from the church."),
       ("14:30", "Ride back", "25–40 minutes with traffic. Leave by 2:45 at the latest."),
       ("15:15", "At the terminal", "")],
      "Missed the 9:00? Walk the Malecón instead. The noon tour would use up the beach time.", ["Walking shoes", "Hat", "Swimsuit", "Small peso notes"],
      "The tour is listed for Tuesdays at 9:00 and 12:00, but isn't confirmed for Dec 29. Tourist office: +52 322 222 0923."),
    P("Hot, tired or a red flag", "Easy", "The same start without the climb, and on the beach by about 11.", "About $35–50 each",
      [("08:30", "Taxi to Hotel Rosita", "10–20 minutes."),
       ("09:00", "Malecón, north to south", "One flat mile, with stops."),
       ("10:00", "Main plaza and the crowned church", ""),
       ("10:40", "Walk to Los Muertos", "About 17 minutes."),
       ("11:00", "Beach or pool, then lunch", "Red flag: stay out of the sea. Sapphire Ocean Club has a pool on the same beach; ask about Dec 29 first."),
       ("14:30", "Ride back", "25–40 minutes with traffic. Leave by 2:45 at the latest."),
       ("15:15", "At the terminal", "")],
      "Taxi straight to Los Muertos. Leave by 2:45 whatever happens.", ["Swimsuit", "Towel", "Sunscreen", "Small peso notes"]),
]

SKIP["pv"] = [
    ("Marietas and Hidden Beach", "Closed on Tuesdays."),
    ("Sayulita, Bucerías, Nuevo Vallarta", "45–60 minutes each way, through the roadworks."),
    ("Yelapa", "Boats back at noon and 4. Neither works."),
    ("Whale trips at 1:00 or 1:30", "Back too late."),
    ("“Free” tours and breakfasts", "Timeshare pitches."),
]

FARES["pv"] = ("Per car, from the terminal", ["To", "Taxi outside the gate", "Uber"], [
    ("Malecón, 10–20 min", "150–200 pesos", "120–150"),
    ("Church, 15–20 min", "180–220", "130–160"),
    ("Los Muertos, 15–25 min", "200–250", "150–180"),
    ("Mismaloya, 30–40 min", "350–450", "300–350"),
    ("Boca de Tomatlán, 40–50 min", "400–550 (est.)", "350–450 (est.)"),
], [
    "Taxis inside the terminal cost more: about $16 to the Malecón and $24 to Los Muertos.",
    "Uber picks up across the avenue by Walmart, not in the port. You need mobile data.",
    "The bus marked Centro or Olas Altas is 11 pesos.",
])

PLACES["pv"] = [
    ("La Palapa", "Los Muertos beach", "Fish tacos, or chilaquiles before noon", "235–255 pesos", "Breakfast 8:30–12, lunch 12–4"),
    ("Marisma Fish Taco", "Naranjo 320, Zona Romántica", "Fried fish and shrimp tacos", "100–200 pesos with a drink", "About 10–6. Cash only"),
    ("Joe Jack's Fish Shack", "Basilio Badillo 212", "Baja fish tacos, fish and chips", "235–265 pesos", "From noon"),
    ("Fredy's Tucán", "Basilio Badillo 245", "A big breakfast", "About 200–270 pesos", "8–2:45. Cash only"),
    ("Tacón de Marlín", "Honduras 145, north of the Malecón", "Smoked-marlin burrito", "115–150 pesos", "About 10:30–5. Cash only"),
]

# ---------------------------------------------------------------- Mazatlán
FIRST["mz"] = [
    ("Stay in and around the old town", "Sinaloa is Level 4, “Do not travel”. U.S. government staff may visit only the historic center and the Malecón up to Route 503. The plans here stay inside that area."),
    ("Recent shootings", "Three in four days. On Dec 19 a man was shot dead in the old town, near Paseo Claussen. On Dec 20 a restaurant worker, and on Dec 22 a pulmonía driver, were shot dead on the Malecón at Avenida Insurgentes. A woman was hurt on Dec 22; reports don't say if she was a visitor. That corner is about 2 km north of the old town, and the plans here don't go there. Ask the ship that morning. Staying aboard is a fine choice too."),
    ("The weakest beach of the three", "Olas Altas is for wading and watching the surf. Save the swim for Cabo."),
    ("Three ships in port", "Expect lines for the port tram. Be at the gate by 3:45."),
]

IDEAS["mz"] = [
    I("Olas Altas beach", "Beach Free Easy Views", "A short city beach under the old seafront hotels, with cafés across the road.",
      "1–2 h", "Easy", "Free", "10 minutes' walk from Plazuela Machado.", know="Open-ocean surf. Wade, don't swim."),
    I("The cliff divers", "Free Easy Views", "Divers leap from a rock more than 14 meters high into a narrow inlet, timing the swell.",
      "30–45 min", "Easy", "Free; tip 50–100 pesos a group", "Paseo Claussen, 10–15 minutes north of Olas Altas.", know="No timetable. Most likely late morning to early afternoon."),
    I("Plazuela Machado", "Free Easy History Food", "The 1837 square at the heart of the old town, with an iron bandstand, painted facades and cafés.",
      "1 h", "Easy", "Free", "End of the blue line from the port."),
    I("Teatro Ángela Peralta", "History Easy", "An 1874 opera house, wrecked by a hurricane in 1975 and reopened in 1992.",
      "20 min", "Easy", "A small fee; not confirmed", "Just off Plazuela Machado.", know="Box office 9–2 and 4–7.", sure="varies"),
    I("Mercado Pino Suárez", "Food History Easy Shopping", "The old covered market. Produce downstairs, small kitchens upstairs.",
      "1 h", "Easy", "A meal is 120–250 pesos ($6–13)", "Three minutes' walk from the cathedral.", know="Cash. Go before 2."),
    I("Paseo Claussen", "Free Easy Views History", "The most sculpture-packed stretch of the seafront, with surf below.",
      "45 min", "Easy", "Free", "North from Olas Altas."),
    I("Aguachile where it was invented", "Food Easy", "Raw shrimp in lime and green chile, in the courtyard at Marde Fondo.",
      "1 h", "Easy", "250 pesos ($12.50)", "Mariano Escobedo 51, near Machado.", know="Opens at noon. Properly hot."),
    I("Seafood over the water", "Food Easy Views", "Ceviche and shrimp on a balcony above the sea at El Sinaloense, with banda music.",
      "1¼ h", "Easy", "286–415 pesos ($14–21)", "Paseo Claussen 802.", know="Opens at 1."),
    I("Archaeology Museum", "History Easy", "The region before the Spanish, a block from the beach.",
      "40 min", "Easy", "145 pesos ($7)", "Sixto Osuna 76.", know="Open 9 to 6."),
    I("Observatorio 1873", "Views History Wildlife", "A funicular to a restored observatory, with rescued birds, iguanas and a view over the old town.",
      "2 h", "Easy", "450–600 pesos ($22–30)", "A short ride from Olas Altas.", know="Open 10 to 6. The advisory doesn't name it either way.", sure="varies"),
]

PLANS["mz"] = [
    P("Seafront and the old town", "Easy", "Breakfast by the waves, the cliff divers, and aguachile near the old square.", "About $40 each",
      [("08:30", "Leave the ship", "Free tram to the gate."),
       ("08:50", "Ride to Olas Altas", "Uber from outside the gate, or a pulmonía."),
       ("09:05", "Breakfast at Looney Bean", "Facing the sea."),
       ("10:05", "Olas Altas beach", "Wade and watch the surfers."),
       ("11:15", "Paseo Claussen and the cliff divers", "10–15 minutes' walk."),
       ("12:30", "Ride to Plazuela Machado", ""),
       ("13:00", "Lunch at Marde Fondo", "Aguachile, or something cooked."),
       ("14:15", "The square and the theater", ""),
       ("14:45", "Blue line back", "25 minutes on foot, or a cart."),
       ("15:10", "At the gate", "Then the tram.")],
      "Ride straight from lunch to the gate.", ["Swimsuit or shorts", "Hat", "Sunscreen", "Small peso notes"]),
    P("Old town and food", "Easy", "The cathedral, the market, the square, a museum and aguachile.", "About $50 each",
      [("08:30", "Leave the ship", "Free tram to the gate."),
       ("08:50", "Ride to the cathedral", "Uber from outside the gate, or a pulmonía."),
       ("09:00", "Breakfast at Panamá", "A bakery-café across the street."),
       ("10:00", "Cathedral", ""),
       ("10:25", "Mercado Pino Suárez", ""),
       ("11:15", "Plazuela Machado and the theater", ""),
       ("12:15", "Archaeology Museum", ""),
       ("13:00", "Lunch at Marde Fondo", ""),
       ("14:20", "Cliff divers", "A five-minute ride."),
       ("14:55", "Ride to the port gate", ""),
       ("15:10", "At the gate", "Then the tram.")],
      "Skip the divers.", ["Walking shoes", "Small peso notes", "Hat"]),
    P("Half a day, then a quiet ship", "Easy", "Coffee by the sea, the old square, and back for lunch and an empty pool.", "About $21 each",
      [("09:00", "Leave after the first rush", "Free tram to the gate."),
       ("09:20", "Ride to Olas Altas", "Uber from outside the gate, or a pulmonía."),
       ("09:30", "Breakfast by the sea", ""),
       ("10:20", "Archaeology Museum", ""),
       ("11:05", "Plazuela Machado", ""),
       ("11:35", "Blue line back", "Or a ride."),
       ("12:00", "At the gate", "")],
      "There are hours to spare.", ["Walking shoes", "Small peso notes"]),
]

SKIP["mz"] = [
    ("A pulmonía tour up the Malecón", "A driver was shot dead there on Dec 22."),
    ("El Faro lighthouse", "It isn't clear that the hill counts as the historic center."),
    ("Stone Island, Deer Island, the aquarium, the mountain towns", "Outside the area the advisory names."),
    ("The Golden Zone", "Four miles off, and only its coast road seems to fit the advisory."),
    ("Cliff-diver “tickets” at the pier", "It's free. Tip the divers."),
]

FARES["mz"] = ("Per cart or car", ["Ride", "Fair price", "Time"], [
    ("Port tram, ship to gate", "Free, required", "5–10 min + line"),
    ("Pulmonía, gate to old town", "200–300 pesos", "5–10 min"),
    ("Pulmonía, short hop", "70–200 pesos", "5 min"),
    ("Uber, port to old town", "100–150 (est.)", "5–10 min"),
], [
    "Agree the total, in pesos, for the whole cart, before you sit down.",
    "The advisory tells U.S. government staff to use app rides or dispatched cars. Pulmonías are street taxis; an Uber does the same trips from outside the port.",
])

PLACES["mz"] = [
    ("Looney Bean", "Paseo Olas Altas 166", "Coffee and breakfast", "About $8–10 (est.)", "7 am–10 pm"),
    ("Panamá", "Facing the cathedral", "Chilaquiles, pastries", "149–189 pesos", "Usually from 7 am; not confirmed here"),
    ("Market kitchens", "Upstairs, Mercado Pino Suárez", "Fried fish, marlin tacos", "120–250 pesos", "Early to mid-afternoon"),
    ("Marde Fondo", "Mariano Escobedo 51", "Aguachile verde", "250 pesos", "From noon"),
    ("El Sinaloense", "Paseo Claussen 802", "Shrimp ceviche", "286 pesos", "From 1 pm"),
]

# ---------------------------------------------------------------- Cabo San Lucas
FIRST["cb"] = [
    ("A short day", "Expect to be ashore around 8:30 (an estimate) and back in the tender line by 12:30."),
    ("Swell decides", "If the harbor master closes the port to small boats, the Arch, snorkel and whale trips stop. Ask before you pay."),
    ("It's New Year's Eve", "No daytime hours for Dec 31 were found for any restaurant, beach club or tour. Message ahead."),
]

LANDED = [("8:30", "Any plan"), ("9:20", "Either beach plan"), ("10:30", "The 10:50 Arch boat, or El Corsario beach"), ("After 11:15", "The craft market, or stay aboard")]

IDEAS["cb"] = [
    I("Lounger on Médano Beach", "Beach Food Easy", "The long main swimming beach, with the Arch across the water. Billygan's is the simple one, SUR the quiet one, Mango Deck the party.",
      "2½–3 h", "Easy", "From about $25, back as food and drink", "Taxi or water taxi $10–15, or 30 minutes on foot.", "Message ahead. All three normally open by 8.", "New Year's Eve minimums may be higher.", sure="varies"),
    I("El Corsario beach", "Beach Free Easy", "A small public beach inside the bay, usually calm, near the ruins of the tuna cannery.",
      "1–2 h", "Easy", "Free", "Seven minutes' walk from the tender.", know="Bring your own mask for a look around. Boats pass close, so stay near shore."),
    I("Snorkel from the sand at Chileno Bay", "Beach Snorkel Active", "A calm cove with a reef you can swim to from the beach. The best snorkeling from shore on this trip.",
      "3 h", "Moderate", "Beach free; taxi about $20–40 a car each way", "20–25 minutes by taxi.", "Agree the fare and an 11:15 pickup with the driver before you go.", "Only if you're ashore by about 9. Bring your own mask and snorkel, and check the flag.", sure="varies"),
    I("The 45-minute Arch boat", "Views Wildlife Easy", "Land's End, the Arch and the sea lion colony.",
      "1¼ h", "Easy", "$16.99 plus tip", "Beside the tender pier.", "Shore Excursioneer, 9:40, with 10:50 as backup.", "No port, no pay.", link=("shoreexcursioneer.com", "https://www.shoreexcursioneer.com/cabo-san-lucas/lands-end-sightseeing-boat.html")),
    I("A private boat for six", "Views Wildlife Easy", "Your own small boat to the Arch and the sea lions.",
      "1¼–1½ h", "Easy", "$100–150 a boat, about $17–25 each", "Along the marina.", "Agree the price at the dock.", "Count the life jackets, and pay at the end."),
    I("Lover's Beach by water taxi", "Beach Views", "The strip of sand beside the Arch.",
      "2–2½ h", "Moderate", "About $20 round trip, plus the park fee", "Water taxis from the marina.", "Set the pickup for 11:15 at the latest.", "Landings stop in a swell. No toilets or shade. Never swim on the Pacific side.", sure="varies"),
    I("Whales by zodiac", "Wildlife Active", "A fast open boat offshore to find humpbacks.",
      "9:00–11:30", "Moderate", "$89, plus $5 cash", "Main marina.", "cabosanlucastours.net, 9:00.", "Bouncy and wet.", link=("cabosanlucastours.net", "https://www.cabosanlucastours.net/Zodiac-Whale-Watching.htm")),
    I("Guided snorkel at Pelican Rock", "Snorkel Wildlife", "45 minutes in the water with a guide, then the sea lions and the Arch.",
      "2¼ h", "Moderate", "$52 with gear", "Cabo Expeditions, 14 minutes' walk along the marina.", "Call +52 624 143 2700 for a start between 9 and 10.", sure="varies", link=("caboexpeditions.com.mx", "https://caboexpeditions.com.mx")),
    I("Kayak at Land's End", "Active Snorkel Views Wildlife", "Paddle toward the Arch, snorkel, and paddle back.",
      "9:00–12:00", "Active", "$109.99 with gear", "Two minutes from the tender pier.", "Shore Excursioneer, 9:00.", "Skip it if there's a swell."),
    I("Parasail over the bay", "Active Views", "A short flight behind a boat.",
      "1¾ h", "Moderate", "$78.99", "Near the tender pier.", "Shore Excursioneer, 9:00 or 10:00."),
    I("Marina walk and craft market", "Free Easy Views Shopping", "Yachts, fishing boats and a giant marlin, with silver, pottery and blankets beside the pier.",
      "1 h", "Easy", "Free", "Starts at the tender pier."),
    I("The old town square", "Free Easy History", "San Lucas church, Plaza Amelia Wilkes, and a little natural history museum with a whale skeleton.",
      "1 h", "Easy", "Free; museum about 50 pesos", "12–15 minutes' walk.", know="The museum opens at 10 at the earliest."),
    I("Fish tacos before the tender", "Food Easy", "Fish, shrimp or smoked-marlin tacos at Los Claros Marina.",
      "1 h", "Easy", "$8–20", "12 minutes from the tender, Plaza de la Danza.", sure="varies"),
]

PLANS["cb"] = [
    P("Beach morning", "Easy", "Loungers and a swim on Médano, facing the Arch.", "About $45–80 each",
      [("08:30", "Land, then a taxi to Médano", "$10–15. Water taxis run too."),
       ("08:55", "Loungers at a beach club", "Billygan's, SUR or Mango Deck."),
       ("11:00", "Tacos on the sand", ""),
       ("11:45", "Taxi back to the marina", ""),
       ("12:00", "Craft market", ""),
       ("12:20", "Tender line", "")],
      "Swim at El Corsario instead, seven minutes from the tender.", ["Swimsuit", "Towel", "Sunscreen", "Cash"]),
    P("The Arch and a swim", "Easy", "The famous rocks and sea lions, then a small calm beach.", "About $25–35 each",
      [("08:30", "Land", "Coffee and the craft market."),
       ("09:25", "Check in for the boat", "Beside the tender pier."),
       ("09:40", "Arch and sea lions", "45 minutes."),
       ("10:40", "El Corsario beach", "Seven minutes' walk."),
       ("11:55", "Walk back", ""),
       ("12:20", "Tender line", "")],
      "Take the 10:50 boat and skip the beach.", ["Swimsuit", "Towel", "Mask", "Cash"],
      "Hungry? Swap the beach for tacos at Los Claros Marina."),
    P("Whale watch", "Moderate", "A fast boat offshore to find humpbacks.", "About $115–130 each",
      [("08:30", "Land and go straight there", "Allow 15 minutes' walk."),
       ("08:45", "Check in", "$5 dock fee."),
       ("09:00", "Zodiac trip", "Two and a half hours."),
       ("11:45", "Quick tacos", ""),
       ("12:10", "Walk to the tender", ""),
       ("12:25", "Tender line", "")],
      "Landing by 8:30 is a gamble. A ship tour goes ashore first, so it's safer.", ["Light jacket", "Motion-sickness pills", "Binoculars", "Cash"]),
]

SKIP["cb"] = [
    ("Santa María beach", "As far as Chileno, with no toilets or shade."),
    ("Boats at 8:00, 8:30, 10:30 or 11:00", "Too early to reach, or back too late. The 10:50 Arch boat is short enough."),
    ("Swimming at Divorce Beach", "Deadly surf."),
    ("San José, Todos Santos, Cabo Pulmo", "Too far for a short day."),
]

FARES["cb"] = ("Fares and fees", ["What", "Price", ""], [
    ("Water taxi, Lover's Beach and back", "About $20", "First offers $40–60"),
    ("Water taxi to Médano", "$10–15 each way", ""),
    ("Taxi in town", "$10–30 a car", "Agree first"),
    ("Uber in town", "$4–10", "Not at the pier"),
    ("Park fee around the Arch", "125 pesos ($6)", "Per person"),
    ("Dock fee", "$2–5 cash", "Some tours include it"),
], [
    "Get a tender number at the time and place in the daily program.",
    "Tender lines run 15–45 minutes at busy times, both ways.",
])

PLACES["cb"] = [
    ("Los Claros Marina", "Plaza de la Danza, 12 min", "Fish, shrimp or marlin tacos", "$10–30", "From 8 or 9"),
    ("Solomon's Landing", "Marina, 11 min", "Chilaquiles, French toast", "", "From 8"),
    ("Baja Cantina Marina", "Docks L-M-N, 14 min", "Breakfast to 11, guacamole", "", "From 7"),
    ("Captain Tony's", "By the marlin statue, 11 min", "Breakfast burrito, pizza", "", "From 5:30 or 6"),
    ("Tacos Guss", "Lázaro Cárdenas, 18 min", "Mixed tacos", "About $2 each", "From 8:30. Cash"),
]
