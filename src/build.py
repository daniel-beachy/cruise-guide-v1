#!/usr/bin/env python3
"""Build the Koningsdam voyage guide: artifact page, standalone offline file, home-screen app bundle."""
import base64, json, math, os, sys
from datetime import datetime, timedelta, timezone
from html import escape as esc

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from content_trip import TRIP, CALLS, LEG_NAMES, POIS, SHIP_SPECS, SHIP_FACTS, HAL_FACTS, CABINS, SITE_URL
from content_today import DAYS, PREP, NOW, OUTLOOK, SUN
import content_onboard as ON
import content_watch as W
import content_activities as A
from content_vibes import VIBES, SD_EMBARK, SD_DISEMBARK, SD_LEAVING
from content_trivia import MORE as TRIVIA_MORE
from content_cards import CARDS
import sky as SKY
from content_ports import PORTS, ZOO, MEXICO, SNORKEL_HOW, TENDER_HOW
import content_ideas as IDEA
from content_play import WILDLIFE, QUIZ, PACKING, DOWNLOADS, GAMES
import build_svg as S
import ship_build as SHIP

M = json.load(open(os.path.join(ROOT, "data", "build-maps.json")))
FC = json.load(open(os.path.join(ROOT, "data", "forecast.json")))
QUIZ = list(QUIZ) + list(TRIVIA_MORE)
PHOTO_CREDITS = {
    'gray': ('José Eugenio Gómez Rodríguez', 'CC BY 3.0', 'Ballena_gris_adulta_con_su_ballenato.jpg'),
    'humpback': ('Juan Cruzado Cortés', 'CC BY 4.0', 'Humpback_whale_breaching_off_Cabo_San_Lucas.jpg'),
    'blue': ('NOAA Photo Library', 'Public domain', 'Anim1754_-_Flickr_-_NOAA_Photo_Library.jpg'),
    'fin': ('Aqqa Rosing-Asvid, Visit Greenland', 'CC BY 2.0', 'Finhval_(1).jpg'),
    'common-dolphin': ('NOAA NMFS', 'Public domain', 'Common_dolphin_noaa.jpg'),
    'bottlenose': ('NASA', 'Public domain', 'Tursiops_truncatus_01-cropped.jpg'),
    'sea-lion': ('Jonathan Eisen', 'CC BY 4.0', 'California_Sea_Lion,_Monterey,_California,_United_States_imported_from_iNaturalist_photo_203598492.jpg'),
    'harbor-seal': ('Charles J. Sharp', 'CC BY-SA 4.0', 'Common_seal_(Phoca_vitulina)_2.jpg'),
    'pelican': ('Frank Schulenburg', 'CC BY-SA 4.0', 'Brown_pelican_in_flight_(Bodega_Bay).jpg'),
    'frigatebird': ('Andrew Turner', 'CC BY 2.0', 'Fregata_magnificens_-Galapagos,_Ecuador_-male-8_(1).jpg'),
    'booby': ('Benjamint444', 'GFDL 1.2', 'Blue-footed-booby.jpg'),
    'mobula': ('Nick Bonzey', 'CC BY-SA 2.0', 'Mobula_breach_2.jpg'),
    'turtle': ('Thierry Caro', 'CC BY-SA 3.0', 'Lepidochelys-olivacea-K%C3%A9lonia-1.JPG'),
    'garibaldi': ('Stan Shebs', 'CC BY-SA 3.0', 'Hypsypops_rubicundus_adult.jpg'),
}

def photo(key, alt):
    b64 = base64.b64encode(open(os.path.join(ROOT, 'photos', key + '.jpg'), 'rb').read()).decode()
    who, lic, f = PHOTO_CREDITS[key]
    return (f'<figure class="photo"><img src="data:image/jpeg;base64,{b64}" alt="{esc(alt)}" width="720" height="450" loading="lazy" decoding="async">'
            f'<figcaption>Photo: <a href="https://commons.wikimedia.org/wiki/File:{f}" target="_blank" rel="noopener">{esc(who)}</a> · {esc(lic)} · cropped</figcaption></figure>')

R = M["route"]
NM_TO_MI = 1.15078

# ------------------------------------------------------------ geometry helpers
def mercator_params():
    (x1, y1), (x2, y2) = R["pts"]["sd"], R["pts"]["pv"]
    l1, l2 = math.radians(-117.1735), math.radians(-105.2520)
    k = (x2 - x1) / (l2 - l1)
    tx = x1 - k * l1
    m1 = math.log(math.tan(math.pi / 4 + math.radians(32.7130) / 2))
    ty = y1 + k * m1
    return k, tx, ty
K, TX, TY = mercator_params()
def inv(x, y):
    lon = math.degrees((x - TX) / K)
    lat = math.degrees(2 * math.atan(math.exp((TY - y) / K)) - math.pi / 2)
    return round(lat, 2), round(lon, 2)

legs_out = {}
leg_times = {"sd_pv": ("2026-12-27T01:00:00Z", "2026-12-29T14:00:00Z"), "pv_mz": ("2026-12-29T23:00:00Z", "2026-12-30T15:00:00Z"),
             "mz_cb": ("2026-12-31T00:00:00Z", "2026-12-31T14:00:00Z"), "cb_sd": ("2026-12-31T21:00:00Z", "2027-01-02T15:00:00Z")}
# Ship clocks change overnight, usually at 2 am: Dec 27 (+1 h), Dec 28 (+1 h), Dec 30 (-1 h), Jan 2 (-1 h). The first three are as the Navigator app lists them; 544 nm is where the ship should be at 2 am on Dec 28.
zones = {"sd_pv": [[0, -8], [153, -7], [544, -6]], "pv_mz": [[0, -6], [104, -7]], "mz_cb": [[0, -7]], "cb_sd": [[0, -7], [646, -8]]}
px_per_nm = []
for leg, L in R["legs"].items():
    sm = [[s[0], s[1], s[2], *inv(s[0], s[1])] for s in L["samples"]]
    for a, b in zip(sm, sm[1:]):
        if b[2] > a[2]:
            px_per_nm.append(math.hypot(b[0] - a[0], b[1] - a[1]) / (b[2] - a[2]))
    legs_out[leg] = {"nm": L["nm"], "s": sm, "dep": leg_times[leg][0], "arr": leg_times[leg][1], "zones": zones[leg]}
PXNM = sum(px_per_nm) / len(px_per_nm)

def parse(t):
    return datetime.fromisoformat(t.replace("Z", "+00:00"))

poi_events = []
for leg, L in legs_out.items():
    for k, (name, text) in POIS.items():
        if k not in R["pts"]:
            continue
        x, y = R["pts"][k]
        best = min(L["s"], key=lambda s: (s[0] - x) ** 2 + (s[1] - y) ** 2)
        off_nm = math.hypot(best[0] - x, best[1] - y) / PXNM
        if off_nm <= 60 and 3 < best[2] < L["nm"] - 3:
            poi_events.append({"leg": leg, "along": best[2], "k": k, "name": name, "text": text, "off": round(off_nm)})
        elif k == "cb" and off_nm <= 60:
            poi_events.append({"leg": leg, "along": best[2], "k": k, "name": name, "text": text, "off": round(off_nm)})
tropic = R["tropic"]

def leg_time_at(leg, along):
    L = legs_out[leg]
    d0, d1 = parse(L["dep"]), parse(L["arr"])
    return d0 + (d1 - d0) * (along / L["nm"])

def zone_at(leg, along):
    z = -8
    for a, off in legs_out[leg]["zones"]:
        if along >= a:
            z = off
    return z

def local(dt, off):
    return (dt + timedelta(hours=off)).strftime("%a %b %d %I:%M %p").replace(" 0", " ")

print("== POI passing times (local where the ship is) ==")
for e in sorted(poi_events, key=lambda e: leg_time_at(e["leg"], e["along"])):
    t = leg_time_at(e["leg"], e["along"])
    print(f'{e["leg"]:6} {e["name"]:22} along {e["along"]:6.1f} nm  off {e["off"]:3} nm  {local(t, zone_at(e["leg"], e["along"]))} (UTC{zone_at(e["leg"], e["along"])})')
for leg, a in tropic.items():
    t = leg_time_at(leg, a)
    print(f"Tropic {leg}: {local(t, zone_at(leg, a))} (UTC{zone_at(leg, a)})")
total_nm = sum(L["nm"] for L in legs_out.values())
print("total nm", total_nm, "mi", round(total_nm * NM_TO_MI), "px/nm", round(PXNM, 3))

# ------------------------------------------------------------ HTML helpers
def icon(name):
    paths = {
        "trip": '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5 13 13l-4.5 2.5L11 11z"/>',
        "ship": '<path d="M3 15h18l-2.5 4.5H5.5z"/><path d="M6 15V10h12v5"/><path d="M9 10V6.5h5V10"/>',
        "ports": '<circle cx="12" cy="5" r="2"/><path d="M12 7v13"/><path d="M8 11h8"/><path d="M4.5 13.5C5 17.5 8 20 12 20s7-2.5 7.5-6.5"/>',
        "play": '<rect x="4" y="4" width="16" height="16" rx="3"/><circle cx="9" cy="9" r="1.1" fill="currentColor"/><circle cx="15" cy="15" r="1.1" fill="currentColor"/><circle cx="15" cy="9" r="1.1" fill="currentColor"/><circle cx="9" cy="15" r="1.1" fill="currentColor"/>',
        "pack": '<rect x="4" y="8" width="16" height="12" rx="2"/><path d="M9 8V5.5h6V8"/><path d="M4 13h16"/>',
    }
    return f'<svg viewBox="0 0 24 24" aria-hidden="true">{paths[name]}</svg>'

VERSION_DATE = "Dec 26, 2026, with activities"  # shown on the page so a phone can be checked: change it with every update
CHEV = '<svg class="chev" viewBox="0 0 24 24" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>'

def h(s):
    return esc(s, quote=False)

def sec(eyebrow, title, body, intro=None, sid=None):
    i = f"<p>{h(intro)}</p>" if intro else ""
    idattr = f' id="{sid}"' if sid else ""
    return f'<section class="sec"{idattr}><header><span class="eyebrow">{h(eyebrow)}</span><h2>{h(title)}</h2>{i}</header>{body}</section>'

def facts_list(items, show=6, more_label="facts"):
    first = "".join(f"<li>{h(x)}</li>" for x in items[:show])
    rest = "".join(f"<li>{h(x)}</li>" for x in items[show:])
    out = f'<ol class="facts card">{first}</ol>'
    if rest:
        out = f'<div class="card"><ol class="facts">{first}</ol><details class="more"><summary>{len(items) - show} more {more_label}</summary><ol class="facts" start="{show + 1}" style="counter-reset:f {show}">{rest}</ol></details></div>'
    return out

def tl(items):
    return '<div class="timeline card">' + "".join(f'<details><summary><b>{h(y)}</b><span>{h(t)}</span></summary><p>{h(d)}</p></details>' for y, t, d in items) + "</div>"

def statgrid(stats):
    return '<div class="statgrid">' + "".join(f"<div><b>{h(v)}</b><span>{h(l)}</span>{f'<small>{h(n)}</small>' if n else ''}</div>" for v, l, n in stats) + "</div>"

def kv_list(cls, items):
    return f'<dl class="{cls}">' + "".join(f"<div><dt>{h(a)}</dt><dd>{h(b)}</dd></div>" for a, b in items) + "</dl>"

def hm(t):
    hh, mm = map(int, t.split(":"))
    return hh + mm / 60

def ampm(t):
    hh, mm = map(int, t.split(":"))
    suf = "am" if hh < 12 else "pm"
    hh = hh % 12 or 12
    return f"{hh}:{mm:02d} {suf}"

# ------------------------------------------------------------ planner
EFFORT = {"Chill": "var(--sea)", "Easy": "var(--c-pv)", "Moderate": "var(--c-cb)", "Active": "var(--accent)"}

def vibe_cards(pid):
    out = '<div class="vibes">'
    for v in VIBES[pid]:
        blocks = "".join(f"<div><dt>{h(w)}</dt><dd>{h(t)}<small>{h(d)}</small></dd></div>" for w, t, d in v["blocks"])
        bring = '<div class="bring"><span class="eyebrow">Bring</span>' + "".join(f"<span>{h(x)}</span>" for x in v["bring"]) + "</div>"
        also = f'<p class="note">{h(v["also"])}</p>' if v.get("also") else ""
        out += (f'<article class="card vibe" style="--ec:{EFFORT[v["effort"]]}"><header><h3>{h(v["name"])}</h3><span class="effort">{h(v["effort"])}</span></header>'
                f'<p class="pitch">{h(v["pitch"])}</p><dl class="steps">{blocks}</dl>{bring}{also}</article>')
    return out + "</div>"


def mins(t):
    hh, mm = map(int, t.split(":"))
    return hh * 60 + mm


def span_words(m):
    hh, mm = divmod(m, 60)
    return " ".join(x for x in (f"{hh} h" if hh else "", f"{mm} min" if mm else "") if x)


def h3(t):
    return f'<h3 class="sub">{h(t)}</h3>'


def ticks(items):
    return '<ul class="ticks">' + "".join(f"<li>{h(x)}</li>" for x in items) + "</ul>"


def first_list(pid):
    crit = ' crit' if pid == "mz" else ""
    return f'<div class="card first{crit}">' + "".join(f"<div><b>{h(a)}</b><p>{h(b)}</p></div>" for a, b in IDEA.FIRST[pid]) + "</div>"


def plan_cards(pid, near=""):
    """Timed day plans. One can be marked as the plan for the day; the Today page then follows it."""
    port, plans = PORTS[pid]["plan"], IDEA.PLANS[pid]
    groups = IDEA.PLAN_ORDER.get(pid) or [("", range(len(plans)))]
    assert sorted(i for _, g in groups for i in g) == list(range(len(plans))), pid
    out, first = "", {g[0]: title for title, g in groups if title}
    for i in (i for _, g in groups for i in g):
        v = plans[i]
        if first.get(i) == "Other plans":
            out += near
        if i in first:
            out += f'<h3 class="eyebrow pinhead">{h(first[i])}</h3>'
        ts = [mins(t) for t, _, _ in v["steps"]]
        assert ts == sorted(ts) and ts[0] >= mins(port["open"]) and ts[-1] <= mins(port["back"]), (pid, v["name"])
        end, gap = v["steps"][-1][0], mins(port["aboard"]) - ts[-1]
        steps = "".join(f'<div data-t="{t}"><dt>{ampm(t)}</dt><dd>{h(n)}{f"<small>{h(d)}</small>" if d else ""}</dd></div>' for t, n, d in v["steps"])
        spare = f'In the tender line at {ampm(end)}' if pid == "cb" else f'Back at {ampm(end)}, {span_words(gap)} before all aboard'
        bring = '<div class="bring"><span class="eyebrow">Bring</span>' + "".join(f"<span>{h(x)}</span>" for x in v["bring"]) + "</div>" if v["bring"] else ""
        swap = f'<p class="note">{h(v["swap"])}</p>' if v["swap"] else ""
        out += (f'<details class="card plan" data-plan="{pid}-{i}" id="{pid}-plan-{i}" style="--ec:{EFFORT[v["effort"]]}"><summary><span class="pl"><b>{h(v["name"])}</b><em>{h(v["pitch"])}</em>'
                f'<small><i class="effort">{h(v["effort"])}</i>{h(v["cost"])}</small></span>{CHEV}</summary><div class="body"><p class="spare">{h(spare)}</p><dl class="steps">{steps}</dl>'
                f'<p class="late"><b>Running late?</b> {h(v["late"])}</p>{swap}{bring}<button class="btn jsonly pick" type="button" data-pick="{pid}-{i}">Follow this plan</button></div></details>')
    return f'<div class="plans">{out}</div>'


SURE = {"checked": "", "estimate": "Prices or times are estimates.", "varies": "Confirm first: sources differ, or it depends on the day."}


def idea_cards(pid):
    ideas, out = IDEA.IDEAS[pid], ""
    count = {w: sum(w in i["wants"] for i in ideas) for w in IDEA.WANTS}
    pills = f'<button class="pill on" type="button" data-w="">All <span class="n">{len(ideas)}</span></button><button class="pill" type="button" data-w="saved">Saved <span class="n">0</span></button>'
    pills += "".join(f'<button class="pill" type="button" data-w="{w}">{w} <span class="n">{count[w]}</span></button>' for w in IDEA.WANTS if count[w])
    for n, i in enumerate(ideas):
        link = f' <a href="{i["link"][1]}" target="_blank" rel="noopener">{h(i["link"][0])}</a>' if i["link"] else ""
        rows = "".join(f"<div><dt>{t}</dt><dd>{h(x)}{link if t == 'Book' else ''}</dd></div>" for t, x in (("Getting there", i["how"]), ("Book", i["book"]), ("Know", i["know"])) if x)
        key = f'{pid}:{i["name"]}'
        out += (f'<div class="ideaw" data-w="{" ".join(i["wants"])}"><details class="card idea"><summary><b>{h(i["name"])}</b><small>{h(i["time"])} · {h(i["cost"])}</small><p>{h(i["what"])}</p></summary>'
                f'<div class="body">{f"<dl class=kv>{rows}</dl>" if rows else ""}<p class="tags"><span>{h(i["effort"])}</span>' + "".join(f"<span>{w}</span>" for w in i["wants"] if w != i["effort"]) + f'</p>{f'<p class="small muted">{SURE[i["sure"]]}</p>' if SURE[i["sure"]] else ""}</div></details>'
                f'<button class="save jsonly" type="button" data-save="{esc(key)}" aria-pressed="false" aria-label="Save {esc(i["name"])}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4h10v16l-5-4-5 4z"/></svg></button></div>')
    return (f'<div class="ideas" data-ideas="{pid}"><div class="chips jsonly filt">{pills}</div><p class="small muted jsonly" aria-live="polite" data-count></p><div class="ideagrid">{out}</div>'
            f'<p class="note" data-empty hidden>Nothing saved yet. Tap the bookmark on an idea to keep it here, on this phone.</p></div>')


def fare_table(pid):
    title, head, rows, notes = IDEA.FARES[pid]
    body = "".join("<tr>" + "".join(f"<td>{h(c)}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="card">{h3(title)}<table class="fares"><thead><tr>{"".join(f"<th>{h(c)}</th>" for c in head)}</tr></thead><tbody>{body}</tbody></table>{ticks(notes)}</div>'


def place_list(pid):
    return '<div class="card places">' + "".join(f"<div><b>{h(n)}</b><small>{h(w)}</small><p>{h(o)}</p><small>{h(" · ".join(x for x in (c, t) if x))}</small></div>" for n, w, o, c, t in IDEA.PLACES[pid]) + "</div>"


def port_bar(port):
    p = port["plan"]
    o0, o1 = hm(p["open"]), hm(p["close"])
    span = o1 - o0
    hours = ""
    for hh in range(math.ceil(o0), int(o1) + 1):
        l = (hh - o0) / span * 100
        hours += f'<span style="left:{l:.2f}%">{hh % 12 or 12}{"a" if hh < 12 else "p"}</span>'
    c = (hm(p["back"]) - o0) / span * 100
    ab = (hm(p["aboard"]) - o0) / span * 100
    ashore = (hm(p["back"]) - o0) - (1.0 if port["id"] == "cb" else 0.5)
    date = next(d["date"] for d in DAYS if d.get("port") == port["id"])
    cd = f'<div class="countdown" data-date="{date}" data-utc="{p["utc"]}" data-aboard="{p["aboard"]}" data-open="{p["open"]}" data-close="{p["close"]}"><span>On board by {ampm(p["aboard"])}</span><b>--</b></div>'
    where = "pier" if port["id"] == "cb" else "gate"
    return (f'{cd}<div class="card portbar"><div class="track" data-open="{p["open"]}" data-close="{p["close"]}">'
            f'<div class="blk ashore" style="left:0;width:{c:.2f}%"><span>About {ashore:.0f} h ashore{" after tender lines" if port["id"] == "cb" else ""}</span></div>'
            f'<div class="blk margin" style="left:{c:.2f}%;width:{ab - c:.2f}%"></div>'
            f'<div class="cut" style="left:{ab:.2f}%"></div></div><div class="hours">{hours}</div>'
            f'<p class="small muted">Ship in port {ampm(p["open"])}–{ampm(p["close"])}. Plan to be back at the {where} by <b>{ampm(p["back"])}</b>; all aboard is about <b>{ampm(p["aboard"])}</b> (dashed line). Confirm in the daily program.</p></div>')


# ------------------------------------------------------------ views
def night_sky():
    rows = SKY.compute()
    W, L, R, T = 400, 62, 8, 26
    rh = 34
    H = T + rh * len(rows) + 30
    span = 16.0
    x = lambda hrs: L + (hrs - SKY.START_H) / span * (W - L - R)
    o = [f'<svg class="chart sky" viewBox="0 0 {W} {H}" role="img" aria-label="Each night from Dec 26 to Jan 1: the darkest stretch runs from the end of twilight until moonrise, growing from about 2 hours on Dec 26 to about 7 hours by Jan 1.">']
    for hh in range(16, 33, 2):
        xx = x(hh)
        o.append(f'<line class="gridl" x1="{xx:.1f}" y1="{T - 4}" x2="{xx:.1f}" y2="{H - 24}"/>')
        lab = f"{hh % 12 or 12}{'a' if hh % 24 < 12 else 'p'}"
        o.append(f'<text class="a" x="{xx:.1f}" y="{H - 12}" text-anchor="middle">{lab}</text>')
    for i, r in enumerate(rows):
        y = T + i * rh
        bh = 18
        o.append(f'<text x="{L - 8}" y="{y + 10}" text-anchor="end" font-weight="600">{r["md"]}</text><text class="a" x="{L - 8}" y="{y + 21}" text-anchor="end">{r["dow"].upper()}</text>')
        # day, twilight, night
        o.append(f'<rect class="s-day" x="{x(SKY.START_H):.1f}" y="{y}" width="{x(r["sunset"]) - x(SKY.START_H):.1f}" height="{bh}" rx="3"/>')
        o.append(f'<rect class="s-twi" x="{x(r["sunset"]):.1f}" y="{y}" width="{x(r["dusk"]) - x(r["sunset"]):.1f}" height="{bh}"/>')
        o.append(f'<rect class="s-night" x="{x(r["dusk"]):.1f}" y="{y}" width="{x(r["dawn"]) - x(r["dusk"]):.1f}" height="{bh}"/>')
        o.append(f'<rect class="s-twi" x="{x(r["dawn"]):.1f}" y="{y}" width="{x(r["sunrise"]) - x(r["dawn"]):.1f}" height="{bh}"/>')
        o.append(f'<rect class="s-day" x="{x(r["sunrise"]):.1f}" y="{y}" width="{x(32) - x(r["sunrise"]):.1f}" height="{bh}" rx="3"/>')
        # moonlit stretch
        m0 = max(r["moonrise"], r["sunset"])
        m1 = min(r["sunrise"], 32)
        if m0 < m1:
            o.append(f'<rect class="s-moon" x="{x(m0):.1f}" y="{y}" width="{x(m1) - x(m0):.1f}" height="{bh}"/>')
        # dark window outline + label
        if r["dark"] > 0.3:
            d1 = min(r["moonrise"], r["dawn"])
            o.append(f'<rect class="s-dark" x="{x(r["dusk"]):.1f}" y="{y - 1}" width="{x(d1) - x(r["dusk"]):.1f}" height="{bh + 2}" rx="3"/>')
            wpx = x(d1) - x(r["dusk"])
            lab = f'{r["dark"]:.1f} h dark' if wpx > 84 else f'{r["dark"]:.1f}h'
            o.append(f'<text class="v s-lab" x="{(x(r["dusk"]) + x(d1)) / 2 - (6 if wpx < 84 else 3):.1f}" y="{y + 12.5}" text-anchor="middle">{lab}</text>')
        # moon icon at moonrise
        mx = x(r["moonrise"])
        k = r["illum"] / 100.0
        o.append(f'<g transform="translate({mx:.1f},{y + bh / 2})"><circle r="6" class="s-moondisc"/><path d="M0,-6 A6,6 0 0 1 0,6 A{abs(6 * (1 - 2 * k)):.2f},6 0 0 {1 if k < .5 else 0} 0,-6 Z" class="s-moonshade"/></g>')
        right = mx + 168 > W - R
        o.append(f'<text class="a" x="{(W - R) if right else (mx + 9):.1f}" y="{y + bh + 9}" text-anchor="{"end" if right else "start"}">rises {SKY.clock(r["moonrise"])} · {r["illum"]}% lit</text>')
    o.append(f'<g transform="translate({L},10)" class="legend"><rect class="s-night" width="12" height="9" rx="2"/><text x="16" y="8">Dark sky</text><rect class="s-moon" x="72" width="12" height="9" rx="2"/><text x="88" y="8">Moon up</text><rect class="s-twi" x="142" width="12" height="9" rx="2"/><text x="158" y="8">Twilight</text><rect class="s-day" x="212" width="12" height="9" rx="2" style="stroke:var(--rule)"/><text x="228" y="8">Day</text></g>')
    o.append("</svg>")
    chart = f'<figure class="card"><div class="svgbox">{"".join(o)}</div><figcaption>Ship time, along the route. "Dark" is after twilight and before moonrise. Last quarter moon is Dec 30.</figcaption></figure>'
    return chart


def do_this(items):
    return f'<div class="card dothis"><span class="eyebrow">Do this</span>{ticks(items)}</div>'


def howto(groups):
    return "".join(f'<div class="card"><h3 class="cardh">{h(a)}</h3>{ticks(b)}</div>' for a, b in groups)


def pairs(items, note=""):
    return ('<div class="card"><dl class="dl">' + "".join(f"<div><dt>{h(a)}</dt><dd>{h(b)}</dd></div>" for a, b in items) + "</dl>"
            + (f'<p class="small muted">{h(note)}</p>' if note else "") + "</div>")


def watch_card(kind, iso, best, body, first):
    """One date, folded. app.js opens the one for today (or tonight)."""
    return (f'<details class="card watch" data-{kind}="{iso}"{" open" if first else ""}><summary><span><b>{dow(iso)} {md(iso)}</b><small>{h(best)}</small></span>'
            f'{CHEV}</summary><div class="body">{body}</div></details>')


def sky_page():
    r5 = lambda x: SKY.clock(round(x * 12) / 12)
    nights = {r["md"]: r for r in SKY.compute()}
    out = ""
    for n, (iso, best, points, steps, note, chg) in enumerate(W.SKY_NIGHTS):
        r = nights[md(iso)]
        fc = next(d for d in FC["days"] if d["date"] == iso)
        cl = min(fc["hours"], key=lambda x: abs(x["h"] - 21))["cloud"]
        sky = "Clear" if cl < 20 else "Partly cloudy" if cl < 60 else "Mostly cloudy"
        facts = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in (("Sunset", r5(r["sunset"])), ("Fully dark", r5(r["dusk"])), ("Moonrise", r5(r["moonrise"])), ("First light", r5(r["dawn"] + chg)), ("Moon", f'{r["illum"]}% lit'), ("Forecast", sky)))
        st = "".join(f"<div><dt>{h(a)}</dt><dd>{h(b)}<small>{h(c)}</small></dd></div>" for a, b, c in steps)
        out += watch_card("night", iso, best, f'<dl class="readout">{facts}</dl><p class="small"><b>The ship points {h(points[0].lower() + points[1:])}</b></p><dl class="steps">{st}</dl><p class="small muted">{h(note)}</p>', n == 0)
    est = f"Ship time, for the estimated track. Forecast from {made_on()}. First light is on the next morning's clock."
    return (do_this(W.SKY_DO) + sec("Dec 26 to Jan 1", "Night by night", out, est, "sky-nights")
            + sec("Moon", "When it's dark", night_sky(), "The moon was full on Dec 23. It rises later every night, so each evening stays dark longer than the last.")
            + sec("With binoculars", "What to point them at", pairs(W.SKY_BINOS, W.SKY_BINOS_NOTE))
            + sec("First time", "How to do it", howto(W.SKY_HOW))
            + sec("On the ship", "Where to stand", rows(W.SKY_WHERE) + f'<p class="note">{h(W.SKY_WHERE_NOTE)}</p>')
            + sec("Going south", "What changes with latitude", pairs(W.SKY_SOUTH)) + sec("Also", "Other things to catch", pairs(W.SKY_ALSO)))


def whale_page():
    out = ""
    for n, (iso, title, best, odds, steps, note) in enumerate(W.WHALE_DAYS):
        st = "".join(f'<div><dt>{h(a)}</dt><dd>{h(b) + (" side" if b in ("Left", "Right") else "") if b else "Off the ship"}<small>{h(c)}</small></dd></div>' for a, b, c in steps)
        out += watch_card("whales", iso, best, f'<p><b>{h(title)}.</b> {h(odds)}.</p><dl class="steps">{st}</dl><p class="small muted">{h(note)}</p>', n == 0)
    wid = f'<figure class="card"><div class="svgbox">{S.whale_id_svg()}</div><figcaption>Blow shape and the back are the best clues at a distance.</figcaption></figure><a class="btn" href="#w-gray">Photos and more on each animal</a>'
    return (do_this(W.WHALE_DO) + sec("Dec 27 to Jan 1", "Day by day", out, f"Times and distances are estimates for the likely track. Left and right are as you face the bow. Odds are typical for the season, not a promise. Sea and wind from the {made_on()} forecast.", "whale-days")
            + sec("First time", "How to look", howto(W.WHALE_HOW)) + sec("Identify it", "Which whale is that?", wid)
            + sec("On the ship", "Where to stand", rows(W.WHALE_WHERE)) + sec("Company", "Do whale watchers meet up?", f'<div class="card">{ticks(W.WHALE_MEET)}</div>'))


SHIP_DATA = SHIP.data()


def ship_time(iso, hhmm, utc):
    """UTC milliseconds for a clock time on that day aboard. 24:00 is midnight at the end of the day."""
    hh, mm = map(int, hhmm.split(":"))
    return int((parse(iso + "T00:00:00Z") + timedelta(hours=hh - utc, minutes=mm)).timestamp() * 1000)


def clock(ms, utc):
    t = datetime.fromtimestamp(ms / 1000, timezone.utc) + timedelta(hours=utc)
    return "Midnight" if (t.hour, t.minute) == (0, 0) else f'{t.hour % 12 or 12}:{t.minute:02d} {"am" if t.hour < 12 else "pm"}'


UTC_ON = {d["date"]: d["utc"] for d in DAYS}
DOWS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")


def md(iso):
    return parse(iso + "T00:00:00Z").strftime("%b %-d")


def dow(iso):
    return DOWS[parse(iso + "T00:00:00Z").weekday()]


def kickoff(iso, et):
    """Kickoff in ship time: (ms, words). Eastern is UTC-5 all week."""
    ms = ship_time(iso, et, -5)
    return ms, clock(ms, UTC_ON[iso])


def link(go, words, cls="small"):
    if not go:
        return ""
    return f'<button type="button" class="linkbtn jsonly" data-map="{go[4:]}">{h(words)}</button>' if go.startswith("map:") else f'<a class="{cls}" href="{go}">{h(words)}</a>'


ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m9 6 6 6-6 6"/></svg>'
PIN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21c4.7-4.3 7-8 7-11a7 7 0 1 0-14 0c0 3 2.3 6.7 7 11z"/><circle cx="12" cy="10" r="2.5"/></svg>'


def go_btn(go, label):
    """A small round button: a place on the ship map, or a page in the guide."""
    if not go:
        return ""
    if go.startswith("map:"):
        return f'<button type="button" class="go jsonly" data-map="{go[4:]}" aria-label="Show {esc(label)} on the ship map">{PIN}</button>'
    return f'<a class="go" href="{go}" aria-label="More: {esc(label)}">{ARROW}</a>'


def deck_of(vid):
    return next(d["n"] for d in SHIP_DATA["decks"] if f'"{vid}"' in json.dumps(d))


def rows(items):
    """Heading and text, with a pin and the deck when it's a place on the ship."""
    names = SHIP_DATA["venues"]

    def where(a, v):
        n = names[v]["name"]
        return f'<small>{"" if n.lower() in a.lower() else h(n) + ", "}Deck {deck_of(v)}</small>'
    return '<div class="card rows">' + "".join(
        f'<div><div><b>{h(a)}</b><p>{h(b)}</p>{where(a, v) if v else ""}</div>{go_btn("map:" + v, names[v]["name"]) if v else ""}</div>' for a, b, v in items) + "</div>"


def forecast_bits(d):
    f = next(x for x in FC["days"] if x["date"] == d["date"])
    seas = [w for x in f["hours"] if x["waves"] for w in x["waves"]]
    out = [("Air", f'{f["lo"]}–{f["hi"]}°F')]
    if "rain" in f:
        out += [("Rain", f'{f["rain"]}%'), ("UV", str(f["uv"]))]
    out.append(("Wind", f'to {max(f["wind"], max(x["wind"] for x in f["hours"]))} mph'))
    if d.get("sea"):
        out.append(("Seas", f"{min(seas)}–{max(seas)} ft"))
    return out


def football_on(iso):
    """Lines for a day's games: playoff games first and marked."""
    out = [(ms, t, f'{g["bowl"]}: {g["a"][1]} – {g["b"][1]}', g["tv"], 1) for g in ON.CFP if g["date"] == iso for ms, t in [kickoff(iso, g["et"])]]
    out += [(ms, t, f"{n} Bowl: {who}", tv, 0) for d0, et, n, who, tv in ON.BOWLS if d0 == iso for ms, t in [kickoff(iso, et)]]
    out += [(ms, t, f"NFL: {who}", tv, 0) for d0, et, _, who, tv in ON.NFL if d0 == iso for ms, t in [kickoff(iso, et)]]
    return sorted(out)


CATS = {"PV": "Vallarta", "MZT": "Mazatlán", "CSL": "Cabo"}

def day_panels():
    pills = panels = ""
    for n, d in enumerate(DAYS, 1):
        iso, port = d["date"], d.get("port")
        pc = f' style="--pc:var(--c-{port})"' if port else ""
        pills += f'<button type="button" class="dayp{" port" if port else ""}" data-day="{iso}"{pc} aria-label="{dow(iso)} {md(iso)}, {h(d["title"])}"><span>{dow(iso)}</span><b>{int(iso[-2:])}</b><i></i></button>'
        ev = ""
        for t, exact, text, go in d["events"]:
            ms = ship_time(iso, t, d["utc"])
            stamp = "" if exact == 2 else f' data-t="{ms}" data-d="{iso}" data-x="{exact}"'
            ev += f'<div data-ms="{ms}"><dt{stamp}>{"" if exact == 1 else "~"}{clock(ms, d["utc"])}</dt><dd>{h(text)}</dd>{go_btn(go, text.split(".")[0])}</div>'
        fx = "".join(f"<div><dt>{a}</dt><dd>{h(b)}</dd></div>" for a, b in forecast_bits(d))
        games = football_on(iso)
        ball = ""
        if games:
            ball = '<div class="dayball"><h4>Football</h4>' + "".join(f'<p class="{"cfp" if big else ""}"><b data-t="{ms}" data-d="{iso}">{t}</b><span>{h(w)}<small>{h(tv)}</small></span></p>' for ms, t, w, tv, big in games) + '<a class="small tapl" href="#on-football">All the games</a></div>'
        mine = f'<p class="dayplan jsonly" data-planfor="{port}" hidden></p>' if port in IDEA.PLANS else ""
        more = f'<a class="btn" href="#{port}-{"plans" if port in IDEA.PLANS else "sail" if n == 1 else "home"}">Open {h(PORTS[port]["name"])}</a>' if port else '<a class="btn" href="#ship-life">Ideas for a sea day</a>'
        panels += (f'<article class="card dayc" id="day-{iso}" data-day="{iso}"{pc}><header><span class="eyebrow">Day {n} · {dow(iso)} {md(iso)}</span><h3>{h(d["title"])}</h3><p>{h(d["sub"])}</p></header>'
                   f'<dl class="fx">{fx}</dl>{mine}<dl class="evs">{ev}</dl>' + (f'<p class="note">{h(d["note"])}</p>' if d["note"] else "") + f'{ball}<div class="btnrow">{more}{f'<a class="btn" href="#today-acts" data-actday="{iso}">Activities</a>' if iso in A.ACTS else ""}</div><p class="small muted">Ship time. Times with ~ are estimates.</p></article>')
    return f'<div class="daypick jsonly" role="group" aria-label="Pick a day">{pills}</div><div class="daycs">{panels}</div>'


def tabs(name, items):
    """Sub-pages: one shown at a time (all of them without JavaScript). items: (id, label, html)."""
    nav = f'<nav class="subnav jsonly" aria-label="{name}"><div>' + "".join(f'<a href="#{i}">{h(n)}</a>' for i, n, _ in items) + "</div></nav>"
    return nav + "".join(f'<div class="ptab" id="{i}">{body}</div>' for i, _, body in items)


def made_on():
    return md(FC["made"][:10])


def weather_page():
    water = {k: v["f"] for k, v in FC["water"].items()}
    spots = [("2026-12-26", "La Jolla"), ("2026-12-29", "Puerto Vallarta"), ("2026-12-30", "Mazatlán"), ("2026-12-31", "Cabo"), ("2027-01-02", "La Jolla")]
    by = {d["date"]: d for d in FC["days"]}
    chart = S.weather_svg([{"place": by[i]["place"], "date": md(i), "hi": by[i]["hi"], "lo": by[i]["lo"], "water": water[w]} for i, w in spots])
    fig = f'<figure class="card"><div class="svgbox">{chart}</div><figcaption>Air forecast from {made_on()}. Sea temperature is a satellite reading from {md(FC["water"]["Cabo"]["date"])}, off La Jolla for San Diego.</figcaption></figure>'
    body = ""
    for d in DAYS:
        body += f'<div><div><b>{dow(d["date"])} {md(d["date"])}</b><small>{h(d["title"] if d.get("port") else by[d["date"]]["place"])}</small></div><dl>' + "".join(f"<div><dt>{a}</dt><dd>{h(b)}</dd></div>" for a, b in forecast_bits(d)) + "</dl></div>"
    return (sec("Weather", "What to expect", f'<div class="card">{ticks(OUTLOOK)}</div>', f"Forecast made {made_on()}. Look again on board: wind and waves more than a few days out are rough guesses.")
            + sec("Ports", "Air and water", fig) + sec("Every day", "Where the ship will be", f'<div class="card fxdays">{body}</div>', "Air, wind and seas at the ship's estimated position. Seas are wave heights in open water, from two models."))


# ------------------------------------------------------------ plates: where the ship crosses the boundary
BOUND = json.load(open(os.path.join(ROOT, "data", "plate-boundary.json")))["steps"]


def crossing(leg, dep, arr):
    """UTC ms when the track crosses the Pacific-North America boundary, at a steady speed (an estimate)."""
    pts = legs_out[leg]["s"]
    seg = [[(math.radians(lo) * K + TX, TY - K * math.log(math.tan(math.pi / 4 + math.radians(la) / 2))) for lo, la in (a, b)] for _, a, b in BOUND]
    side = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    for a, b in zip(pts, pts[1:]):
        for p, q in seg:
            if side(p, q, a) * side(p, q, b) < 0 and side(a, b, p) * side(a, b, q) < 0:
                t0, t1 = parse(dep), parse(arr)
                return (t0 + (t1 - t0) * (a[2] / pts[-1][2])).timestamp() * 1000


CALL = {c["id"]: c for c in CALLS}
PLATE_X = [clock(round(crossing(leg, CALL[a]["dep"], CALL[b]["arr"]) / 36e5) * 36e5, z) for leg, a, b, z in (("sd_pv", "sd", "pv", -6), ("mz_cb", "mz", "cb", -7))]
print("plate boundary crossed", PLATE_X)
hour = lambda t: t.split(":")[0] + " " + t.split()[-1]
PLATE_CROSS = f"You sail over the boundary at about {hour(PLATE_X[0])} on Dec 28 and again at about {hour(PLATE_X[1])} on the way from Mazatlán to Cabo."


SAVE_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4h10v16l-5-4-5 4z"/></svg>'


def acts_page():
    """The ship's own program. app.js fills the list from DATA["acts"]; saved picks stay on the phone under kdg:acts."""
    total = sum(len(v) for v in A.ACTS.values())
    days = "".join(f'<button type="button" class="dayp2" data-aday="{iso}" aria-label="{dow(iso)} {md(iso)}"><span>{dow(iso)}</span><b>{int(iso[-2:])}</b></button>' for iso in A.ACTS)
    days += f'<button type="button" class="dayp2 sv" data-aday="saved" aria-label="Saved activities">{SAVE_SVG}<b data-an>0</b></button>'
    pills = '<button type="button" class="pill" data-ak="">All</button>' + "".join(f'<button type="button" class="pill" data-ak="{k}">{h(n)} <span class="n"></span></button>' for k, n in A.KINDS)
    return f'''<div class="hero"><h1>Activities</h1><p class="lede">All {total} listings from the ship's Navigator app. Tap the bookmark to save one.</p></div>
<noscript><p class="note">This list needs JavaScript.</p></noscript>
<div class="acts jsonly" id="acts"><div class="daypick2" role="group" aria-label="Pick a day">{days}</div>
<h2 class="acth" id="actTitle"></h2><p class="small muted" id="actSub"></p>
<div class="filt" role="group" aria-label="Kind of activity">{pills}</div>
<div id="actList" aria-live="off"></div></div>
<p class="small muted">Read from the app on Dec 26 at 9:51 am, in the ship's time. Things move, so check the app or the printed program on the day. Bookings are made in the app, on the ship's Wi-Fi. Jan 2 is left out: that day's list is for the next cruise.</p>'''


def acts_data():
    ids = list(A.PLACES)
    kinds = {k for k, _ in A.KINDS}
    out, seen = {}, set()
    for iso, rows_ in A.ACTS.items():
        out[iso] = []
        for t, mins, title, place, kind, price in rows_:
            assert kind in kinds and (iso, t, title, place) not in seen, (iso, t, title)
            seen.add((iso, t, title, place))
            note = next((n for (d, at, start), n in A.NOTES.items() if d == iso and at == t and title.startswith(start)), "")
            out[iso].append([t, mins, title, ids.index(place), kind, price] + ([note] if note else []))
    return {"days": out, "places": [list(v) for v in A.PLACES.values()], "dress": A.DRESS}


def view_trip():
    pre = "".join(f'<label for="pr-{k}"><input type="checkbox" id="pr-{k}" data-prep="{k}"><span>{h(t)}</span></label>' + go_btn(go, t) for k, t, go in PREP)
    prep = f'<section class="sec" id="prep"><header><span class="eyebrow">While you\'re online</span><h2>Before you lose signal</h2></header><div class="card prep">{pre}</div></section>'
    now = f'''<div class="card nowcard"><div class="nowmap jsonly" id="nowMap" aria-hidden="true"></div>
<div class="nowbody"><div class="nowtime jsonly"><b id="nClock"></b><span id="nDay"></span></div>
<h1 id="nTitle">Mexican Riviera Holiday</h1><p id="nText">Seven nights on ms Koningsdam, Dec 26 to Jan 2: down the Baja coast, three Mexican ports, and New Year's Eve at sea.</p>
<div class="trail jsonly" id="nTrail" aria-hidden="true"><i></i></div><dl class="nowstats jsonly" id="nStats"></dl>
<p class="clockfix jsonly" id="nFix" hidden><span id="nFixT">Clock on board different?</span><button type="button" class="btn" data-clk="-1">1 h earlier</button><button type="button" class="btn" data-clk="1">1 h later</button><button type="button" class="btn" data-clk="0" hidden>Reset</button></p></div></div>
<section class="sec jsonly" id="nNextSec"><header><h2>Up next</h2></header><div class="card nextl" id="nNext"></div></section>
<section class="sec jsonly" id="nGoodSec"><header><h2>Good right now</h2></header><div class="goodg" id="nGood"></div></section>'''

    legs = '<div class="legs card"><div class="row h"><span>Leg</span><span>nm</span><span>hrs</span><span>knots</span></div>'
    tot_h = 0
    for leg, (a, b, hrs) in LEG_NAMES.items():
        nm = legs_out[leg]["nm"]
        tot_h += hrs
        legs += f'<div class="row"><span>{h(a)} → {h(b)}</span><span class="data">{nm:,}</span><span class="data">{hrs}</span><span class="data">{nm / hrs:.1f}</span></div>'
    legs += f'<div class="row"><span>Total under way</span><span class="data">{total_nm:,}</span><span class="data">{tot_h}</span><span class="data">{total_nm / tot_h:.1f}</span></div></div>'
    route = f'''<div class="routewrap"><figure class="card"><div class="svgbox">{S.route_svg(M, poi_events)}</div>
<div class="jsonly" style="margin-top:12px"><div class="slider"><label class="eyebrow" for="voyage">Scrub through the voyage</label><input type="range" id="voyage" min="0" max="9480" step="10" value="0" aria-describedby="voyageOut"><div class="ticks-row"><span>Dec 26</span><span>Dec 28</span><span>Dec 30</span><span>Jan 1</span><span>Jan 2</span></div></div>
<div class="btnrow" style="margin:10px 0 12px"><button class="btn primary" id="vPlay" type="button">Play voyage</button><button class="btn" id="vNow" type="button">Jump to now</button></div>
<dl class="readout" id="voyageOut" aria-live="polite"><div><dt>Local time</dt><dd id="rTime">Sat Dec 26 · 5:00 pm</dd></div><div><dt>Status</dt><dd id="rStatus">Sailing from San Diego</dd></div><div><dt>Sailed</dt><dd id="rSailed">0 nm</dd></div><div><dt>Speed</dt><dd id="rSpeed">17.0 kn</dd></div><div class="wide"><dt>Nearby</dt><dd id="rNear">Point Loma and the lights of San Diego</dd></div></dl></div>
<figcaption>The track, distances and times are close estimates: Holland America doesn't publish them.</figcaption></figure>{legs}</div>'''

    tect = f'''<figure class="card"><div class="jsonly"><canvas id="plateCv" role="img" aria-label="Baja California moving northwest from mainland Mexico over the last six million years, with new seafloor filling the gap."></canvas>
<dl class="readout platenow"><div><dt>Time</dt><dd id="plT">Today</dd></div><div><dt>Cabo–Vallarta</dt><dd id="plD">540 km</dd></div></dl>
<div class="slider" style="margin-top:10px"><input type="range" id="plR" min="0" max="600" step="1" value="600" aria-label="Millions of years ago"><div class="ticks-row"><span>6 million years ago</span><span>3</span><span>Today</span></div></div>
<div class="btnrow" style="margin-top:8px"><button class="btn primary" id="plPlay" type="button">Play</button></div>
<div class="platekey"><i></i><span>New seafloor: just formed</span><span>6 million years old</span></div></div>
<figcaption>Baja rides the Pacific plate, about 5 cm a year away from mainland Mexico. The crust splits along the red ridges and new seafloor fills the gap. {PLATE_CROSS} A reconstruction that assumes steady motion. The plain blue between the colored strips is mostly older crust, stretched thin.</figcaption></figure>'''

    k = lambda v, l, n="": f'<div class="kpi"><b>{v}</b><span>{l}</span>{f"<small>{n}</small>" if n else ""}</div>'
    kpis = f'''<div class="kpis">{k(f"{total_nm:,} nm", "total distance", f"about {round(total_nm * NM_TO_MI):,} statute miles")}{k("7", "nights", "Dec 26 – Jan 2")}{k("3", "time zones", "UTC−8, −7 and −6")}{k("2×", "Tropic of Cancer", "crossed Dec 28 and Dec 31")}</div>'''
    pages = [
        ("today-now", "Now", now + prep + sec("Day by day", "The week", day_panels())),
        ("today-acts", "Activities", acts_page()),
        ("today-voyage", "Voyage", sec("Route", "The voyage on a chart", route + kpis, "Down Baja's Pacific coast, across the mouth of the Sea of Cortez to Banderas Bay, north to Mazatlán, across to Cabo, and home.")
         + sec("Geology", "Why the Sea of Cortez exists", tect, "Six million years ago, Cabo was about 250 km from Puerto Vallarta. Today it is 540.")),
        ("today-weather", "Weather", weather_page()),
        ("today-whales", "Whales", '<div class="hero"><h1>Whales from the ship</h1><p class="lede">Humpbacks around Land\'s End and Banderas Bay, and gray whales down the coast of Baja.</p></div>' + whale_page()),
        ("today-sky", "Stars", '<div class="hero"><h1>Stars at sea</h1><p class="lede">What to look for each night, and which way to face.</p></div>' + sky_page()),
    ]
    return f'<section class="view" id="trip" aria-label="Today">{tabs("Today pages", pages)}</section>'


def cabins_card():
    rows = ""
    for i, c in enumerate(CABINS):
        rows += (f'<div class="cabrow"><i class="cabdot cab{i}"></i><input id="cabWho{i}" class="cabwho" type="text" value="{h(c["who"])}" maxlength="24" aria-label="Who">'
                 f'<input id="cabNum{i}" class="cabnum" type="text" inputmode="numeric" placeholder="Cabin #" maxlength="5" aria-label="Cabin number for {h(c["who"])}">'
                 f'<p class="cabinfo" id="cabInfo{i}" hidden></p></div>')
    return (f'<div class="card"><div class="cabins">{rows}</div><p class="note">Type a cabin number once you have it. It stays on this phone only. '
            f'You\'ll see where the cabin is, the nearest elevators, and what is above and below it.</p></div>')


def ship_map():
    """The full-screen map. It stays hidden until something with data-map is tapped."""
    decks = "".join(f'<button type="button" data-deck="{d["n"]}" aria-label="Deck {d["n"]}, {h(d["name"])}">{d["n"]}</button>' for d in reversed(SHIP_DATA["decks"]))
    x = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 6 12 12M18 6 6 18"/></svg>'
    return (f'<div id="shipmap" role="dialog" aria-modal="true" aria-label="Ship map" hidden><div class="maptop"><button type="button" id="mapClose" class="mapicon" aria-label="Close the map">{x}</button>'
            '<form role="search"><input id="mapQ" type="search" placeholder="Find coffee, a cabin…" aria-label="Search the ship" autocomplete="off" autocorrect="off" enterkeyhint="search">'
            '<button type="button" id="mapClear" hidden>Cancel</button></form><button type="button" id="mapMode" class="btn">Whole ship</button></div>'
            '<div class="mapbody"><canvas id="mapCv" role="img" aria-label="Deck plan. Everything on it is also in the list below and in search."></canvas>'
            f'<div id="mapDecks" role="group" aria-label="Decks">{decks}</div><div id="mapResults" hidden></div>'
            '<div id="mapSheet" class="mapsheet peek"><button type="button" id="mapGrip" aria-label="Show more or less"><i></i></button><div id="mapSheetBody" aria-live="polite"></div></div></div></div>')


def view_ship():
    plate = '<dl class="plate">' + "".join(f"<div><dt>{h(a)}</dt><dd>{h(b)}</dd></div>" for a, b in SHIP_SPECS) + "</dl>"
    head = '<div class="hero"><span class="coords">13 DECKS · 1,349 CABINS ON THE PLAN</span><h1>Find your way around</h1><p class="lede">Every deck of ms Koningsdam, drawn to scale. Search for a place or a cabin and get walking directions, with no signal needed.</p></div>'
    wants = "".join(f'<button type="button" class="pill" data-map="want-{i}">{h(w[0])}</button>' for i, w in enumerate(SHIP_DATA["wants"])) + '<button type="button" class="pill" data-map="want-wc">Restrooms</button>'
    finder = f'''<div class="card shipfind jsonly"><button type="button" class="shipcard" data-map="ship" aria-label="Open the whole ship"><canvas id="shipCard" role="img" aria-label="The ship's 13 decks pulled apart, colored by what is on them"></canvas></button>
<form id="shipFind" role="search"><input name="q" type="search" placeholder="Coffee, quiet, pizza, 6131…" aria-label="Search the ship" autocomplete="off"><button class="btn primary" type="submit">Find</button></form>
<div class="chips">{wants}</div><div class="btnrow"><button type="button" class="btn" data-map="deck-9">Open the deck plans</button></div></div>'''
    by_id = SHIP_DATA["venues"]
    guide = ""
    for d in reversed(SHIP_DATA["decks"]):
        seen, rows = set(), ""
        for z in d["z"]:
            if z[0] == "wc" or z[0] in seen:
                continue
            seen.add(z[0])
            v = by_id[z[0]]
            when = f'<small>{h(" ".join(x for x in (v.get("when"), v.get("cost")) if x))}</small>' if v.get("when") or v.get("cost") else ""
            rows += f'<div><dt><a href="#ship" data-map="{z[0]}">{h(v["name"])}</a></dt><dd>{h(v["what"])}{when}</dd></div>'
        n = len(seen)
        sub = (f'{n} place{"s" if n != 1 else ""}' if n else "") + (" · " if n and d["cab"] else "") + (f'{len(d["cab"])} cabins' if d["cab"] else "")
        guide += (f'<details class="deck"><summary><b>{d["n"]}</b><span class="dk"><span>{h(d["name"])}</span><em>{sub}</em></span>{CHEV}</summary><div class="body"><p>{h(SHIP_DATA["tips"][d["n"]])}</p>'
                  + (f'<dl class="dl">{rows}</dl>' if rows else "") + f'<div class="btnrow jsonly"><button type="button" class="btn" data-map="deck-{d["n"]}">Open this deck</button></div></div></details>')
    deck = f'<div class="decklist">{guide}</div><p class="note">Drawn for this guide from Holland America\'s deck plan for sailings after March 29, 2026. Prices come from menus and passenger reports up to December 2026, and can change. Distances and walking times are estimates.</p>'
    nameplate = f'<div class="card"><p class="small muted" style="margin-bottom:10px">The first of Holland America\'s Pinnacle class, built in Venice in 2016 and christened by Queen Máxima. IMO 9692557, call sign PBGJ, registered in Rotterdam.</p>{plate}</div>'

    power = f'''<div class="card" style="display:grid;gap:12px"><div class="svgbox">{S.power_svg()}</div>
<div class="jsonly"><div class="speedbig"><b id="spdOut">18.0</b><span>knots</span></div><div class="slider"><label class="eyebrow" for="spd">Ship speed</label><input type="range" id="spd" min="0" max="22.2" step="0.1" value="18"><div class="ticks-row"><span>In port</span><span>11</span><span>18 service</span><span>22.2 max</span></div></div>
<div class="btnrow" style="margin-top:8px" id="spdPresets"><button class="pill" data-v="0" type="button">In port</button><button class="pill" data-v="11.5" type="button">PV → Mazatlán</button><button class="pill" data-v="17" type="button">Down Baja</button><button class="pill on" data-v="18" type="button">Service 18</button><button class="pill" data-v="22.2" type="button">Flat out</button></div></div>
<div class="gauges" id="gauges"><div><b id="gTotal">23.4 MW</b><span>electrical load</span></div><div><b id="gHp">31,400 hp</b><span>equivalent</span></div><div><b id="gEng">3 of 4</b><span>engines online</span></div><div><b id="gFuel">107 t</b><span>fuel per day</span></div><div><b id="gGph">1,190 gal</b><span>fuel per hour</span></div><div><b id="gGpm">57 gal</b><span>per statute mile</span></div><div><b id="gPmpg">46</b><span>passenger-miles per gallon</span></div><div><b id="gCo2">332 t</b><span>CO₂ per day</span></div><div><b id="gLeg">58 h</b><span>San Diego → Vallarta at this speed</span></div></div>
<p class="note">Estimates, not Holland America figures. The model assumes the pods reach their 28 MW at the 22.2-knot maximum, propulsion power rising with speed cubed, an 8.5 MW hotel load, about 190 g of fuel per kWh, generators kept under 85% load, and 2,650 guests.</p></div>'''

    size = f'<figure class="card"><div class="svgbox">{S.size_svg()}</div><div class="svgbox" style="margin-top:14px">{S.tonnage_svg()}</div><figcaption>Gross tonnage measures enclosed volume, not weight. Titanic\'s figure is in the older gross register tons, which are close but not identical.</figcaption></figure>'

    pages = [
        ("ship-map", "Map", head + finder + sec("Cabins", "Where your cabin is", cabins_card(), sid="cabins") + sec("Deck by deck", "What's on each deck", deck, "Tap a name to see it on the map.")),
        ("ship-life", "On board", life_page()),
        ("on-football", "Football", football_page()),
        ("ship-about", "The ship", sec("The ship", "Koningsdam in numbers", nameplate)
         + sec("Power lab", "How a diesel-electric ship moves", power, "Four generators make electricity. Everything else, including the propellers, is an electrical load. Drag the speed and watch the plant respond.")
         + sec("Scale", "How big is 300 meters?", size) + sec("The ship", f"{len(SHIP_FACTS)} facts about Koningsdam", facts_list(SHIP_FACTS))
         + sec("The line", f"Holland America Line · {len(HAL_FACTS)} facts", facts_list(HAL_FACTS))),
    ]
    return f'<section class="view" id="ship" aria-label="Ship">{tabs("Ship pages", pages)}</section>'


def life_page():
    jump = '<div class="chips jumps">' + "".join(f'<a class="pill" href="#{i}">{n}</a>' for i, n in (("on-first", "First afternoon"), ("on-eve", "Before a port"), ("on-seaday", "Sea day"), ("on-evening", "Evenings"), ("on-nye", "New Year\'s Eve"), ("on-cost", "Prices"), ("on-know", "Good to know"))) + "</div>"
    head = f'<div class="hero"><h1>Life on board</h1><p class="lede">The times are from this sailing\'s program in the Navigator app. Everything on it is under <a href="#today-acts">Activities</a>.</p></div>{jump}'
    cost = "".join(f"<tr><td>{h(a)}</td><td>{h(b)}</td></tr>" for a, b in ON.EXTRA)
    return head + "".join([
        sec("Saturday, Dec 26", "Your first afternoon", rows(ON.FIRST_DAY), "In this order.", "on-first"),
        sec("Dec 28, 29 and 30", "The night before a port", rows(ON.PORT_EVE), None, "on-eve"),
        sec("Dec 27, Dec 28, Jan 1", "A sea day", rows(ON.SEA_DAY), sid="on-seaday"),
        sec("Every night", "Evenings", rows(ON.EVENING), sid="on-evening"),
        sec("Thursday, Dec 31", "New Year's Eve at sea", rows(ON.NYE), sid="on-nye"),
        sec("Money", "What costs extra", f'<div class="card"><table class="fares"><tbody>{cost}</tbody></table><p class="small muted">{h(ON.EXTRA_NOTE)}</p></div>', sid="on-cost"),
        sec("Practical", "Good to know", rows(ON.GOOD_TO_KNOW), sid="on-know")])


def football_page():
    big = ""
    for g in ON.CFP:
        ms, t = kickoff(g["date"], g["et"])
        team = lambda x: f'<div><i>{x[0]}</i><b>{h(x[1])}</b></div>'
        hh, mm = map(int, g["et"].split(":"))
        big += (f'<article class="card game6"><header><span class="eyebrow">{h(g["bowl"])} · playoff quarterfinal</span></header><div class="teams">{team(g["a"])}{team(g["b"])}</div>'
                f'<p class="kick"><b data-t="{ms}" data-d="{g["date"]}">{t}</b> {dow(g["date"])} {md(g["date"])}, ship time</p><p class="small muted">{hh % 12 or 12}:{mm:02d} {"am" if hh < 12 else "pm"} Eastern · {h(g["tv"])} · {h(g["sky"])}</p></article>')
    mine = "".join(f'<div><div><b>{h(a)}</b><p>{h(b)}</p></div></div>' for a, b in ON.MY_TEAMS)

    def table(items):
        out, last = "", ""
        for d0, et, n, who, tv in items:
            out += f'<tr><td>{"" if d0 == last else dow(d0) + " " + md(d0)}</td><td data-t="{kickoff(d0, et)[0]}" data-d="{d0}">{kickoff(d0, et)[1]}</td><td>{f"<b>{h(n)}</b> " if n else ""}{h(who)}<small>{h(tv)}</small></td></tr>'
            last = d0
        return f'<table class="fares ball"><thead><tr><th>Day</th><th>Ship time</th><th>Game</th></tr></thead><tbody>{out}</tbody></table>'
    return "".join([
        '<div class="hero"><h1>Football</h1><p class="lede">Every kickoff in ship time.</p></div>',
        f'<div class="games6">{big}</div><p class="note">On Jan 1 the ship\'s clock may already be on San Diego time. If so, all three games start an hour earlier.</p>',
        sec("Pro teams", "Broncos and Seahawks", f'<div class="card rows">{mine}</div>'),
        sec("More games", "Other bowls", f'<div class="card">{table(ON.BOWLS)}</div>'),
        sec("More games", "NFL this week", f'<div class="card">{table(ON.NFL)}<p class="small muted">Schedules checked Dec 23.</p></div>')])


PORT_TABS = {k: [("plans", "Plans"), ("ideas", "Ideas"), ("food", "Food"), ("around", "Around"), ("about", "About")] for k in ("pv", "mz", "cb")}
PORT_TABS["sd"] = [("sail", "Dec 26"), ("home", "Jan 2"), ("zoo", "The Zoo"), ("about", "About")]
PORT_TABS["mx"] = [("safety", "Safety"), ("money", "Money"), ("spanish", "Spanish"), ("about", "About")]


def port_tabs(pid, panels):
    """The port's pages: one shown at a time (all of them without JavaScript)."""
    tabs = PORT_TABS[pid]
    nav = f'<nav class="subnav jsonly" aria-label="{esc(dict(PORT_NAV)[pid])} pages"><div>' + "".join(f'<a href="#{pid}-{k}" data-sub="{k}">{h(n)}</a>' for k, n in tabs) + "</div></nav>"
    out = ""
    for i, (k, n) in enumerate(tabs):
        nxt = f'<a class="btn nextsub jsonly" href="#{pid}-{tabs[i + 1][0]}">Next: {h(tabs[i + 1][1])}</a>' if i + 1 < len(tabs) else ""
        out += f'<div class="ptab" id="{pid}-{k}">{panels[k]}{nxt}</div>'
    return nav + out


def port_about(pid):
    p = PORTS[pid]
    pops = [("San Diego", 1.39), ("Mazatlán", 0.50), ("Los Cabos", 0.35), ("Puerto Vallarta", 0.29)]
    hl = {"sd": "San Diego", "mz": "Mazatlán", "cb": "Los Cabos", "pv": "Puerto Vallarta"}[pid]
    chart = S.hbar_svg(pops, {hl}, "Population of each port city or municipality, 2020 census", lambda v: f"{v:.2f} M", note="City (San Diego) or municipality (Mexico), 2020 census")
    return "".join([
        sec("Overview", "What it's known for", '<div class="card prose">' + "".join(f"<p>{h(x)}</p>" for x in p["overview"]) + '</div><div class="chips">' + "".join(f'<span class="chip">{h(x)}</span>' for x in p["known"]) + "</div>"),
        sec("By the numbers", "At a glance", statgrid(p["stats"]) + f'<figure class="card"><div class="svgbox">{chart}</div></figure>'),
        sec("History", "From first peoples to now", tl(p["history"]), "Tap an era to expand it."),
        sec("Fun facts", f"{len(p['facts'])} things to know about {p['name']}", facts_list(p["facts"]))])


def port_page(pid):
    p = PORTS[pid]
    meta = "".join(f"<span>{h(x)}</span>" for x in (p["when"], p["mode"], p["zone"]))
    head = f'<div class="porthead"><span class="coords">{h(p["coords"])} · {h(p["state"]).upper()}</span><h2>{h(p["name"])}</h2><p>{h(p["tagline"])}</p><div class="meta">{meta}</div></div>'
    panels = {"about": port_about(pid)}
    if pid == "sd":
        panels["sail"] = sec("Sat Dec 26", "Getting on the ship", f'<div class="card">{ticks(SD_EMBARK)}</div>')
        panels["home"] = (sec("Sat Jan 2", "Getting off the ship", pairs(SD_LEAVING) + f'<div class="card">{ticks(SD_DISEMBARK)}</div>')
                          + sec("Sat Jan 2", "Ways to spend the day", vibe_cards("sd"), None)
                          + sec("More San Diego", "Other good stops", '<div class="card">' + kv_list("dl", ZOO["more"]) + "</div>"))
        panels["zoo"] = zoo_page()
    else:
        cb = pid == "cb"
        landed = ""
        if cb:
            landed = f'<div class="card">{h3("Landed late? What still fits")}<dl class="kv">' + "".join(f"<div><dt>{h(a)}</dt><dd>{h(b)}</dd></div>" for a, b in IDEA.LANDED) + "</dl></div>"
        near = ""
        if pid == "pv":
            near = (f'<figure class="card" id="pv-stops">{h3("What is near what")}<div class="svgbox">{S.pv_walk_svg()}</div>'
                      '<figcaption>To scale, north at the top. Walking times are at a flat, steady pace. Map data © OpenStreetMap contributors.</figcaption></figure>')
        n = len(IDEA.IDEAS[pid])
        panels["plans"] = (sec("Read first", "What shapes the day", port_bar(p) + first_list(pid))
                           + sec("Day plans", "Pick one to follow", plan_cards(pid, near) + landed, "Costs are per person, with food and rides. Tap Follow and the Today page keeps you on time."))
        panels["ideas"] = (sec("Ideas", f"{n} ways to spend the day", idea_cards(pid), "Filter, tap for details, and save the ones you like.")
                           + sec("Doesn't fit", "What to skip", '<div class="card">' + kv_list("dl", IDEA.SKIP[pid]) + "</div>"))
        panels["food"] = (sec("Food", "What to order", '<div class="card">' + kv_list("eats", p["eat"]) + "</div>")
                          + sec("Food", "Where to eat", place_list(pid), "Main-dish prices, from December menus and reviews. Holiday hours weren't posted.")
                          + sec("Spanish", "Handy here", '<div class="card">' + kv_list("phr", p["phrases"]) + '<p><a class="small tapl" href="#mx-spanish">Full phrasebook</a></p></div>'))
        maps = {
            "pv": lambda: sec("Map", "Banderas Bay", f'<figure class="card"><div class="svgbox">{S.pv_svg(M)}</div><figcaption>Coastline from OpenStreetMap-derived data, simplified.</figcaption></figure>'),
            "mz": lambda: sec("Map", "The old town and the seafront", f'<figure class="card"><div class="svgbox">{S.mz_svg()}</div><figcaption>A sketch, not to scale. The shaded area approximates the advisory\'s wording: the historic center from Avenida Gutiérrez Nájera to the ocean, and the Malecón north to Route 503.</figcaption></figure>'),
            "cb": lambda: sec("Map", "Land's End", f'<figure class="card"><div class="svgbox">{S.cabo_svg()}</div><figcaption>A sketch, not to scale. Lover\'s Beach and Divorce Beach share one strip of sand: calm bay on one side, Pacific surf on the other.</figcaption></figure>'),
        }
        panels["around"] = (sec("Getting ashore", "From the ship to town", f'<div class="card">{ticks(p["getting"])}</div>' + fare_table(pid))
                            + (sec("Step by step", "How the tender works", pairs(TENDER_HOW, "This is how it usually goes on Holland America. The daily program has the details for this stop."), sid="cb-tender") if pid == "cb" else "")
                             + maps[pid]()
                            + sec("In the water", "Is the snorkeling good?", f'<div class="card">{ticks(p["snorkel"])}</div><div class="card"><h3 class="cardh">If you haven\'t done it much</h3>{ticks(SNORKEL_HOW)}</div>')
                            + sec("Safety", "Worth knowing", f'<div class="card">{ticks(p["safety"])}<p><a class="small tapl" href="#mx-safety">The advisory, state by state</a></p></div>'))
    return f'<article class="port" id="ports-{pid}" style="--pc:var(--c-{pid})">{head}{port_tabs(pid, panels)}</article>'


def zoo_page():
    z = ZOO
    stats = '<div class="statgrid">' + "".join(f"<div><b>{h(v)}</b><span>{h(l)}</span></div>" for v, l in z["stats"]) + "</div>"
    route = f'<div class="card">{h3("Morning route")}<dl class="zooroute">' + "".join(f"<div><dt>{ampm(t if len(t) == 5 else '0' + t)}</dt><i></i><dd><b>{h(n)}</b><small>{h(d)}</small></dd></div>" for t, n, d in z["route"]) + '</dl><p class="note">Stops in order, not a map. Grab the paper map at the gate or use the Zoo app for paths.</p></div>'
    pandas = f'<div class="card">{h3("The pandas")}{ticks(z["pandas"])}</div>'
    prac = f'<div class="card">{h3("Tickets, hours, parking")}{ticks(z["practical"])}</div>'
    return (sec("Sat Jan 2", "San Diego Zoo", stats + prac + route + pandas + f'<div class="card">{h3("Safari Park instead?")}<p>{h(z["safari"])}</p></div>', "It opens at 9 am, and animals are most active in the first two hours.")
            + sec("Fun facts", "About the Zoo", facts_list(z["facts"], more_label="Zoo facts")))


def mexico_page():
    x = MEXICO
    head = '<div class="porthead"><span class="coords">ESTADOS UNIDOS MEXICANOS · 32 STATES</span><h2>Mexico</h2><p>Safety, money, manners and Spanish for the week.</p></div>'
    gdp = S.hbar_svg(x["gdp_share"], {"Jalisco", "Sinaloa", "Baja California Sur"}, "Share of Mexico's GDP by state, 2024", lambda v: f"{v:.2f}%", note="Preliminary 2024 figures, IIEG / INEGI. Your three states highlighted.", labw=136)
    pax = S.hbar_svg(x["cruise_pax"], {"Cabo San Lucas", "Puerto Vallarta", "Mazatlán"}, "Cruise passengers per year at Mexican Pacific ports", lambda v: f"{v:.2f} M", note="Years differ; Mazatlán's 2025 figure runs to Nov 4.", labw=136)
    adv = '<dl class="adv">' + "".join(f'<div><b>{h(a)}</b><em class="l{b[-1]}">{h(b)}</em><p>{h(c)}</p></div>' for a, b, c in x["advisory"]) + "</dl>"
    pesos = '<dl class="pesos">' + "".join(f"<div><dt>{h(a)}</dt><dd>{h(b)}</dd></div>" for a, b in x["pesos"]) + "</dl>"
    panels = {
        "safety": sec("Safety", "If something flares up while you're ashore", f'<div class="card">{ticks(x["flare"])}</div>')
        + sec("Safety", "U.S. travel advisory by state", f'<div class="card">{adv}</div><div class="card">{h3("Why the levels are what they are")}{kv_list("dl", x["advisory_why"])}</div><p class="note">Advisory as reissued May 29, 2026, checked Dec 23 from search copies because the State Department\'s site couldn\'t be read directly. Sinaloa figures are from September 2026. Look at travel.state.gov before you sail.</p>'),
        "money": sec("Money", "What a peso note is worth", f'<div class="card">{pesos}<p class="small muted">About 20 pesos to the dollar (20.09 on Dec 18, 2026). To convert, drop a zero and halve it: 300 pesos is $15.</p></div>' + f'<div class="card">{h3("Tipping")}{kv_list("dl", x["tipping"])}</div>')
        + sec("Manners", "Small things that help", f'<div class="card">{ticks(x["etiquette"])}</div>'),
        "spanish": sec("Phrasebook", "Spanish for the week", '<div class="card">' + kv_list("phr", x["phrases"]) + "</div>"),
        "about": sec("Traditions", "Late December in Mexico", '<div class="card">' + kv_list("dl", x["traditions"]) + "</div>")
        + sec("Country", "Mexico by the numbers", f'{statgrid(x["stats"])}<div class="card">{h3("What Mexico sells")}{ticks(x["exports"])}</div>')
        + sec("States", "Where your three states rank", f'<figure class="card"><div class="svgbox">{gdp}</div><figcaption>Jalisco is Mexico\'s fourth-largest state economy. Baja California Sur is one of the smallest but among the fastest-growing.</figcaption></figure><figure class="card"><div class="svgbox">{pax}</div><figcaption>Ensenada, which you pass on the first night, was Mexico\'s busiest Pacific cruise port in 2025.</figcaption></figure>'),
    }
    return f'<article class="port" id="ports-mx" style="--pc:var(--c-mx)">{head}{port_tabs("mx", panels)}</article>'


PORT_NAV = [("sd", "San Diego"), ("pv", "Vallarta"), ("mz", "Mazatlán"), ("cb", "Cabo"), ("mx", "Mexico")]


def view_ports():
    nav = '<nav class="portnav" aria-label="Ports"><div class="seg">' + "".join(f'<a class="pill" href="#ports-{k}" data-port="{k}" style="--dot:var(--c-{k})"><span class="dot"></span>{h(n)}</a>' for k, n in PORT_NAV) + "</div></nav>"
    pages = "".join(port_page(k) for k in ("sd", "pv", "mz", "cb")) + mexico_page()
    return f'<section class="view" id="ports" aria-label="Ports">{nav}{pages}</section>'


def view_play():
    order = ["Ship", "Line", "Route", "PV", "MZT", "CSL", "Mexico", "Spanish", "Food", "San Diego", "Animals", "Sky"]
    cats = sorted({q[0] for q in QUIZ}, key=lambda c: order.index(c))
    counts = {c: sum(1 for q in QUIZ if q[0] == c) for c in cats}
    quiz = f'''<div class="card quiz jsonly" id="quiz"><div class="seg" id="qCats"><button class="pill on" data-c="all" type="button">All</button>{"".join(f'<button class="pill" data-c="{h(CATS.get(c, c))}" type="button">{h(CATS.get(c, c))} <span class="n">{counts[c]}</span></button>' for c in cats)}</div>
<div class="meta"><span id="qProg">Question 1</span></div><p class="q" id="qText">…</p><div class="opts" id="qOpts"></div><p class="ex" id="qEx"></p>
<div class="btnrow"><button class="btn primary" id="qNext" type="button">Next question</button><button class="btn" id="qRestart" type="button">Shuffle</button></div></div>'''
    shuffle = '<div class="card factcard jsonly" id="factCard"><span class="eyebrow" id="fcSrc">Random fact</span><p class="f" id="fcText">…</p><div class="btnrow"><button class="btn primary" id="fcNext" type="button">Another fact</button></div></div>'
    critters = '<div class="critters">'
    for w in WILDLIFE:
        critters += f'''<article class="card critter" id="w-{w["id"]}">{photo(w["id"], w["name"])}<header><div><h3>{h(w["name"])}</h3><span class="sci">{h(w["sci"])}</span></div><label class="spot"><input type="checkbox" data-spot="{w["id"]}" id="spot-{w["id"]}"> Spotted</label></header>
<div class="tags"><span>{h(w["when"])}</span><span>{h(w["odds"])}</span></div><p><b>Where:</b> {h(w["where"])}</p><p><b>ID:</b> {h(w["id_tip"])}</p><p class="f">{h(w["fact"])}</p></article>'''
    critters += "</div>"
    wid = f'<figure class="card"><div class="svgbox">{S.whale_id_svg()}</div><figcaption>Blow shape and the back are your best clues at a distance. Gray whales are the likeliest off Baja on Dec 27 and Jan 1; humpbacks in Banderas Bay and off Land\'s End.</figcaption></figure>'
    cards = '<div class="games">'
    for g in CARDS:
        steps = "".join(f"<li>{h(x)}</li>" for x in g["play"])
        cards += (f'<details class="card game"><summary><span><b>{h(g["name"])}</b><small>{h(g["kind"])}</small></span><em>{h(g["players"])}</em></summary>'
                  f'<div class="body"><p class="goal">{h(g["goal"])}</p><dl class="dl"><div><dt>Setup</dt><dd>{h(g["setup"])}</dd></div>'
                  f'<div><dt>Play</dt><dd><ul class="ticks">{steps}</ul></dd></div><div><dt>Scoring</dt><dd>{h(g["score"])}</dd></div></dl>'
                  f'<p class="note">{h(g["tip"])} · About {h(g["time"])}.</p></div></details>')
    cards += "</div>"
    games = '<div class="card">' + kv_list("dl", GAMES) + '</div>'
    return f'''<section class="view" id="play" aria-label="Play">
<div class="hero"><span class="coords">SEA DAYS · DEC 27 · DEC 28 · JAN 1</span><h1>Sea-day deck</h1><p class="lede">Trivia, a fact deck, a wildlife field guide and rules for card games, for whenever you have a quiet hour.</p></div>
{sec("Sea days", "Trivia", quiz, f"{len(QUIZ)} questions on the ship, the ports, Mexico, Spanish, wildlife and the night sky. Pick a category or shuffle them all.")}
{sec("Fact shuffle", "One fact at a time", shuffle, "Draws from all the ship, line, port and Zoo facts in this guide.")}
{sec("Field guide", "Which whale is that?", wid)}
{sec("Checklist", "Wildlife you might see", '<p class="small muted" id="spotCount" style="margin-top:-4px"></p>' + critters, "Tick what you spot. It saves on this phone.")}
{sec("Card games", "Rules for a standard deck", cards, "Tap a game for the rules. These are the common versions; agree on house rules before you start.")}
{sec("Games", "Small games that travel well", games)}
</section>'''


def view_pack():
    checks = '<div class="checks" id="packList">'
    for gi, (cat, items) in enumerate(PACKING):
        checks += f"<fieldset><legend>{h(cat)}</legend>" + "".join(f'<label for="pk{gi}-{ii}"><input type="checkbox" id="pk{gi}-{ii}" data-pack="{h(it)}"><span>{h(it)}</span></label>' for ii, it in enumerate(items)) + "</fieldset>"
    checks += "</div>"
    prog = '<div class="card jsonly" style="display:grid;gap:8px"><div style="display:flex;justify-content:space-between;align-items:baseline;gap:8px"><b id="packCount">0 of 0 packed</b><span class="small muted" id="countdown2"></span></div><div class="progress"><i id="packBar"></i></div><div class="btnrow"><button class="btn" id="packReset" type="button">Clear all ticks</button><button class="btn" id="packConfirm" type="button" hidden>Yes, clear them</button></div></div>'
    dls = '<div class="card">' + kv_list("dl", DOWNLOADS) + "</div>"
    how = f'''<div class="card" style="display:grid;gap:12px"><h3>Put it on your home screen</h3><ol class="how">
<li><span>On your iPhone, open <b>{SITE_URL}</b> in Safari while you have a connection.</span></li>
<li><span>Tap Share, then <b>Add to Home Screen</b>.</span></li>
<li><span>Open it once from the home screen. From then on it works in airplane mode at sea.</span></li>
<li><span>To get an update, open the guide from the home screen with a connection, wait about 10 seconds, close it fully (swipe it away), then open it again. The bottom of this page says which copy you have.</span></li></ol>
<p class="note">Packing ticks and wildlife sightings are saved on each phone separately. Android: open the link in Chrome and choose Install app or Add to Home screen.</p></div>'''
    colophon = f'''<footer class="colophon"><span class="eyebrow">About this guide</span><p><b>This copy: {VERSION_DATE}.</b></p><p>Compiled October 2026 and rechecked in December 2026, from Holland America, Fincantieri, the U.S. State Department, INEGI and IIEG, the San Diego Zoo Wildlife Alliance, the Congressional Research Service, the National Park Service, NOAA, ORCA and port and tourism sources. Prices, hours and advisories change: check again before you rely on one. Distances, fuel and timing figures marked as estimates are calculations, not official numbers.</p><p>Coastlines from OpenStreetMap-derived data (© OpenStreetMap contributors, ODbL) and Natural Earth via geo-maps. Plate boundary from Bird (2003), digitized by Hugo Ahlenius (ODC-By); plate motion from NUVEL-1A. Forecasts from Open-Meteo; sea temperature from NASA JPL and NOAA. Wildlife photos from Wikimedia Commons; each photo's author and license are on its card.</p></footer>'''
    return f'''<section class="view" id="pack" aria-label="Pack">
<div class="hero"><span class="coords">ESSENTIALS · OFFLINE KIT</span><h1>Before you go</h1><p class="lede">Tick off the essentials as they go in the bag. Then download the offline kit while you still have a good connection at home.</p></div>
{sec("Checklist", "Essentials", prog + checks)}
{sec("Offline kit", "Download before you go", dls, sid="pack-offline")}
{sec("This guide", "How to carry it", how, sid="pack-home")}
{colophon}
</section>'''


# ------------------------------------------------------------ data for JS
facts_pool = [("Koningsdam", f) for f in SHIP_FACTS] + [("Holland America", f) for f in HAL_FACTS] + [(PORTS[k]["name"], f) for k in ("sd", "pv", "mz", "cb") for f in PORTS[k]["facts"]] + [("San Diego Zoo", f) for f in ZOO["facts"]] + [(w["name"], w["fact"]) for w in WILDLIFE]
DATA = {
    "legs": legs_out, "legOrder": ["sd_pv", "pv_mz", "mz_cb", "cb_sd"], "pois": poi_events, "tropic": tropic,
    "calls": CALLS, "start": "2026-12-27T01:00:00Z", "end": "2027-01-02T15:00:00Z",
    "quiz": [{"c": CATS.get(c, c), "q": q, "o": o, "a": a, "x": x} for c, q, o, a, x in QUIZ],
    "acts": acts_data(), "facts": facts_pool, "ship": SHIP_DATA, "now": NOW,
    "days": [{"date": d["date"], "utc": d["utc"], "title": d["title"], "sub": d["sub"], "port": d.get("port"), "sea": d.get("sea", 0), "ev": [[ship_time(d["date"], t, d["utc"]), x, w, go] for t, x, w, go in d["events"]]} for d in DAYS],
    "sun": {d["date"]: [ship_time(d["date"], datetime.strptime(x.upper(), "%I:%M %p").strftime("%H:%M"), d["utc"]) for x in SUN[d["date"]]] for d in DAYS}, "games": [[kickoff(g["date"], g["et"])[0], f'{g["bowl"]}: {g["a"][1]} – {g["b"][1]}, {g["tv"]}', g["date"]] for g in ON.CFP],
    "dep": "2026-12-27T01:00:00Z",
    "plate": {"base": M["tect"]["base"], "baja": M["tect"]["baja"], "steps": BOUND, "k": [K, TX, TY], "tracks": [[[round(p[0], 1), round(p[1], 1)] for p in R["legs"][leg]["samples"][::3]] for leg in ("sd_pv", "pv_mz", "mz_cb", "cb_sd")]},
    "portdays": {k: {"date": next(d["date"] for d in DAYS if d.get("port") == k), **PORTS[k]["plan"],
                     "plans": [{"name": v["name"], "late": v["late"], "steps": [list(x) for x in v["steps"]]} for v in IDEA.PLANS[k]]} for k in IDEA.PLANS},
}

def font_face():
    fd = os.path.join(ROOT, "fonts")
    faces = [("Newsreader", "normal", "newsreader-latin-wght-normal.woff2", "200 800"),
             ("Newsreader", "italic", "newsreader-latin-wght-italic.woff2", "200 800"),
             ("Martian Mono", "normal", "martian-mono-latin-wght-normal.woff2", "100 800")]
    css = ""
    for fam, style, path, wght in faces:
        b64 = base64.b64encode(open(os.path.join(fd, path), "rb").read()).decode()
        css += f'@font-face{{font-family:"{fam}";font-style:{style};font-weight:{wght};font-display:swap;src:url(data:font/woff2;base64,{b64}) format("woff2");}}\n'
    return css


def body_html(pwa=False):
    css = open(os.path.join(HERE, "styles.css")).read()
    js = open(os.path.join(HERE, "app.js")).read()
    bar = [("trip", "Today"), ("ship", "Ship"), ("ports", "Ports"), ("play", "Play"), ("pack", "Pack")]
    tabbar = '<nav class="tabbar" aria-label="Sections"><div class="wrap">' + "".join(f'<a href="#{k}" data-tab="{k}">{icon(k)}<span>{n}</span></a>' for k, n in bar) + "</div></nav>"
    top = '<header class="topbar"><div class="wrap"><div class="brand"><b>Koningsdam</b><span>Dec 26 – Jan 2</span></div><span class="status" id="status">7 nights · 3 ports</span></div></header>'
    main = '<main class="wrap">' + view_trip() + view_ship() + view_ports() + view_play() + view_pack() + "</main>" + ship_map()
    js += "\n" + open(os.path.join(HERE, "ship.js")).read() + "\nwindow.KDG.start();"
    data = json.dumps(DATA, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    sw = "<script>if('serviceWorker' in navigator&&(location.protocol==='https:'||location.hostname==='localhost')){var had=!!navigator.serviceWorker.controller;navigator.serviceWorker.addEventListener('controllerchange',function(){if(!had){had=true;return}var b=document.createElement('button');b.type='button';b.className='newver';b.textContent='New version ready. Tap to load it.';b.onclick=function(){location.reload()};document.body.appendChild(b)});addEventListener('load',function(){navigator.serviceWorker.register('sw.js').then(function(r){document.addEventListener('visibilitychange',function(){if(!document.hidden)r.update().catch(function(){})})}).catch(function(){})})}</script>" if pwa else ""
    return f'''<title>Koningsdam Voyage Guide</title>
<meta name="claude:viewport-fit-sides" content="cover">
<style>{font_face()}{css}</style>
<script>document.documentElement.classList.add('js')</script>
{top}{main}{tabbar}
<script type="application/json" id="guideData">{data}</script>
<script>{js}</script>{sw}'''


RESET = ':root{color-scheme:light;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0;font:14px system-ui,-apple-system,sans-serif}img{max-width:100%}[hidden]{display:none!important}'

def full_doc(body, pwa=False):
    extra = ""
    if pwa:
        extra = '<link rel="manifest" href="manifest.webmanifest"><link rel="icon" type="image/png" href="icon-192.png"><link rel="apple-touch-icon" href="apple-touch-icon.png"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="default"><meta name="apple-mobile-web-app-title" content="Koningsdam"><meta name="theme-color" content="#F1F5F5">'
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">{extra}<style>{RESET}</style></head><body>{body}</body></html>'


SW = """// Offline cache for the Koningsdam guide. Bump VERSION to push an update.
const VERSION = "kdg-v1";
const FILES = ["./", "index.html", "manifest.webmanifest", "icon-192.png", "icon-512.png", "apple-touch-icon.png"];
self.addEventListener("install", e => { e.waitUntil(caches.open(VERSION).then(c => c.addAll(FILES.map(f => new Request(f, { cache: "reload" })))).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET") return;
  e.respondWith(caches.match(e.request, { ignoreSearch: true }).then(hit => hit || fetch(e.request).then(res => {
    const copy = res.clone(); caches.open(VERSION).then(c => c.put(e.request, copy)); return res;
  }).catch(() => caches.match("index.html"))));
});
"""


def make_icons(d):
    from PIL import Image, ImageDraw
    for size, name in ((512, "icon-512.png"), (192, "icon-192.png"), (180, "apple-touch-icon.png")):
        S2 = size * 4
        im = Image.new("RGB", (S2, S2), (19, 36, 58))
        dr = ImageDraw.Draw(im)
        u = S2 / 100
        # route arc
        pts = [(18 + i * 0.64, 30 + 40 * (i / 100) ** 1.4) for i in range(0, 101, 2)]
        for i in range(0, len(pts) - 1, 2):
            (x1, y1), (x2, y2) = pts[i], pts[i + 1]
            dr.line([(x1 * u, y1 * u), (x2 * u, y2 * u)], fill=(231, 100, 179), width=int(3.2 * u))
        for cx, cy in ((18, 30), (82, 70)):
            dr.ellipse([(cx - 4.5) * u, (cy - 4.5) * u, (cx + 4.5) * u, (cy + 4.5) * u], fill=(241, 245, 245), outline=(231, 100, 179), width=int(2 * u))
        # ship profile
        dr.polygon([(30 * u, 56 * u), (70 * u, 56 * u), (64 * u, 66 * u), (36 * u, 66 * u)], fill=(241, 245, 245))
        dr.rectangle([38 * u, 47 * u, 62 * u, 56 * u], fill=(241, 245, 245))
        dr.rectangle([44 * u, 40 * u, 54 * u, 47 * u], fill=(241, 245, 245))
        im = im.resize((size, size), Image.LANCZOS)
        im.save(os.path.join(d, name))


if __name__ == "__main__":
    out = os.path.join(ROOT, "dist")
    site = os.path.join(ROOT, "docs")
    os.makedirs(out, exist_ok=True)
    os.makedirs(site, exist_ok=True)
    art = body_html()
    open(os.path.join(out, "koningsdam-guide-artifact.html"), "w").write(art)
    open(os.path.join(out, "Koningsdam-Voyage-Guide.html"), "w").write(full_doc(art))
    open(os.path.join(site, "index.html"), "w").write(full_doc(body_html(pwa=True), pwa=True))
    open(os.path.join(site, ".nojekyll"), "w").write("")
    manifest = {"name": "Koningsdam Voyage Guide", "short_name": "Koningsdam", "start_url": "./", "scope": "./", "display": "standalone",
                "background_color": "#F1F5F5", "theme_color": "#13243A",
                "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]}
    json.dump(manifest, open(os.path.join(site, "manifest.webmanifest"), "w"), indent=2)
    import hashlib
    ver = "kdg-" + hashlib.sha1(open(os.path.join(site, "index.html"), "rb").read()).hexdigest()[:10]
    open(os.path.join(site, "sw.js"), "w").write(SW.replace('"kdg-v1"', '"' + ver + '"'))
    make_icons(site)
    print("site:", site, os.path.getsize(os.path.join(site, "index.html")), "bytes; cache", ver)
