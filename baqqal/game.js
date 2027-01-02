"use strict";
/* منطق اللعبة. الكلام والأسعار والأيام في content.js. */
{
const BAG_MAX = 4, TIP_AFTER = 0.5;     // بقشيش لو لسه نص الصبر أو أكتر
const KEY = "baqqal-v1";
const $ = id => document.getElementById(id);
const pick = a => a[Math.floor(Math.random() * a.length)];
const shuffle = a => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const pic = (n, cls) => Shop3D.img("p:" + n, cls), boxPic = n => Shop3D.img("b:" + n), who3d = (w, m = "ok") => Shop3D.img(`f:${w}:${m}`);
const sum = a => a.reduce((x, y) => x + y, 0);
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const egp = n => `${n} جنيه`;
const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);

/* ---------- مراجعة ملف المحتوى ---------- */
const problems = [];
const orders = ORDERS.filter((o, i) => {
  const bad = [];
  if (!CUSTOMERS[o.who]) bad.push(`زبون مش معروف "${o.who}"`);
  if (!o.text) bad.push("مفيش كلام");
  if (!o.want?.length) bad.push("مفيش want");
  for (const p of o.want || []) if (!PRODUCTS[p]) bad.push(`منتج مش معروف "${p}"`);
  if (bad.length) problems.push(`الطلب رقم ${i + 1}: ${bad.join("، ")}`);
  return !bad.length;
});
for (const p in PRODUCTS) if (Object.values(SECTIONS).flat().filter(x => x === p).length !== 1) problems.push(`"${p}" لازم يبقى في قسم واحد بالظبط`);

/* ---------- الحفظ ---------- */
// shelf = {صنف: عدده على الرف} للي عندك بس. boxes عند الباب، store في المخزن، hand الكرتونة اللي في إيدك: [صنف، عدد]
const startShelf = () => Object.fromEntries(START_STOCK.map((p, i) => [p, 3 + i % 3]));
const fresh = () => ({ name: "", shop: "", awning: Object.keys(AWNINGS)[0], decor: [], up: {}, money: START_MONEY, debt: 0, happy: 0, best: {}, stars: {}, seen: [], told: [], toured: false, guided: false, calm: false, muted: false, novoice: false, run: null, shelf: startShelf(), boxes: FIRST_BOXES.map(n => [n, BOX_COUNT]), store: [], hand: null });
const save = fresh();
try { Object.assign(save, JSON.parse(localStorage.getItem(KEY)) || {}); } catch {}
if (save.up?.["قلب زيادة"]) { save.money += 1200; delete save.up["قلب زيادة"]; }   // القلوب اتشالت، فتمن تطويرها يرجع
const store = () => { try { localStorage.setItem(KEY, JSON.stringify(save)); } catch {} };
const fill = t => t.replaceAll("{اسم}", save.name).replaceAll("{المحل}", save.shop);

/* ---------- الأيام والتطويرات والمستوى ---------- */
const WEEK = Object.keys(DAYS).length;
// بعد أول أسبوع الأيام بتكمّل لوحدها: كل أنواع الطلبات، وكل أسبوع أصعب شوية
const dayConf = d => DAYS[d] || {
  customers: 10, types: ["مباشر", "تلميح", "طلبين", "تلاتة", "تغيير رأي"],
  slow: Math.max(0.8, 1.25 - 0.06 * (weekOf(d) - 1)), title: ["كوكتيل", "زحمة السوق", "يوم القبض", "قبل العيد", "يوم الجمعة", "عزومات", "آخر الأسبوع"][(d - 1) % WEEK],
  tip: "كل أنواع الطلبات مع بعض.",
};
const weekOf = d => Math.ceil(d / WEEK);
const unlocked = d => d === 1 || save.stars[d - 1] > 0;
const nextDay = () => { let d = 1; while (save.stars[d]) d++; return d; };
const up = n => save.up[n] || 0;
const level = h => LEVELS.filter(l => h >= l.happy).length - 1;

/* ---------- الصوت ---------- */
let audio;
const wake = () => { try { audio ??= new (window.AudioContext || window.webkitAudioContext)(); if (audio.state !== "running") audio.resume(); } catch {} };
const tone = (f, at, len, type, vol, to) => {
  if (save.muted || !audio) return;
  const t = audio.currentTime + at, o = audio.createOscillator(), g = audio.createGain();
  o.type = type; o.frequency.setValueAtTime(f, t); if (to) o.frequency.exponentialRampToValueAtTime(to, t + len);
  g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.001, t + len);
  o.connect(g).connect(audio.destination); o.start(t); o.stop(t + len);
};
const sound = {
  right() { tone(988, 0, .12, "triangle", .3); tone(1319, .1, .4, "triangle", .3); tone(2637, .1, .3, "sine", .08); },
  pick() { tone(660, 0, .08, "triangle", .18); },
  put() { tone(300, 0, .07, "triangle", .3, 180); },
  thud() { tone(120, 0, .16, "sine", .5, 60); },
  tear() { for (let i = 0; i < 6; i++) tone(900 + Math.random() * 1600, i * .03, .04, "sawtooth", .05); },
  cash() { tone(1760, 0, .08, "square", .06); tone(2349, .07, .25, "square", .06); },
  wrong() { tone(220, 0, .2, "sawtooth", .16, 150); tone(160, .18, .35, "sawtooth", .16, 80); },
};
addEventListener("pointerdown", wake);

/* ---------- كلام الزباين: ملف جاهز لكل زبون في voice/ ---------- */
// بنفك الصوت بـ WebAudio عشان الآيفون يسمح بيه بعد أول لمسة. لو ماتحملش، الكلام مكتوب وخلاص.
const clips = {}, asked = new Set(); let saying = null;
function loadVoices(list) {
  for (const o of list) {
    const ready = () => [...(VOICE[o.text] || []), ...gagsOf(o.who).flatMap(j => [j[0], j[1][1], j[2][1]]).flatMap(t => VOICE[t] || [])].forEach(decode), src = VOICE_FILES[o.who];
    if (!src) continue;
    if (asked.has(src)) { ready(); continue; }
    const s = document.createElement("script"); s.src = src; s.onload = () => { asked.add(src); ready(); }; document.head.append(s);
  }
}
function decode(id) {
  if (!id || clips[id] || !VOICE_DATA[id] || !audio) return;
  clips[id] = "loading";
  audio.decodeAudioData(Uint8Array.from(atob(VOICE_DATA[id]), c => c.charCodeAt(0)).buffer, b => { clips[id] = b; }, () => { delete clips[id]; });
}
const clipMs = id => clips[id]?.duration ? clips[id].duration * 1000 : 0;
function speak(id, text) {
  hush(); const buf = clips[id]; if (save.muted || save.novoice) return;
  if (!buf?.duration || !audio) return text && deviceSpeak(text);
  saying = audio.createBufferSource(); saying.buffer = buf; saying.connect(audio.destination); saying.start(); return true;
}
function hush() { try { saying?.stop(); } catch {} saying = null; try { speechSynthesis.cancel(); } catch {} }
// الكلام اللي مالوش تسجيل: صوت الموبايل العربي نفسه لو موجود، بطبقة مختلفة لكل زبون
const synth = window.speechSynthesis; let primed = false;
function deviceSpeak(text) {
  const arabic = synth?.getVoices().filter(v => /^ar/i.test(v.lang)) || []; if (!arabic.length) return;
  const c = CUSTOMERS[order?.who] || { voice: ["am", 0] }, u = new SpeechSynthesisUtterance(fill(text)); u.voice = arabic.find(v => /EG/i.test(v.lang)) || arabic[0]; u.lang = u.voice.lang;
  u.pitch = clamp(1 + c.voice[1] * .1 + (/^(Hanan|Sarah|Rana|Mariam|Hadeer|Yasmin|Yara)$/.test(c.voice[0]) ? .25 : -.1), .5, 1.9); u.rate = 1.05; synth.speak(u);
}
addEventListener("pointerdown", () => { if (primed || !synth) return; primed = true; try { const u = new SpeechSynthesisUtterance(" "); u.volume = 0; synth.speak(u); } catch {} });

/* ---------- السوبر ماركت: خريطة بوحدات ---------- */
// الرفوف ضهرها في ضهر بعض: صف وشّه للكاونتر وصف وشّه للممر اللي وراه. y هنا = العمق.
const COLS = 5, UNIT = { w: 264, h: 110 }, GAP = 96, AISLE = 330, TOP = 520, STAND = 148, BASE_SPEED = 360;
const units = Object.entries(SECTIONS).map(([name, items], i) => { const row = Math.floor(i / COLS); return { name, items, row, flip: row % 2 === 0, x: GAP + (COLS - 1 - i % COLS) * (UNIT.w + GAP), y: TOP + Math.floor(row / 2) * (2 * UNIT.h + AISLE) + row % 2 * UNIT.h }; });
const ROWS = Math.ceil(units.length / COLS); for (const u of units) u.last = ROWS % 2 === 1 && u.row === ROWS - 1;
const BLOCKS = Math.ceil(ROWS / 2), blockEnd = k => TOP + k * (2 * UNIT.h + AISLE) + 2 * UNIT.h, WORLD = { w: GAP + COLS * (UNIT.w + GAP), h: blockEnd(BLOCKS - 1) + 240 }, MID = WORLD.w / 2;
const SPOT = { counter: { x: MID, y: 274 }, scale: { x: MID - 50, y: 298 }, pc: { x: MID - 250, y: 300 }, store: { x: 200, y: 300 }, door: { x: MID + 330, y: 330 } };
const AIM = { scale: { x: MID - 50, h: 58, y: 226 },  pc: { x: MID - 256, h: 74, y: 206 }, store: { x: 190, h: 62, y: 90 }, door: { x: MID + 330, h: 34, y: 205 }, sign: { x: MID, h: 118, y: 40 } };   // بيبصّ على إيه لما يوصل
const LANES = { x: Array.from({ length: COLS + 1 }, (_, i) => GAP / 2 + i * (UNIT.w + GAP)), y: [300, TOP - STAND, ...Array.from({ length: BLOCKS }, (_, k) => blockEnd(k) + (k < BLOCKS - 1 ? AISLE / 2 : STAND))] };
const ZONE = {}; Object.entries(ZONES).forEach(([name, z], i) => { for (const s in z.sections) ZONE[s] = { name, no: i + 1, color: z.color, say: z.say }; });   // القسم -> جناحه
const hue = s => ZONE[s.name].color;
const places = {}, home = {};       // المنتج -> مكان الوقوف قدامه، والقسم بتاعه
const standOff = s => ["shelf", "fridge"].includes(FIXTURES[s.name] || "shelf") ? STAND : 92;     // الفريزر والخضار بتقرّب منهم عشان تبصّ جواهم
const frontOf = s => s.flip ? s.y - standOff(s) : s.y + UNIT.h + standOff(s);
units.forEach(s => s.items.forEach((p, i) => { const x = PLAN(s.name)[i].x; home[p] = s; places[p] = { x: s.flip ? s.x + UNIT.w - x : s.x + x, y: frontOf(s) }; }));
const walls = units.map(s => [s.x - 24, s.y - (s.flip ? 30 : 0), s.x + UNIT.w + 24, s.y + UNIT.h + (s.flip ? 0 : 30)]);
const START = () => ({ ...SPOT.counter, yaw: Math.PI, pitch: -.05, walking: false, aim: null, free: false });
let me = START(), route = [], goal = null, stick = null, spin = 0;
const inside = (x, y) => walls.some(([a, b, c, d]) => x > a && x < c && y > b && y < d);
function clear(a, b) {
  const n = Math.ceil(Math.hypot(b.x - a.x, b.y - a.y) / 8);
  for (let i = 1; i < n; i++) if (inside(a.x + (b.x - a.x) * i / n, a.y + (b.y - a.y) * i / n)) return false;
  return true;
}
// أقصر طريق بين الممرات (Dijkstra على تقاطعات الممرات)
const walkTo = (x, y) => { route = pathTo(x, y); };
function pathTo(x, y, from = me) {
  x = clamp(x, 33, WORLD.w - 33); y = clamp(y, 270, WORLD.h - 40);
  if (inside(x, y)) { const w = walls.find(([a, b, c, d]) => x > a && x < c && y > b && y < d); y = Math.abs(y - w[1]) < Math.abs(w[3] - y) ? w[1] - 2 : w[3] + 2; }
  const goal = { x, y };
  if (clear(from, goal)) return [goal];
  const nodes = [{ ...from }, goal, ...LANES.y.flatMap(ly => LANES.x.map(lx => ({ x: lx, y: ly })))];
  nodes.forEach((n, i) => { n.d = i ? Infinity : 0; n.done = false; n.from = null; });
  for (;;) {
    const a = nodes.filter(n => !n.done && n.d < Infinity).sort((p, q) => p.d - q.d)[0];
    if (!a || a === goal) break;
    a.done = true;
    for (const b of nodes) if (!b.done) { const d = a.d + Math.hypot(a.x - b.x, a.y - b.y); if (d < b.d && clear(a, b)) { b.d = d; b.from = a; } }
  }
  const way = []; for (let n = goal; n?.from; n = n.from) way.unshift(n); return way;
}

const walkSecs = list => { let at = SPOT.counter, d = 0; for (const s of [...list.map(p => places[p]), SPOT.counter]) { d += Math.abs(s.x - at.x) + Math.abs(s.y - at.y); at = s; } return d / BASE_SPEED; };
function go(spot, fn, aim) { goal = fn || null; me.aim = aim || null; me.free = false; walkTo(spot.x, spot.y); }
const slotAim = p => { const v = Shop3D.slotPos(p); return { x: v.x, h: v.y * .62 + (v.y > 70 || v.y < 50 ? 36 : 22), y: v.z }; };
const guestAim = low => ({ x: MID, h: Shop3D.guestHead() * (low ? 1.14 : 1.02), y: 180 });

/* ---------- البضاعة ---------- */
const view = {};                    // اللي باين على الرف: المخزون ناقص اللي في الكيس
const see = p => { if (save.shelf[p] !== undefined) view[p] = save.shelf[p] - (inBag.includes(p) ? 1 : 0); };
function syncShelf() { for (const p in view) delete view[p]; for (const p in save.shelf) see(p); Shop3D.sync(view); }
const syncBoxes = () => Shop3D.setBoxes(save.boxes.map(b => b[0]), save.store.map(b => b[0]));
const storeMax = () => RACK * (1 + up("مخزن أكبر"));
const boxCost = p => Math.max(3, Math.round(PRODUCTS[p].price * BOX_COUNT * WHOLESALE));
const inBoxes = p => sum([...save.boxes, ...save.store].filter(b => b[0] === p).map(b => b[1]));
const lowStock = () => Object.keys(save.shelf).filter(p => save.shelf[p] <= 1 && !inBoxes(p));

function buildShop() {
  Shop3D.init({ ...WORLD, path: (a, b) => pathTo(b.x, b.y, a), stops: units.filter((s, i) => i % 5 !== 2).map(s => ({ x: s.x + UNIT.w / 2, y: frontOf(s), face: s.flip ? 0 : Math.PI })), mid: MID, units, home, color: hue, zones: Array.from({ length: ROWS }, (_, r) => { const u = units.find(x => x.row === r); return { ...ZONE[u.name], x: MID, y: frontOf(u) + (u.flip ? 70 : -70) }; }), pc: { x: SPOT.pc.x }, store: { x2: 380 }, pallet: { x: SPOT.door.x }, levels: () => 1 + up("مخزن أكبر") });
}
// دليل المحل: الأجنحة والأقسام وكل صنف باسمه. بيتعرض في الخريطة وفي شاشة "فين الحاجة؟"
const guideHtml = () => Object.entries(ZONES).map(([name, z], i) => `<section style="--z:${z.color}"><h3><b>${i + 1}</b>${name}</h3><div>${Object.keys(z.sections).map(s => { const u = units.findIndex(x => x.name === s); return `<article><button data-s="${u}">${pic(units[u].items[0])}<span>${esc(s)}</span></button><p>${units[u].items.map(p => `<button data-p="${esc(p)}" class="${save.shelf[p] === undefined ? "none" : ""}">${esc(p)}</button>`).join("")}</p></article>`; }).join("")}</div></section>`).join("");
const zoneTabs = () => `<div class="zones">${Object.entries(ZONES).map(([name, z], i) => `<button data-z="${i}" style="background:${z.color}"><b>${i + 1}</b>${name}</button>`).join("")}</div>`;
function drawMap() {
  const spots = [["store", "المخزن"], ["pc", "الكمبيوتر"], ["counter", "الكاونتر"], ["door", "البضاعة"]];
  $("map").innerHTML = `<div class="side"><div class="spots">${spots.map(([k, n]) => `<button data-spot="${k}">${n}</button>`).join("")}</div>${zoneTabs()}</div><div class="guide">${guideHtml()}</div>`;
}
function enterShop(cls) {            // ادخل المحل: يوم شغل أو جولة أو رصّ
  $("screen").hidden = true; $("game").hidden = false; $("game").className = cls; turnStage(); paying(false); $("map").hidden = true; $("tourbar").replaceChildren(); $("answer").replaceChildren();
  me = START(); stick = null; spin = 0; held.clear(); route = []; jobs = []; goal = null; paused = false; timers = []; inBag = []; page = "";
  drawMap(); Shop3D.setName(save.shop); Shop3D.attach($("view"), "shop"); Shop3D.guest(null); Shop3D.carry(null); Shop3D.weigh(null); syncShelf(); syncBoxes(); marks(); hintSection();
}
const marks = () => Shop3D.marks(jobs.filter(j => j !== GIVE), [...inBag]);
function hintSection(list = []) {   // أسهم صفرا فوق المكان المطلوب
  Shop3D.point(list.map(p => typeof p === "string" ? { x: Shop3D.slotPos(p).x, y: Shop3D.slotPos(p).z, h: 202 } : p));
  for (const e of $("map").querySelectorAll("[data-p]")) e.classList.toggle("here", list.includes(e.dataset.p));
}
function moveKeeper(dt) {
  const fast = BASE_SPEED * (1 + .15 * up("جزمة سريعة")) * (save.hand ? .85 : 1); let step = fast * dt, dir = null;
  while (step > 0 && route.length) {
    const g = route[0], dx = g.x - me.x, dy = g.y - me.y, d = Math.hypot(dx, dy); if (d > 1) dir = Math.atan2(dx, dy);
    if (d <= step) { me.x = g.x; me.y = g.y; step -= d; route.shift(); if (!route.length) { step = 0; arrived(); } }
    else { me.x += dx / d * step; me.y += dy / d * step; step = 0; }
  }
  const s = stick && canWalk() ? stick : null;
  if (s && Math.hypot(s.x, s.y) > .12) {       // العصاية: قدام وورا ويمين وشمال حسب ما هو باصص
    const fx = Math.sin(me.yaw), fy = Math.cos(me.yaw), vx = (-s.y * fx - s.x * fy) * fast * dt, vy = (-s.y * fy + s.x * fx) * fast * dt, ok = (x, y) => x > 30 && x < WORLD.w - 30 && y > 268 && y < WORLD.h - 40 && !inside(x, y);
    if (ok(me.x + vx, me.y)) me.x += vx; if (ok(me.x, me.y + vy)) me.y += vy;
  }
  me.walking = route.length > 0 || !!s && Math.hypot(s.x, s.y) > .12;
  if (spin && canLook()) { me.free = true; me.yaw += spin * 2.1 * dt; }
  // اتجاه النظر: قدامه وهو ماشي، وعلى الحاجة اللي رايح لها لما يقرّب
  if (me.free) return; const left = route.reduce((a, p, i) => a + Math.hypot(p.x - (i ? route[i - 1].x : me.x), p.y - (i ? route[i - 1].y : me.y)), 0), a = me.aim && left < 130 ? me.aim : null; let yaw = dir, pitch = -.1;
  if (a) { const dx = a.x - me.x, dy = a.y - me.y; yaw = Math.atan2(dx, dy); pitch = Math.atan2(a.h - 98, Math.hypot(dx, dy)); } if (yaw === null) return;
  const d = Math.atan2(Math.sin(yaw - me.yaw), Math.cos(yaw - me.yaw)), k = 1 - Math.exp(-dt * (me.slow || 7)); me.yaw += d * k; me.pitch += (pitch - me.pitch) * k;
}
const lookAt = (aim, slow) => { me.aim = aim; me.slow = slow; me.free = false; };

/* ---------- الرصّ والمخزن: تشيل كرتونة وتفضّيها على رفّها ---------- */
let tidying = false, unpacking = false;
const near = p => Math.hypot(me.x - p.x, me.y - p.y) < 14, canStack = () => tidying || touring?.act;
const talk = (text, title = save.shop) => { $("who").textContent = title; $("say").textContent = text; $("say").className = text.length > 62 ? "long" : ""; $("bubble").className = ""; };
function startTidy() {
  run = null; order = null; touring = null; live = false; tidying = true; unpacking = false; enterShop("tidy"); me.yaw = Math.PI; if (save.boxes.length) { Object.assign(me, SPOT.door); lookAt(AIM.door); } $("face").innerHTML = who3d("keeper", "happy");
  if (save.hand) { save.boxes.push(save.hand); save.hand = null; store(); syncBoxes(); }
  tidyHelp();
}
function tidyHelp() {
  const h = save.hand, free = [...save.boxes, ...save.store].length;
  if (h) { talk(unpacking ? `المس الرف تاني وحطّ كمان. فاضل ${h[1]} في الكرتونة.` : `كرتونة ${h[0]} في إيدك. رفّها في قسم ${home[h[0]].name}، امشي ورا السهم.`); hintSection([h[0]]); }
  else if (save.boxes.length) { talk(`${save.boxes.length === 1 ? "عندك كرتونة واحدة" : `عندك ${save.boxes.length} ${save.boxes.length > 10 ? "كرتونة" : "كراتين"}`} عند الباب. المس كرتونة عشان تشيلها وترصّها.`); hintSection([{ x: SPOT.door.x, y: 200, h: 150 }]); }
  else if (free) { talk("مفيش حاجة عند الباب. في كراتين في المخزن، المس واحدة لو رف فضي."); hintSection([{ x: SPOT.store.x, y: 120, h: 210 }]); }
  else { talk("كل حاجة مرصوصة. محتاج بضاعة؟ المس الكمبيوتر واطلب."); hintSection([{ x: SPOT.pc.x, y: 200, h: 140 }]); }
  const at = h && near(places[h[0]]), put = `<button class="big" data-t="put">${at ? "حطّ على الرف" : "روح للرف"}</button>`;
  if (touring) { $("tourbar").innerHTML = `<button class="plain" data-t="end">عدّي الجولة</button>${h ? put : ""}`; return; }
  $("tourbar").innerHTML = h ? `<button class="plain" data-t="keep">${save.store.length < storeMax() ? "خزّنها" : "المخزن مليان"}</button>${put}`
    : `<button class="plain" data-t="all" ${free ? "" : "disabled"}>رصّ كل حاجة</button>${save.boxes.length ? `<button class="big" data-t="lift">هات كرتونة</button>` : `<button class="plain" data-t="pc">الكمبيوتر</button>`}<button class="${save.boxes.length ? "plain" : "big"}" data-t="home">خلصت</button>`;
}
function tapStock(h) {
  const box = save.hand;
  if (h.pc && !touring) return go(SPOT.pc, () => screens.pc(), AIM.pc);
  if (h.box && !box) return go(SPOT[h.where], () => lift(h.where, h.box), AIM[h.where]);
  if (box) {
    if (h.p) { if (home[h.p] !== home[box[0]]) return talk(`دي كرتونة ${box[0]}، ومكانها قسم ${home[box[0]].name}.`); return toShelf(); }
    if (!touring && (h.store || h.where === "store")) return go(SPOT.store, keepBox, AIM.store);
    if (!touring && h.where === "door") return go(SPOT.door, () => { save.boxes.push(box); emptyHands(); }, AIM.door);
  }
  walkHere(h);
}
function lift(where, name) {
  const list = where === "door" ? save.boxes : save.store, i = list.findIndex(b => b[0] === name); if (i < 0 || save.hand) return;
  save.hand = list.splice(i, 1)[0]; unpacking = false; store(); sound.pick(); Shop3D.carry(name); syncBoxes(); tidyHelp();
}
function emptyHands() { save.hand = null; unpacking = false; store(); Shop3D.carry(null); syncBoxes(); tidyHelp(); }
function keepBox() {
  if (!save.hand) return;
  if (save.store.length >= storeMax()) return talk("المخزن مليان. فضّي رف، أو كبّر المخزن من التطويرات.");
  save.store.push(save.hand); sound.thud(); emptyHands();
}
const toShelf = () => { const p = places[save.hand[0]]; near(p) && !route.length ? putOne() : go(p, putOne, slotAim(save.hand[0])); };
function putOne() {
  const b = save.hand; if (!b) return; const p = b[0];
  if ((save.shelf[p] || 0) >= SHELF_MAX) { tidyHelp(); return talk(`رف ${p} مليان. خزّن الباقي في المخزن.`); }
  const isNew = save.shelf[p] === undefined; if (!unpacking) { unpacking = true; Shop3D.openCarry(); sound.tear(); }
  save.shelf[p] = (save.shelf[p] || 0) + 1; b[1]--; see(p); if (isNew) Shop3D.sync(view); Shop3D.placed(p); sound.put();
  if (b[1]) { store(); tidyHelp(); return; }
  emptyHands(); sound.right(); pop("اترصّت", p); if (touring) tourStep(touring.i + 1);
}
function stackAll() {                // رصّ سريع: الرف الأول، والزيادة للمخزن
  const all = [...(save.hand ? [save.hand] : []), ...save.boxes, ...save.store]; save.hand = null; save.boxes = []; save.store = [];
  for (const b of all) { const p = b[0], n = Math.min(b[1], SHELF_MAX - (save.shelf[p] || 0)); if (n > 0) { save.shelf[p] = (save.shelf[p] || 0) + n; b[1] -= n; } if (b[1]) (save.store.length < storeMax() ? save.store : save.boxes).push(b); }
  store(); Shop3D.carry(null); syncShelf(); syncBoxes(); sound.right(); pop("اترصّ كله", ""); tidyHelp();
}

/* ---------- حالة اليوم ---------- */
// run بيتحفظ بين كل زبون والتاني. phase: "shop" بيجمع الطلب، "till" بيحاسب.
let run = null, order = null, inBag = [], left = 0, total = 0, live = false, talking = false, paused = false, phase = "shop", timers = [], touring = null;
const after = (ms, fn) => timers.push({ ms, fn });
const DRAWER = { 200: 0, 100: 1, 50: 2, 20: 4, 10: 4, 5: 4, 1: 8 };

function buildQueue(conf, day) {
  // الطلبات اللي ماظهرتش قريب الأول، واللي بضاعتها موجودة بس، وكل زبون مرة واحدة في اليوم
  const voiced = o => VOICE[o.text]?.[0] ? 0 : 1;      // اللي ليه تسجيل الأول، عشان كل الناس تطلب بصوت
  const pool = shuffle(orders.filter(o => conf.types.includes(o.type))).sort((a, b) => voiced(a) - voiced(b) || save.seen.indexOf(a.text) - save.seen.indexOf(b.text)), q = [], stock = { ...save.shelf };
  const star = day && haggler(day), lead = star && (pool.find(o => o.who === star && !voiced(o) && o.want.every(w => stock[w] > 0)) || pool.find(o => o.who === star && o.want.every(w => stock[w] > 0)));
  const add = o => { if (q.length >= conf.customers || q.includes(o) || !o.want.every(w => stock[w] > 0)) return; o.want.forEach(w => stock[w]--); q.push(o); };
  for (const o of pool) if (!voiced(o) && !q.some(x => x.who === o.who)) add(o);
  for (const o of pool) if (!voiced(o) && q.at(-1)?.who !== o.who) add(o);
  for (const o of pool) if (!q.some(x => x.who === o.who || x.want.some(w => o.want.includes(w)))) add(o);
  for (const o of pool) if (!q.some(x => x.who === o.who)) add(o);
  for (const o of pool) if (q.at(-1)?.who !== o.who) add(o);
  if (lead) { const at = q.findIndex(o => o.who === star); if (at >= 0 || q.length >= conf.customers) q.splice(at, 1); q.splice(1, 0, lead); }   // تاني زبون
  return q;
}
const expected = day => buildQueue(dayConf(day)).length;
function undoRun() {                 // يوم اتلغى أو اتخسر: البضاعة ترجع الرف
  for (const p of save.run?.sold || []) save.shelf[p] = Math.min(SHELF_MAX, (save.shelf[p] || 0) + 1); save.run = null;
}
function startDay(day) {
  undoRun(); let q = buildQueue(dayConf(day), day), gift = false;
  // لو المحل فاضي خالص، المورّد بيبعت شوية حاجات ببلاش عشان اللعبة ماتقفش
  if (q.length < 4) { gift = true; for (const p of START_STOCK) save.shelf[p] = Math.max(save.shelf[p] || 0, 2); q = buildQueue(dayConf(day), day); }
  const texts = q.map(o => o.text); save.seen = [...save.seen.filter(t => !texts.includes(t)), ...texts];
  save.run = { day, gift, queue: texts, i: 0, sales: 0, tips: 0, loss: 0, debt: 0, served: 0, sold: [], drawer: { ...DRAWER } };
  store(); play();
}
const orderOf = t => orders.find(o => o.text === t);
function play() {
  run = structuredClone(save.run); touring = null; tidying = false;
  if (save.hand) { save.boxes.push(save.hand); save.hand = null; store(); }
  wake(); enterShop(""); { const here = new Set(run.queue.map(t => orderOf(t).who)); Shop3D.crowd(shuffle(Object.keys(CUSTOMERS).filter(w => !here.has(w))).slice(0, 2)); } loadVoices([...run.queue.map(orderOf), ...run.queue.flatMap(t => gagsOf(orderOf(t).who)).flatMap(j => [j[1][0], j[2][0]]).map(text => ({ who: "البقّال", text }))]); drawTop(); nextCustomer();
}
function nextCustomer() {
  order = orderOf(run.queue[run.i]); phase = "shop"; paying(false);
  const c = CUSTOMERS[order.who], n = order.want.length;
  inBag = []; jobs = []; hintSection();
  total = left = (c.patience * dayConf(run.day).slow + walkSecs(order.want) * 1.5 + 3 * n) * (save.calm ? 1.6 : 1) * (1 + .1 * up("كراسي ومروحة"));
  Shop3D.guest(order.who); if (near(SPOT.counter)) lookAt({ x: MID, h: 86, y: 180 }); mood = null; $("face").innerHTML = who3d(order.who) + ["worry", "mad", "happy"].map(m => who3d(order.who, m)).join("");
  need = orderNeed(order); weighed = {}; scale = null; joke = null; $("game").classList.remove("joking");
  const kilos = Object.keys(need).length ? " " + orderKilos(order) : ""; total = left = total + 11 * Object.keys(need).length;
  const nx = orderOf(run.queue[run.i + 1]); if (nx) after(1500, () => PEOPLE.load(nx.who));
  $("bubble").className = "hide"; $("answer").replaceChildren(); marks(); drawBag(); drawPatience(); drawTop();
  const parts = order.text.split("|"), [clip1, clip2, clip3] = VOICE[order.text] || [];
  talking = parts.length > 1;
  after(1500, () => {
    if (near(SPOT.counter) && !me.free) lookAt(guestAim()); say(talking ? parts[0] : parts[0] + kilos, clip1, true); live = true; drawBag(); if (!talking) sayKilos(clip1, kilos, clip3);
    if (talking) after(Math.max(2200, clipMs(clip1) + 250, clip1 ? 0 : parts[0].length * 75), () => { talking = false; say(parts.join("") + kilos, clip2); if (!clips[clip2]?.duration && !save.muted && !save.novoice) deviceSpeak(fill(parts[1] + kilos)); else sayKilos(clip2, kilos, clip3); drawBag(); });
  });
  // أول يومين السهم بيطلع لوحده عشان تحفظ الأماكن
  after((save.lined || 0) < LINED ? 2600 : 1e9, faceTrail);
  const helper = up("صبي المحل") || (run.day <= 2 ? 2 : 0); if (helper) after(helper > 1 ? 5000 : 12000, () => { if (live && phase === "shop" && !talking) hintSection(order.want); });
}
function say(raw, clip, aloud) {
  const text = fill(raw), c = CUSTOMERS[order.who];
  $("who").textContent = c.name;
  $("say").textContent = text; $("say").className = text.length > 62 ? "long" : ""; $("bubble").className = "";
  Shop3D.say((speak(clip, aloud ? text : "") ? clipMs(clip) : text.length * 60) / 1000);
}

/* ---------- جمع الطلب: قايمة والبقال بيمشي ينفذها ---------- */
const GIVE = "#give"; let jobs = [];
const canPick = () => touring ? touring.pick : live && phase === "shop";
const bubbleNote = t => { if (touring) talk(t); else pop(t, ""); };
function want(name) {
  if (!canPick() || paused) return;
  if (save.shelf[name] === undefined) return bubbleNote("مش عندك لسه");
  if (!jobs.includes(name) && !inBag.includes(name) && view[name] <= 0) return bubbleNote("خلص من الرف");
  if (jobs.includes(name)) jobs = jobs.filter(j => j !== name);
  else if (inBag.includes(name) || inBag.length + jobs.filter(j => j !== GIVE).length >= BAG_MAX) return nudge();
  else jobs = [...jobs.filter(j => j !== GIVE), name];
  nextJob(); marks(); drawBag();
}
function nudge() { $("bag").className = ""; void $("bag").offsetWidth; $("bag").className = "full"; }
function drop(name) { if (!canPick() || paused) return; inBag = inBag.filter(n => n !== name); see(name); Shop3D.placed(name); drawBag(); marks(); }
function nextJob() {
  const j = jobs[0]; if (!j) { route = []; return; }
  go(j === GIVE ? SPOT.counter : places[j], null, j === GIVE ? guestAim() : slotAim(j));
}
function arrived() {
  if (goal) { const f = goal; goal = null; return f(); }
  const j = jobs.shift(); if (!j) return;
  if (j === GIVE) { if (live && phase === "shop" && !talking && inBag.length) hand(); return; }
  if (canPick()) { inBag.push(j); sound.pick(); see(j); Shop3D.took(j); }
  marks(); nextJob(); drawBag();
  if (touring?.pick && j === touring.pick) tourStep(touring.i + 1);
}
function hand() {                   // سلّم الكيس
  if (inBag.length !== order.want.length || !order.want.every(w => inBag.includes(w))) return finish("wrong");
  const l = order.want.filter(w => need[w]); l.length ? weighNext(l) : checkout();
}
const checkout = () => haggler() === order.who ? startHaggle() : jokeTime() ? startJoke() : bill();
const bill = () => CUSTOMERS[order.who].credit ? finish("right") : openTill();

/* ---------- القفشات قبل الحساب ---------- */
// الصبر واقف طول القفشة. اللي ماتقالش قبل كده بيطلع الأول، ولو ماردّيتش بتعدّي لوحدها
let joke = null;
const gagsOf = who => [...(JOKES[who] || []), ...(HAGGLE[who] || [])], spoken = j => [j[0], ...j[1], ...j[2]].every(t => VOICE[t]);
const haggler = (day = run.day) => { const w = Object.keys(HAGGLE).filter(w => HAGGLE[w].every(spoken)); return w.length && day - (save.haggle?.day ?? -9) >= 3 ? w[(save.haggle?.n || 0) % w.length] : ""; };   // اللي بتفاصل: مرة كل 3 أيام، وبالدور
const jokeFor = who => (JOKES[who] || []).filter(spoken).sort((a, b) => save.told.indexOf(a[0]) - save.told.indexOf(b[0]))[0];
const JOKES_A_DAY = 2;              // أكتر من كده بتبوخ
const jokeTime = () => {             // مش ورا بعض، والإفيه مابيتعادش قبل 24 غيره، ولو نص اليوم عدّى من غير ولا واحد يبقى دلوقتي
  const j = jokeFor(order.who), past = run.jokes || [];
  return !!j && past.length < JOKES_A_DAY && (!past.length || run.i - past.at(-1) >= 3) && !save.told.slice(-24).includes(j[0]) && (!past.length && run.i >= run.queue.length / 2 || Math.random() < .4);
};
function startJoke() {
  const j = jokeFor(order.who); save.told = [...save.told.filter(t => t !== j[0]), j[0]]; run.jokes = [...(run.jokes || []), run.i]; openJoke([j]);
}
function startHaggle() {             // فصال على 3 جولات قدام لوحة "الفصال ممنوع"، وبتتحسب بقفشات اليوم كله
  save.haggle = { day: run.day, n: (save.haggle?.n || 0) + 1 }; run.jokes = [run.i, run.i]; openJoke(HAGGLE[order.who]);
}
function openJoke(rounds) {
  joke = { rounds, tip: 0, wins: 0 }; phase = "joke"; live = false; route = []; lookAt(guestAim(true)); hintSection(); drawBag(); $("map").hidden = true;
  store(); paying(false); $("game").classList.add("joking"); askJoke();
}
function askJoke() {
  const j = joke.j = joke.rounds.shift(); joke.done = false; sayJoke(j[0]);
  $("tourbar").innerHTML = shuffle([1, 2]).map((k, i) => `<button class="plain" data-joke="${k}">${esc(fill(j[k][0]))}<kbd>${i + 1}</kbd></button>`).join("");
  after(14000, () => { if (joke?.j === j && !joke.done) endJoke(); });
}
const sayJoke = text => say(text, VOICE[text]?.[0], true);
function answerJoke(k) {             // ردّك بيتقال بصوتك الأول، وبعده ردّ الزبون
  if (!joke || joke.done || paused) return;
  const [mine, react] = joke.j[k], won = k === 1, id = VOICE[mine]?.[0]; joke.done = true; $("tourbar").replaceChildren();
  $("who").textContent = save.name || save.shop; $("say").textContent = fill(mine); speak(id, fill(mine));
  after(Math.max(1100, clipMs(id) + 200), () => {
    if (won) { const first = !joke.wins++; joke.tip = 3; sound.right(); setFace("happy"); Shop3D.guestMood("happy", "hop"); pop("قفشة جامدة!", first && !CUSTOMERS[order.who].credit ? "وبقشيش 3" : ""); } else pop("مالهاش رد!", "");
    sayJoke(react); after(Math.max(1900, clipMs(VOICE[react]?.[0]) + 300), () => joke.rounds.length ? askJoke() : endJoke());
  });
}
function endJoke() { $("tourbar").replaceChildren(); $("game").classList.remove("joking"); live = true; bill(); }

/* ---------- الميزان: الخضار والفاكهة بالكيلو ---------- */
let need = {}, weighed = {}, scale = null;          // المطلوب بالجرام، واللي اتوزن فعلا، واللي على الميزان دلوقتي
const kilo = g => kiloName(order, g);
const priceOf = p => weighed[p] ? Math.max(1, Math.round(PRODUCTS[p].price * weighed[p] / 1000)) : PRODUCTS[p].price;
const nameFor = p => localName(order, p);
const sayKilos = (clip, t, id) => { if (t && clips[clip]?.duration && !save.muted && !save.novoice) after(clipMs(clip) + 60, () => { if (phase === "shop") speak(id, t); }); };
function weighNext(list) {
  const p = list[0]; phase = "weigh"; scale = { p, list, on: [], g: GRAMS[p], target: need[p] }; left = Math.min(total, left + 8);
  $("game").classList.add("weighing"); go(SPOT.scale, null, AIM.scale); Shop3D.weigh(p, PRODUCTS[p].price); sound.thud();
  say(`${nameFor(p)}: ${kilo(need[p])}.`); drawScale(); drawBag();
}
function drawScale() {
  const n = scale.on.length;
  $("tourbar").innerHTML = `<button class="plain" data-t="off" ${n ? "" : "disabled"} aria-label="شيل واحدة من الميزان">− شيل<kbd>↓</kbd></button><button class="plain" data-t="on" aria-label="حطّ واحدة على الميزان">+ حطّ<kbd>↑</kbd></button><button class="big" data-t="weighed" ${n ? "" : "disabled"}>تمام كده</button>`;
}
function weighOn() {
  if (!scale || paused) return; if (scale.on.length >= 20) return say("كفاية! الميزان هيقع!");
  const g = Math.round(scale.g * (.84 + Math.random() * .32) / 5) * 5; scale.on.push(g); Shop3D.weighOn(g); sound.put(); drawScale();
}
function weighOff() { if (!scale?.on.length || paused) return; scale.on.pop(); Shop3D.weighOff(); sound.pick(); drawScale(); }
function weighDone() {
  if (!scale?.on.length || paused) return; const w = sum(scale.on), off = w - scale.target, ok = Math.max(scale.g * .6, scale.target * .05);
  if (Math.abs(off) > ok) { left -= 2; sound.wrong(); Shop3D.guestMood(mood || "ok", "shake"); return say(off < 0 ? pick(["لسه ناقص، زوّد شوية.", "الميزان بيقول ناقص يا {اسم}!"]) : pick(["ده كتير! شيل شوية.", `أنا قلت ${kilo(scale.target)} بس!`])); }
  weighed[scale.p] = w; sound.cash(); pop(Math.abs(off) <= scale.target * .02 ? "وزن مظبوط" : `${w} جرام`, `${priceOf(scale.p)} جنيه`);
  const rest = scale.list.slice(1); scale = null; $("tourbar").replaceChildren(); phase = "wait";
  after(900, () => { if (rest.length) return weighNext(rest); weighEnd(); go(SPOT.counter, null, guestAim(true)); checkout(); });
}
function weighEnd() { scale = null; $("game").classList.remove("weighing"); if (run) $("tourbar").replaceChildren(); Shop3D.weigh(null); }

/* ---------- الكاشير ---------- */
const paying = on => { $("game").classList.toggle("paying", on); $("till").hidden = !on; Shop3D.shift(on ? .28 : 0); };
const CASH = [200, 100, 50, 20, 10, 5, 1];
let till = null;
const cashOf = l => sum(l.map(x => x === "gum" ? 1 : x));
function makeChange(n, box, from = 0) {       // الفكة من الدرج بالعدد الموجود، أو null
  if (!n) return [];
  for (let i = from; i < CASH.length; i++) {
    const c = CASH[i]; if (c > n || !box[c]) continue;
    for (let k = Math.min(box[c], Math.floor(n / c)); k > 0; k--) { const rest = makeChange(n - k * c, box, i + 1); if (rest) return [...Array(k).fill(c), ...rest]; }
  }
  return null;
}
function split(n) { const l = []; for (const c of CASH) while (n >= c) { l.push(c); n -= c; } return l; }
function payment(cost) {
  // لو الفكة قلّت في الدرج، الزبون بيدفع فكة، فالدرج عمره ما يفضى
  const small = sum([20, 10, 5, 1].map(c => c * run.drawer[c]));
  if (small < 45 || Math.random() < .12) return split(cost);
  const options = [...new Set([5, 10, 20, 50, 100, 200].map(s => Math.ceil(cost / s) * s))].filter(x => x > cost);
  return split(pick(options));
}
function openTill() {
  const cost = sum(order.want.map(priceOf)), paid = payment(cost);
  phase = "till"; route = []; lookAt(guestAim(true)); hush(); hintSection(); sound.cash(); left = Math.min(total, left + 14);
  till = { cost, paid, need: cashOf(paid) - cost, given: [], gum: 0, extra: 0, slips: 0 };
  sound.pick(); say(till.need ? pick(["اتفضل الفلوس.", "خد الفلوس أهي.", "الحساب كام؟ اتفضل."]) : "معايا الفلوس مظبوطة."); drawTill(); drawBag();
}
function drawTill() {
  const t = till, d = run.day, showSum = d <= 5 || up("كاشير إلكتروني") > 0, showNeed = d <= 3 || up("كاشير إلكتروني") > 1;
  const box = { ...run.drawer }; t.given.forEach(x => { if (x !== "gum") box[x]--; });
  $("till").innerHTML = `<div class="bill">${order.want.map(w => `<div>${pic(w)}<span>${esc(w)}${weighed[w] ? ` <small>${weighed[w] / 1000} كجم</small>` : ""}</span><b>${priceOf(w)}</b></div>`).join("")}
      ${order.want.length > 1 || showNeed ? `<div class="tot"><span>الحساب</span><b>${showSum ? t.cost : "اجمع"}</b></div>` : ""}</div>
    <div class="paid"><span>دفع ${cashOf(t.paid)}</span><div>${t.paid.slice(0, 6).map(c => money(c)).join("")}</div>${showNeed ? `<b>الباقي ${t.need}</b>` : ""}</div>
    <div class="tray"><span>في إيدك ${cashOf(t.given)}</span><div>${t.given.map((c, i) => `<button data-back="${i}" aria-label="رجّع ${c === "gum" ? "لبانة" : c}">${money(c)}</button>`).join("")}</div></div>
    <div class="drawer">${CASH.map(c => `<button data-cash="${c}" ${box[c] ? "" : "disabled"} aria-label="${egp(c)}">${money(c)}<small>${box[c]}</small><kbd>${CASH.indexOf(c) + 1}</kbd></button>`).join("")}
      <button data-cash="gum" ${t.gum ? "" : "disabled"} aria-label="لبانة">${money("gum")}<small>بجنيه</small><kbd>8</kbd></button></div>
    <div class="pair"><button class="plain" id="nochange" ${t.gum || !t.need ? "disabled" : ""}>مافيش فكة</button><button class="big" id="done">${t.need ? "خد الباقي" : "متشكرين"}</button></div>`;
  paying(true);
}
function noChange() {
  const t = till, box = run.drawer;
  if (makeChange(t.need, box)) { left -= 2; say(pick(["ما الفكة قدامك في الدرج!", "بصّ كويس، الفكة موجودة."])); return; }
  let best = t.need; while (!makeChange(best, box)) best--;
  const rest = t.need - best; t.given = [];
  if (rest > 9) { t.paid = split(t.cost); t.need = 0; say("مفيش مشكلة، معايا فلوس مظبوطة."); }
  else if (Math.random() < .25) { t.need = best; t.extra = rest; say(`خلّي الـ${rest} جنيه عشانك.`); }
  else { t.gum = rest; say(CUSTOMERS[order.who].kid || order.who === "العيل" ? "هاتهم لبان! هاتهم لبان!" : pick(["طيب، إديني بالباقي لبان.", "خلاص يا {اسم}، باقي الباقي لبان."])); }
  drawTill();
}
function closeTill() {
  const t = till, g = cashOf(t.given), gums = t.given.filter(x => x === "gum").length;
  if (g < t.need) { left -= 3; t.slips++; $("till").classList.remove("shake"); void $("till").offsetWidth; $("till").classList.add("shake"); return say(pick([`الباقي ناقص!`, "عدّ تاني، لسه ليّا باقي."])); }
  const over = g - t.need;
  if (over && Math.random() < .4) { t.given = []; drawTill(); return say(`إنت مديني ${over} زيادة يا {اسم}! عدّ تاني.`); }
  for (const c of t.paid) run.drawer[c]++;
  for (const c of t.given) if (c !== "gum") run.drawer[c]--;
  run.loss += over;
  finish("right", { gums, over, extra: t.extra, slips: t.slips });
}
// شكل مبسط للفلوس: لون كل فئة ورقمها، من غير أي رسمة حقيقية
const NOTE = { 200: "#8a8f4a", 100: "#4f7fb8", 50: "#b5604a", 20: "#3f9a6a", 10: "#d98a4a", 5: "#3f9fa8" };
const money = c => c === "gum" ? `<svg viewBox="0 0 60 34"><g transform="rotate(-6 30 17)"><path d="M6 7h48v20H6z" fill="#ff7fae"/><path d="M6 7h11v20H6zM43 7h11v20H43z" fill="#fff"/><text x="30" y="21.5" text-anchor="middle" font-size="11" font-family="Lalezar" fill="#7a1140">لبان</text></g></svg>`
  : c === 1 ? `<svg viewBox="0 0 60 34"><circle cx="30" cy="17" r="16" fill="#c9d3d9"/><circle cx="30" cy="17" r="11.5" fill="#e6bd3c"/><text x="30" y="22.5" text-anchor="middle" font-size="16" font-family="Lalezar" fill="#5d3f08">1</text></svg>`
  : `<svg viewBox="0 0 60 34"><path d="M1 2h58v30H1z" fill="${NOTE[c]}"/><path d="M4 5h52v24H4z" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="1.5"/><circle cx="13" cy="17" r="6" fill="#fff" opacity=".35"/><text x="36" y="24" text-anchor="middle" font-size="20" font-family="Lalezar" fill="#fff">${c}</text></svg>`;

/* ---------- نهاية كل زبون ---------- */
function finish(result, pay) {      // right | wrong | late
  live = talking = false; timers = []; jobs = []; hush(); hintSection(); marks(); if (scale || phase === "wait") go(SPOT.counter, null, guestAim()); weighEnd(); phase = "done"; if (near(SPOT.counter)) lookAt(guestAim()); paying(false); $("map").hidden = true;
  const c = CUSTOMERS[order.who], lines = c[result] || REPLIES[c.dialect][result], price = sum(order.want.map(priceOf));
  let wait = 1700, line = pick(lines);
  if (result === "right") {
    const ratio = left / total, kid = c.kid || order.who === "العيل";
    let tip = ratio >= TIP_AFTER ? Math.ceil(c.tip * ratio * (1 + .3 * up("خدمة بابتسامة"))) : 0;
    if (pay?.gums) { tip = kid ? tip + 1 : 0; line = kid ? "لبااان! أحسن محل!" : pick(["لبان تاني؟ ماشي يا {اسم}.", "بقى عندي في البيت كشك لبان!"]); }
    if (pay?.over || pay?.slips) tip = 0;
    tip += (pay?.extra || 0) + (joke?.tip || 0);
    run.served++; for (const w of order.want) { save.shelf[w] = Math.max(0, save.shelf[w] - 1); run.sold.push(w); }
    if (c.credit) run.debt += price; else { run.sales += price; run.tips += tip; }
    sound.right(); pop(c.credit ? "على النوتة" : `+${price}`, c.credit ? egp(price) : pay?.over ? `اديته ${pay.over} زيادة` : tip ? `وبقشيش ${tip}` : "");
    setFace("happy"); Shop3D.guestMood("happy", "hop");
  } else {
    wait = 2900;
    sound.wrong(); pop(result === "late" ? "صبره خلص" : "غلط", "مشي من غير ما يدفع", true);
    setFace("mad"); Shop3D.guestMood("mad", "shake");
    $("answer").innerHTML = "<span>الطلب كان:</span>" + order.want.map(w => pic(w) + `<b>${esc(w)}</b>`).join("");
  }
  say(line); drawTop(); drawBag(); save.lined = (save.lined || 0) + 1;
  run.i++;
  const over = run.i >= run.queue.length;
  if (over) { save.run = null; settle(); } else save.run = structuredClone(run);
  store();
  after(wait, () => { Shop3D.guest(null); $("bubble").className = "hide"; for (const b of inBag.splice(0)) see(b); syncShelf(); marks(); drawBag(); });
  after(wait + 700, () => over ? endScreen() : nextCustomer());
}
function settle() {                 // حساب آخر اليوم
  const before = level(save.happy); save.happy += run.served; run.level = level(save.happy);
  run.prize = run.level > before ? LEVELS[run.level].prize : 0;
  run.paid = save.debt; run.total = run.sales + run.tips - run.loss + run.paid + run.prize;
  save.money += run.total; save.debt = run.debt;
  const day = run.sales + run.tips - run.loss; run.record = day > (save.best[run.day] || 0);
  save.stars[run.day] = 1;
  if (run.record) save.best[run.day] = day;
}

/* ---------- الرسم ---------- */
function drawTop() {
  $("count").textContent = `زبون ${Math.min(run.i + 1, run.queue.length)} من ${run.queue.length}`;
  $("cash").textContent = egp(run.sales + run.tips - run.loss);
}
function drawBag() {
  $("items").innerHTML = inBag.length ? inBag.map(n => `<button data-p="${esc(n)}" aria-label="شيل ${esc(n)}">${pic(n)}</button>`).join("") : "الكيس فاضي";
  $("give").classList.toggle("going", jobs.includes(GIVE));
  $("give").disabled = !live || phase !== "shop" || talking || !(inBag.length || jobs.length);
  $("give").textContent = talking && live ? "استنى…" : "اتفضل";
}
let mood = null;
const setFace = m => [...$("face").children].forEach((e, i) => { e.hidden = ["ok", "worry", "mad", "happy"][i] !== m; });
function drawPatience() {
  const r = Math.max(0, left / total); $("bar").style.transform = `scaleX(${r})`;
  const m = r > .5 ? "" : r > .22 ? "worry" : "mad";
  if (m === mood) return; mood = m;
  $("patience").className = m; setFace(m || "ok"); Shop3D.guestMood(m || "ok");
}
function pop(big, small, bad) {
  const p = $("pop"); p.className = ""; p.textContent = big;
  if (small) { const s = document.createElement("small"); s.textContent = small; p.append(s); }
  void p.offsetWidth; p.className = bad ? "go bad" : "go";
}


/* ---------- الوقت: بيقف لو اللعبة متوقفة أو الموبايل اتقفل ---------- */
let last = performance.now();
// اسم القسم اللي واقف قدامه. اليافطة ساعات بتستخبى ورا كلام الزبون
const LINED = 6;                     // أول كام طلب يترسم لهم خط على الأرض لحد الحاجة
let trailIn = 0;
const lining = () => live && phase === "shop" && !talking && (save.lined || 0) < LINED;
const nextWant = () => order.want.find(w => !inBag.includes(w));
function drawTrail(dt) {
  if ((trailIn -= dt) > 0) return; trailIn = 120;
  const p = lining() && !paused && $("map").hidden ? nextWant() : null, on = lining() && !paused && $("map").hidden, to = p ? places[p] : SPOT.counter;
  Shop3D.trail(on && Math.hypot(to.x - me.x, to.y - me.y) > 40 ? [{ x: me.x, y: me.y }, ...pathTo(to.x, to.y)] : []);
  if (on && p !== trailTo) { trailTo = p; hintSection(p ? [p] : []); if (!p) pop("ارجع للكاونتر", "وسلّم الكيس"); }
  if (!on) trailTo = undefined;
}
let trailTo;
function faceTrail() {               // الرفوف وراه وهو واقف للزبون، فبيلفّ لوحده لأول الخط
  if (!lining() || me.free || route.length || !near(SPOT.counter)) return;
  const q = places[nextWant()] && pathTo(places[nextWant()].x, places[nextWant()].y)[0]; if (q) lookAt({ x: q.x, h: 62, y: q.y }, 4);
  if (!save.lined) pop("امشي ورا الخط", "لحد الحاجة اللي طلبها");
}
let here = null;
function drawHere() {
  const s = units.find(u => me.x > u.x - 20 && me.x < u.x + UNIT.w + 20 && Math.abs(me.y - frontOf(u)) < 75 && Math.cos(me.yaw) * (u.flip ? 1 : -1) > .45) || null;
  if (s === here) return;
  here = s; $("here").hidden = !s; if (s) { $("here").textContent = s.name; $("here").style.background = ZONE[s.name].color; }
}
function frame(now) {
  const dt = Math.min(now - last, 250); last = now;
  if ((run || touring || tidying) && !paused && $("screen").hidden) {
    for (const t of timers) t.ms -= dt;
    const due = timers.filter(t => t.ms <= 0); timers = timers.filter(t => t.ms > 0); due.forEach(t => t.fn());
    moveKeeper(Math.min(dt, 50) / 1000);
    if (live) { left -= dt / 1000; drawPatience(); if (left <= 0) finish("late"); }
  }
  drawHere(); drawTrail(dt);
  if (!paused) Shop3D.frame(Math.min(dt, 50) / 1000, me);
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);

/* ---------- جولة التعريف بالمكان ---------- */
const tourSteps = () => { const side = (r, k) => { const s = units.filter(x => x.row === r)[k]; return { x: s.x + 132, h: 112, y: s.y + 55 }; }, rows = Object.values(ZONES).map(z => units.find(u => u.name in z.sections).row); return [
  { at: SPOT.counter, aim: AIM.sign, text: TOUR.hello }, { text: TOUR.game }, { text: TOUR.patience },
  { at: SPOT.counter, aim: { x: MID, h: 78, y: 170 }, text: TOUR.counter }, { at: SPOT.counter, aim: { x: MID, h: 232, y: 560 }, text: TOUR.zones },
  ...Object.values(ZONES).map((z, i) => { const r = rows[i]; return { at: r ? { x: MID, y: LANES.y[1 + Math.ceil(r / 2)] } : SPOT.counter, aim: side(r, r % 2 ? 4 : 0), to: side(r, r % 2 ? 0 : 4), zone: i, text: z.say }; }),
  { at: SPOT.pc, aim: AIM.pc, text: TOUR.pc }, { at: SPOT.store, aim: AIM.store, text: TOUR.store },
  ...(save.boxes.length ? [{ act: "box", at: SPOT.door, aim: AIM.door, text: TOUR.box }] : []),
  { text: document.body.classList.contains("touch") ? TOUR.walkTouch : TOUR.walkPc, walk: true },
  { map: true, text: TOUR.map }, { pick: "شوكولاتة", at: SPOT.counter, aim: side(0, 2), text: TOUR.quiz }, { end: true, text: TOUR.end },
]; };
const tourTexts = () => [...Object.values(TOUR), ...Object.values(ZONES).map(z => z.say)];
function startTour() {
  save.shelf["شوكولاتة"] = Math.max(1, save.shelf["شوكولاتة"] || 0);
  run = null; order = null; live = false; tidying = false; phase = "shop"; wake(); enterShop("tour"); loadVoices(tourTexts().map(text => ({ who: "الجولة", text }))); if (rot) pop("لفّ الموبايل", "اللعبة بالعرض"); $("face").innerHTML = who3d("keeper", "happy"); tourStep(0);
}
let told = 0;
function tourSay(text) {             // التسجيل ممكن يتأخر ثانية وهو بيتفك
  const id = VOICE[text]?.[0], n = ++told, from = performance.now(); hush(); (function wait() { if (n !== told || !touring) return; if (id && !clips[id]?.duration && performance.now() - from < 2500) return setTimeout(wait, 120); speak(id, text); })();
}
function tourStep(i) {
  const list = tourSteps(), s = list[i]; touring = { i, pick: s.pick, act: s.act, walk: s.walk, map: s.map }; timers = []; $("map").hidden = !s.map;
  if (s.at) { go(s.at, null, s.aim); me.slow = 4; if (s.to) goal = () => after(700, () => lookAt(s.to, .8)); }
  hintSection(s.pick ? [s.pick] : []); if (s.pick) { inBag = []; drawBag(); syncShelf(); }
  talk(fill(s.text), s.zone === undefined ? `جولة في ${save.shop}` : `الجناح ${s.zone + 1} من ${Object.keys(ZONES).length}`); tourSay(s.text);
  $("tourbar").innerHTML = s.end ? `<button class="big" data-t="end">يلا نفتح</button>` : `<button class="plain" data-t="end">عدّي الجولة</button>${i && !s.pick && !s.act ? `<button class="plain" data-t="back">ارجع</button>` : ""}${s.pick || s.act ? "" : `<button class="big" data-t="next">كمّل</button>`}`;
}
function endTour() {
  told++; hush(); const first = !save.guided, d = nextDay(); save.toured = save.guided = true; if (save.hand) { save.boxes.push(save.hand); save.hand = null; } store(); touring = null; inBag = []; jobs = []; hintSection();
  if (first) intro(d); else screens.home();
}

/* ---------- الشاشات ---------- */
let page = "";
function show(name, html) {
  page = name; $("screen").className = name; $("screen").innerHTML = html; $("screen").hidden = false; $("screen").scrollTop = 0; turnStage();
  const el = $("screen").querySelector(".pic");
  if (el) Shop3D.front(el, { shop: save.shop, awning: save.awning, decor: save.decor }); else if (name !== "pause") Shop3D.detach();
  if (!run && !tidying) $("game").hidden = true;
}
document.fonts?.load("40px Lalezar", "بقالة").then(() => Shop3D.frontSign($("newshop")?.value || save.shop));
const front = () => `<div class="pic"></div>`;
const top_ = title => `<div class="top"><button class="back" data-go="home" aria-label="ارجع"><svg viewBox="0 0 24 24"><path d="M8 4l8 8-8 8" fill="none" stroke="currentColor" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/></svg></button><h2>${title}</h2><span class="coin">${egp(save.money)}</span></div>`;
const field = (id, label, value, max, ph) => `<label for="${id}">${label}</label><input id="${id}" maxlength="${max}" value="${esc(value)}" placeholder="${ph}" autocomplete="off" enterkeyhint="done">`;

const screens = {
  welcome() {
    show("welcome", `${front()}<div class="box"><p class="lead">أهلًا بيك في الحارة. المحل جاهز، وناقصه صاحبه.</p>
      ${warnings()}<button class="big" data-go="askName">يلا نبدأ</button></div>`);
  },
  askName() {
    show("ask", `<div class="box"><div class="keeper">${who3d("keeper", "happy")}</div>
      <form data-form="name">${field("newname", "اسمك إيه؟", save.name, 14, "اكتب اسمك")}<p class="hint">الزباين هينادوك بيه.</p><p class="err" id="err"></p><button class="big">كمّل</button></form></div>`);
    $("newname").focus();
  },
  askShop() {
    show("ask", `${front()}<div class="box"><form data-form="shop">${field("newshop", `وعايز تسمّي البقالة إيه يا ${esc(save.name)}؟`, save.shop, 18, "اسم البقالة")}
      <div class="chips">${SHOP_NAMES.map(n => `<button type="button" data-go="suggest">${esc(fill(n).slice(0, 18))}</button>`).join("")}</div><p class="err" id="err"></p>
      <button class="big">علّق اليافطة</button></form></div>`);
  },
  home() {
    run = null; touring = null; tidying = false; live = false; hush(); Shop3D.guest(null);
    if (!save.name) return screens.welcome();
    if (!save.shop) return screens.askShop();
    if (save.run && !(save.run.drawer && save.run.queue.every(t => orders.some(o => o.text === t)))) save.run = null;
    const n = save.boxes.length, low = lowStock().length, next = nextDay(), r = save.run, lv = level(save.happy), to = LEVELS[lv + 1], from = LEVELS[lv].happy;
    show("home", `${front()}<div class="box">${warnings()}
      <div class="rank"><b>${LEVELS[lv].name}</b><div><i style="width:${to ? Math.round((save.happy - from) / (to.happy - from) * 100) : 100}%"></i></div><small>${to ? `فاضل ${to.happy - save.happy} زبون مبسوط وتبقى ${to.name}` : "أعلى مستوى في البلد"}</small></div>
      <div class="money"><span>في الدرج <b>${egp(save.money)}</b></span>${save.debt ? `<span>على النوتة <b>${egp(save.debt)}</b></span>` : ""}</div>
      ${r ? `<button class="big" data-go="resume">كمّل يوم ${r.day}<small>واقف عند زبون ${r.i + 1} من ${r.queue.length}</small></button>`
          : `<button class="big" data-go="day" data-day="${next}">افتح المحل<small>يوم ${next}: ${dayConf(next).title}</small></button>`}
      <div class="pair"><button class="plain tall" data-go="tidy">${icon.box}<span>رتّب المحل<small>${n ? `${n === 1 ? "كرتونة واحدة" : n > 10 ? n + " كرتونة" : n + " كراتين"} عند الباب` : "الرفوف والمخزن"}</small></span></button><button class="plain tall" data-go="pc">${icon.pc}<span>الكمبيوتر<small>${low ? `${low} أصناف بتخلص` : "اطلب بضاعة"}</small></span></button></div>
      <nav><button data-go="guide">${icon.map}الأقسام</button><button data-go="days">${icon.days}الأيام</button><button data-go="upgrades">${icon.up}التطويرات</button><button data-go="decorate">${icon.decor}الزينة</button><button data-go="settings">${icon.gear}الإعدادات</button></nav></div>`);
  },
  guide() { show("guide", `${top_("فين الحاجة؟")}<div class="finder">${zoneTabs()}<div class="guide">${guideHtml()}</div></div>`); },
  days(b) {
    const now = weekOf(nextDay()), w = clamp(+b?.dataset?.week || now, 1, now);
    show("days", `${top_(`الأسبوع ${w}`)}<div class="box">${now > 1 ? `<div class="pair"><button class="plain" data-go="days" data-week="${w - 1}" ${w < 2 ? "disabled" : ""}>اللي قبله</button><button class="plain" data-go="days" data-week="${w + 1}" ${w >= now ? "disabled" : ""}>اللي بعده</button></div>` : ""}
      ${Array.from({ length: WEEK }, (_, i) => (w - 1) * WEEK + i + 1).map(d => { const x = dayConf(d); return unlocked(d)
      ? `<button class="row" data-go="day" data-day="${d}"><b class="num">${d}</b><span><strong>${x.title}</strong><small>${save.best[d] ? `أحسن دخل: ${egp(save.best[d])}` : "لسه مالعبتوش"}</small></span>${save.stars[d] ? `<b class="ok" aria-label="خلص">✓</b>` : ""}</button>`
      : `<div class="row locked"><b class="num">${d}</b><span><strong>${x.title}</strong><small>خلّص يوم ${d - 1} الأول</small></span>${icon.lock}</div>`; }).join("")}</div>`);
  },
  upgrades() {
    show("upgrades", `${top_("التطويرات")}<div class="box">${Object.entries(UPGRADES).map(([n, x]) => { const have = up(n), cost = x.prices[have], can = save.money >= cost;
      return `<div class="row"><span><strong>${n}</strong><small>${x.text[Math.min(have, x.text.length - 1)]}</small><i class="pips">${x.prices.map((_, i) => `<i class="${i < have ? "on" : ""}"></i>`).join("")}</i></span>
        <button class="buy" data-go="upgrade" data-n="${n}" ${cost && can ? "" : "disabled"}>${cost ? can ? egp(cost) : `ناقصك ${cost - save.money}` : "كامل"}</button></div>`; }).join("")}</div>`);
  },
  decorate() {
    show("decorate", `${top_("زينة المحل")}${front()}<div class="box"><div class="colors" role="group" aria-label="لون التندة"><span>لون التندة</span>${Object.entries(AWNINGS).map(([n, c]) => `<button data-go="awning" data-n="${n}" aria-label="${n}" aria-pressed="${n === save.awning}" style="background:${c}"></button>`).join("")}</div>
      <div class="goods">${Object.entries(DECOR).map(([n, x]) => { const have = save.decor.includes(n), can = save.money >= x.price;
        return `<button data-go="buy" data-n="${n}" ${have || !can ? "disabled" : ""} class="${have ? "have" : ""}">${Shop3D.img("d:" + n)}<strong>${n}</strong><small>${have ? "عندك" : can ? egp(x.price) : `ناقصك ${egp(x.price - save.money)}`}</small></button>`; }).join("")}</div></div>`);
  },
  // موقع الجملة على شاشة الكمبيوتر
  pc(b) {
    if (b?.dataset?.tab) tab = b.dataset.tab;
    const low = lowStock(), list = tab === LOW ? low : SECTIONS[tab], room = DOOR_MAX - save.boxes.length - sum(Object.values(cart)), cost = sum(Object.entries(cart).map(([p, n]) => n * boxCost(p)));
    show("pc", `<div class="monitor"><div class="chrome"><button data-go="leavePc" aria-label="اقفل الكمبيوتر">✕</button><span>elgomla.shop</span></div>
      <div class="site"><h2>موقع الجملة</h2><span class="coin">${egp(save.money)}</span></div>
      <div class="tabs">${[...(low.length ? [LOW] : []), ...Object.keys(SECTIONS)].map(s => `<button data-go="pc" data-tab="${s}" aria-pressed="${s === tab}">${s}</button>`).join("")}</div>
      <div class="list">${list.length ? "" : "<p>مفيش أصناف ناقصة.</p>"}${list.map(p => { const n = cart[p] || 0, own = save.shelf[p], bx = inBoxes(p);
        return `<div class="item">${boxPic(p)}<div><strong>${p}${PRODUCTS[p].brand ? ` <em>${PRODUCTS[p].brand}</em>` : ""}</strong><small>${own === undefined && !bx ? "صنف جديد" : `على الرف ${own || 0}${bx ? `، وفي الكراتين ${bx}` : ""}`}</small><small>كرتونة ${BOX_COUNT} بـ <b>${boxCost(p)}</b>، وتبيع بـ ${PRODUCTS[p].price * BOX_COUNT}</small></div>
          <div class="qty"><button data-go="less" data-p="${p}" ${n ? "" : "disabled"} aria-label="شيل كرتونة ${p}">−</button><b>${n}</b><button data-go="more" data-p="${p}" ${room > 0 && cost + boxCost(p) <= save.money ? "" : "disabled"} aria-label="زوّد كرتونة ${p}">+</button></div></div>`; }).join("")}</div>
      <div class="cart"><p>${room <= 0 ? "المكان عند الباب اتملى. رصّ اللي وصل الأول." : `الباب يشيل ${room} كراتين كمان.`}</p>
        <div class="pair"><button class="plain" data-go="whole" ${list.length && room > 0 ? "" : "disabled"}>كرتونة من كل صنف</button><button class="big" data-go="buyCart" ${cost ? "" : "disabled"}>${cost ? `اطلب بـ ${cost}` : "السلة فاضية"}</button></div></div></div>`);
    $("screen").querySelector(".tabs [aria-pressed=true]")?.scrollIntoView({ block: "nearest", inline: "center" });
  },
  arrived_() {
    show("van", `<div class="box mid split"><div class="crates">${save.boxes.slice(0, 9).map(b => boxPic(b[0])).join("")}</div><div><h1>العربية وصلت!</h1><p class="lead">${save.boxes.length} كراتين نزلت قدام الباب. رصّها على الرفوف عشان تتباع.</p>
      <button class="big" data-go="tidy">يلا نرصّ</button><button class="plain" data-go="pc">اطلب تاني</button><button class="plain" data-go="home">ارجع للمحل</button></div></div>`);
  },
  settings() {
    const sw = (key, on, title, sub) => `<button class="row" role="switch" aria-checked="${on}" data-go="toggle" data-key="${key}"><span><strong>${title}</strong><small>${sub}</small></span><i class="switch"></i></button>`;
    show("settings", `${top_("الإعدادات")}<div class="box">${sw("muted", !save.muted, "الصوت", "كل أصوات اللعبة")}
      ${sw("novoice", !save.novoice, "كلام الزباين", "الزبون بيقول طلبه بصوته")}
      ${sw("flip", save.flip, "اعكس اتجاه النظر", "لو عايز السحب يبقى بالعكس")}
      ${sw("calm", save.calm, "زباين هادية", "وقت أطول مع كل زبون")}
      <button class="row" data-go="rename"><span><strong>اسمك واسم البقالة</strong><small>${esc(save.name)}، ${esc(save.shop)}</small></span></button>
      <button class="row" data-go="tour"><span><strong>جولة في السوبر ماركت</strong><small>أماكن الأقسام كلها</small></span></button>
      <button class="row" data-go="help"><span><strong>إزاي تلعب</strong><small>القواعد وزراير الكمبيوتر</small></span></button>
      <button class="row danger" data-go="wipe"><span><strong>ابدأ من الأول</strong><small>بيمسح الفلوس والأيام والتطويرات والأسماء</small></span></button></div>`);
  },
  rename() {
    show("rename", `${top_("الأسماء")}<div class="box"><form data-form="rename">${field("newname", "اسمك", save.name, 14, "اكتب اسمك")}${field("newshop", "اسم البقالة", save.shop, 18, "اسم البقالة")}<p class="err" id="err"></p><button class="big">احفظ</button></form></div>`);
  },
  help() { show("help", `${top_("إزاي تلعب")}<div class="box">${pcKeys()}${rules()}<button class="big" data-go="home">فهمت</button></div>`); },
  finale() {
    show("finale", `${front()}<div class="box"><h1>الأسبوع خلص!</h1><p class="lead">بقى كل الحارة بتقول: روحوا عند ${esc(save.name)}، ${esc(save.shop)}.</p>
      <div class="money"><span>زباين مبسوطة <b>${save.happy}</b></span><span>في الدرج <b>${egp(save.money)}</b></span></div>
      <p>والأسبوع الجاي أصعب: كل أنواع الطلبات مع بعض، وزباين أكتر.</p><button class="big" data-go="day" data-day="${WEEK + 1}">ابدأ الأسبوع التاني</button><button class="plain" data-go="home">ارجع للمحل</button></div>`);
  },
};
const LOW = "اللي بيخلص"; let tab = "حاجة ساقعة", cart = {};
const icon = {
  map: `<svg viewBox="0 0 32 32"><path d="M16 2a10 10 0 0 1 10 10c0 7-10 18-10 18S6 19 6 12A10 10 0 0 1 16 2z" fill="#ff5a4a"/><circle cx="16" cy="12" r="4.5" fill="#fff"/></svg>`,
  box: `<svg viewBox="0 0 32 32"><path d="M3 10l13-6 13 6v14l-13 6-13-6z" fill="#c79a63"/><path d="M3 10l13 6 13-6M16 16v14" stroke="#8a5a2a" stroke-width="2" fill="none"/><path d="M9 7l13 6v5" stroke="#f3e0b4" stroke-width="3" fill="none"/></svg>`,
  pc: `<svg viewBox="0 0 32 32"><path d="M2 5h28v18H2z" fill="#2b343a"/><path d="M5 8h22v12H5z" fill="#57c7f5"/><path d="M12 23h8l2 5H10z" fill="#9fb0b8"/></svg>`,
  days: `<svg viewBox="0 0 32 32"><path d="M4 7h24v21H4z" fill="#fff"/><path d="M4 7h24v7H4z" fill="#ff5a4a"/><path d="M10 3v7M22 3v7" stroke="#ffd23a" stroke-width="3.5" stroke-linecap="round"/><path d="M9 19h4M15 19h4M21 19h3M9 24h4M15 24h4" stroke="#12807c" stroke-width="3"/></svg>`,
  decor: `<svg viewBox="0 0 32 32"><path d="M17 15L27 4" stroke="#d6a566" stroke-width="4.5" stroke-linecap="round"/><path d="M19 13q5 5 0 10-6 6-15 4 4-3 4-8 1-8 11-6z" fill="#ffd23a"/></svg>`,
  up: `<svg viewBox="0 0 32 32"><path d="M5 27h6V17H5zM13 27h6V11h-6z" fill="#8fd35a"/><path d="M21 27h6V5h-6z" fill="#ffd23a"/></svg>`,
  gear: `<svg viewBox="0 0 32 32"><path d="M16 3v26M3 16h26M7 7l18 18M25 7L7 25" stroke="#d5efed" stroke-width="5"/><circle cx="16" cy="16" r="9" fill="#d5efed"/><circle cx="16" cy="16" r="4" fill="#0c5553"/></svg>`,
  lock: `<svg class="lock" viewBox="0 0 24 24"><path d="M7 11V8q0-5 5-5t5 5v3" fill="none" stroke="#9cc9c6" stroke-width="2.5"/><rect x="4" y="11" width="16" height="11" rx="2" fill="#9cc9c6"/></svg>`,
};
const warnings = () => problems.length ? `<div class="warn">في غلط في content.js، والطلبات دي اتشالت: ${esc(problems.join(" / "))}</div>` : "";
const pcKeys = () => `<div class="keys">${[["W A S D", "امشي"], ["← →", "لفّ"], ["ماوس", "اسحب وبصّ"], ["F", "هات اللي قدامك"], ["مسافة", "اتفضل أو كمّل"], ["R", "بصّ وراك"], ["M", "الخريطة"], ["P", "وقّف"], ["1 - 8", "فلوس الباقي"], ["0", "رجّع آخر حتة"], ["N", "مافيش فكة"], ["↑ ↓", "حطّ وشيل من الميزان"], ["Enter", "خد الباقي"]].map(([k, t]) => `<span><kbd>${k}</kbd>${t}</span>`).join("")}</div>`;
const rules = () => `<ul class="how"><li>${pic("شاي")}<span>اسحب عشان تبصّ، والعصاية للمشي. المس أي حاجة على الرف تروح تجيبها، والمسها في الكيس ترجع.</span></li>
  <li><b class="num">!</b><span>طلب غلط أو صبر خلص: الزبون بيمشي من غير ما يدفع.</span></li>
  <li>${pic("شوكولاتة")}<span>لما تخلص دوس "اتفضل" وحاسب الزبون. السرعة ليها بقشيش.</span></li>
  <li>${Shop3D.img("s:scale")}<span>الخضار والفاكهة بالكيلو: سلّم الكيس، وبعدين حطّ على الميزان لحد ما يوصل الوزن المطلوب.</span></li>
  <li><i class="coinpic">${money("gum")}</i><span>إديله الباقي من الدرج. لو الفكة خلصت قول "مافيش فكة"، وكمّل الباقي لبان.</span></li>
  <li>${Shop3D.img("d:قطة")}<span>الفلوس بتطوّر بيها المحل وتزوّقه. واللي على النوتة بيتسدد اليوم اللي بعده.</span></li></ul>`;

function intro(day) {
  const d = dayConf(day), few = expected(day);
  show("intro", `<div class="box mid split"><div>
    <h1>يوم ${day}: ${d.title}</h1><p class="lead">${d.tip}</p>${save.stars[1] ? `<p>${d.customers} زباين النهارده.</p>` : rules()}
    ${few < d.customers ? `<p class="warn">البضاعة اللي على الرفوف تكفي ${few} زباين بس${few < 4 ? "، والمورّد هيسلّفك شوية حاجات" : ""}. اطلب من الكمبيوتر ورصّ عشان ييجي أكتر.</p>` : ""}
    ${save.run ? `<p class="warn">لو بدأت دلوقتي، يوم ${save.run.day} اللي واقف في نصه هيتلغي.</p>` : ""}
    </div><div><div class="trio">${shuffle(Object.keys(CUSTOMERS)).slice(0, 3).map(w => who3d(w, "happy")).join("")}</div><button class="big" data-go="start" data-day="${day}">افتح المحل</button><button class="plain" data-go="home">ارجع</button></div></div>`);
}
function endScreen() {
  const r = run, day = r.day, low = lowStock(); run = null;
  show("end", `<div class="box mid split"><div><h1>${r.record ? "أحسن دخل ليك!" : `خلص يوم ${day}`}</h1>
    <p class="lead">رضّيت ${r.served} زباين من ${r.queue.length}.</p>
    <div class="sheet"><div><span>بيع</span><span>${egp(r.sales)}</span></div><div><span>بقشيش</span><span>${egp(r.tips)}</span></div>
    ${r.paid ? `<div><span>سيد سدّد النوتة القديمة</span><span>${egp(r.paid)}</span></div>` : ""}
    ${r.debt ? `<div class="later"><span>لسه على النوتة</span><span>${egp(r.debt)}</span></div>` : ""}
    ${r.loss ? `<div class="later"><span>باقي زيادة راح</span><span>${egp(r.loss)}-</span></div>` : ""}
    ${r.prize ? `<div><span>بقيت ${LEVELS[r.level].name}! هدية</span><span>${egp(r.prize)}</span></div>` : ""}
    <div><span>دخل الدرج</span><span>${egp(r.total)}</span></div></div></div><div>
    ${low.length ? `<button class="plain tall" data-go="pcLow">${icon.pc}<span>${low.length} أصناف بتخلص<small>${low.slice(0, 3).join("، ")}${low.length > 3 ? "…" : ""}</small></span></button>` : ""}
    ${day !== WEEK ? `<button class="big" data-go="day" data-day="${day + 1}">يوم ${day + 1}</button>` : `<button class="big" data-go="finale">شوف نتيجة الأسبوع</button>`}
    <div class="pair"><button class="plain" data-go="day" data-day="${day}">عيد اليوم</button><button class="plain" data-go="upgrades">التطويرات</button></div><button class="plain" data-go="home">ارجع للمحل</button></div></div>`);
}
function pause() {
  if (!run || paused || phase === "done" && run.i >= run.queue.length) return;
  paused = true; hush();
  show("pause", `<div class="box mid"><h1>المحل واقف</h1><p class="lead">الزبون مستني، والصبر مش بينزل.</p>
    <button class="big" data-go="unpause">كمّل</button><button class="plain" data-go="mute">${save.muted ? "شغّل الصوت" : "اقفل الصوت"}</button>
    <button class="plain" data-go="home">اخرج للمحل</button></div>`);
}

/* ---------- اللمس ---------- */
$("screen").addEventListener("click", e => {
  const b = e.target.closest("[data-go]"); if (!b) return;
  const day = +b.dataset.day;
  if (screens[b.dataset.go]) return screens[b.dataset.go](b);
  ({ day: () => save.guided ? intro(day) : startTour(), guide: () => screens.guide(), start: () => startDay(day), resume: play, tour: startTour,
     upgrade() {
       const n = b.dataset.n, cost = UPGRADES[n].prices[up(n)]; if (!cost || save.money < cost) return;
       save.money -= cost; save.up[n] = up(n) + 1; store(); sound.right(); keepScroll(screens.upgrades);
     },
     tidy: startTidy, pcLow() { tab = LOW; screens.pc(); },
     leavePc() { cart = {}; if (tidying) { $("screen").hidden = true; Shop3D.attach($("view"), "shop"); tidyHelp(); } else screens.home(); },
     more() { const p = b.dataset.p; cart[p] = (cart[p] || 0) + 1; sound.pick(); keepScroll(screens.pc); },
     less() { const p = b.dataset.p; if (!--cart[p]) delete cart[p]; keepScroll(screens.pc); },
     whole() {
       let room = DOOR_MAX - save.boxes.length - sum(Object.values(cart)), cash = save.money - sum(Object.entries(cart).map(([p, n]) => n * boxCost(p)));
       for (const p of tab === LOW ? lowStock() : SECTIONS[tab]) if (room > 0 && boxCost(p) <= cash) { cart[p] = (cart[p] || 0) + 1; room--; cash -= boxCost(p); }
       sound.pick(); keepScroll(screens.pc);
     },
     buyCart() {
       const cost = sum(Object.entries(cart).map(([p, n]) => n * boxCost(p))); if (!cost || cost > save.money) return;
       save.money -= cost; for (const p in cart) for (let i = 0; i < cart[p]; i++) save.boxes.push([p, BOX_COUNT]); cart = {}; if (tab === LOW) tab = Object.keys(SECTIONS)[0]; store(); sound.cash(); screens.arrived_();
     },
     suggest() { $("newshop").value = b.textContent; Shop3D.frontSign(b.textContent); },
     awning() { save.awning = b.dataset.n; store(); keepScroll(screens.decorate); },
     buy() {
       const n = b.dataset.n; if (save.decor.includes(n) || save.money < DECOR[n].price) return;
       save.money -= DECOR[n].price; save.decor.push(n); store(); sound.right(); keepScroll(screens.decorate);
     },
     toggle() { const k = b.dataset.key; save[k] = !save[k]; store(); keepScroll(screens.settings); if (k === "muted") sound.right(); },
     wipe() {
       if (!b.dataset.sure) { b.dataset.sure = 1; b.querySelector("strong").textContent = "متأكد؟ المس تاني عشان تمسح"; return; }
       Object.assign(save, fresh()); store(); screens.home();
     },
     unpause() { paused = false; $("screen").hidden = true; turnStage(); Shop3D.attach($("view"), "shop"); },
     mute() { save.muted = !save.muted; store(); b.textContent = save.muted ? "شغّل الصوت" : "اقفل الصوت"; if (!save.muted) sound.right(); } })[b.dataset.go]();
});
const scrolls = () => [$("screen"), ...$("screen").querySelectorAll(".box,.list,.tabs")], keepScroll = fn => { const y = scrolls().map(e => e.scrollTop); fn(); scrolls().forEach((e, i) => { if (y[i]) e.scrollTop = y[i]; }); };
$("screen").addEventListener("input", e => { if (e.target.id === "newshop") Shop3D.frontSign(e.target.value); });
$("screen").addEventListener("submit", e => {
  e.preventDefault();
  const get = id => $(id)?.value.trim().replace(/\s+/g, " "), name = get("newname"), shop = get("newshop");
  if (name === "" || shop === "") { $("err").textContent = name === "" ? "اكتب اسمك الأول." : "اكتب اسم للبقالة الأول."; return; }
  if (name) save.name = name; if (shop) save.shop = shop;
  store(); document.activeElement?.blur();
  const f = e.target.dataset.form;
  if (f === "shop" && !save.guided) startTour(); else screens[{ name: "askShop", shop: "home", rename: "settings" }[f]]();
});
$("items").addEventListener("click", e => { const b = e.target.closest("[data-p]"); if (b) drop(b.dataset.p); });
// الموبايل لو ماسكه بالطول، اللعبة بتترسم نايمة بالعرض، فاللمسة لازم تتلف معاها
let rot = false; const turned = (x, y) => rot ? { x: y, y: -x } : { x, y };
function turnStage() {
  rot = innerHeight > innerWidth && matchMedia("(pointer:coarse)").matches && !($("screen").hidden === false && (!save.shop || $("screen").querySelector("input")));
  document.body.classList.toggle("rot", rot); Shop3D.fit();
}
const hitAt = e => { const r = $("view").getBoundingClientRect(), p = turned(e.clientX - (rot ? r.right : r.left), e.clientY - r.top); return Shop3D.pick(p.x, p.y); };
const canWalk = () => !paused && (run && phase === "shop" || touring?.pick || touring?.walk || canStack()), canLook = () => !paused && (run && phase === "shop" || touring || tidying);
const ROW_AIM = s => standOff(s) === STAND ? 88 : 52;
const walkHere = h => { const s = h.unit || h.p && home[h.p]; jobs = []; marks(); drawBag(); go(s ? { x: s.x + UNIT.w / 2, y: frontOf(s) } : { x: h.x, y: h.y }, null, s ? { x: s.x + UNIT.w / 2, h: ROW_AIM(s), y: s.y + 55 } : null); };
// سحب = بصّ حواليك. لمسة = هات الحاجة أو امشي هنا.
let drag = null;
$("view").addEventListener("pointerdown", e => { if (drag || e.button || !canLook() || e.target.closest("#map,#till,button,#stick")) return; drag = { id: e.pointerId, x: e.clientX, y: e.clientY, far: 0 }; });
addEventListener("pointermove", e => {
  if (drag?.id !== e.pointerId) return; const { x: dx, y: dy } = turned(e.clientX - drag.x, e.clientY - drag.y); drag.far += Math.hypot(dx, dy); drag.x = e.clientX; drag.y = e.clientY; if (drag.far < 9) return;
  const k = save.flip ? -1 : 1; me.free = true; me.yaw -= dx * .0055 * k; me.pitch = clamp(me.pitch - dy * .0045 * k, -1.15, .6);   // يمين = بصّ يمين، فوق = بصّ فوق
});
const drop_ = tap => e => {
  if (drag?.id !== e.pointerId) return; const d = drag; drag = null; if (tap && d.far < 9 && canWalk()) tapAt(hitAt(e));
};
const tapAt = h => canStack() ? tapStock(h) : h.p ? want(h.p) : walkHere(h);
addEventListener("pointerup", drop_(true)); addEventListener("pointercancel", drop_(false));
// الميزان: المس القفص تحطّ، والمس الكفة تشيل
$("view").addEventListener("click", e => { if (phase !== "weigh" || !scale || e.target.closest("button,#map")) return; const h = hitAt(e).scale; if (h === "crate") weighOn(); else if (h === "pan") weighOff(); });
// عصاية المشي، وأسهم الكيبورد للي على كمبيوتر
const nub = $("stick").firstElementChild; let stickId = null;
const push = e => { const r = $("stick").getBoundingClientRect(), R = r.width / 2; let { x, y } = turned((e.clientX - r.left - R) / R, (e.clientY - r.top - R) / R); const d = Math.max(1, Math.hypot(x, y)); x /= d; y /= d; stick = { x, y }; nub.style.transform = `translate(${x * 30}px,${y * 30}px)`; };
const grab = () => { if (!canWalk()) return false; route = []; goal = null; jobs = []; marks(); drawBag(); me.free = true; return true; };
$("stick").addEventListener("pointerdown", e => { if (!grab()) return; stickId = e.pointerId; $("stick").setPointerCapture(e.pointerId); push(e); });
$("stick").addEventListener("pointermove", e => { if (e.pointerId === stickId) push(e); });
for (const t of ["pointerup", "pointercancel"]) $("stick").addEventListener(t, () => { stickId = null; stick = null; nub.style.transform = ""; });
/* ---------- الكمبيوتر: كيبورد وماوس ---------- */
const KEYS = { ArrowUp: [0, -1, 0], KeyW: [0, -1, 0], ArrowDown: [0, 1, 0], KeyS: [0, 1, 0], KeyA: [-1, 0, 0], KeyD: [1, 0, 0], ArrowLeft: [0, 0, 1], KeyQ: [0, 0, 1], ArrowRight: [0, 0, -1], KeyE: [0, 0, -1] }, held = new Set();
const keys = () => { const l = [...held].map(k => KEYS[k]), at = i => clamp(sum(l.map(k => k[i])), -1, 1); stick = at(0) || at(1) ? { x: at(0), y: at(1) } : null; spin = at(2); };
const press = sel => { const b = document.querySelector(sel); if (b && !b.disabled) b.click(); };
const touchy = on => document.body.classList.toggle("touch", on); touchy(matchMedia("(pointer:coarse)").matches);
addEventListener("pointerdown", e => touchy(e.pointerType !== "mouse"));
addEventListener("click", e => { if (e.detail && document.activeElement?.tagName === "BUTTON") document.activeElement.blur(); });   // عشان المسافة ماتدوسش آخر زرار تاني
addEventListener("keydown", e => {
  if (e.target.tagName === "INPUT" || e.ctrlKey || e.metaKey || e.altKey) return;
  const c = e.code, go_ = c === "Space" || c === "Enter" || c === "NumpadEnter", num = /^(?:Digit|Numpad)([0-9])$/.exec(c)?.[1];
  if (go_ && document.activeElement?.tagName === "BUTTON") return;      // اللي بيتنقّل بـTab
  if (!$("screen").hidden) { if (e.repeat) return; if (page === "pause" && (c === "Escape" || c === "KeyP")) press("#screen [data-go=unpause]"); else if (go_ && page !== "pc") { e.preventDefault(); press("#screen .big"); } return; }
  if ($("game").hidden) return;
  if (joke && phase === "joke") { if (num === "1" || num === "2") { e.preventDefault(); $("tourbar").children[num - 1]?.click(); } if (c !== "KeyP" && c !== "Escape") return; }
  const use = go_ || num || KEYS[c] || ["KeyF", "KeyM", "KeyR", "KeyP", "KeyN", "Escape", "Backspace", "Equal", "Minus", "NumpadAdd", "NumpadSubtract"].includes(c); if (!use) return;
  e.preventDefault(); if (e.repeat && phase !== "weigh") return; touchy(false);
  if (phase === "till" && run && !$("till").hidden) {
    if (go_) press("#done"); else if (c === "KeyN") press("#nochange"); else if (c === "Backspace" || num === "0") press("#till .tray div button:last-child");
    else if (num) press(`#till .drawer button:nth-child(${num})`); else if (c === "KeyP" || c === "Escape") pause(); return;
  }
  if (phase === "weigh" && run) { if (go_) weighDone(); else if (["ArrowUp", "KeyW", "Equal", "NumpadAdd"].includes(c)) weighOn(); else if (["ArrowDown", "KeyS", "Minus", "NumpadSubtract", "Backspace"].includes(c)) weighOff(); else if (c === "KeyP" || c === "Escape") pause(); return; }
  if (KEYS[c]) { const t = KEYS[c][2]; if (t ? !canLook() : !grab()) return; if (t) me.free = true; held.add(c); return keys(); }
  if (c === "KeyM") press("#mapbtn"); else if (c === "KeyR") press("#turn180");
  else if (c === "Escape" && !$("map").hidden && !touring?.map) $("map").hidden = true;
  else if (c === "Escape" || c === "KeyP") pause();
  else if (c === "KeyF") { if (canWalk() && $("map").hidden) tapAt(Shop3D.pick($("view").clientWidth / 2, $("view").clientHeight / 2)); }
  else if (go_) press(run ? "#give" : "#tourbar .big");
});
addEventListener("keyup", e => { if (held.delete(e.code)) keys(); }); addEventListener("blur", () => { held.clear(); stick = null; spin = 0; });
$("turn180").addEventListener("click", () => { if (!canLook()) return; lookAt({ x: me.x - Math.sin(me.yaw) * 200, h: 80, y: me.y - Math.cos(me.yaw) * 200 }); });
$("view").addEventListener("scroll", () => $("view").scrollTo(0, 0));
addEventListener("resize", turnStage);
$("give").addEventListener("click", () => {
  if (!live || phase !== "shop" || talking || paused || !(inBag.length || jobs.length) || jobs.includes(GIVE)) return;
  jobs.push(GIVE); if (jobs.length === 1) nextJob(); drawBag();
});
$("pause").addEventListener("click", pause);
document.addEventListener("visibilitychange", () => { if (document.hidden) pause(); });
$("mapbtn").addEventListener("click", () => { if (!paused && phase === "shop") $("map").hidden = !$("map").hidden; });
const toZone = (root, i) => { const g = root.querySelector(".guide"), s = g.children[i]; g.scrollTop = s.offsetTop - g.offsetTop; };
$("map").addEventListener("click", e => {
  const b = e.target.closest("button"); if (!b) return; if (b.dataset.z) return toZone($("map"), b.dataset.z);
  if (touring && !touring.pick && !touring.act && !touring.walk) return;
  const s = units[b.dataset.s], k = b.dataset.spot, p = b.dataset.p; $("map").hidden = true; jobs = []; marks();
  s ? walkHere({ unit: s }) : p ? go(places[p], null, slotAim(p)) : go(SPOT[k], k === "pc" && tidying ? () => screens.pc() : null, AIM[k] || guestAim());
});
// من شاشة الأقسام: المس أي حاجة، ويدخّلك المحل لحد عندها
$("screen").addEventListener("click", e => {
  const b = page === "guide" && e.target.closest("button"); if (!b) return; if (b.dataset.z) return toZone($("screen"), b.dataset.z);
  const s = units[b.dataset.s], p = b.dataset.p; if (!s && !p) return; startTidy(); s ? walkHere({ unit: s }) : go(places[p], null, slotAim(p));
});
$("till").addEventListener("click", e => {
  const b = e.target.closest("button"); if (!b || phase !== "till" || paused) return;
  if (b.id === "done") closeTill();
  else if (b.id === "nochange") noChange();
  else if (b.dataset.back) { till.given.splice(+b.dataset.back, 1); drawTill(); }
  else if (b.dataset.cash) {
    const c = b.dataset.cash === "gum" ? "gum" : +b.dataset.cash;
    if (c === "gum" && till.given.filter(x => x === "gum").length >= till.gum) return say("كل ده لبان؟ كفاية!");
    till.given.push(c); sound.pick(); drawTill();
  }
});
$("tourbar").addEventListener("click", e => {
  const k = e.target.closest("[data-joke]")?.dataset.joke; if (k) return answerJoke(+k);
  const t = e.target.closest("[data-t]")?.dataset.t; if (!t) return;
  ({ on: weighOn, off: weighOff, weighed: weighDone, next: () => tourStep(touring.i + 1), back: () => tourStep(touring.i - 1), end: endTour, all: stackAll, lift: () => go(SPOT.door, () => save.boxes.length && lift("door", save.boxes.at(-1)[0]), AIM.door), home: () => screens.home(), put: toShelf, pc: () => go(SPOT.pc, () => screens.pc(), AIM.pc), keep: () => go(SPOT.store, keepBox, AIM.store) })[t]();
});

$("bag").insertAdjacentHTML("afterbegin", BAG);
// الخط لازم يوصل قبل ما اليفط تترسم
Promise.race([document.fonts?.load("40px Lalezar", "بقالة"), new Promise(r => setTimeout(r, 2500))]).catch(() => {}).then(() => { buildShop(); screens.home(); });
}
