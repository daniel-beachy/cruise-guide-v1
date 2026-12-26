(function () {
  "use strict";
  var D = JSON.parse(document.getElementById("guideData").textContent);
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var store = {
    get: function (k, d) { try { var v = localStorage.getItem("kdg:" + k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem("kdg:" + k, JSON.stringify(v)); } catch (e) { /* storage unavailable */ } }
  };
  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  var DAY = 864e5, HR = 36e5;
  var START = Date.parse(D.start), END = Date.parse(D.end);
  var DOW = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"], MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  function now() { return Date.now(); }
  function fmtLocal(ms, off, withDay) {
    var d = new Date(ms + off * HR), h = d.getUTCHours(), m = d.getUTCMinutes();
    var t = (h % 12 || 12) + ":" + (m < 10 ? "0" : "") + m + (h < 12 ? " am" : " pm");
    return withDay === false ? t : DOW[d.getUTCDay()] + " " + MON[d.getUTCMonth()] + " " + d.getUTCDate() + " · " + t;
  }
  function nf(n, d) { return Number(n).toLocaleString("en-US", { maximumFractionDigits: d || 0, minimumFractionDigits: d || 0 }); }
  function dur(ms) { var m = Math.max(0, Math.round(ms / 6e4)), h = Math.floor(m / 60); return (h ? h + " h " : "") + (m % 60) + " m"; }

  window.KDG = { D: D, store: store, reduce: reduce, now: now };

  /* ---------------- routing ---------------- */
  var VIEWS = ["trip", "ship", "ports", "play", "pack"];
  function show(hash, keepScroll) {
    var h = (hash || "").replace(/^#/, ""), view = null, port = null, anchor = null, shown = $("#ports.active .port:not([hidden])"), moved = shown && shown.id.slice(6), was = ($(".view.active") || {}).id;
    if (h.indexOf("ports-") === 0) { view = "ports"; port = h.slice(6); }
    else if (VIEWS.indexOf(h) >= 0) view = h;
    else if (h) {
      var el = document.getElementById(h);
      if (el) { var v = el.closest(".view"); if (v) view = v.id; var pp = el.closest(".port"); if (pp) port = pp.id.slice(6); anchor = el; }
    }
    if (!view) view = "trip";
    VIEWS.forEach(function (v) { var el = document.getElementById(v); if (el) el.classList.toggle("active", v === view); });
    $$(".tabbar a").forEach(function (a) { if (a.dataset.tab === view) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current"); });
    if (view === "ports") {
      if (!port || !document.getElementById("ports-" + port)) port = store.get("port", defaultPort());
      $$("#ports .port").forEach(function (p) { p.hidden = p.id !== "ports-" + port; });
      $$(".portnav .pill").forEach(function (p) { p.setAttribute("aria-current", p.dataset.port === port ? "true" : "false"); });
      store.set("port", port);
    }
    /* a page with sub-tabs: a port, or Today and Ship */
    var pg = view === "ports" ? document.getElementById("ports-" + port) : document.getElementById(view);
    if ($(".subnav", pg)) {
      var pt = anchor && anchor.closest(".ptab"), first = $(".ptab", pg);
      if (!pt && view === "trip" && !keepScroll) pt = first;
      if (!pt && was === view && h === view && !keepScroll) pt = first;
      if (pt || !$(".ptab.on", pg)) subTab(pg, pt || first);
      if (anchor && anchor === pt) {
        anchor = null;
        if (view === "ports" ? moved === port : was === view) {
          var top = $(".subnav", pg).previousElementSibling, y = (top ? top.getBoundingClientRect().bottom : pg.getBoundingClientRect().top) + scrollY - $(".topbar").offsetHeight;
          scrollTo(0, Math.max(0, Math.min(scrollY, y))); keepScroll = true;
        }
      }
    }
    store.set("view", view); store.set("viewAt", now());
    pinIdeas();
    if (view === "trip" && window.KDG.today) window.KDG.today();
    if (anchor && !anchor.classList.contains("port")) anchor.scrollIntoView({ block: "start" });
    else if (!keepScroll) window.scrollTo(0, 0);
  }
  function subTab(pg, tab) {
    $$(".ptab", pg).forEach(function (x) { x.classList.toggle("on", x === tab); });
    $$(".subnav a", pg).forEach(function (a) { a.setAttribute("aria-current", a.getAttribute("href") === "#" + tab.id ? "true" : "false"); });
  }
  function defaultPort() {
    var t = now();
    var map = [["2026-12-29", "pv"], ["2026-12-30", "mz"], ["2026-12-31", "cb"], ["2027-01-02", "sd"], ["2027-01-01", "sd"]];
    var iso = new Date(t - 7 * HR).toISOString().slice(0, 10);
    for (var i = 0; i < map.length; i++) if (map[i][0] === iso) return map[i][1];
    return t < Date.parse("2026-12-30T00:00:00Z") ? "pv" : "sd";
  }
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest('a[href^="#"]');
    if (!a) return;
    var hsh = a.getAttribute("href");
    if (hsh.length < 2) return;
    e.preventDefault();
    show(hsh);
    try { history.replaceState(null, "", hsh); } catch (err) { /* ignore */ }
  });
  window.addEventListener("hashchange", function () { show(location.hash); });

  /* ---------------- voyage model ---------------- */
  var legs = D.legOrder.map(function (k) { var L = D.legs[k]; return { k: k, nm: L.nm, s: L.s, dep: Date.parse(L.dep), arr: Date.parse(L.arr), zones: L.zones }; });
  var names = { sd_pv: ["San Diego", "Puerto Vallarta"], pv_mz: ["Puerto Vallarta", "Mazatlán"], mz_cb: ["Mazatlán", "Cabo San Lucas"], cb_sd: ["Cabo San Lucas", "San Diego"] };
  var portZone = { "San Diego": -8, "Puerto Vallarta": -6, "Mazatlán": -7, "Cabo San Lucas": -7 };
  function sampleAt(L, along) {
    var s = L.s, lo = 0, hi = s.length - 1;
    if (along <= s[0][2]) return s[0].concat([s[1]]);
    if (along >= s[hi][2]) return s[hi].concat([s[hi - 1]], [true]);
    while (hi - lo > 1) { var mid = (lo + hi) >> 1; if (s[mid][2] <= along) lo = mid; else hi = mid; }
    var a = s[lo], b = s[hi], f = (along - a[2]) / ((b[2] - a[2]) || 1);
    return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, along, a[3] + (b[3] - a[3]) * f, a[4] + (b[4] - a[4]) * f, b];
  }
  function zoneAt(L, along) { var z = -8; L.zones.forEach(function (p) { if (along >= p[0]) z = p[1]; }); return z; }
  function stateAt(ms) {
    var sailed = 0;
    for (var i = 0; i < legs.length; i++) {
      var L = legs[i];
      if (ms < L.dep) {
        var at = names[L.k][0], p = L.s[0];
        return { mode: "port", place: at, x: p[0], y: p[1], lat: p[3], lon: p[4], hd: 0, zone: portZone[at], sailed: sailed, until: L.dep, leg: L };
      }
      if (ms <= L.arr) {
        var f = (ms - L.dep) / (L.arr - L.dep), along = f * L.nm, smp = sampleAt(L, along);
        var nx = smp[5], hd = Math.atan2(nx[1] - smp[1], nx[0] - smp[0]) * 180 / Math.PI;
        if (smp[6]) hd += 180;
        return { mode: "sea", leg: L, along: along, x: smp[0], y: smp[1], lat: smp[3], lon: smp[4], hd: hd, zone: zoneAt(L, along), sailed: sailed + along, speed: L.nm / ((L.arr - L.dep) / HR) };
      }
      sailed += L.nm;
    }
    var last = legs[legs.length - 1], q = last.s[last.s.length - 1];
    return { mode: "home", place: "San Diego", x: q[0], y: q[1], lat: q[3], lon: q[4], hd: 0, zone: -8, sailed: sailed };
  }
  function sunElev(ms, lat, lon) {
    var rad = Math.PI / 180, d = ms / DAY + 2440587.5 - 2451545.0;
    var g = (357.529 + 0.98560028 * d) * rad, q = 280.459 + 0.98564736 * d;
    var L = (q + 1.915 * Math.sin(g) + 0.020 * Math.sin(2 * g)) * rad, e = (23.439 - 0.00000036 * d) * rad;
    var ra = Math.atan2(Math.cos(e) * Math.sin(L), Math.cos(L)), dec = Math.asin(Math.sin(e) * Math.sin(L));
    var gmst = ((18.697374558 + 24.06570982441908 * d) % 24 + 24) % 24;
    var ha = (gmst * 15 + lon) * rad - ra;
    return Math.asin(Math.sin(lat * rad) * Math.sin(dec) + Math.cos(lat * rad) * Math.cos(dec) * Math.cos(ha)) / rad;
  }
  function light(el) { return el > 0 ? "daylight" : el > -6 ? "twilight" : "night"; }

  var portNearby = {
    "San Diego": "Point Loma, the Navy piers and the Coronado Bridge.",
    "Puerto Vallarta": "Docked at Marina Vallarta, 3 miles north of the Malecón.",
    "Mazatlán": "Docked in the commercial port below El Faro.",
    "Cabo San Lucas": "At anchor off El Arco. Tenders run to the marina."
  };
  function nearby(st) {
    if (st.mode !== "sea") return portNearby[st.place] || "";
    var L = st.leg, best = null;
    D.pois.forEach(function (p) { if (p.leg === L.k && Math.abs(p.along - st.along) <= 45 && (!best || Math.abs(p.along - st.along) < Math.abs(best.along - st.along))) best = p; });
    var tr = D.tropic[L.k];
    if (tr != null && Math.abs(tr - st.along) <= 25) return "Crossing the Tropic of Cancer, 23°26′ N. " + (L.k === "sd_pv" ? "You're entering the tropics." : "Leaving the tropics behind.");
    if (best) return best.name + ". " + best.text;
    var next = null;
    D.pois.forEach(function (p) { if (p.leg === L.k && p.along > st.along && (!next || p.along < next.along)) next = p; });
    var dest = names[L.k][1];
    return "Open ocean. Next: " + (next ? next.name + " in " + nf(next.along - st.along) + " nm" : dest + " in " + nf(L.nm - st.along) + " nm") + ".";
  }

  /* ---------------- route slider ---------------- */
  var vr = $("#voyage");
  if (vr) {
    var mk = $("#shipMk"), playing = null;
    var render = function () {
      var ms = START + Number(vr.value) * 6e4, st = stateAt(ms);
      mk.setAttribute("transform", "translate(" + st.x.toFixed(1) + "," + st.y.toFixed(1) + ") rotate(" + st.hd.toFixed(0) + ")");
      var el = sunElev(ms, st.lat, st.lon);
      $("#rTime").textContent = fmtLocal(ms, st.zone) + " · " + light(el);
      if (st.mode === "port") $("#rStatus").textContent = (Number(vr.value) === 0 ? "Sailing from " : "In ") + st.place + (Number(vr.value) === 0 ? "" : " until " + fmtLocal(st.until, st.zone, false));
      else if (st.mode === "sea") $("#rStatus").textContent = "At sea → " + names[st.leg.k][1] + " · ETA " + fmtLocal(st.leg.arr, portZone[names[st.leg.k][1]], true);
      else $("#rStatus").textContent = "Home in San Diego";
      $("#rSailed").textContent = nf(st.sailed) + " nm · " + nf(st.sailed * 1.15078) + " mi";
      $("#rSpeed").textContent = st.mode === "sea" ? st.speed.toFixed(1) + " kn average" : "0 kn";
      $("#rNear").textContent = nearby(st);
    };
    vr.addEventListener("input", function () { if (playing) stop(); render(); });
    var stop = function () { cancelAnimationFrame(playing); playing = null; $("#vPlay").textContent = "Play voyage"; };
    $("#vPlay").addEventListener("click", function () {
      if (playing) return stop();
      if (Number(vr.value) >= Number(vr.max)) vr.value = 0;
      var t0 = performance.now(), v0 = Number(vr.value), span = Number(vr.max) - v0, dur = 28000 * span / Number(vr.max);
      $("#vPlay").textContent = "Pause";
      var step = function (t) {
        var f = Math.min(1, (t - t0) / dur);
        vr.value = Math.round((v0 + span * f) / 10) * 10; render();
        if (f < 1) playing = requestAnimationFrame(step); else stop();
      };
      playing = requestAnimationFrame(step);
    });
    $("#vNow").addEventListener("click", function () {
      var t = now();
      if (playing) stop();
      if (t < START) { vr.value = 0; render(); $("#rNear").textContent = "The trip hasn't started. " + Math.ceil((START - t) / DAY) + " days to sail away."; return; }
      vr.value = Math.min(Number(vr.max), Math.round((t - START) / 6e5) * 10); render();
    });
    var t = now();
    vr.value = t > START && t < END ? Math.round((t - START) / 6e5) * 10 : 0;
    render();
  }

  /* ---------------- header status ---------------- */
  var SHORT = { "Puerto Vallarta": "Vallarta", "Cabo San Lucas": "Cabo" };
  function status() {
    var t = now(), el = $("#status"), c2 = $("#countdown2");
    if (t < START) {
      var days = Math.floor((START - 8 * HR - Math.floor((t - 8 * HR) / DAY) * DAY) / DAY);
      el.textContent = days < 1 ? "Sailing today" : days + (days === 1 ? " day" : " days") + " to go";
      if (c2) c2.textContent = days < 1 ? "You sail today" : days + (days === 1 ? " day" : " days") + " until you sail";
    } else if (t <= END) {
      var st = stateAt(t), dayN = Math.floor((t - 8 * HR - Date.parse("2026-12-26T00:00:00Z")) / DAY) + 1;
      el.textContent = "Day " + dayN + " · " + (st.mode === "sea" ? "At sea" : (SHORT[st.place] || st.place));
      if (c2) c2.textContent = "You're on the ship";
    } else { el.textContent = "Welcome home"; if (c2) c2.textContent = ""; }
  }
  status();
  setInterval(status, 60000);

  /* ---------------- power lab ---------------- */
  (function () {
    var sp = $("#spd");
    if (!sp) return;
    var GEN = 12.6, VMAX = 22.2, PODMAX = 28, HOTEL = 8.5, SFOC = 0.190, PAX = 2650;
    function setFlow(id, mw) {
      var f = document.getElementById(id);
      if (!f) return;
      f.setAttribute("stroke-width", mw > 0.05 ? (1.6 + mw * 0.32).toFixed(2) : 1.4);
      f.classList.toggle("idle", mw <= 0.05);
      f.classList.toggle("run", mw > 0.05);
      f.style.setProperty("--dur", Math.max(0.35, 2.2 - mw / 8).toFixed(2) + "s");
    }
    function update() {
      var v = Number(sp.value), prop = PODMAX * Math.pow(v / VMAX, 3), hotel = v < 0.5 ? 7.5 : HOTEL, total = prop + hotel;
      var eng = Math.max(1, Math.ceil(total / (GEN * 0.85))), each = total / eng;
      var tday = total * 24 * SFOC, gph = tday / 0.99 * 264.172 / 24, mph = v * 1.15078, gpm = mph > 0 ? gph / mph : 0;
      $("#spdOut").textContent = v.toFixed(1);
      for (var i = 0; i < 4; i++) {
        var on = i < eng;
        document.getElementById("gen" + i).classList.toggle("off", !on);
        document.getElementById("genT" + i).classList.toggle("off", !on);
        $("#genV" + i).textContent = on ? each.toFixed(1) + " MW " + Math.round(each / GEN * 100) + "%" : "standby";
        setFlow("genF" + i, on ? each : 0);
      }
      ["pod0", "pod1"].forEach(function (p) {
        setFlow(p + "F", prop / 2);
        $("#" + p + "V").textContent = (prop / 2).toFixed(1) + " MW";
        var pr = $("#" + p + "P");
        if (pr) { pr.classList.toggle("spin", v > 0.2); pr.style.setProperty("--spin", Math.max(0.25, 3 - v / 8).toFixed(2) + "s"); }
      });
      setFlow("thrF", 0); $("#thrV").textContent = "0 MW";
      setFlow("hotelF", hotel); $("#hotelV").textContent = hotel.toFixed(1) + " MW";
      $("#fuelV").textContent = nf(tday) + " t/day";
      $("#totV").textContent = total.toFixed(1) + " MW total";
      $("#engV").textContent = "ENGINES ONLINE: " + eng + " OF 4";
      $("#gTotal").textContent = total.toFixed(1) + " MW";
      $("#gHp").textContent = nf(Math.round(total * 1341 / 100) * 100) + " hp";
      $("#gEng").textContent = eng + " of 4 · " + Math.round(each / GEN * 100) + "%";
      $("#gFuel").textContent = nf(tday) + " t";
      $("#gGph").textContent = nf(Math.round(gph / 10) * 10) + " gal";
      $("#gGpm").textContent = v > 0.2 ? nf(gpm) + " gal" : "—";
      $("#gPmpg").textContent = v > 0.2 ? nf(PAX / gpm) : "—";
      $("#gCo2").textContent = nf(tday * 3.114) + " t";
      $("#gLeg").textContent = v > 0.2 ? nf(1037 / v) + " h" : "—";
      $$("#spdPresets .pill").forEach(function (b) { b.classList.toggle("on", Math.abs(Number(b.dataset.v) - v) < 0.05); });
    }
    sp.addEventListener("input", update);
    $$("#spdPresets .pill").forEach(function (b) { b.addEventListener("click", function () { sp.value = b.dataset.v; update(); }); });
    update();
  })();

  /* ---------------- plates: Baja's last six million years ---------------- */
  (function () {
    var cv = $("#plateCv"), P = D.plate;
    if (!cv || !cv.getContext) return;
    var ctx = cv.getContext("2d"), K = P.k[0], TX = P.k[1], TY = P.k[2], RAD = Math.PI / 180, MAX = 6, RATE = 0.749 * RAD;
    var X0 = 72, Y0 = 76, W = 328, H = 348, r = $("#plR"), anim = null, played = false;
    function vec(lo, la) { lo *= RAD; la *= RAD; return [Math.cos(la) * Math.cos(lo), Math.cos(la) * Math.sin(lo), Math.sin(la)]; }
    function un(x, y) { return vec((x - TX) / K / RAD, (2 * Math.atan(Math.exp((TY - y) / K)) - Math.PI / 2) / RAD); }
    // Pacific-North America rotation pole (NUVEL-1A). A positive angle turns the clock back.
    var ax = vec(-78.2, 48.7);
    function rot(v, a) {
      var c = Math.cos(a), s = Math.sin(a), d = (v[0] * ax[0] + v[1] * ax[1] + v[2] * ax[2]) * (1 - c);
      return [v[0] * c + (ax[1] * v[2] - ax[2] * v[1]) * s + ax[0] * d, v[1] * c + (ax[2] * v[0] - ax[0] * v[2]) * s + ax[1] * d, v[2] * c + (ax[0] * v[1] - ax[1] * v[0]) * s + ax[2] * d];
    }
    function px(v) { return [Math.atan2(v[1], v[0]) * K + TX, TY - K * Math.log(Math.tan(Math.PI / 4 + Math.asin(v[2]) / 2))]; }
    function rings(d) {
      return d.split("M").slice(1).map(function (q) { return q.replace("Z", "").split("L").map(function (c) { c = c.split(","); return un(+c[0], +c[1]); }); });
    }
    var base = rings(P.base), baja = rings(P.baja), steps = P.steps.map(function (s) { return [s[0], vec(s[1][0], s[1][1]), vec(s[2][0], s[2][1])]; });
    var north = P.steps.filter(function (s) { return s[1][1] > 31.3; }).map(function (s) { return s[1]; }).concat([[-114.118, 31.356]]);
    var west = [[-125, 34.04]].concat(north, [[-125, 31.356]]).map(function (p) { return vec(p[0], p[1]); });
    var east = [[-100, 34.04]].concat(north, [[-114.118, 15], [-100, 15]]).map(function (p) { return vec(p[0], p[1]); });
    var cabo = vec(-109.915, 22.88), pv = vec(-105.252, 20.654), mz = vec(-106.42, 23.19);
    function trace(list, a) {
      ctx.beginPath();
      list.forEach(function (g) { g.forEach(function (v, i) { var p = px(a ? rot(v, a) : v); ctx[i ? "lineTo" : "moveTo"](p[0], p[1]); }); ctx.closePath(); });
    }
    var look;
    function css(n) { return look.getPropertyValue(n).trim(); }
    function rgb(h) { return [1, 3, 5].map(function (i) { return parseInt(h.substr(i, 2), 16); }); }
    function mix(a, b, f) { a = rgb(a); b = rgb(b); return "rgb(" + a.map(function (v, i) { return Math.round(v * f + b[i] * (1 - f)); }).join(",") + ")"; }
    function tag(t, x, y, align, color, bold) {
      ctx.font = (bold ? "700 " : "600 ") + "11px " + css("--f-body"); ctx.textAlign = align; ctx.lineWidth = 3; ctx.lineJoin = "round";
      ctx.strokeStyle = css("--paper"); ctx.fillStyle = color; ctx.strokeText(t, x, y); ctx.fillText(t, x, y);
    }
    function dot(p, c) { ctx.beginPath(); ctx.arc(p[0], p[1], 3.6, 0, 7); ctx.fillStyle = c; ctx.fill(); ctx.lineWidth = 1.4; ctx.strokeStyle = css("--card"); ctx.stroke(); }
    function draw() {
      var ma = MAX * (1 - r.value / 600), now = RATE * ma, box = cv.clientWidth, dpr = Math.min(3, window.devicePixelRatio || 1);
      if (!box) return;
      look = getComputedStyle(cv);
      if (cv.width !== Math.round(box * dpr)) { cv.width = Math.round(box * dpr); cv.height = Math.round(box * H / W * dpr); }
      var z = cv.width / W, sea = css("--water"), land = css("--land"), hot = css("--accent"), ink = css("--ink");
      ctx.setTransform(z, 0, 0, z, -X0 * z, -Y0 * z);
      ctx.fillStyle = sea; ctx.fillRect(X0, Y0, W, H);
      // seafloor made since: each ridge sweeps a strip onto both plates, half the motion each
      var N = 12;
      for (var i = N - 1; i >= 0; i--) {
        var a1 = Math.max(ma, i * MAX / N), a2 = (i + 1) * MAX / N;
        if (a2 <= ma) continue;
        ctx.fillStyle = ctx.strokeStyle = mix(hot, css("--sea"), Math.pow(1 - (a1 + a2) / 2 / MAX, 1.3)); ctx.lineWidth = 0.4;
        steps.forEach(function (s) {
          if (!s[0]) return;
          [[RATE * a1 / 2, RATE * a2 / 2], [now - RATE * a1 / 2, now - RATE * a2 / 2]].forEach(function (g) {
            var q = [px(rot(s[1], g[0])), px(rot(s[2], g[0])), px(rot(s[2], g[1])), px(rot(s[1], g[1]))];
            ctx.beginPath(); q.forEach(function (p, j) { ctx[j ? "lineTo" : "moveTo"](p[0], p[1]); }); ctx.closePath(); ctx.fill(); ctx.stroke();
          });
        });
      }
      // land: mainland stays, everything west of the boundary moves
      ctx.lineWidth = 0.7; ctx.strokeStyle = css("--land-edge"); ctx.fillStyle = land;
      ctx.save(); trace([east]); ctx.clip(); trace(base); ctx.stroke(); ctx.fill(); ctx.restore();
      ctx.fillStyle = mix(css("--c-cb"), land, 0.3);
      trace(baja, now); ctx.stroke();
      ctx.save(); trace([west], now); ctx.clip(); trace(base, now); ctx.stroke(); ctx.fill(); ctx.restore();
      trace(baja, now); ctx.fill();
      // the boundary itself
      steps.forEach(function (s) {
        var p = px(rot(s[1], now / 2)), q = px(rot(s[2], now / 2));
        ctx.beginPath(); ctx.moveTo(p[0], p[1]); ctx.lineTo(q[0], q[1]); ctx.lineCap = "round";
        ctx.lineWidth = s[0] ? 3 : 1; ctx.strokeStyle = s[0] ? hot : ink; ctx.stroke();
      });
      if (ma < 0.4) {
        ctx.globalAlpha = 1 - ma / 0.4; ctx.setLineDash([3, 3]); ctx.lineWidth = 1.2; ctx.strokeStyle = ink;
        P.tracks.forEach(function (t) { ctx.beginPath(); t.forEach(function (p, i) { ctx[i ? "lineTo" : "moveTo"](p[0], p[1]); }); ctx.stroke(); });
        ctx.setLineDash([]); ctx.globalAlpha = 1;
      }
      var c = rot(cabo, now), pc = px(c), pp = px(pv), pm = px(mz);
      dot(pc, hot); dot(pp, ink); dot(pm, ink);
      tag("Cabo", pc[0] - 7, pc[1] + 12, "end", ink, true); tag("Puerto Vallarta", 394, pp[1] + 16, "end", ink, true); tag("Mazatlán", 395, pm[1] - 8, "end", ink, true);
      tag("Pacific plate", X0 + 12, 330, "start", css("--ink-2")); tag("North American plate", 392, Y0 + 22, "end", css("--ink-2"));
      var km = 6371 * Math.acos(c[0] * pv[0] + c[1] * pv[1] + c[2] * pv[2]);
      $("#plT").textContent = ma < 0.05 ? "Today" : ma.toFixed(1) + " million years ago";
      $("#plD").textContent = Math.round(km / 10) * 10 + " km";
    }
    function stop() { if (anim) cancelAnimationFrame(anim); anim = null; $("#plPlay").textContent = "Play"; }
    function play() {
      var t0 = null;
      $("#plPlay").textContent = "Pause"; r.value = 0;
      anim = requestAnimationFrame(function step(t) {
        if (t0 === null) t0 = t;
        var f = Math.max(0, Math.min(1, (t - t0 - 900) / 8000));
        r.value = Math.round(600 * f); draw();
        if (f < 1) anim = requestAnimationFrame(step); else stop();
      });
    }
    r.addEventListener("input", function () { stop(); draw(); });
    $("#plPlay").addEventListener("click", function () { if (anim) stop(); else play(); });
    if (window.ResizeObserver) new ResizeObserver(draw).observe(cv); else window.addEventListener("resize", draw);
    var dark = window.matchMedia("(prefers-color-scheme: dark)"); if (dark.addEventListener) dark.addEventListener("change", draw);
    // plays once by itself when it first comes into view
    if (window.IntersectionObserver && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      var io = new IntersectionObserver(function (es) { if (!played && es[0].isIntersecting) { played = true; io.disconnect(); play(); } }, { threshold: 0.7 });
      io.observe(cv);
    }
    draw();
  })();

  /* ---------------- keep the bars in place on iPhone ---------------- */
  /* iOS can go on treating the page as if a keyboard were open after it has gone, even another app's keyboard
     (WebKit bug 297779). Everything fixed then sits a keyboard's height too high: the bottom bar mid-page, the
     header off the top. When nobody is typing and both the viewport and the bar itself show that shift, move
     them back by exactly that much. Otherwise this does nothing. */
  (function () {
    var vv = window.visualViewport, bar = $(".tabbar"), root = document.documentElement, lift = 0;
    if (!vv || !bar) return;
    function typing() {
      var a = document.activeElement;
      return !!a && (a.isContentEditable || a.tagName === "TEXTAREA" || (a.tagName === "INPUT" && !/^(checkbox|radio|range|button|submit)$/.test(a.type)));
    }
    function fit() {
      var by = 0, off = vv.offsetTop, gap;
      if (off > 20 && Math.abs(vv.scale - 1) < 0.02 && !typing()) {
        gap = innerHeight - (bar.getBoundingClientRect().bottom - lift);
        if (Math.abs(gap - off) < 4 && gap < innerHeight * 0.7) by = Math.round(gap);
      }
      if (by === lift) return;
      lift = by; root.style.setProperty("--lift", by + "px"); root.classList.toggle("lifted", by > 0);
    }
    ["resize", "scroll"].forEach(function (n) { vv.addEventListener(n, fit); addEventListener(n, fit, { passive: true }); });
    ["focusin", "focusout", "visibilitychange"].forEach(function (n) { document.addEventListener(n, function () { setTimeout(fit, 60); }); });
    addEventListener("pageshow", fit);
    setInterval(fit, 1000);
  })();

  /* ---------------- ideas: filter, save, and saved ones first ---------------- */
  /* A card only moves when that can't confuse: at once if the top of the list is on screen, otherwise when it is
     out of sight, or the next time the list is opened. */
  var pinners = [];
  $$(".ideas").forEach(function (box) {
    var saved = store.get("ideas", {}), want = "", grid = $(".ideagrid", box), rows = $$(".ideaw", box), pills = $$(".filt .pill", box);
    var top1 = document.createElement("p"), top2 = document.createElement("p"), wait = 0, touching = false;
    top1.className = top2.className = "eyebrow pinhead"; top1.textContent = "Saved"; top2.textContent = "More ideas";
    grid.insertBefore(top2, grid.firstChild); grid.insertBefore(top1, top2);
    function keep(w) { return !!saved[$(".save", w).dataset.save]; }
    function heads() {
      var a = rows.some(function (w) { return !w.hidden && w.classList.contains("pinned"); }), b = rows.some(function (w) { return !w.hidden && !w.classList.contains("pinned"); });
      top1.hidden = !a || want === "saved"; top2.hidden = !a || !b || want === "saved";
    }
    function draw() {
      var n = 0;
      rows.forEach(function (w) {
        var on = !want || (want === "saved" ? keep(w) : (" " + w.dataset.w + " ").indexOf(" " + want + " ") >= 0);
        w.hidden = !on; n += on ? 1 : 0;
        $(".save", w).setAttribute("aria-pressed", keep(w) ? "true" : "false");
        w.classList.toggle("later", keep(w) && !w.classList.contains("pinned") && want !== "saved");
      });
      pills.forEach(function (p) { var on = p.dataset.w === want; p.classList.toggle("on", on); p.setAttribute("aria-pressed", on); if (p.dataset.w === "saved") $(".n", p).textContent = rows.filter(keep).length; });
      $("[data-count]", box).textContent = want ? n + " of " + rows.length + " ideas" : rows.length + " ideas. Tap one for details.";
      $("[data-empty]", box).hidden = !(want === "saved" && !n);
      heads();
    }
    function late() { return rows.filter(function (w) { return keep(w) !== w.classList.contains("pinned"); }); }
    function arrange() {
      /* saved first, then the rest, each in the guide's own order */
      if (!late().length) return;
      var f = document.activeElement;
      rows.forEach(function (w) { w.classList.toggle("pinned", keep(w)); });
      rows.filter(keep).forEach(function (w) { grid.insertBefore(w, top2); });
      rows.forEach(function (w) { if (!keep(w)) grid.appendChild(w); });
      if (f && f !== document.activeElement && grid.contains(f)) f.focus({ preventScroll: true });
      draw();
    }
    function seen(el) { var r = el.getBoundingClientRect(); return r.height > 0 && r.bottom > 110 && r.top < innerHeight - 60; }
    function listTopSeen() { return seen($(".filt", box)) || seen(rows.filter(function (w) { return !w.hidden; }).sort(function (a, b) { return a.getBoundingClientRect().top - b.getBoundingClientRect().top; })[0] || box); }
    function settle() {
      if (touching || !box.offsetParent) return;
      var l = late(), topOn = listTopSeen();
      if (!l.length || l.some(function (w) { return seen(w) && !(topOn && keep(w)); })) return;
      var hold = topOn ? null : rows.filter(seen)[0], y = hold && hold.getBoundingClientRect().top;
      arrange();
      if (hold) { var by = hold.getBoundingClientRect().top - y; if (Math.abs(by) > 1) scrollBy(0, by); }
    }
    function soon() { if (late().length) { clearTimeout(wait); wait = setTimeout(settle, 250); } }
    addEventListener("scroll", soon, { passive: true });
    addEventListener("touchstart", function () { touching = true; }, { passive: true });
    ["touchend", "touchcancel"].forEach(function (n) { addEventListener(n, function (e) { touching = e.touches.length > 0; soon(); }, { passive: true }); });
    box.addEventListener("click", function (e) {
      var p = e.target.closest(".filt .pill"), s = e.target.closest(".save");
      if (p) { want = p.dataset.w; arrange(); draw(); }
      if (s) {
        saved = store.get("ideas", {}); if (saved[s.dataset.save]) delete saved[s.dataset.save]; else saved[s.dataset.save] = 1; store.set("ideas", saved);
        if (keep(s.closest(".ideaw")) && listTopSeen()) arrange(); else draw();
      }
    });
    arrange(); draw(); pinners.push(arrange);
  });
  function pinIdeas() { pinners.forEach(function (f) { f(); }); }

  /* ---------------- day plans: follow one ---------------- */
  function planNow(pid, t) {
    /* the plan being followed for a port, with the step under way: -1 before the first */
    var P = D.portdays[pid], i = store.get("plans", {})[pid], plan = i == null ? null : P.plans[i];
    if (!plan) return null;
    var cur = -1, d = P.date.split("-").map(Number);
    var at = plan.steps.map(function (s) { var x = s[0].split(":").map(Number); return Date.UTC(d[0], d[1] - 1, d[2], x[0], x[1]) - P.utc * HR; });
    at.forEach(function (ms, k) { if (t >= ms) cur = k; });
    return { i: i, plan: plan, at: at, cur: cur, live: new Date(t + P.utc * HR).toISOString().slice(0, 10) === P.date };
  }
  function drawPlans() {
    var mine = store.get("plans", {});
    $$(".plan").forEach(function (el) {
      var k = el.dataset.plan.split("-"), on = mine[k[0]] === Number(k[1]), st = on ? planNow(k[0], now()) : null, b = $(".pick", el);
      el.classList.toggle("mine", on);
      b.textContent = on ? "Stop following" : "Follow this plan"; b.classList.toggle("primary", !on);
      $$(".steps div", el).forEach(function (r, n) { r.classList.toggle("past", !!st && st.live && n < st.cur); r.classList.toggle("cur", !!st && st.live && n === st.cur); });
    });
  }
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-pick]");
    if (!b) return;
    var k = b.dataset.pick.split("-"), mine = store.get("plans", {}), n = Number(k[1]);
    if (mine[k[0]] === n) delete mine[k[0]]; else mine[k[0]] = n;
    store.set("plans", mine); drawPlans(); if (window.KDG.today) window.KDG.today();
  });
  drawPlans();
  setInterval(drawPlans, 60000);

  /* ---------------- today ---------------- */
  (function () {
    var box = $("#today-now");
    if (!box) return;
    var byDate = {}, picked = null, IN_PORT = {}, watched = {};
    D.days.forEach(function (d) { byDate[d.date] = d; });
    function esc(t) { return String(t).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
    function isoAt(ms, off) { return new Date(ms + off * HR).toISOString().slice(0, 10); }
    function fix(iso) { return store.get("clock", {})[iso] || 0; }
    function utcOn(iso) { return byDate[iso] ? byDate[iso].utc + fix(iso) : -8; }
    function clock(ms, iso) { var t = fmtLocal(ms, utcOn(iso), false); return t === "12:00 am" ? "Midnight" : t; }
    function onDay(iso, hhmm, utc) { var d = iso.split("-").map(Number), x = hhmm.split(":").map(Number); return Date.UTC(d[0], d[1] - 1, d[2], x[0], x[1]) - utc * HR; }
    function span(ms) { var m = Math.max(0, Math.round(ms / 6e4)), d = Math.floor(m / 1440), hh = Math.floor(m / 60); return d >= 2 ? d + " days" : hh ? hh + " h" + (hh < 12 && m % 60 ? " " + m % 60 + " min" : "") : m + " min"; }
    Object.keys(D.portdays).forEach(function (k) { var P = D.portdays[k]; IN_PORT[P.date] = { id: k, open: onDay(P.date, P.open, P.utc), aboard: onDay(P.date, P.aboard, P.utc), close: onDay(P.date, P.close, P.utc) }; });

    /* a small chart cut from the big one */
    var big = $("#routeSvg"), mini = big.cloneNode(true), box0 = big.viewBox.baseVal;
    mini.removeAttribute("id"); mini.removeAttribute("role"); mini.removeAttribute("aria-label");
    $$("[id]", mini).forEach(function (n) { if (n.id === "shipMk") n.setAttribute("class", "mk0"); n.removeAttribute("id"); });
    $$("g > rect", mini).forEach(function (n) { n.parentNode.remove(); });
    mini.setAttribute("preserveAspectRatio", "xMidYMid slice");
    $("#nowMap").appendChild(mini);
    function chart(st) {
      var w = 150, hh = 78, x = Math.max(0, Math.min(box0.width - w, st.x - w / 2)), y = Math.max(0, Math.min(box0.height - hh, st.y - hh / 2));
      mini.setAttribute("viewBox", [x, y, w, hh].map(function (n) { return n.toFixed(1); }).join(" "));
      $(".mk0", mini).setAttribute("transform", "translate(" + st.x.toFixed(1) + "," + st.y.toFixed(1) + ") rotate(" + st.hd.toFixed(0) + ") scale(.62)");
    }

    function stats(list) { $("#nStats").innerHTML = list.map(function (r) { return "<div><dt>" + esc(r[0]) + "</dt><dd>" + esc(r[1]) + "</dd></div>"; }).join(""); }
    function opener(go, cls, inner) {
      if (!go) return '<div class="' + cls + '">' + inner + "</div>";
      return go.indexOf("map:") === 0 ? '<button type="button" class="' + cls + '" data-map="' + go.slice(4) + '">' + inner + "</button>" : '<a class="' + cls + '" href="' + go + '">' + inner + "</a>";
    }

    function upNext(t, iso) {
      var list = [];
      D.days.forEach(function (d) { d.ev.forEach(function (e) { var ms = e[0] - (e[1] === 2 ? fix(d.date) * HR : 0); if (ms > t) list.push({ ms: ms, iso: d.date, about: e[1] !== 1, text: e[2], go: e[3] }); }); });
      D.games.forEach(function (g) { if (g[0] > t) list.push({ ms: g[0], iso: g[2], text: g[1], go: "#on-football" }); });
      var P = IN_PORT[iso], mine = P && planNow(P.id, t);
      if (mine) mine.at.forEach(function (ms, k) {
        if (ms > t || k === mine.cur) list.push({ ms: ms, iso: iso, text: mine.plan.steps[k][1], go: "#" + P.id + "-plans", plan: 1, live: k === mine.cur });
      });
      var kept = actsSaved().filter(function (a) { return a.end > t && (a.ms > t || a.min <= 180); });
      kept.forEach(function (a) { list.push({ ms: a.ms, iso: a.iso, text: a.title + ", " + a.place, go: "#today-acts", kept: 1, live: a.ms <= t }); });
      list.sort(function (a, b) { return (b.live ? 1 : 0) - (a.live ? 1 : 0) || a.ms - b.ms; });
      return list.slice(0, (mine ? 5 : 4) + (kept.length ? 1 : 0));
    }

    function goodNow(t, off, iso, st) {
      var d = byDate[iso], P = IN_PORT[iso], x = new Date(t + off * HR), hh = x.getUTCHours() + x.getUTCMinutes() / 60, before = isoAt(t - DAY, off);
      var out = !!P && t >= P.open && t < P.aboard, aboard = !!P && !out, evening = t > START && t < END - 6 * HR && (hh >= 19 || hh < 5);
      return D.now.filter(function (r) {
        if (r[5] === "plans" && P && planNow(P.id, t)) return false;
        var on = hh >= r[1] && hh < r[2];
        if (r[0] === iso) return on;
        if (r[0] === before) return r[2] > 24 && hh + 24 < r[2];
        return on && (r[0] === "sea" ? !!(d && d.sea) : r[0] === "out" ? out : r[0] === "aboard" ? aboard : r[0] === "eve" ? evening : false);
      }).slice(0, 4).map(function (r) {
        var go = r[5];
        if (go.indexOf("#") < 0 && go.indexOf("map:") < 0) go = P ? "#" + P.id + "-" + go : "";
        return opener(go, "card good", "<b>" + esc(r[3]) + "</b><span>" + esc(r[4]) + "</span>");
      }).join("");
    }

    function pick(iso) {
      picked = iso;
      $$(".dayp").forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.day === iso ? "true" : "false"); });
      $$(".dayc").forEach(function (c) { c.classList.toggle("on", c.dataset.day === iso); });
      var b = $('.dayp[data-day="' + iso + '"]'), row = b.parentNode;
      row.scrollLeft = b.offsetLeft - row.clientWidth / 2 + b.offsetWidth / 2;
    }
    $$(".dayp").forEach(function (b) { b.addEventListener("click", function () { pick(b.dataset.day); }); });
    $$("[data-clk]").forEach(function (b) {
      b.addEventListener("click", function () {
        var iso = $("#nFix").dataset.day, all = store.get("clock", {});
        if (b.dataset.clk === "0") all[iso] = 0; else all[iso] = Number(b.dataset.clk);
        store.set("clock", all); draw();
      });
    });

    var prep = $$("[data-prep]");
    prep.forEach(function (b) {
      b.checked = !!store.get("prep", {})[b.dataset.prep];
      b.addEventListener("change", function () { var p = store.get("prep", {}); p[b.dataset.prep] = b.checked ? 1 : 0; store.set("prep", p); });
    });

    var auto = null;
    function draw() {
      var t = now(), st = stateAt(t), iso = isoAt(t, st.zone), off = byDate[iso] ? utcOn(iso) : st.zone, d = byDate[iso], P = IN_PORT[iso];
      if (d && d.sea === 0 && st.mode === "sea") off = st.zone;
      var boarding = iso === "2026-12-26" && t < START, before = t < START && !boarding, after = t > END && iso !== "2027-01-02";
      var clockOff = d && d.sea ? off : st.zone, trail = null;
      chart(st);
      box.classList.toggle("before", before);
      $("#nClock").textContent = fmtLocal(t, clockOff, false);
      if (before) {
        var days = Math.round((Date.parse("2026-12-26T00:00:00Z") - Date.parse(isoAt(t, -8) + "T00:00:00Z")) / DAY);
        $("#nTitle").textContent = days === 1 ? "Tomorrow" : days + " days to go";
        $("#nText").textContent = "ms Koningsdam sails from San Diego at 5 pm on Saturday, Dec 26. Seven nights, three Mexican ports, and New Year's Eve at sea.";
        stats([]);
      } else if (after) {
        $("#nTitle").textContent = "Welcome home";
        $("#nText").textContent = "Seven nights, three ports and " + nf(st.sailed) + " nautical miles.";
        stats([]);
      } else {
        var sunLine = null;
        D.days.forEach(function (x) { [0, 1].forEach(function (k) { if (!sunLine && D.sun[x.date][k] > t) sunLine = [k ? "Sunset" : "Sunrise", clock(D.sun[x.date][k], x.date)]; }); });
        var list = [];
        $("#nDay").textContent = "Day " + (D.days.indexOf(d) + 1) + " of 8 · " + DOW[new Date(iso + "T00:00:00Z").getUTCDay()] + " " + MON[Number(iso.slice(5, 7)) - 1] + " " + Number(iso.slice(8));
        if (st.mode === "sea") {
          var to = names[st.leg.k][1], left = st.leg.arr - t;
          $("#nTitle").textContent = "At sea";
          $("#nText").textContent = nearby(st);
          list.push([(to === "San Diego" ? "Home" : SHORT[to] || to), "in " + span(left)]);
          list.push(["Position", Math.abs(st.lat).toFixed(1) + "° N, " + Math.abs(st.lon).toFixed(1) + "° W"]);
          list.push(["Speed", "about " + Math.round(st.speed) + " knots"]);
          trail = st.along / st.leg.nm;
        } else if (st.mode === "home") {
          $("#nTitle").textContent = "Home again";
          $("#nText").textContent = "San Diego. Seven nights and " + nf(st.sailed) + " nautical miles.";
        } else if (boarding) {
          var open = byDate[iso].ev[0][0], shut = byDate[iso].ev[1][0];
          $("#nTitle").textContent = "Boarding day";
          $("#nText").textContent = t < open ? "Boarding starts around noon. Go at the time on your boarding pass." : t < shut ? "Check-in closes at 3:30 pm. The ship sails at 5." : "The ship sails at 5 pm.";
          list.push(t < shut ? ["Check-in closes", "in " + span(shut - t)] : ["Sailing", "in " + span(START - t)]);
        } else {
          $("#nTitle").textContent = st.place;
          $("#nText").textContent = nearby(st);
          list.push(t < P.aboard ? ["All aboard", fmtLocal(P.aboard, st.zone, false)] : ["Sailing", fmtLocal(P.close, st.zone, false)]);
          list.push(["Time left", t < P.aboard ? span(P.aboard - t) : "Be aboard now"]);
          trail = Math.max(0, Math.min(1, (t - P.open) / (P.aboard - P.open)));
        }
        if (sunLine) list.push(sunLine);
        stats(list);
      }
      var tr = $("#nTrail"); tr.hidden = trail == null; tr.classList.toggle("off", trail == null); if (trail != null) tr.firstChild.style.width = (trail * 100).toFixed(1) + "%";
      var fx = $("#nFix"), sea = !!(d && d.sea) && t > START; fx.classList.toggle("off", !sea); fx.hidden = !sea; fx.dataset.day = iso;
      var corr = fix(iso);
      $("#nFixT").textContent = corr ? "Showing times 1 h " + (corr > 0 ? "later" : "earlier") : "Clock on board different?";
      $$("[data-clk]", fx).forEach(function (b) { b.hidden = (b.dataset.clk === "0") === !corr; });

      var next = before || after ? [] : upNext(t, iso);
      $("#nNextSec").classList.toggle("off", !next.length);
      $("#nNext").innerHTML = next.map(function (e) {
        var at = clock(e.ms, e.iso), other = e.iso === iso ? "" : at === "Midnight" && e.ms - t < 0.5 * DAY ? "Tonight<br>" : DOW[new Date(e.iso + "T00:00:00Z").getUTCDay()] + "<br>";
        return opener(e.go, "nx" + (e.live ? " live" : ""), "<b>" + other + (e.about ? "~" : "") + at + "</b><span>" + esc(e.text) + "<small>" + (e.plan ? "Your plan · " : e.kept ? "Saved · " : "") + (e.live ? "now" : "in " + span(e.ms - t)) + "</small></span>");
      }).join("");
      var good = before || after ? "" : goodNow(t, clockOff, iso, st);
      $("#nGoodSec").classList.toggle("off", !good); $("#nGood").innerHTML = good;
      $("#prep").classList.toggle("off", t > START);

      /* the week */
      $$("[data-t][data-d]").forEach(function (n) { n.textContent = (n.dataset.x === "0" ? "~" : "") + clock(Number(n.dataset.t), n.dataset.d); });
      $$(".evs [data-ms]").forEach(function (r) { r.classList.toggle("past", Number(r.dataset.ms) < t); });
      $$("[data-planfor]").forEach(function (p) {
        var k = p.dataset.planfor, m = planNow(k, t);
        p.hidden = false;
        p.innerHTML = m ? '<a href="#' + k + '-plans">Your plan: ' + esc(m.plan.name) + "</a>" : '<a href="#' + k + '-plans">Pick a plan for the day</a>';
      });
      $$(".dayp").forEach(function (b) { b.classList.toggle("today", b.dataset.day === iso); b.classList.toggle("past", b.dataset.day < iso); });
      var want = d ? iso : t < START ? D.days[0].date : D.days[7].date;
      if (auto !== want) { auto = want; pick(want); }
      /* whale and star cards: open the one for today, or for tonight until noon tomorrow */
      [["whales", iso], ["night", isoAt(t - DAY / 2, st.zone)]].forEach(function (w) {
        if (watched[w[0]] === w[1]) return;
        watched[w[0]] = w[1];
        var all = $$("[data-" + w[0] + "]"), mine = all.filter(function (x) { return x.getAttribute("data-" + w[0]) === w[1]; })[0];
        all.forEach(function (x) { x.open = x === (mine || all[0]); x.classList.toggle("on", x === mine); });
      });
    }

    /* the ship's own program: a day at a time, or everything saved. Picks are kept as date|start|title|place. */
    var A = D.acts, aBox = $("#acts"), aList = $("#actList"), aDay = null, aKind = "", aPast = false, aLast = "";
    function actsOn(iso) {
      return A.days[iso].map(function (r) {
        var ms = onDay(iso, r[0], utcOn(iso));
        return { iso: iso, ms: ms, end: ms + (r[1] || 15) * 6e4, min: r[1], title: r[2], place: A.places[r[3]][0], map: A.places[r[3]][1], kind: r[4], price: r[5], note: r[6], at: r[0], key: iso + "|" + r[0] + "|" + r[2] + "|" + r[3] };
      });
    }
    function actsSaved() {
      var s = store.get("acts", {}), out = [];
      Object.keys(A.days).forEach(function (iso) { actsOn(iso).forEach(function (a) { if (s[a.key]) out.push(a); }); });
      return out;
    }
    function dayName(iso) { return DOW[new Date(iso + "T00:00:00Z").getUTCDay()] + " " + MON[Number(iso.slice(5, 7)) - 1] + " " + Number(iso.slice(8)); }
    function lasts(m) { return !m ? "" : m < 60 ? m + "\u00a0min" : Math.floor(m / 60) + "\u00a0h" + (m % 60 ? "\u00a0" + m % 60 + "\u00a0min" : ""); }
    function actRow(a, s, clash) {
      var p = a.at.split(":").map(Number), on = !!s[a.key], bits = [lasts(a.min), a.price && a.price + " a person"].filter(Boolean).join(" · ");
      return '<div class="actr' + (on ? " on" : "") + '"><b class="t">' + (p[0] % 12 || 12) + ":" + a.at.slice(3) + "<small>" + (p[0] < 12 ? "am" : "pm") + "</small></b><div><b>" + esc(a.title) + "</b><p>"
        + (a.map ? '<button type="button" class="linkbtn" data-map="' + a.map + '">' + esc(a.place) + "</button>" : esc(a.place)) + (bits ? " · " + bits : "") + "</p>"
        + (a.note ? '<p class="nt">' + esc(a.note) + "</p>" : "") + (clash ? '<p class="nt">Overlaps with ' + esc(clash) + "</p>" : "") + "</div>"
        + '<button type="button" class="save" data-act="' + esc(a.key) + '" aria-pressed="' + on + '" aria-label="Save ' + esc(a.title) + '">' + SAVE + "</button></div>";
    }
    var SAVE = $("svg", $(".dayp2.sv")).outerHTML;
    function drawActs() {
      var t = now(), s = store.get("acts", {}), mine = actsSaved(), out = "", iso = isoAt(t, stateAt(t).zone);
      if (!aDay) aDay = A.days[iso] ? iso : t < START ? "2026-12-26" : "2027-01-01";
      var saved = aDay === "saved", all = saved ? mine : actsOn(aDay);
      $("[data-an]", aBox).textContent = mine.length;
      $$("[data-aday]", aBox).forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.aday === aDay); b.classList.toggle("today", b.dataset.aday === iso); b.classList.toggle("past", b.dataset.aday < iso); });
      $(".filt", aBox).hidden = saved;
      $$("[data-ak]", aBox).forEach(function (b) {
        var n = all.filter(function (a) { return a.kind === b.dataset.ak; }).length, on = b.dataset.ak === aKind;
        b.classList.toggle("on", on); b.setAttribute("aria-pressed", on); if (b.dataset.ak) { $(".n", b).textContent = n; b.hidden = !n && !on; }
      });
      $("#actTitle").textContent = saved ? "Saved" : dayName(aDay);
      if (saved) {
        $("#actSub").textContent = mine.length ? "In order, across the week. The next ones also show on the Now page." : "Nothing saved yet. Pick a day, then tap the bookmark on anything you like.";
        Object.keys(A.days).forEach(function (d) {
          var L = mine.filter(function (a) { return a.iso === d; });
          if (!L.length) return;
          out += '<h3 class="eyebrow">' + dayName(d) + '</h3><div class="card actl">' + L.map(function (a) {
            var c = L.filter(function (b) { return b !== a && a.min <= 180 && b.min <= 180 && b.ms < a.end && a.ms < b.end; })[0];
            return actRow(a, s, c && c.title);
          }).join("") + "</div>";
        });
      } else {
        var sales = all.filter(function (a) { return a.kind === "sale"; }).length, L = all.filter(function (a) { return aKind ? a.kind === aKind : a.kind !== "sale"; }), gone = L.filter(function (a) { return a.end <= t; });
        if (gone.length && !aPast) L = L.filter(function (a) { return a.end > t; });
        $("#actSub").textContent = "Dinner dress: " + A.dress[aDay].toLowerCase() + "." + (aKind ? "" : " The " + sales + " sales, spa and casino listings are under their own button.");
        if (gone.length) out += '<button type="button" class="btn" data-apast>' + (aPast ? "Hide" : "Show") + " " + gone.length + " that " + (gone.length === 1 ? "is" : "are") + " over</button>";
        [["Morning", 0, 12], ["Afternoon", 12, 17], ["Evening", 17, 24]].forEach(function (g) {
          var P = L.filter(function (a) { var x = Number(a.at.slice(0, 2)); return x >= g[1] && x < g[2]; });
          if (P.length) out += '<h3 class="eyebrow">' + g[0] + '</h3><div class="card actl">' + P.map(function (a) { return actRow(a, s); }).join("") + "</div>";
        });
        if (!L.length) out += '<p class="note">Nothing ' + (gone.length ? "left " : "") + "here.</p>";
      }
      if (out !== aLast) { aLast = out; aList.innerHTML = out; }
    }
    aBox.addEventListener("click", function (e) {
      var d = e.target.closest("[data-aday]"), k = e.target.closest("[data-ak]"), b = e.target.closest("[data-act]");
      if (d) { aDay = d.dataset.aday; aPast = false; drawActs(); }
      else if (k) { aKind = k.dataset.ak; drawActs(); }
      else if (e.target.closest("[data-apast]")) { aPast = !aPast; drawActs(); }
      else if (b) {
        var s = store.get("acts", {}), on = !s[b.dataset.act];
        if (on) s[b.dataset.act] = 1; else delete s[b.dataset.act];
        store.set("acts", s);
        /* the row stays where it is, so a slip of the thumb can be undone */
        b.setAttribute("aria-pressed", on); b.closest(".actr").classList.toggle("on", on); $("[data-an]", aBox).textContent = actsSaved().length; aLast = "";
      }
    });
    document.addEventListener("click", function (e) { var a = e.target.closest && e.target.closest("[data-actday]"); if (a) { aDay = a.dataset.actday; aPast = false; drawActs(); } }, true);
    window.KDG.today = function () { draw(); drawActs(); };
    drawActs();
    draw();
    setInterval(function () { draw(); if (aDay !== "saved" && !(aList.contains(document.activeElement))) drawActs(); }, 30000);
    document.addEventListener("visibilitychange", function () { if (!document.hidden) { draw(); status(); drawPlans(); portClock(); } });
  })();

  /* ---------------- port-day countdowns ---------------- */
  function portClock() {
    var t = now();
    $$(".countdown").forEach(function (c) {
      var off = Number(c.dataset.utc), iso = new Date(t + off * HR).toISOString().slice(0, 10);
      var port = c.closest(".port");
      $$(".track .now", port).forEach(function (n) { n.remove(); });
      if (iso !== c.dataset.date || !c.dataset.aboard) { c.classList.remove("show"); return; }
      var p = c.dataset.date.split("-").map(Number), a = c.dataset.aboard.split(":").map(Number);
      var aboard = Date.UTC(p[0], p[1] - 1, p[2], a[0], a[1]) - off * HR;
      c.classList.add("show");
      $("b", c).textContent = aboard > t ? dur(aboard - t) + " to go" : "Should be aboard now";
      var o = c.dataset.open.split(":").map(Number), cl = c.dataset.close.split(":").map(Number);
      var o0 = Date.UTC(p[0], p[1] - 1, p[2], o[0], o[1]) - off * HR, o1 = Date.UTC(p[0], p[1] - 1, p[2], cl[0], cl[1]) - off * HR;
      if (t > o0 && t < o1) $$(".track", port).forEach(function (tr) { var n = document.createElement("div"); n.className = "now"; n.style.left = ((t - o0) / (o1 - o0) * 100).toFixed(2) + "%"; tr.appendChild(n); });
    });
  }
  portClock();
  setInterval(portClock, 30000);

  /* ---------------- cabins (typed here, kept on this phone) ---------------- */
  function cabins() {
    var nums = $$(".cabnum"), map = window.KDG.map;
    if (!nums.length || !map) return;
    var saved = store.get("cabins", []);
    function render() {
      store.set("cabins", nums.map(function (inp, i) { return [$("#cabWho" + i).value.trim(), inp.value.trim()]; }));
      nums.forEach(function (inp, i) {
        var o = map.cabin(parseInt(inp.value, 10)), out = $("#cabInfo" + i), n = inp.value.trim();
        out.hidden = !n; out.innerHTML = "";
        if (!n) return;
        if (!o) { out.textContent = n.length < 4 ? "" : "No cabin " + n + " on this ship's plan. Check the number."; return; }
        var nb = map.near(o), b = document.createElement("button");
        out.appendChild(document.createTextNode(map.where(o) + ". " + map.type(o) + ". Nearest elevators: " + map.banks[nb.k].name + ", " + map.meters(nb.m) + ". "));
        b.type = "button"; b.className = "linkbtn"; b.dataset.map = String(o.n); b.textContent = "Show on the map"; out.appendChild(b);
      });
      map.redraw();
    }
    nums.forEach(function (inp, i) {
      var w = $("#cabWho" + i);
      if (saved[i]) { if (saved[i][0]) w.value = saved[i][0]; inp.value = saved[i][1] || ""; }
      inp.addEventListener("input", render); w.addEventListener("input", render);
    });
    render();
  }

  /* ---------------- trivia ---------------- */
  (function () {
    var box = $("#quiz");
    if (!box) return;
    var cat = "all", list = [], i = 0, answered = false;
    function shuffle(a) { for (var j = a.length - 1; j > 0; j--) { var k = Math.floor(Math.random() * (j + 1)), t = a[j]; a[j] = a[k]; a[k] = t; } return a; }
    function start() { list = shuffle(D.quiz.filter(function (q) { return cat === "all" || q.c === cat; }).slice()); i = 0; ask(); }
    function ask() {
      answered = false;
      var opts = $("#qOpts"); opts.innerHTML = "";
      $("#qEx").textContent = "";
      if (i >= list.length) {
        $("#qText").textContent = "That's every question" + (cat === "all" ? "" : " in " + cat) + ". Shuffle to go again, or pick another category.";
        $("#qProg").textContent = "All done"; $("#qNext").hidden = true; return;
      }
      $("#qNext").hidden = false;
      var q = list[i];
      $("#qProg").textContent = q.c + " · " + (i + 1) + " of " + list.length;
      $("#qText").textContent = q.q;
      var order = shuffle(q.o.map(function (_, k) { return k; }));
      order.forEach(function (k) {
        var b = document.createElement("button"); b.type = "button"; b.className = "opt"; b.textContent = q.o[k]; b.dataset.k = k;
        b.addEventListener("click", function () {
          if (answered) return; answered = true;
          $$(".opt", opts).forEach(function (x) { x.disabled = true; if (Number(x.dataset.k) === q.a) x.classList.add("right"); });
          if (k === q.a) { $("#qEx").textContent = "Right. " + q.x; } else { b.classList.add("wrong"); $("#qEx").textContent = "Not quite. " + q.x; }
        });
        opts.appendChild(b);
      });
    }
    $("#qNext").addEventListener("click", function () { i++; ask(); });
    $("#qRestart").addEventListener("click", start);
    $$("#qCats .pill").forEach(function (p) { p.addEventListener("click", function () { cat = p.dataset.c; $$("#qCats .pill").forEach(function (x) { x.classList.toggle("on", x === p); }); start(); }); });
    start();
  })();

  /* ---------------- fact shuffle ---------------- */
  (function () {
    var btn = $("#fcNext");
    if (!btn) return;
    var deck = [], n = 0;
    function draw() {
      if (n >= deck.length) { deck = D.facts.map(function (_, k) { return k; }); for (var j = deck.length - 1; j > 0; j--) { var k = Math.floor(Math.random() * (j + 1)), t = deck[j]; deck[j] = deck[k]; deck[k] = t; } n = 0; }
      var f = D.facts[deck[n++]];
      $("#fcSrc").textContent = f[0] + " · fact " + n + " of " + deck.length;
      $("#fcText").textContent = f[1];
    }
    btn.addEventListener("click", draw);
    draw();
  })();

  /* ---------------- wildlife ---------------- */
  (function () {
    var boxes = $$("[data-spot]");
    if (!boxes.length) return;
    var seen = store.get("spotted", {});
    function count() { var c = boxes.filter(function (b) { return b.checked; }).length; $("#spotCount").textContent = c + " of " + boxes.length + " spotted so far."; }
    boxes.forEach(function (b) {
      b.checked = !!seen[b.dataset.spot];
      b.addEventListener("change", function () { seen[b.dataset.spot] = b.checked ? Date.now() : 0; store.set("spotted", seen); count(); });
    });
    count();
  })();

  /* ---------------- packing ---------------- */
  (function () {
    var boxes = $$("[data-pack]");
    if (!boxes.length) return;
    var done = store.get("packed2", {});
    function prog() {
      var c = boxes.filter(function (b) { return b.checked; }).length;
      $("#packCount").textContent = c + " of " + boxes.length + " packed";
      $("#packBar").style.width = (c / boxes.length * 100).toFixed(1) + "%";
    }
    boxes.forEach(function (b) {
      b.checked = !!done[b.dataset.pack];
      b.addEventListener("change", function () { done[b.dataset.pack] = b.checked; store.set("packed2", done); prog(); });
    });
    var reset = $("#packReset"), conf = $("#packConfirm"), tmr = null;
    reset.addEventListener("click", function () { conf.hidden = false; clearTimeout(tmr); tmr = setTimeout(function () { conf.hidden = true; }, 5000); });
    conf.addEventListener("click", function () { boxes.forEach(function (b) { b.checked = false; }); done = {}; store.set("packed2", done); conf.hidden = true; prog(); });
    prog();
  })();

  window.KDG.start = function () {
    cabins();
    /* back to where you were if that was minutes ago, otherwise to Today */
    show(location.hash || "#" + (now() - store.get("viewAt", 0) < 18e5 ? store.get("view", "trip") : "trip"), true);
    /* the browser scrolls to #ports-xx by itself, under the header: a port opens at its top */
    if (location.hash.indexOf("#ports-") === 0) addEventListener("load", function () { requestAnimationFrame(function () { scrollTo(0, 0); }); });
    window.KDG.today();
  };
})();
