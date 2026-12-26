/* The ship map: every deck drawn from data, a whole-ship 3D view, search, and walking directions.
   Everything is on the page already, so it works offline. Cabins stay in this phone's storage. */
(function () {
  "use strict";
  var K = window.KDG, S = K.D.ship, V = S.venues, store = K.store, reduce = K.reduce;
  var root = document.getElementById("shipmap");
  if (!root || !S) return;
  var $ = function (s, r) { return (r || root).querySelector(s); };
  var cv = $("#mapCv"), cx = cv.getContext("2d"), sheet = $("#mapSheet"), panel = $("#mapDecks"), input = $("#mapQ"), res = $("#mapResults");
  var DK = {}, ORDER = [];
  S.decks.forEach(function (d, i) { d.i = i; DK[d.n] = d; ORDER.push(d.n); });
  var SPOTS = [];
  var DARK = matchMedia("(prefers-color-scheme: dark)");
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };

  /* ---------- geometry ---------- */
  function inPoly(p, x, y) {
    if (!Array.isArray(p)) { var c = p.c, dx = (x - c[0]) / c[2], dy = (y - c[1]) / (c[3]); return dx * dx + dy * dy <= 1; }
    var inside = false;
    for (var i = 0, j = p.length - 2; i < p.length; j = i, i += 2) {
      if ((p[i + 1] > y) !== (p[j + 1] > y) && x < (p[j] - p[i]) * (y - p[i + 1]) / (p[j + 1] - p[i + 1]) + p[i]) inside = !inside;
    }
    return inside;
  }
  function bbox(p) {
    if (!Array.isArray(p)) return [p.c[0] - p.c[2], p.c[1] - p.c[3], p.c[0] + p.c[2], p.c[1] + p.c[3]];
    var b = [1e9, 1e9, -1e9, -1e9];
    for (var i = 0; i < p.length; i += 2) { b[0] = Math.min(b[0], p[i]); b[1] = Math.min(b[1], p[i + 1]); b[2] = Math.max(b[2], p[i]); b[3] = Math.max(b[3], p[i + 1]); }
    return b;
  }
  function dist(a, b, c, d) { return Math.sqrt((a - c) * (a - c) + (b - d) * (b - d)); }

  /* ---------- places and cabins ---------- */
  var CAB = {};
  S.decks.forEach(function (d) {
    d.z.forEach(function (z) {
      var b = bbox(z[2]);
      SPOTS.push({ t: "v", id: z[0], kind: z[1], deck: d.n, shape: z[2], b: b, l: z[3] || [(b[0] + b[2]) / 2, (b[1] + b[3]) / 2], door: z[4] || z[3] || [(b[0] + b[2]) / 2, (b[1] + b[3]) / 2], v: V[z[0]] || { name: z[1] === "wc" ? "Restroom" : z[0] } });
    });
    d.cab.forEach(function (c) {
      CAB[c[0]] = { t: "c", n: c[0], deck: d.n, b: [c[1], c[2], c[3], c[4]], cat: S.cats[c[5]], l: [(c[1] + c[3]) / 2, (c[2] + c[4]) / 2], door: [(c[1] + c[3]) / 2, (c[2] + c[4]) / 2], shape: S.odd[c[0]] };
    });
  });
  function catInfo(cat) { return S.types[cat] || ["Cabin", "in"]; }
  function part(y) { var f = y / 690; return f < 0.2 ? "forward" : f < 0.4 ? "forward of midship" : f < 0.62 ? "midship" : f < 0.8 ? "aft of midship" : "aft"; }
  function side(x) { return x < -7 ? "port (left) side" : x > 7 ? "starboard (right) side" : "center"; }
  function deckName(n) { return n === "A" ? "Deck A" : "Deck " + n; }
  function where(o) { return deckName(o.deck) + " · " + part(o.l[1]) + " · " + side(o.l[0]); }
  function title(o) { return o.t === "c" ? "Cabin " + o.n : o.t === "b" ? S.banks[o.id].name + " elevators and stairs" : o.t === "p" ? "Spot you picked" : o.v.name; }

  /* ---------- walking network ---------- */
  var N = [], ADJ = [], NID = {};
  function link(a, b, w, how) { ADJ[a].push([b, w, how]); ADJ[b].push([a, w, how]); }
  S.decks.forEach(function (d) {
    var p = d.walk[0], e = d.walk[1], i;
    d.off = N.length;
    for (i = 0; i < p.length; i += 2) { N.push([d.n, p[i], p[i + 1]]); ADJ.push([]); }
    for (i = 0; i < e.length; i += 2) { var a = d.off + e[i], b = d.off + e[i + 1]; link(a, b, dist(N[a][1], N[a][2], N[b][1], N[b][2]) * S.m, null); }
    Object.keys(d.banks).forEach(function (k) { NID[k + d.n] = d.off + d.banks[k]; });
  });
  var EXTRA = S.stairs.map(function (s) {
    var near = function (n, x, y) { var d = DK[n], best = -1, bd = 1e9; for (var i = 0; i < d.walk[0].length; i += 2) { var q = dist(d.walk[0][i], d.walk[0][i + 1], x, y); if (q < bd) { bd = q; best = d.off + i / 2; } } return best; };
    return { a: near(s[0], s[1], s[2]), b: near(s[3], s[4], s[5]), name: s[6] };
  });
  function project(o) {
    var d = DK[o.deck], p = d.walk[0], e = d.walk[1], best = null;
    for (var i = 0; i < e.length; i += 2) {
      var ax = p[e[i] * 2], ay = p[e[i] * 2 + 1], bx = p[e[i + 1] * 2], by = p[e[i + 1] * 2 + 1], L = (bx - ax) * (bx - ax) + (by - ay) * (by - ay);
      var f = L ? Math.max(0, Math.min(1, ((o.door[0] - ax) * (bx - ax) + (o.door[1] - ay) * (by - ay)) / L)) : 0;
      var x = ax + f * (bx - ax), y = ay + f * (by - ay), q = dist(x, y, o.door[0], o.door[1]);
      if (!best || q < best.q) best = { q: q, x: x, y: y, a: d.off + e[i], b: d.off + e[i + 1] };
    }
    return best;
  }
  var WALK = 65;                      // metres a minute, an easy pace indoors
  function route(A, B, stairs) {
    var pa = project(A), pb = project(B), n = N.length, s = n, t = n + 1, adj = {}, i;
    var add = function (a, b, w, how) { (adj[a] = adj[a] || []).push([b, w, how]); (adj[b] = adj[b] || []).push([a, w, how]); };
    var pos = function (k) { return k === s ? [A.deck, pa.x, pa.y] : k === t ? [B.deck, pb.x, pb.y] : N[k]; };
    [[s, pa], [t, pb]].forEach(function (q) { [q[1].a, q[1].b].forEach(function (m) { add(q[0], m, dist(q[1].x, q[1].y, N[m][1], N[m][2]) * S.m / WALK * 60, null); }); });
    if (A.deck === B.deck && pa.a === pb.a && pa.b === pb.b) add(s, t, dist(pa.x, pa.y, pb.x, pb.y) * S.m / WALK * 60, null);
    Object.keys(S.banks).forEach(function (k) {
      var ds = ORDER.filter(function (x) { return NID[k + x] !== undefined; });
      ds.forEach(function (u, a) { ds.forEach(function (w, b) {
        if (b <= a) return;
        var gap = b - a;
        if (stairs && u !== "11" && w !== "11" || stairs && k === "F") add(NID[k + u], NID[k + w], 5 + gap * 20, { k: k, how: "stairs" });
        else if (!stairs) add(NID[k + u], NID[k + w], 60 + gap * 6, { k: k, how: "lift" });
      }); });
    });
    if (stairs) EXTRA.forEach(function (x) { add(x.a, x.b, 25, { how: "extra", name: x.name }); });
    var D2 = [], P = [], done = [], INF = 1e9;
    for (i = 0; i < n + 2; i++) D2[i] = INF;
    D2[s] = 0;
    for (;;) {
      var u = -1, bu = INF;
      for (i = 0; i < n + 2; i++) if (!done[i] && D2[i] < bu) { bu = D2[i]; u = i; }
      if (u < 0 || u === t) break;
      done[u] = true;
      var rel = function (e, scale) { var nd = D2[u] + e[1] * scale; if (nd < D2[e[0]]) { D2[e[0]] = nd; P[e[0]] = [u, e[2]]; } };
      if (u < n) ADJ[u].forEach(function (e) { rel(e, 60 / WALK); });
      (adj[u] || []).forEach(function (e) { rel(e, 1); });
    }
    if (D2[t] >= INF) return null;
    var path = [], c = t;
    while (c !== s) { path.unshift([c, P[c][1]]); c = P[c][0]; }
    path.unshift([s, null]);
    var legs = [], cur = { deck: A.deck, pts: [pos(s).slice(1)], m: 0 };
    path.slice(1).forEach(function (q) {
      var p = pos(q[0]);
      if (q[1]) { legs.push(cur); legs.push({ via: q[1], from: cur.deck, to: p[0] }); cur = { deck: p[0], pts: [p.slice(1)], m: 0 }; }
      else { var l = cur.pts[cur.pts.length - 1]; cur.m += dist(l[0], l[1], p[1], p[2]) * S.m; cur.pts.push(p.slice(1)); }
    });
    legs.push(cur);
    return { legs: legs, min: Math.max(1, Math.round(D2[t] / 60)), m: legs.reduce(function (a, l) { return a + (l.m || 0); }, 0) };
  }
  function nearestBank(o) {
    var best = null;
    Object.keys(DK[o.deck].banks).forEach(function (k) {
      var b = { t: "b", id: k, deck: o.deck, l: [0, S.banks[k].y], door: [N[NID[k + o.deck]][1], N[NID[k + o.deck]][2]] }, r = route(o, b, false);
      if (r && r.legs.length === 1 && (!best || r.m < best.m)) best = { k: k, m: r.m, dy: S.banks[k].y - o.l[1] };
    });
    return best;
  }
  function meters(m) { return m < 8 ? "a few steps" : "about " + Math.round(m / 5) * 5 + " m (" + Math.round(m * 3.28 / 10) * 10 + " ft)"; }

  /* ---------- colors, read from the page's theme ---------- */
  var C = {};
  function theme() {
    var cs = getComputedStyle(document.documentElement);
    ["paper", "card", "ink", "ink-2", "ink-3", "rule", "accent", "on-accent", "m-sea", "m-floor", "m-closed", "m-line", "m-teak", "m-teak2", "k-eat", "k-drink", "k-show", "k-play", "k-active", "k-relax", "k-shop", "k-help", "k-wc", "k-kids", "k-pool", "k-out", "k-room", "k-lift", "t-in", "t-ov", "t-ve", "t-vi", "t-su", "cab-0", "cab-1", "cab-2"].forEach(function (k) { C[k] = cs.getPropertyValue("--" + k).trim(); });
  }

  /* ---------- state ---------- */
  var st = { open: false, mode: "deck", deck: "9", x: 0, y: 330, k: 3, sel: null, from: null, to: null, route: null, stairs: false, picking: false, yaw: 1.2, pitch: 0.42, gap: 1, sheet: "peek" };
  var W = 0, H = 0, dpr = 1, dash = 0, raf = 0;
  function pad() { return { l: 6, r: 58, t: 6, b: sheet.offsetHeight + 6 }; }
  function center() { var p = pad(); return [(p.l + W - p.r) / 2, (p.t + H - p.b) / 2]; }
  function fitK() { var p = pad(); return (W - p.l - p.r) / 98; }
  function minK() { var p = pad(); return Math.max(0.4, (H - p.t - p.b) / 720); }
  function X(x) { return (x - st.x) * st.k + center()[0]; }
  function Y(y) { return (y - st.y) * st.k + center()[1]; }
  function clamp() { st.k = Math.max(minK(), Math.min(16, st.k)); st.x = Math.max(-50, Math.min(50, st.x)); st.y = Math.max(0, Math.min(700, st.y)); }
  function draw() { if (!raf) raf = requestAnimationFrame(frame); }
  function size() {
    var r = cv.getBoundingClientRect(); dpr = Math.min(3, window.devicePixelRatio || 1);
    if (r.width === W && r.height === H && cv.width === Math.round(W * dpr)) return;
    W = r.width; H = r.height; cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
  }
  function frame() {
    raf = 0;
    if (!st.open) return;
    size(); cx.setTransform(dpr, 0, 0, dpr, 0, 0); cx.clearRect(0, 0, W, H);
    if (st.mode === "deck") drawDeck(); else draw3d(cx, W, H, st, center());
    if (st.route && !reduce) { dash = (dash + 0.45) % 14; draw(); }
  }

  /* ---------- one deck ---------- */
  function trace(p, c) {
    c = c || cx; c.beginPath();
    if (!Array.isArray(p)) { c.ellipse(X(p.c[0]), Y(p.c[1]), p.c[2] * st.k, p.c[3] * st.k, 0, 0, 7); return; }
    for (var i = 0; i < p.length; i += 2) { if (i) c.lineTo(X(p[i]), Y(p[i + 1])); else c.moveTo(X(p[0]), Y(p[1])); }
    c.closePath();
  }
  function wrap(text, w) {
    var out = [], line = "";
    text.split(" ").forEach(function (word) { var t = line ? line + " " + word : word; if (line && cx.measureText(t).width > w) { out.push(line); line = word; } else line = t; });
    out.push(line); return out;
  }
  function label(name, short, b, l, color) {
    var w = Math.min(b[2] - b[0], 2 * Math.min(l[0] - b[0], b[2] - l[0]) + 3) * st.k - 6, h = (b[3] - b[1]) * st.k - 4, tries = short && short !== name ? [name, short] : [name], fs, t, lines, max;
    for (t = 0; t < tries.length; t++) for (fs = Math.min(15, 9.5 + st.k); fs >= 9.5; fs -= 1) {
      cx.font = "600 " + fs + "px system-ui, -apple-system, sans-serif";
      lines = wrap(tries[t], w); max = Math.max.apply(null, lines.map(function (s) { return cx.measureText(s).width; }));
      if (max <= w && lines.length * fs * 1.12 <= h) { return put(lines, l, fs, color); }
    }
    if (h > w && w > 8) {
      cx.font = "600 11px system-ui, -apple-system, sans-serif"; t = tries[tries.length - 1];
      if (cx.measureText(t).width <= h) { cx.save(); cx.translate(X(l[0]), Y(l[1])); cx.rotate(-Math.PI / 2); cx.textAlign = "center"; cx.textBaseline = "middle"; cx.fillStyle = color; cx.fillText(t, 0, 0); cx.restore(); return; }
    }
    if (st.k > 4.2) { cx.font = "600 10px system-ui, -apple-system, sans-serif"; return put(wrap(tries[tries.length - 1], Math.max(w, 46)), l, 10, color, true); }
    cx.fillStyle = color; cx.beginPath(); cx.arc(X(l[0]), Y(l[1]), 3, 0, 7); cx.fill();
  }
  function put(lines, l, fs, color, halo) {
    var x = X(l[0]), y = Y(l[1]) - (lines.length - 1) * fs * 0.56;
    cx.textAlign = "center"; cx.textBaseline = "middle";
    lines.forEach(function (s, i) {
      if (halo) { cx.strokeStyle = C["m-floor"]; cx.lineWidth = 3; cx.lineJoin = "round"; cx.strokeText(s, x, y + i * fs * 1.12); }
      cx.fillStyle = color; cx.fillText(s, x, y + i * fs * 1.12);
    });
  }
  function mix(a, alpha) { cx.globalAlpha = alpha; cx.fillStyle = a; cx.fill(); cx.globalAlpha = 1; }
  function drawDeck() {
    var d = DK[st.deck], k = st.k, i;
    trace(d.hull); cx.fillStyle = d.fill ? C["m-closed"] : C["m-floor"]; cx.fill();
    cx.save(); trace(d.hull); cx.clip();
    if (d.fill) {
      cx.strokeStyle = C["m-floor"]; cx.lineWidth = 4.4 * k; cx.lineJoin = "round"; cx.lineCap = "butt";
      d.halls.forEach(function (p) { cx.beginPath(); for (i = 0; i < p.length; i += 2) { if (i) cx.lineTo(X(p[i]), Y(p[i + 1])); else cx.moveTo(X(p[0]), Y(p[1])); } cx.stroke(); });
      Object.keys(d.banks).forEach(function (b) { var q = S.banks[b]; cx.fillStyle = C["m-floor"]; cx.fillRect(X(-7), Y(q.y - 4), 14 * k, (q.l[1] - q.y + 6) * k); });
    }
    d.crew.forEach(function (p) { trace(p); cx.fillStyle = C["m-closed"]; cx.fill(); });
    d.open.forEach(function (p) {
      cx.save(); trace(p); cx.fillStyle = C["m-teak"]; cx.fill();
      if (k > 1.6) { cx.clip(); cx.strokeStyle = C["m-teak2"]; cx.lineWidth = 0.7; cx.beginPath(); for (var x = -50; x < 51; x += 2.6) { cx.moveTo(X(x), 0); cx.lineTo(X(x), H); } cx.stroke(); }
      cx.restore();
    });
    d.void.forEach(function (p) { trace(p[0]); cx.fillStyle = C["m-sea"]; cx.fill(); cx.setLineDash([4, 4]); cx.strokeStyle = C["m-line"]; cx.lineWidth = 1; cx.stroke(); cx.setLineDash([]); label(p[1], null, bbox(p[0]).map(function (v, i) { return i === 0 ? v + 7 : i === 2 ? v - 7 : v; }), [0, 235], C["ink-2"]); });
    drawCabins(d, k);
    SPOTS.forEach(function (s) {
      if (s.deck !== d.n) return;
      trace(s.shape); var col = C["k-" + s.kind], on = st.sel === s;
      mix(col, on ? 0.62 : s.kind === "out" ? 0.12 : 0.3);
      cx.strokeStyle = on ? C.accent : col; cx.lineWidth = on ? 3 : 1.2; cx.lineJoin = "round"; if (s.kind !== "out" || on) cx.stroke();
      if (s.id === "stage" || s.id === "stage3" || s.id === "atrium" || s.id === "hydro") return;
    });
    cx.restore();
    trace(d.hull); cx.strokeStyle = C["m-line"]; cx.lineWidth = Math.max(1.6, k * 0.45); cx.lineJoin = "round"; cx.stroke();
    drawBanks(d, k);
    SPOTS.forEach(function (s) { if (s.deck === d.n) { if (s.kind === "wc") { if (k > 2.2) label("WC", null, [s.l[0] - 9, 0, s.l[0] + 9, 9], s.l, C["ink-2"]); } else label(s.v.name, s.v.short, s.b, s.l, C.ink); } });
    if (st.route) drawRoute();
    drawPins();
    drawMini(d);
  }
  function drawCabins(d, k) {
    var fs = Math.min(13, k * 3.5), show = fs >= 8;
    d.cab.forEach(function (c) {
      var o = CAB[c[0]], info = catInfo(o.cat), x = X(c[1]), y = Y(c[2]), w = (c[3] - c[1]) * k, h = (c[4] - c[2]) * k, on = st.sel === o;
      if (y > H || y + h < 0) return;
      if (info[1] === "ve" || info[1] === "vi" || info[1] === "su") {
        cx.fillStyle = C["m-teak"];
        if (c[2] > 660 && Math.abs(o.l[0]) < 34) cx.fillRect(x, y + h, w, 7 * k);
        else if (o.l[0] < -14) cx.fillRect(x - 6 * k, y, 6 * k, h); else if (o.l[0] > 14) cx.fillRect(x + w, y, 6 * k, h);
      }
      if (o.shape) trace(o.shape); else { cx.beginPath(); cx.rect(x, y, w, h); }
      cx.fillStyle = on ? C.accent : C["t-" + info[1]]; cx.fill();
      cx.strokeStyle = C["m-floor"]; cx.lineWidth = 1; cx.stroke();
      if (show) {
        cx.fillStyle = on ? C["on-accent"] : C.ink; cx.textAlign = "center"; cx.textBaseline = "middle";
        cx.font = (on ? "700 " : "500 ") + fs + "px system-ui, -apple-system, sans-serif";
        if (w < cx.measureText(String(o.n)).width + 2 && h > w) { cx.save(); cx.translate(x + w / 2, y + h / 2); cx.rotate(-Math.PI / 2); cx.fillText(o.n, 0, 0); cx.restore(); }
        else cx.fillText(o.n, x + w / 2, y + h / 2 + 0.5);
      }
    });
  }
  function drawBanks(d, k) {
    Object.keys(d.banks).forEach(function (b) {
      var q = S.banks[b], half = d.n === "11" && b === "A", cols = half ? [[7, 14]] : [[-13, -7], [7, 14]], h = (q.l[1] - q.l[0]) / 2, i;
      var on = st.sel && st.sel.t === "b" && st.sel.id === b;
      cols.forEach(function (c) { for (i = 0; i < 2; i++) { cx.beginPath(); cx.rect(X(c[0]), Y(q.l[0] + i * h), (c[1] - c[0]) * k, h * k); cx.fillStyle = on ? C.accent : C["k-lift"]; cx.fill(); cx.strokeStyle = C["m-floor"]; cx.lineWidth = 1; cx.stroke(); } });
      if (!half) {
        cx.fillStyle = C["m-floor"]; cx.fillRect(X(-7), Y(q.s[0]), 14 * k, (q.s[1] - q.s[0]) * k);
        cx.strokeStyle = on ? C.accent : C["k-lift"]; cx.lineWidth = 1.1; cx.beginPath();
        for (i = 0; i <= 8; i++) { cx.moveTo(X(-7 + i * 1.75), Y(q.s[0])); cx.lineTo(X(-7 + i * 1.75), Y(q.s[1])); } cx.stroke();
      }
      if (k > 2.4) {                      // up/down arrows inside the elevator boxes
        cx.fillStyle = C["m-floor"];
        cols.forEach(function (c) { for (i = 0; i < 2; i++) { var mx = X((c[0] + c[1]) / 2), my = Y(q.l[0] + (i + 0.5) * h), r = Math.min(6, k * 1.3); cx.beginPath(); cx.moveTo(mx - r, my - 1); cx.lineTo(mx, my - r - 1); cx.lineTo(mx + r, my - 1); cx.closePath(); cx.moveTo(mx - r, my + 1); cx.lineTo(mx, my + r + 1); cx.lineTo(mx + r, my + 1); cx.closePath(); cx.fill(); } });
      }
    });
  }
  function drawRoute() {
    st.route.legs.forEach(function (l, li) {
      if (l.via || l.deck !== st.deck) return;
      cx.beginPath(); l.pts.forEach(function (p, i) { if (i) cx.lineTo(X(p[0]), Y(p[1])); else cx.moveTo(X(p[0]), Y(p[1])); });
      cx.lineCap = "round"; cx.lineJoin = "round";
      cx.strokeStyle = C["m-floor"]; cx.lineWidth = 8; cx.stroke(); cx.strokeStyle = C.accent; cx.lineWidth = 5; cx.stroke();
      cx.strokeStyle = C["on-accent"]; cx.lineWidth = 1.8; cx.setLineDash([4, 10]); cx.lineDashOffset = -dash; cx.stroke(); cx.setLineDash([]);
      var a = l.pts[0], z = l.pts[l.pts.length - 1];
      if (li === 0) dot(a, "A");
      if (li === st.route.legs.length - 1) dot(z, "B");
    });
  }
  function dot(p, s) { cx.beginPath(); cx.arc(X(p[0]), Y(p[1]), 11, 0, 7); cx.fillStyle = C.accent; cx.fill(); cx.strokeStyle = C["m-floor"]; cx.lineWidth = 2.5; cx.stroke(); cx.fillStyle = C["on-accent"]; cx.font = "700 12px system-ui, sans-serif"; cx.textAlign = "center"; cx.textBaseline = "middle"; cx.fillText(s, X(p[0]), Y(p[1]) + 0.5); }
  function myCabins() {
    return store.get("cabins", []).map(function (c, i) { return { who: c[0] || "Cabin " + (i + 1), o: CAB[parseInt(c[1], 10)], i: i }; }).filter(function (c) { return c.o; });
  }
  function drawPins() {
    myCabins().forEach(function (c) {
      if (c.o.deck !== st.deck) return;
      var x = X(c.o.l[0]), y = Y(c.o.l[1]) - 4;
      cx.beginPath(); cx.moveTo(x, y); cx.bezierCurveTo(x - 14, y - 14, x - 10, y - 30, x, y - 30); cx.bezierCurveTo(x + 10, y - 30, x + 14, y - 14, x, y);
      cx.fillStyle = C["cab-" + c.i % 3]; cx.fill(); cx.strokeStyle = C["m-floor"]; cx.lineWidth = 2; cx.stroke();
      cx.fillStyle = C["m-floor"]; cx.font = "700 11px system-ui, sans-serif"; cx.textAlign = "center"; cx.textBaseline = "middle"; cx.fillText(c.who.charAt(0).toUpperCase(), x, y - 19);
    });
  }
  /* small whole-deck outline showing which part is on screen; tap it to jump */
  var MINI = { x: 10, y: 10, s: 0.2 };
  function drawMini(d) {
    if (st.k < minK() * 1.6) return;
    var m = MINI, p = d.hull, i;
    cx.save(); cx.globalAlpha = 0.92; cx.beginPath();
    cx.roundRect(m.x - 4, m.y - 4, 102 * m.s + 8, 696 * m.s + 8, 8); cx.fillStyle = C.card; cx.fill(); cx.strokeStyle = C.rule; cx.lineWidth = 1; cx.stroke(); cx.globalAlpha = 1;
    cx.beginPath(); for (i = 0; i < p.length; i += 2) cx.lineTo(m.x + (p[i] + 51) * m.s, m.y + p[i + 1] * m.s); cx.closePath(); cx.fillStyle = C["m-closed"]; cx.fill(); cx.strokeStyle = C["m-line"]; cx.stroke();
    var c = center(), q = pad(), top = st.y - (c[1] - q.t) / st.k, bot = st.y + (H - q.b - c[1]) / st.k;
    top = Math.max(-4, top); bot = Math.min(694, bot);
    cx.strokeStyle = C.accent; cx.lineWidth = 2; cx.strokeRect(m.x - 1, m.y + top * m.s, 102 * m.s + 2, (bot - top) * m.s);
    cx.restore();
  }

  /* ---------- the whole ship, pulled apart ---------- */
  function draw3d(c, w, h, s, mid) {
    var sc = Math.min((w - 74) / 690, 0.9) * (s.zoom || 1), gap = Math.min(44, (h - (mid[1] < h / 2 ? (h - 2 * mid[1]) : 0) - 90) / 13) * s.gap + 7 * (1 - s.gap);
    var ca = Math.cos(s.yaw), sa = Math.sin(s.yaw), sp = Math.sin(s.pitch), cxm = mid[0], cym = mid[1];
    s._p = { sc: sc, gap: gap, ca: ca, sa: sa, sp: sp, cxm: cxm, cym: cym };
    var P = function (x, y, z) { var yy = y - 346; return [cxm + (x * ca - yy * sa) * sc, cym + (x * sa + yy * ca) * sc * sp - (z - 6) * gap]; };
    var poly = function (p, z) {
      var i, q;
      if (!Array.isArray(p)) { for (i = 0; i < 20; i++) { q = P(p.c[0] + p.c[2] * Math.cos(i * 0.314), p.c[1] + p.c[3] * Math.sin(i * 0.314), z); if (i) c.lineTo(q[0], q[1]); else c.moveTo(q[0], q[1]); } c.closePath(); return; }
      for (i = 0; i < p.length; i += 2) { q = P(p[i], p[i + 1], z); if (i) c.lineTo(q[0], q[1]); else c.moveTo(q[0], q[1]); } c.closePath();
    };
    var pins = myCabins();
    S.decks.forEach(function (d) {
      var z = d.i, focus = !s.focus || s.focus === d.n || (s === st && st.route && st.route.legs.some(function (l) { return !l.via && l.deck === d.n; })), a = focus ? 1 : 0.28;
      c.globalAlpha = a * 0.5; c.beginPath(); poly(d.hull, z - 0.1); c.fillStyle = C["m-line"]; c.fill();
      c.globalAlpha = a; c.beginPath(); poly(d.hull, z); c.fillStyle = d.fill ? C["m-closed"] : C["m-floor"]; c.fill();
      if (d.open.length) { c.beginPath(); d.open.forEach(function (p) { poly(p, z); }); c.fillStyle = C["m-teak"]; c.fill(); }
      if (d.crew.length) { c.beginPath(); d.crew.forEach(function (p) { poly(p, z); }); c.fillStyle = C["m-closed"]; c.fill(); }
      ["in", "ov", "ve", "vi", "su"].forEach(function (t) {
        var any = false; c.beginPath();
        d.cab.forEach(function (q) { if (catInfo(S.cats[q[5]])[1] === t) { any = true; poly([q[1], q[2], q[3], q[2], q[3], q[4], q[1], q[4]], z); } });
        if (any) { c.fillStyle = C["t-" + t]; c.fill(); }
      });
      SPOTS.forEach(function (o) { if (o.deck === d.n && o.kind !== "wc") { c.beginPath(); poly(o.shape, z); c.fillStyle = st.sel === o ? C.accent : C["k-" + o.kind]; c.globalAlpha = a * (o.kind === "out" ? 0.2 : 0.72); c.fill(); c.globalAlpha = a; } });
      Object.keys(d.banks).forEach(function (b) { var q = S.banks[b]; c.beginPath(); poly([-13, q.l[0], 14, q.l[0], 14, q.l[1], -13, q.l[1]], z); c.fillStyle = C["k-lift"]; c.fill(); });
      c.beginPath(); poly(d.hull, z); c.strokeStyle = s.focus === d.n ? C.accent : C["m-line"]; c.lineWidth = s.focus === d.n ? 2 : 0.8; c.stroke();
      if (st.route && s === st) st.route.legs.forEach(function (l) {
        if (l.via || l.deck !== d.n) return;
        c.beginPath(); l.pts.forEach(function (q, i) { var r = P(q[0], q[1], z); if (i) c.lineTo(r[0], r[1]); else c.moveTo(r[0], r[1]); }); c.strokeStyle = C.accent; c.lineWidth = 3.5; c.lineCap = "round"; c.stroke();
      });
      pins.forEach(function (q) { if (q.o.deck !== d.n) return; var r = P(q.o.l[0], q.o.l[1], z); c.globalAlpha = 1; c.beginPath(); c.arc(r[0], r[1], 5.5, 0, 7); c.fillStyle = C["cab-" + q.i % 3]; c.fill(); c.strokeStyle = C["m-floor"]; c.lineWidth = 2; c.stroke(); });
      c.globalAlpha = 1;
    });
    if (st.route && s === st) st.route.legs.forEach(function (l, i, all) {
      if (!l.via) return;
      var u = all[i - 1], v = all[i + 1], a = u.pts[u.pts.length - 1], b = v.pts[0], p = P(a[0], a[1], DK[u.deck].i), q = P(b[0], b[1], DK[v.deck].i);
      c.beginPath(); c.moveTo(p[0], p[1]); c.lineTo(q[0], q[1]); c.strokeStyle = C.accent; c.lineWidth = 3; c.setLineDash([3, 5]); c.stroke(); c.setLineDash([]);
    });
    if (s.gap > 0.6) {
      c.globalAlpha = Math.min(1, (s.gap - 0.6) * 2.5); c.textBaseline = "middle"; c.textAlign = "left"; c.font = "600 11px 'Martian Mono', ui-monospace, monospace";
      var bow = P(0, 40, 0)[0] < P(0, 650, 0)[0];
      S.decks.forEach(function (d) {
        var ys = [], hull = Array.isArray(d.hull) ? d.hull : [0, 0, 0, 690], i, q; for (i = 1; i < hull.length; i += 2) ys.push(hull[i]);
        q = P(0, Math.max.apply(null, ys) + 4, d.i); c.textAlign = bow ? "left" : "right"; c.fillStyle = s.focus === d.n ? C.accent : C["ink-2"]; c.fillText(d.n, q[0] + (bow ? 7 : -7), q[1]);
      });
      c.fillStyle = C["ink-3"]; c.textAlign = "center"; c.fillText(bow ? "← bow" : "bow →", bow ? cxm - 345 * sc * Math.abs(sa) + 26 : cxm + 345 * sc * Math.abs(sa) - 26, P(0, 346, 12)[1] - 50 * sc * sp - 44);
      c.globalAlpha = 1;
    }
  }
  function pick3d(x, y) {
    var p = st._p;
    for (var z = 12; z >= 0; z--) {
      var u = (x - p.cxm) / p.sc, v = (y - p.cym + (z - 6) * p.gap) / (p.sc * p.sp), px = u * p.ca + v * p.sa, py = -u * p.sa + v * p.ca + 346;
      if (inPoly(S.decks[z].hull, px, py)) return { deck: S.decks[z].n, y: py, x: px };
    }
    return null;
  }

  /* ---------- moving around ---------- */
  var anim = 0;
  function fly(x, y, k, done) {
    cancelAnimationFrame(anim); clampTo();
    var a = [st.x, st.y, st.k], t0 = performance.now(), T = reduce ? 1 : 380;
    function clampTo() { k = Math.max(minK(), Math.min(16, k)); }
    (function step(t) {
      var f = Math.min(1, Math.max(0, (t - t0) / T)), e = 1 - Math.pow(1 - f, 3);
      st.x = a[0] + (x - a[0]) * e; st.y = a[1] + (y - a[1]) * e; st.k = a[2] * Math.pow(k / a[2], e); draw();
      if (f < 1) anim = requestAnimationFrame(step); else if (done) done();
    })(t0);
  }
  function setDeck(n, keep) {
    st.deck = n;
    if (st.mode === "ship") st.focus = n;
    if (st.sel && st.sel.deck !== n && !keep && !st.route) { st.sel = null; }
    if (!keep && !st.route) { deckSheet(st.sheet === "full" ? "full" : "peek"); }
    deckButtons();
    var b = bbox(DK[n].hull), half = (H - pad().t - pad().b) / 2 / st.k, y = b[3] - b[1] < 2 * half ? (b[1] + b[3]) / 2 : Math.max(b[1] + half * 0.9, Math.min(b[3] - half * 0.9, st.y));
    if (st.mode === "deck" && !keep && Math.abs(y - st.y) > 1) fly(st.x, y, st.k); else draw();
  }
  function setMode(m) {
    st.mode = m; root.classList.toggle("is3d", m === "ship");
    $("#mapMode").textContent = m === "ship" ? "Deck plan" : "Whole ship";
    if (m === "ship") { st.focus = st.route ? null : null; unfold(st, draw); if (!st.route && !st.sel) shipSheet(); } else if (!st.route && !st.sel) deckSheet("peek");
    deckButtons(); draw();
  }
  function unfold(s, cb) {
    if (reduce) { s.gap = 1; cb(); return; }
    var t0 = performance.now(), y1 = s.yaw; s.gap = 0;
    (function step(t) { var f = Math.min(1, Math.max(0, (t - t0) / 900)), e = 1 - Math.pow(1 - f, 3); s.gap = e; s.yaw = y1 - 0.5 * (1 - e); cb(); if (f < 1) requestAnimationFrame(step); })(t0);
  }
  function deckButtons() {
    var pins = {}; myCabins().forEach(function (c) { pins[c.o.deck] = 1; });
    var on = {}; if (st.route) st.route.legs.forEach(function (l) { if (!l.via) on[l.deck] = 1; });
    Array.prototype.forEach.call(panel.children, function (b) {
      var n = b.dataset.deck, cur = st.mode === "deck" ? n === st.deck : n === st.focus;
      b.setAttribute("aria-pressed", cur ? "true" : "false"); b.classList.toggle("way", !!on[n]); b.classList.toggle("mine", !!pins[n]);
    });
  }

  var ptr = {}, last = null, moved = 0, tapT = 0, tapAt = null, vel = [0, 0], glide = 0, pinch = null;
  cv.addEventListener("pointerdown", function (e) {
    cv.setPointerCapture(e.pointerId); cancelAnimationFrame(anim); cancelAnimationFrame(glide);
    ptr[e.pointerId] = [e.offsetX, e.offsetY]; var n = Object.keys(ptr).length;
    if (n === 1) { moved = 0; vel = [0, 0]; last = [e.offsetX, e.offsetY, e.timeStamp]; } else pinch = null;
    if (document.activeElement === input) input.blur();
  });
  cv.addEventListener("pointermove", function (e) {
    if (!ptr[e.pointerId]) return;
    var p = ptr[e.pointerId], dx = e.offsetX - p[0], dy = e.offsetY - p[1], ids = Object.keys(ptr);
    ptr[e.pointerId] = [e.offsetX, e.offsetY]; moved += Math.abs(dx) + Math.abs(dy);
    if (ids.length === 1) {
      if (moved < 7) return;
      if (st.mode === "ship") { st.yaw += dx * 0.008; st.pitch = Math.max(0.12, Math.min(1.2, st.pitch + dy * 0.004)); }
      else { st.x -= dx / st.k; st.y -= dy / st.k; clamp(); var dt = Math.max(1, e.timeStamp - last[2]); vel = [0.7 * vel[0] + 0.3 * dx / dt, 0.7 * vel[1] + 0.3 * dy / dt]; last[2] = e.timeStamp; }
      draw();
    } else if (ids.length === 2) {
      var a = ptr[ids[0]], b = ptr[ids[1]], dd = dist(a[0], a[1], b[0], b[1]), mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2;
      if (pinch) { if (st.mode === "deck") { zoomAt(mx, my, dd / pinch[0]); st.x -= (mx - pinch[1]) / st.k; st.y -= (my - pinch[2]) / st.k; clamp(); } else { st.zoom = Math.max(0.8, Math.min(2.5, (st.zoom || 1) * dd / pinch[0])); } draw(); }
      pinch = [dd, mx, my]; moved = 99;
    }
  });
  function zoomAt(px, py, f) { var c = center(), x = (px - c[0]) / st.k + st.x, y = (py - c[1]) / st.k + st.y; st.k *= f; clamp(); st.x = x - (px - c[0]) / st.k; st.y = y - (py - c[1]) / st.k; clamp(); }
  function up(e) {
    if (!ptr[e.pointerId]) return;
    delete ptr[e.pointerId]; pinch = null;
    if (e.type === "pointercancel" || Object.keys(ptr).length) return;
    if (moved < 7) {
      if (st.mode === "deck" && tapAt && e.timeStamp - tapT < 300 && dist(tapAt[0], tapAt[1], e.offsetX, e.offsetY) < 30) { var k = st.k < fitK() * 1.7 ? 2 : 0.45, c = center(); fly((e.offsetX - c[0]) / st.k * (1 - 1 / k) + st.x, (e.offsetY - c[1]) / st.k * (1 - 1 / k) + st.y, st.k * k); tapAt = null; return; }
      tapT = e.timeStamp; tapAt = [e.offsetX, e.offsetY]; tap(e.offsetX, e.offsetY); return;
    }
    if (st.mode === "deck" && !reduce && e.timeStamp - last[2] < 60) {
      (function g() { vel = [vel[0] * 0.94, vel[1] * 0.94]; if (Math.abs(vel[0]) + Math.abs(vel[1]) < 0.02) return; st.x -= vel[0] * 16 / st.k; st.y -= vel[1] * 16 / st.k; clamp(); draw(); glide = requestAnimationFrame(g); })();
    }
  }
  cv.addEventListener("pointerup", up); cv.addEventListener("pointercancel", up);
  cv.addEventListener("wheel", function (e) { e.preventDefault(); if (st.mode === "deck") { if (e.ctrlKey) zoomAt(e.offsetX, e.offsetY, Math.exp(-e.deltaY * 0.01)); else { st.x += e.deltaX / st.k; st.y += e.deltaY / st.k; clamp(); } } else st.yaw += (e.deltaX + e.deltaY) * 0.003; draw(); }, { passive: false });

  function tap(px, py) {
    if (st.mode === "ship") { var q = pick3d(px, py); if (q) { st.deck = q.deck; st.mode = "ship"; setMode("deck"); st.k = fitK(); st.x = 0; st.y = q.y; clamp(); setDeck(q.deck, !!st.route); } return; }
    if (st.k >= minK() * 1.6 && px < MINI.x + 102 * MINI.s + 8 && py < MINI.y + 696 * MINI.s + 8) { fly(0, Math.max(0, Math.min(690, (py - MINI.y) / MINI.s)), st.k); return; }
    var c = center(), x = (px - c[0]) / st.k + st.x, y = (py - c[1]) / st.k + st.y, hit = at(st.deck, x, y);
    if (!hit) {
      var bd = 16 / st.k; SPOTS.forEach(function (s) { if (s.deck === st.deck) { var d = Math.min(dist(x, y, s.l[0], s.l[1]), dist(x, y, s.door[0], s.door[1])); if (d < bd) { bd = d; hit = s; } } });
    }
    if (st.picking) {
      if (!hit && !inPoly(DK[st.deck].hull, x, y)) return;
      choose(hit || { t: "p", deck: st.deck, l: [x, y], door: [x, y] }); return;
    }
    if (st.route) return;
    if (hit) select(hit, true); else { st.sel = null; deckSheet("peek"); draw(); }
  }
  function at(deck, x, y) {
    var d = DK[deck], hit = null;
    SPOTS.forEach(function (s) { if (s.deck === deck && inPoly(s.shape, x, y) && (!hit || hit.kind === "out" || s.kind === "wc")) hit = s; });
    if (hit && hit.kind !== "out") return hit;
    Object.keys(d.banks).forEach(function (b) { var q = S.banks[b]; if (Math.abs(x) < 15 && y > q.s[0] && y < q.l[1]) hit = { t: "b", id: b, deck: deck, l: [0, q.y], door: [0, q.y] }; });
    if (hit) return hit;
    d.cab.forEach(function (c) { if (x >= c[1] && x <= c[3] && y >= c[2] && y <= c[4]) hit = CAB[c[0]]; });
    return hit;
  }

  /* ---------- the sheet at the bottom ---------- */
  function sizeSheet(m) {
    st.sheet = m; sheet.className = "mapsheet " + m;
    var room = sheet.parentNode.offsetHeight - (window.innerWidth >= 900 ? 0 : sheet.offsetHeight) - 14, on = $('[aria-pressed="true"]', panel);
    panel.style.maxHeight = Math.max(room, 150) + "px"; panel.style.setProperty("--dh", Math.max(40, Math.min(42, (room - 2) / S.decks.length)) + "px");
    if (on) panel.scrollTop = on.offsetTop - panel.clientHeight / 2 + 20;
    size(); draw();
  }
  function setSheet(html, mode) { $("#mapSheetBody").innerHTML = html; $("#mapSheetBody").scrollTop = 0; sizeSheet(mode || "peek"); }
  (function () {
    var y0 = null, el = $("#mapGrip"), steps = ["peek", "mid", "full"];
    el.style.touchAction = "none";
    el.addEventListener("pointerdown", function (e) { y0 = e.clientY; el.setPointerCapture(e.pointerId); });
    el.addEventListener("pointercancel", function () { y0 = null; });
    el.addEventListener("pointerup", function (e) {
      if (y0 === null) return;
      var d = y0 - e.clientY, i = steps.indexOf(st.sheet); y0 = null;
      sizeSheet(Math.abs(d) < 12 ? (st.sheet === "peek" ? "full" : "peek") : steps[Math.max(0, Math.min(2, i + (d > 0 ? 1 : -1) * (Math.abs(d) > 220 ? 2 : 1)))]);
    });
    el.addEventListener("click", function (e) { if (!e.detail) sizeSheet(st.sheet === "peek" ? "full" : "peek"); });
  })();

  function row(o, sub) { return '<button type="button" class="maprow" data-go="' + key(o) + '"><i style="background:var(--' + (o.t === "c" ? "t-" + catInfo(o.cat)[1] : "k-" + (o.kind || "lift")) + ')"></i><span><b>' + esc(title(o)) + "</b><small>" + esc(sub || where(o)) + "</small></span></button>"; }
  function key(o) { return o.t === "c" ? "c:" + o.n : o.t === "b" ? "b:" + o.id + ":" + o.deck : "v:" + SPOTS.indexOf(o); }
  function unkey(k) { var p = k.split(":"); if (p[0] === "c") return CAB[p[1]]; if (p[0] === "b") return { t: "b", id: p[1], deck: p[2], l: [0, S.banks[p[1]].y], door: [0, S.banks[p[1]].y] }; return SPOTS[Number(p[1])]; }
  function deckSheet(mode) {
    var d = DK[st.deck], seen = {}, list = SPOTS.filter(function (s) { if (s.deck !== d.n || s.kind === "wc" || seen[s.id]) return false; seen[s.id] = 1; return true; });
    var types = {}; d.cab.forEach(function (c) { var i = catInfo(S.cats[c[5]]); types[i[1]] = 1; });
    var leg = [["in", "Interior"], ["ov", "Ocean view"], ["ve", "Verandah"], ["vi", "Vista Suite"], ["su", "Larger suite"]].filter(function (t) { return types[t[0]]; }).map(function (t) { return '<span><i style="background:var(--t-' + t[0] + ')"></i>' + t[1] + "</span>"; }).join("");
    setSheet('<h3>' + deckName(d.n) + (d.name && d.n !== "A" ? " · " + esc(d.name) : "") + '</h3><p class="small muted">' + (list.length ? list.length + (list.length === 1 ? " place" : " places") : "") + (d.cab.length ? (list.length ? " and " : "") + d.cab.length + " cabins" : "") + ". " + esc(S.tips[d.n] || "Tap anything on the plan.") + "</p>" + (leg ? '<p class="maplegend">' + leg + "</p>" : "") + '<div class="maplist">' + list.map(function (o) { return row(o, part(o.l[1]) + " · " + side(o.l[0])); }).join("") + "</div>", mode);
  }
  function shipSheet() { setSheet('<h3>Whole ship</h3><p class="small muted">Drag to turn it, pinch to zoom, tap a deck to open its plan. Not to scale: the decks are pulled apart so you can see each one.</p>', "peek"); }
  function overlapsAt(o, dn) {
    var d = DK[dn], b = o.b, out = [], seen = {};
    [[0.5, 0.5], [0.2, 0.2], [0.8, 0.8], [0.2, 0.8], [0.8, 0.2]].forEach(function (f) {
      var x = b[0] + f[0] * (b[2] - b[0]), y = b[1] + f[1] * (b[3] - b[1]), h = at(dn, x, y), t;
      if (h) t = h.t === "c" ? "Cabin " + h.n : title(h);
      else if (!inPoly(d.hull, x, y)) t = null;
      else if (d.open.some(function (p) { return inPoly(p, x, y); })) t = "open deck";
      else if (d.crew.some(function (p) { return inPoly(p, x, y); })) t = "a crew or service area";
      else if (d.fill) t = "a corridor or service area";
      else t = "a walkway or seating area";
      if (t && !seen[t]) { seen[t] = 1; out.push(t); }
    });
    var named = out.filter(function (t) { return !/^a /.test(t); });
    out = named.length ? named : out;
    return out.length ? out.slice(0, 3).join(", ") + " (" + deckName(dn) + ")" : "Nothing: open air";
  }
  function detail(o) {
    var h = '<button type="button" class="mapx" data-act="back" aria-label="Back to the deck">×</button>', nb = o.t === "b" ? null : nearestBank(o);
    if (o.t === "c") {
      var i = ORDER.indexOf(o.deck), info = catInfo(o.cat), mine = myCabins().filter(function (c) { return c.o === o; });
      h += "<h3>Cabin " + o.n + '</h3><p class="small muted">' + esc(where(o)) + (mine.length ? " · " + esc(mine.map(function (m) { return m.who; }).join(", ")) : "") + '</p><dl class="dl"><div><dt>Type</dt><dd>' + esc(info[0]) + (info[2] ? '<br><span class="small muted">' + esc(info[2]) + "</span>" : "") + "</dd></div>";
      if (nb) h += "<div><dt>Nearest stairs</dt><dd>" + S.banks[nb.k].name + " elevators and stairs, " + meters(nb.m) + (Math.abs(nb.dy) > 6 ? nb.dy < 0 ? " toward the bow" : " toward the stern" : "") + "</dd></div>";
      if (i < 12) h += "<div><dt>Above</dt><dd>" + esc(overlapsAt(o, ORDER[i + 1])) + "</dd></div>";
      if (i > 0) h += "<div><dt>Below</dt><dd>" + esc(overlapsAt(o, ORDER[i - 1])) + "</dd></div>";
      h += '</dl><div class="btnrow"><button type="button" class="btn primary" data-act="dir">Directions</button></div>';
    } else if (o.t === "b") {
      var ds = ORDER.filter(function (n) { return DK[n].banks[o.id] !== undefined; });
      h += "<h3>" + esc(title(o)) + '</h3><p class="small muted">Decks ' + ds[0] + " to " + (o.id === "A" ? "10" : ds[ds.length - 1]) + (o.id === "A" ? ". The two starboard elevators go on to the Sun Deck on 11." : ".") + '</p><div class="btnrow"><button type="button" class="btn primary" data-act="dir">Directions</button></div>';
    } else {
      var v = o.v;
      h += "<h3>" + esc(v.name) + '</h3><p class="small muted">' + esc(where(o)) + "</p>" + (v.what ? "<p>" + esc(v.what) + "</p>" : "") + '<dl class="dl">' + [["When", v.when], ["Cost", v.cost], ["Tip", v.tip]].map(function (x) { return x[1] ? "<div><dt>" + x[0] + "</dt><dd>" + esc(x[1]) + "</dd></div>" : ""; }).join("") + (nb ? "<div><dt>Nearest elevators</dt><dd>" + S.banks[nb.k].name + ", " + meters(nb.m) + "</dd></div>" : "") + '</dl><div class="btnrow"><button type="button" class="btn primary" data-act="dir">Directions</button></div>';
    }
    return h;
  }
  function select(o, stay) {
    st.sel = o; st.route = null; st.picking = false; st.deck = o.deck;
    if (st.mode === "ship") setMode("deck");
    setSheet(detail(o), "mid"); deckButtons();
    requestAnimationFrame(function () { var k = stay ? st.k : fitK(), b = o.b; fly(stay && st.k > fitK() ? o.l[0] : 0, o.l[1], b && !stay ? Math.max(k, fitK()) : k); });
  }

  /* ---------- directions ---------- */
  function startDir(o) {
    st.to = o; var mine = myCabins();
    if (!st.from || st.from === o) st.from = mine.length && mine[0].o !== o ? mine[0].o : null;
    if (st.from) runDir(); else askFrom();
  }
  function askFrom() {
    st.picking = "from"; st.route = null;
    setSheet('<button type="button" class="mapx" data-act="back" aria-label="Cancel">×</button><h3>Where are you now?</h3><p class="small muted">Tap a spot or cabin on the plan, search above, or pick one:</p><div class="maplist">' + myCabins().map(function (c) { return row(c.o, c.who); }).join("") + ["atrium", "lidomarket", "crow", "stage"].map(function (id) { return row(find(id)); }).join("") + "</div>", "mid"); deckButtons();
  }
  function choose(o) { if (st.picking === "to") st.to = o; else st.from = o; st.picking = false; input.value = ""; hideResults(); if (st.from && st.to) runDir(); else askFrom(); }
  function runDir() {
    st.sel = null; st.picking = false; st.route = route(st.from, st.to, st.stairs); st.focus = null;
    var r = st.route, h = '<button type="button" class="mapx" data-act="back" aria-label="Close directions">×</button><h3>' + (r ? "About " + r.min + " min" : "No route found") + '</h3><p class="small muted">' + (r ? "Walking " + meters(r.m) + ". Distances are estimates from the plan." : "") + '</p><div class="mapends"><button type="button" class="btn" data-act="from"><small>From</small>' + esc(title(st.from)) + '</button><button type="button" class="btn" data-act="swap" aria-label="Swap start and end">⇅</button><button type="button" class="btn" data-act="to"><small>To</small>' + esc(title(st.to)) + '</button></div><div class="seg2" role="group" aria-label="Between decks"><button type="button" data-act="lift" aria-pressed="' + !st.stairs + '">Elevators, no stairs</button><button type="button" data-act="stairs" aria-pressed="' + st.stairs + '">Stairs</button></div>';
    if (r) {
      h += '<ol class="mapsteps">';
      r.legs.forEach(function (l, i) {
        if (l.via) { var upw = ORDER.indexOf(l.to) > ORDER.indexOf(l.from); h += "<li><button type=\"button\" data-deckgo=\"" + l.to + "\">" + (l.via.how === "lift" ? "Take the " + S.banks[l.via.k].name.toLowerCase() + " elevator" : l.via.how === "stairs" ? "Take the " + S.banks[l.via.k].name.toLowerCase() + " stairs" : "Take " + esc(l.via.name)) + (upw ? " up" : " down") + " to " + deckName(l.to) + (l.to === "11" && l.via.k === "A" ? " (the starboard pair goes that far)" : "") + "</button></li>"; return; }
        var a = l.pts[0], z = l.pts[l.pts.length - 1], dy = z[1] - a[1], end = i === r.legs.length - 1, nx = r.legs[i + 1], to = end ? title(st.to) : nx.via.k ? "the " + S.banks[nx.via.k].name.toLowerCase() + (nx.via.how === "lift" ? " elevators" : " stairs") : nx.via.name;
        var go = l.m < 6 ? (end ? esc(to) + " is right there" : "Start at " + esc(to)) : (Math.abs(dy) < 10 ? "Cross the ship" : dy < 0 ? "Walk toward the bow" : "Walk toward the stern") + " " + meters(l.m) + " to " + esc(to);
        var sd = end && Math.abs(st.to.l[0]) > 7 ? ", on the " + side(st.to.l[0]) : "";
        h += '<li><button type="button" data-deckgo="' + l.deck + '">' + go + sd + "<small>" + deckName(l.deck) + "</small></button></li>";
      });
      h += "</ol>";
    }
    st.deck = st.from.deck; setSheet(h, "mid"); deckButtons(); requestAnimationFrame(function () { showLeg(st.from.deck); });
  }
  function showLeg(n) {
    if (st.mode === "ship") { st.focus = n; draw(); deckButtons(); return; }
    st.deck = n; deckButtons();
    var ys = [], xs = []; st.route.legs.forEach(function (l) { if (!l.via && l.deck === n) l.pts.forEach(function (p) { ys.push(p[1]); xs.push(p[0]); }); });
    if (!ys.length) { draw(); return; }
    var a = Math.min.apply(null, ys), b = Math.max.apply(null, ys), p = pad(), k = Math.min(fitK(), (H - p.t - p.b) / (b - a + 60)); fly(0, (a + b) / 2, k);
  }
  function endDir() { st.route = null; st.picking = false; st.sel = null; if (st.mode === "ship") shipSheet(); else deckSheet("peek"); deckButtons(); draw(); }

  sheet.addEventListener("click", function (e) {
    var b = e.target.closest("button"); if (!b) return;
    if (b.dataset.go) { var o = unkey(b.dataset.go); if (st.picking) choose(o); else select(o); return; }
    if (b.dataset.deckgo) { showLeg(b.dataset.deckgo); return; }
    var a = b.dataset.act;
    if (a === "dir") startDir(st.sel); else if (a === "back") endDir();
    else if (a === "swap") { var t = st.from; st.from = st.to; st.to = t; runDir(); }
    else if (a === "lift" || a === "stairs") { st.stairs = a === "stairs"; runDir(); }
    else if (a === "from") askFrom();
    else if (a === "to") { st.picking = "to"; st.route = null; setSheet('<button type="button" class="mapx" data-act="back" aria-label="Cancel">×</button><h3>Where to?</h3><p class="small muted">Tap a place on the plan or search above.</p>', "peek"); draw(); }
  });
  panel.addEventListener("click", function (e) { var b = e.target.closest("button"); if (b) { if (st.route) showLeg(b.dataset.deck); else setDeck(b.dataset.deck, st.picking); } });

  /* ---------- search ---------- */
  function find(id) { for (var i = 0; i < SPOTS.length; i++) if (SPOTS[i].id === id) return SPOTS[i]; return null; }
  function norm(s) { return String(s).toLowerCase().normalize("NFD").replace(/[\u0300-\u036f’'.]/g, "").replace(/[^a-z0-9 ]+/g, " ").trim(); }
  var INDEX = [];
  (function () { var seen = {}; SPOTS.forEach(function (s) { var k = s.id + s.deck; if (s.kind === "wc" || seen[k]) return; seen[k] = 1; INDEX.push({ o: s, n: norm(s.v.name), k: norm(s.v.name + " " + (s.v.aka || "")), w: norm(s.v.what || "") }); }); })();
  function search(q) {
    var s = norm(q), out = [], html = "";
    if (!s) return "";
    var num = s.match(/^(?:cabin |room |stateroom )?(\d{1,5})$/);
    if (num && num[1].length >= 2) {
      var hits = Object.keys(CAB).filter(function (n) { return n.indexOf(num[1]) === 0; }).slice(0, 12);
      html += hits.map(function (n) { return row(CAB[n], where(CAB[n]) + " · " + catInfo(CAB[n].cat)[0]); }).join("");
      if (!hits.length) html += '<p class="note">No cabin ' + esc(num[1]) + " on this ship's plan. Check the number: cabin numbers start with the deck.</p>";
      return html;
    }
    var words = s.split(" ");
    if (/^(wc|toilets?|restrooms?|bathrooms?|loo|washrooms?)$/.test(s)) return wcList();
    S.answers.forEach(function (a) { if (a[0].split("|").some(function (w) { return w.indexOf(s) === 0 || s.indexOf(w) >= 0; }) && s.length > 2) html += '<div class="mapans"><b>' + esc(a[1]) + "</b><p>" + esc(a[2]) + "</p>" + (a[3] ? '<div class="maplist">' + a[3].map(function (id) { return row(find(id)); }).join("") + "</div>" : "") + "</div>"; });
    INDEX.forEach(function (e) {
      var sc = 0;
      words.forEach(function (w) { var r = e.n.indexOf(w) === 0 ? 6 : (" " + e.n).indexOf(" " + w) >= 0 ? 5 : (" " + e.k).indexOf(" " + w) >= 0 ? 3 : w.length > 3 && e.w.indexOf(w) >= 0 ? 1 : -9; sc += r; });
      if (sc > 0) out.push([sc, e.o]);
    });
    out.sort(function (a, b) { return b[0] - a[0]; });
    html += out.slice(0, 14).map(function (x) { return row(x[1]); }).join("");
    return html || '<p class="note">Nothing by that name on the plan. Try a word like coffee, quiet, gym or pizza, or a cabin number.</p>';
  }
  function wcList() {
    var ref = st.route ? st.from.l[1] : st.mode === "deck" ? st.y : 346, list = SPOTS.filter(function (s) { return s.kind === "wc"; }).sort(function (a, b) { return (a.deck === st.deck ? 0 : 1000) - (b.deck === st.deck ? 0 : 1000) + Math.abs(a.l[1] - ref) - Math.abs(b.l[1] - ref) + 40 * (Math.abs(ORDER.indexOf(a.deck) - ORDER.indexOf(st.deck)) - Math.abs(ORDER.indexOf(b.deck) - ORDER.indexOf(st.deck))); }).slice(0, 8);
    return '<p class="small muted">Nearest to where the map is now:</p>' + list.map(function (o) { return row(o); }).join("");
  }
  function chipRow() { return '<div class="mapchips">' + S.wants.map(function (w, i) { return '<button type="button" class="pill" data-want="' + i + '">' + esc(w[0]) + "</button>"; }).join("") + '<button type="button" class="pill" data-want="wc">Restrooms</button></div>'; }
  function showResults() { res.hidden = false; res.innerHTML = chipRow() + '<div class="maplist">' + search(input.value) + "</div>"; $("#mapClear").hidden = false; }
  function hideResults() { res.hidden = true; $("#mapClear").hidden = true; }
  input.addEventListener("focus", showResults); input.addEventListener("input", showResults);
  input.form.addEventListener("submit", function (e) { e.preventDefault(); var b = $(".maprow", res); if (b) b.click(); input.blur(); });
  $("#mapClear").addEventListener("click", function () { input.value = ""; hideResults(); input.blur(); });
  function want(i) {
    res.hidden = false; $("#mapClear").hidden = false; var w = S.wants[i];
    res.innerHTML = chipRow() + '<div class="maplist">' + (i === "wc" ? wcList() : w[1].map(function (p) { var o = find(p[0]); return o ? row(o, deckName(o.deck) + " · " + p[1]) : ""; }).join("")) + "</div>";
    Array.prototype.forEach.call(res.querySelectorAll("[data-want]"), function (b) { b.classList.toggle("on", b.dataset.want === String(i)); });
  }
  res.addEventListener("click", function (e) {
    var b = e.target.closest("button"); if (!b) return;
    if (b.dataset.want) { want(b.dataset.want); return; }
    if (b.dataset.go) { var o = unkey(b.dataset.go); input.value = ""; hideResults(); input.blur(); if (st.picking) choose(o); else select(o); }
  });

  /* ---------- open and close ---------- */
  var lastFocus = null;
  function open(target) {
    if (!st.open) {
      lastFocus = document.activeElement;
      /* put the keyboard away first: iOS draws the map off the screen while it is up, and focus must not bring it back */
      if (lastFocus && lastFocus.tagName === "INPUT") { lastFocus.blur(); lastFocus = null; }
      root.hidden = false; st.open = true; document.documentElement.classList.add("maplock"); theme(); size();
      try { history.pushState({ map: 1 }, ""); } catch (e) { /* ignore */ }
      if (!st.ready) { st.ready = true; deckSheet("peek"); st.k = fitK(); }
    }
    hideResults(); input.value = "";
    if (!target) { if (st.mode === "ship") setMode("deck"); deckButtons(); draw(); return; }
    if (target === "ship") { st.route = null; st.sel = null; setMode("ship"); return; }
    if (target.indexOf("deck-") === 0) { st.sel = null; st.route = null; if (st.mode === "ship") setMode("deck"); setDeck(target.slice(5)); return; }
    if (target.indexOf("want-") === 0) { deckButtons(); draw(); want(target.slice(5)); return; }
    if (target.indexOf("q-") === 0) { deckButtons(); draw(); input.value = target.slice(2); showResults(); return; }
    var o = CAB[target] || find(target); if (o) select(o); else draw();
  }
  function close(pop) {
    if (!st.open) return;
    if (document.activeElement === input) input.blur();
    st.open = false; root.hidden = true; document.documentElement.classList.remove("maplock");
    if (!pop) try { history.back(); } catch (e) { /* ignore */ }
    if (lastFocus && lastFocus.focus) lastFocus.focus({ preventScroll: true });
  }
  window.addEventListener("popstate", function () { close(true); });
  $("#mapClose").addEventListener("click", function () { close(); });
  $("#mapMode").addEventListener("click", function () { setMode(st.mode === "ship" ? "deck" : "ship"); });
  document.addEventListener("keydown", function (e) { if (st.open && e.key === "Escape") { if (!res.hidden) hideResults(); else close(); } });
  window.addEventListener("resize", function () { if (st.open) { size(); clamp(); sizeSheet(st.sheet); } drawCard(); });
  document.addEventListener("click", function (e) { var a = e.target.closest && e.target.closest("[data-map]"); if (a && !root.contains(a)) { e.preventDefault(); e.stopPropagation(); open(a.dataset.map); } }, true);
  var f = document.getElementById("shipFind");
  if (f) f.addEventListener("submit", function (e) { e.preventDefault(); open("q-" + f.elements.q.value); });

  /* ---------- the picture on the Ship page ---------- */
  var card = document.getElementById("shipCard"), cs = { yaw: 1.22, pitch: 0.42, gap: 1 }, shown = false;
  function drawCard() {
    if (!card || !card.offsetWidth) return;
    var w = card.offsetWidth, h = card.offsetHeight, r = Math.min(3, window.devicePixelRatio || 1), c = card.getContext("2d");
    if (card.width !== Math.round(w * r)) { card.width = Math.round(w * r); card.height = Math.round(h * r); }
    c.setTransform(r, 0, 0, r, 0, 0); c.clearRect(0, 0, w, h); theme(); draw3d(c, w, h, cs, [w / 2, h / 2 + 8]);
  }
  if (card && window.IntersectionObserver) new IntersectionObserver(function (es) { if (es[0].isIntersecting) { if (!shown) { shown = true; unfold(cs, drawCard); } else drawCard(); } }).observe(card); else drawCard();
  DARK.addEventListener("change", function () { theme(); draw(); drawCard(); });
  K.map = { open: open, close: close, cabin: function (n) { return CAB[n]; }, where: where, near: nearestBank, meters: meters, redraw: drawCard, type: function (o) { return catInfo(o.cat)[0]; }, banks: S.banks, route: route, spots: SPOTS, cabins: CAB, find: find, state: st };
})();
