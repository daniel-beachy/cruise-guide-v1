"""Fetch the forecast for the sailing and save it to data/forecast.json (src/build.py reads that file).

    python3 scripts/forecast.py && python3 src/build.py

Weather and waves come from Open-Meteo (free, no key), sea temperature from NASA/JPL's satellite analysis on NOAA's
ERDDAP server. Only places and dates are sent. Ship positions are the guide's own estimates along its route."""
import json, os, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "forecast.json")
# day, place, the hours that matter (ship time), ship clock, and where the ship is at those hours
DAYS = [
    ("2026-12-26", "San Diego", -8, [(12, 32.72, -117.17), (17, 32.70, -117.20), (21, 31.75, -117.05)]),
    ("2026-12-27", "Off northern Baja", -7, [(9, 28.9, -116.0), (13, 27.9, -115.4), (17, 26.9, -114.7), (21, 25.9, -113.9)]),
    ("2026-12-28", "Off southern Baja", -7, [(8, 23.8, -111.4), (12, 23.0, -110.3), (16, 22.5, -109.2), (21, 21.9, -107.8)]),
    ("2026-12-29", "Puerto Vallarta", -6, [(8, 20.66, -105.30), (12, 20.62, -105.30), (16, 20.62, -105.30), (20, 21.0, -105.9)]),
    ("2026-12-30", "Mazatlán", -7, [(8, 23.18, -106.45), (12, 23.20, -106.45), (16, 23.20, -106.45), (21, 23.1, -107.4)]),
    ("2026-12-31", "Cabo San Lucas", -7, [(8, 22.87, -109.89), (12, 22.87, -109.89), (17, 23.2, -110.6), (22, 24.2, -111.9)]),
    ("2027-01-01", "Off northern Baja", -7, [(9, 26.6, -114.2), (13, 27.5, -115.2), (17, 28.6, -115.7), (21, 29.7, -116.1)]),
    ("2027-01-02", "San Diego", -8, [(9, 32.72, -117.17), (12, 32.72, -117.17), (16, 32.72, -117.17)]),
]
TOWNS = {"2026-12-26": (32.72, -117.17), "2026-12-29": (20.62, -105.23), "2026-12-30": (23.20, -106.42), "2026-12-31": (22.89, -109.91), "2027-01-02": (32.72, -117.17)}
SEA = [("La Jolla", 32.86, -117.28), ("Puerto Vallarta", 20.60, -105.45), ("Mazatlán", 23.15, -106.50), ("Cabo", 22.87, -109.88)]


def get(url, **q):
    with urllib.request.urlopen(url + ("?" + urllib.parse.urlencode(q, safe=",") if q else ""), timeout=180) as r:
        return json.load(r)


def main():
    days = []
    for iso, place, utc, stops in DAYS:
        span = dict(start_date=(datetime.fromisoformat(iso) - timedelta(days=1)).date().isoformat(), end_date=(datetime.fromisoformat(iso) + timedelta(days=1)).date().isoformat(), timezone="UTC")
        ll = dict(latitude=",".join(str(s[1]) for s in stops), longitude=",".join(str(s[2]) for s in stops))
        wx = get("https://api.open-meteo.com/v1/forecast", **ll, **span, hourly="temperature_2m,wind_speed_10m,wind_direction_10m,cloud_cover", temperature_unit="fahrenheit", wind_speed_unit="mph", cell_selection="sea")
        sea = get("https://marine-api.open-meteo.com/v1/marine", **ll, **span, hourly="wave_height,swell_wave_period,wave_direction", models="ncep_gfswave025,ecmwf_wam025", length_unit="imperial")
        hours = []
        for (hr, la, lo), w, m in zip(stops, wx, sea):
            i = w["hourly"]["time"].index((datetime.fromisoformat(iso) + timedelta(hours=hr - utc)).strftime("%Y-%m-%dT%H:%M"))
            H, S = w["hourly"], m["hourly"]
            both = [S[f"wave_height_{k}"][i] for k in ("ncep_gfswave025", "ecmwf_wam025")]
            both = [x for x in both if x is not None]
            hours.append({"h": hr, "temp": round(H["temperature_2m"][i]), "wind": round(H["wind_speed_10m"][i]), "from": H["wind_direction_10m"][i], "cloud": H["cloud_cover"][i],
                          "waves": [round(min(both)), round(max(both))] if both else None, "period": S["swell_wave_period_ncep_gfswave025"][i], "wavefrom": S["wave_direction_ncep_gfswave025"][i]})
        d = {"date": iso, "place": place, "hours": hours}
        if iso in TOWNS:
            la, lo = TOWNS[iso]
            t = get("https://api.open-meteo.com/v1/forecast", latitude=la, longitude=lo, start_date=iso, end_date=iso, timezone="auto", temperature_unit="fahrenheit", wind_speed_unit="mph", precipitation_unit="inch",
                    daily="temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum,uv_index_max,cloud_cover_mean,wind_speed_10m_max")["daily"]
            d.update(hi=round(t["temperature_2m_max"][0]), lo=round(t["temperature_2m_min"][0]), rain=t["precipitation_probability_max"][0], inches=t["precipitation_sum"][0], uv=round(t["uv_index_max"][0]), cloud=t["cloud_cover_mean"][0], wind=round(t["wind_speed_10m_max"][0]))
        else:
            d.update(hi=max(x["temp"] for x in hours), lo=min(x["temp"] for x in hours), cloud=round(sum(x["cloud"] for x in hours) / len(hours)), wind=max(x["wind"] for x in hours))
        days.append(d)
    old = json.load(open(OUT))["water"] if os.path.exists(OUT) else {}

    def sea_temp(spot):  # slow server: a failed reading keeps the last one, which carries its own date
        name, la, lo = spot
        try:
            r = get(f"https://coastwatch.pfeg.noaa.gov/erddap/griddap/jplMURSST41.json?analysed_sst%5B(last)%5D%5B({la})%5D%5B({lo})%5D")["table"]["rows"][0]
            return name, {"f": round(r[3] * 9 / 5 + 32), "date": r[0][:10]}
        except OSError as e:
            print("sea temperature failed for", name, e)
            return name, old[name]
    with ThreadPoolExecutor(4) as pool:
        water = dict(pool.map(sea_temp, SEA))
    made = datetime.now(timezone(timedelta(hours=-8)))
    json.dump({"made": made.strftime("%Y-%m-%d %H:%M PST"), "days": days, "water": water}, open(OUT, "w"), indent=1, ensure_ascii=False)
    for d in days:
        print(d["date"], d["place"], d["hi"], d["lo"], "rain", d.get("rain"), "wind", d["wind"], "cloud", d["cloud"], [(x["h"], x["wind"], x["from"], x["waves"], x["period"], x["wavefrom"]) for x in d["hours"]])
    print(water)


if __name__ == "__main__":
    main()
