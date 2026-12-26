import os
PORT = os.environ.get("PORT", "8765")
import asyncio, subprocess, time
from playwright.async_api import async_playwright

async def main():
    srv = subprocess.Popen(["python3", "-m", "http.server", PORT, "--bind", "127.0.0.1"], cwd=str(__import__("pathlib").Path(__file__).resolve().parent.parent / "docs"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None)
            ctx = await b.new_context(viewport={"width": 390, "height": 844})
            page = await ctx.new_page()
            errs = []
            page.on("pageerror", lambda e: errs.append(str(e)))
            await page.goto(f"http://localhost:{PORT}/")
            await page.wait_for_timeout(1500)
            # slider at Dec 28 1:48 pm MST = 20:48Z -> minutes from Dec 27 01:00Z
            for label, iso in (("Land's End southbound", "2026-12-28T20:48:00Z"), ("Tropic south", "2026-12-28T16:48:00Z"), ("In PV", "2026-12-29T18:00:00Z"), ("Ojo Jan1", "2027-01-01T18:26:00Z"), ("NYE midnight", "2027-01-01T07:00:00Z")):
                mins = await page.evaluate(f"(Date.parse('{iso}') - Date.parse('2026-12-27T01:00:00Z'))/60000")
                await page.evaluate(f"const r=document.getElementById('voyage'); r.value={int(mins)}; r.dispatchEvent(new Event('input'))")
                txt = await page.evaluate("['rTime','rStatus','rSailed','rSpeed','rNear'].map(i=>document.getElementById(i).textContent).join(' | ')")
                print(label, '->', txt)
            # power at 22.2 and 0
            for v in ("22.2", "0", "11.5"):
                await page.evaluate(f"const s=document.getElementById('spd'); s.value={v}; s.dispatchEvent(new Event('input'))")
                g = await page.evaluate("['gTotal','gEng','gFuel','gGpm','gPmpg','gLeg'].map(i=>document.getElementById(i).textContent).join(' | ')")
                print('speed', v, '->', g)
            # packing persistence
            await page.evaluate("location.hash='#today-voyage'"); await page.wait_for_timeout(300)
            print('plates:', await page.evaluate("""() => [0, 300, 600].map(v => { const r = document.getElementById('plR'); r.value = v; r.dispatchEvent(new Event('input'));
                return document.getElementById('plT').textContent + ' ' + document.getElementById('plD').textContent; })"""))
            await page.evaluate("location.hash='#pack'")
            await page.check("#pk0-0")
            await page.check("#pk2-0")
            await page.reload(); await page.wait_for_timeout(800)
            print('pack after reload:', await page.text_content('#packCount'))
            # ship map: every place and cabin can be reached, search, taps, back button
            await page.evaluate("location.hash='#ship'")
            await page.wait_for_timeout(600)
            print('ship routes:', await page.evaluate("""() => { const m = KDG.map, bad = []; let n = 0, worst = 0;
                const from = [m.cabin(6131), m.find('dining2'), m.find('crow')], all = m.spots.concat(Object.values(m.cabins));
                for (const a of from) for (const b of all) for (const s of [false, true]) { n++; const r = m.route(a, b, s); if (!r || !r.legs.length || !(r.min >= 1)) bad.push([a.n || a.id, b.n || b.id, s]); else worst = Math.max(worst, r.min); }
                return n + ' tried, failed ' + JSON.stringify(bad.slice(0, 5)) + ', longest ' + worst + ' min'; }"""))
            await page.click('[data-map="deck-9"]')
            await page.wait_for_timeout(500)
            for q in ("coffee", "quiet", "gym", "laundry", "pizza", "7101", "9999", "zzz", "doctor", "sunset", "bathroom", "movie", "ice cream", "smoking"):
                await page.fill('#mapQ', q)
                print('  search', q, '->', await page.evaluate("[...document.querySelectorAll('#mapResults .maprow b, #mapResults .mapans h3, #mapResults .mapans b, #mapResults .maplist > p')].slice(0,4).map(e=>e.textContent).join(', ')"))
            await page.fill('#mapQ', 'pizza'); await page.keyboard.press('Enter'); await page.wait_for_timeout(700)
            print('  opened:', await page.text_content('#mapSheet h3'))
            await page.mouse.click(60, 400); await page.wait_for_timeout(500)
            await page.go_back(); await page.wait_for_timeout(300)
            print('  back closes the map:', await page.evaluate("document.getElementById('shipmap').hidden + ' ' + location.hash"))
            await page.fill('#cabNum0', '6131')
            print('  cabin:', await page.text_content('#cabInfo0'))
            # port pages: every sub-tab opens, a plan can be followed, an idea saved
            res = await page.evaluate("""async () => {
              const out = [], wait = ms => new Promise(r => setTimeout(r, ms)), tabs = [...document.querySelectorAll('.subnav a')];
              for (const a of tabs) {
                location.hash = a.getAttribute('href'); await wait(60);
                const t = document.querySelector(a.getAttribute('href'));
                if (!t || !t.offsetHeight) out.push(a.getAttribute('href'));
              }
              document.querySelector('[data-pick="pv-1"]').click();
              document.querySelector('#pv-ideas .save').click();
              return [tabs.length, out, localStorage.getItem('kdg:plans'), localStorage.getItem('kdg:ideas')];
            }""")
            print('sub-tabs:', res[0], 'empty:', res[1], '| plan', res[2], '| saved', res[3])
            assert not res[1], res[1]
            # the live page at different moments of the trip: headline, next event, suggestions
            for iso, want in (("2026-12-23T20:00:00Z", "3 days to go"), ("2026-12-26T07:30:00Z", "Tomorrow"), ("2026-12-26T21:00:00Z", "Boarding day"), ("2026-12-27T21:00:00Z", "At sea"), ("2026-12-28T20:40:00Z", "At sea"),
                              ("2026-12-29T17:00:00Z", "Puerto Vallarta"), ("2026-12-30T21:00:00Z", "Mazatlán"), ("2026-12-31T20:00:00Z", "Cabo San Lucas"), ("2027-01-01T07:30:00Z", "At sea"), ("2027-01-01T20:00:00Z", "At sea"),
                              ("2027-01-02T17:00:00Z", "Home again"), ("2027-01-04T17:00:00Z", "Welcome home")):
                r = await page.evaluate("""iso => { const real = Date.now; Date.now = () => Date.parse(iso); location.hash = '#trip'; KDG.today(); Date.now = real;
                    const t = s => [...document.querySelectorAll(s)].map(e => e.textContent), bad = [...document.querySelectorAll('#nGood [href^="#"], #nNext [href^="#"]')].filter(a => !document.querySelector(a.getAttribute('href'))).map(a => a.getAttribute('href'));
                    const badMap = [...document.querySelectorAll('#nGood [data-map], #nNext [data-map]')].filter(b => b.dataset.map !== 'ship' && !KDG.map.find(b.dataset.map)).map(b => b.dataset.map);
                    return [document.getElementById('nTitle').textContent, document.getElementById('nClock').textContent, t('#nNext .nx > b')[0] || '', t('#nGood b').join(', '), bad.concat(badMap)]; }""", iso)
                print("  today", iso, "->", r)
                assert r[0] == want and not r[4], r
            # every link and map pin in the guide goes somewhere
            dead = await page.evaluate("""() => [...document.querySelectorAll('a[href^="#"]')].filter(a => a.getAttribute('href').length > 1 && !document.querySelector(a.getAttribute('href').replace(/^#ports-(\\w+)$/, '#ports-$1'))).map(a => a.getAttribute('href'))
                .concat([...document.querySelectorAll('[data-map]')].map(b => b.dataset.map).filter(m => !/^(deck-|want-|q-|ship|\\d+$)/.test(m) && !KDG.map.find(m)))""")
            print("dead links:", dead)
            assert not dead, dead
            # nothing the script writes may spoil the page, and plan steps keep the text they were built with
            broken = await page.evaluate("""() => { const c = document.body.cloneNode(true); c.querySelectorAll('script, style').forEach(x => x.remove()); const all = c.textContent, st = [...document.querySelectorAll('.ptab [data-t]:not([data-d])')];
                return [(all.match(/NaN|undefined|Invalid Date/g) || []).length, st.length, st.filter(e => !e.querySelector('dt, dd, b, time') || e.textContent.trim().length < 8).length]; }""")
            print("broken text:", broken[0], "| plan steps:", broken[1], "empty:", broken[2])
            assert not broken[0] and broken[1] > 50 and not broken[2], broken
            # activities: every listing can be reached, saving works, and a saved one shows up next
            acts = await page.evaluate("""async () => { location.hash = '#today-acts'; await new Promise(r => setTimeout(r, 80));
                const D = KDG.D.acts, real = Date.now, out = []; Date.now = () => Date.parse('2026-12-26T19:00:00Z'); KDG.today();
                const kinds = [...document.querySelectorAll('[data-ak]')].map(b => b.dataset.ak).filter(Boolean);
                for (const iso of Object.keys(D.days)) { document.querySelector('[data-aday="' + iso + '"]').click(); let n = 0;
                  for (const k of kinds) { const b = document.querySelector('[data-ak="' + k + '"]'); b.click(); n += document.querySelectorAll('.actr').length; }
                  out.push([iso, n, D.days[iso].length]); document.querySelector('[data-ak=""]').click(); }
                document.querySelector('[data-aday="2026-12-27"]').click(); document.querySelectorAll('.actr .save')[2].click(); document.querySelector('[data-aday="saved"]').click();
                const kept = document.querySelectorAll('.actr').length, title = document.querySelector('.actr div > b').textContent; Date.now = () => Date.parse('2026-12-27T07:00:00Z'); KDG.today();
                const next = [...document.querySelectorAll('#nNext .nx')].map(e => e.textContent).filter(x => x.includes('Saved')); Date.now = real; KDG.today();
                return [out, kept, title, next, localStorage.getItem('kdg:acts')]; }""")
            print("activities:", acts)
            assert all(a == b for _, a, b in acts[0]) and acts[1] == 1 and len(acts[3]) == 1, acts
            # quiz click
            await page.evaluate("location.hash='#play'")
            await page.click("#qOpts .opt >> nth=0")
            print('quiz:', await page.text_content('#qEx'))
            # offline reload
            await page.wait_for_timeout(2500)
            sw = await page.evaluate("navigator.serviceWorker.controller ? 'controlled' : 'not controlled'")
            print('service worker:', sw)
            await ctx.set_offline(True)
            await page.reload(); await page.wait_for_timeout(800)
            print('offline title:', await page.title(), '| h1:', await page.text_content('#nTitle'))
            print('errors:', errs)
            await b.close()
    finally:
        srv.terminate()

asyncio.run(main())
