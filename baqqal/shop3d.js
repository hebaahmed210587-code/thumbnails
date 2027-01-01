/* المحل بالـ3D: المبنى والرفوف والتلاجات والمخزن والكاميرا. game.js بيقوله يعرض إيه، وهو بيرسم. */
let Shop3D;
{
const T = THREE, M = MODELS, P_ = PEOPLE, { cube, cyl, ball, ring, tubeTo, join, at, spin } = M;
const FOV = 32, EYE = 98, ROOF = 250;      // الواجهة بعدسة 32، وجوه المحل الكاميرا هي عين البقّال
const wx = (s, x) => s.flip ? s.x + 264 - x : s.x + x, wz = (s, z) => s.flip ? s.y + 110 - z : s.y + z;
const mesh = (parts, mat = M.plain()) => new T.Mesh(join(parts), mat);
const glass = (o = .16) => new T.MeshStandardMaterial({ color: "#e6f6fb", transparent: true, opacity: o, roughness: .05, metalness: .1, envMapIntensity: 1.8, depthWrite: false, side: T.DoubleSide });
const flat = (tex, o = {}) => new T.MeshBasicMaterial({ map: tex, toneMapped: false, ...o });
let W, units, slots = [], hits = [], renderer, inside, outside, cam, host = null, mode = "", keeper, guest = null, arrows = [], flying = [], carryBox = null, clock = 0, state = null, builtFront = "";
const unitOf = {}, boxesAt = [];

/* ---------- تجهيز ---------- */
function envFor(r) {                 // إضاءة سوبر ماركت: صفوف كشافات في السقف
  const s = new T.Scene(); s.background = new T.Color("#8d9aa0"); const m = c => new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(5) });
  for (let i = -2; i < 3; i++) { const b = new T.Mesh(new T.BoxGeometry(1.2, .1, 12), m("#ffffff")); b.position.set(i * 4, 6, 0); s.add(b); }
  const f = new T.Mesh(new T.PlaneGeometry(40, 40), new T.MeshBasicMaterial({ color: "#a8957c" })); f.rotation.x = -Math.PI / 2; f.position.y = -4; s.add(f);
  return new T.PMREMGenerator(r).fromScene(s, .03).texture;
}
function lights(s, sun = 2.1) { s.add(new T.HemisphereLight("#ffffff", "#c9a987", 1.5)); const d = new T.DirectionalLight("#fff3dc", sun); d.position.set(-.45, 1, .75); s.add(d); }
function setup(r, w, h, ratio) { r.setPixelRatio(ratio); r.setSize(w, h, false); r.toneMapping = T.NeutralToneMapping; r.toneMappingExposure = 1; return r; }
function floorTex() {
  const c = M.canvas(256, 256), x = c.getContext("2d"); x.fillStyle = "#efe6d6"; x.fillRect(0, 0, 256, 256); x.fillStyle = "#e4d8c2"; x.fillRect(0, 0, 128, 128); x.fillRect(128, 128, 128, 128);
  x.strokeStyle = "#cdbfa6"; x.lineWidth = 3; x.strokeRect(0, 0, 128, 128); x.strokeRect(128, 128, 128, 128); x.fillStyle = "rgba(255,255,255,.25)"; for (const [a, b] of [[20, 20], [150, 150], [150, 20], [20, 150]]) { x.beginPath(); x.moveTo(a, b + 60); x.lineTo(a + 60, b); x.lineTo(a + 75, b); x.lineTo(a, b + 75); x.fill(); }
  const t = M.texture(c); t.wrapS = t.wrapT = T.RepeatWrapping; return t;
}
let blobTex; const blob = (w, d, o = .34) => {
  if (!blobTex) { const c = M.canvas(64, 64), x = c.getContext("2d"), g = x.createRadialGradient(32, 32, 6, 32, 32, 32); g.addColorStop(0, "rgba(50,28,20,1)"); g.addColorStop(.6, "rgba(50,28,20,.6)"); g.addColorStop(1, "rgba(50,28,20,0)"); x.fillStyle = g; x.fillRect(0, 0, 64, 64); blobTex = M.texture(c); }
  const m = new T.Mesh(new T.PlaneGeometry(w, d), new T.MeshBasicMaterial({ map: blobTex, transparent: true, opacity: o, depthWrite: false })); m.rotation.x = -Math.PI / 2; m.position.y = .3; return m;
};
function board(text, w, h, bg, fg = "#fff", border) {   // يافطة مكتوبة
  const c = M.canvas(512, Math.round(512 * h / w)), x = c.getContext("2d"); x.fillStyle = bg; x.fillRect(0, 0, 512, c.height);
  if (border) { x.strokeStyle = border; x.lineWidth = 12; x.strokeRect(8, 8, 496, c.height - 16); }
  M.word(x, text, 256, c.height * .54, 470, c.height * .74, fg); return new T.Mesh(new T.PlaneGeometry(w, h), flat(M.texture(c)));
}

/* ---------- وحدات العرض ---------- */
const CARD = "#f6f8f9";
// بيرجع مكان كل صنف من الستة: [س، ارتفاع، ع، ميل، نوع الرصّ]
const spots = (top, low) => i => [216 - 84 * (i % 3), ...(i < 3 ? top : low)];
const FIX = {
  shelf(c) {
    const wood = "#b97a3c", g = [cube(264, 124, 4, M.light(c, .72), 132, 62, 2), cube(5, 124, 60, wood, 2, 62, 30), cube(5, 124, 60, wood, 262, 62, 30), cube(264, 12, 110, wood, 132, 6, 55), cube(264, 2, 110, "#e9c48e", 132, 12.5, 55), cube(260, 4, 58, "#e9c48e", 132, 67, 31),
      cube(264, 13, 2, M.light(wood, .15), 132, 65, 61), cube(264, 13, 2, M.light(wood, .15), 132, 6.5, 111), cube(260, 3, 30, c, 132, 124, 16)];
    return { parts: g, slot: spots([69, 31, 0, "stand", 50], [13.6, 85, 0, "stand", 46]), tag: i => i < 3 ? [65, 62.4, -.55] : [7, 112.4, -.55], top: 126 };
  },
  fridge(c) {
    const st = "#dfe6ea", g = [cube(264, 134, 4, "#f4fafc", 132, 67, 2), cube(6, 134, 108, st, 3, 67, 54), cube(6, 134, 108, st, 261, 67, 54), cube(264, 12, 110, "#3d4a52", 132, 6, 55), cube(252, 2, 108, "#f7fbfd", 132, 12.5, 55), cube(252, 3, 58, "#eef5f8", 132, 67, 31), cube(264, 12, 60, st, 132, 130, 30),
      cube(252, 2, 3, "#9fe4ff", 132, 64.6, 59), ...[0, 88, 176, 264].map(x => cube(3.4, 128, 3.4, "#aeb9c0", Math.min(262, Math.max(2, x)), 70, 86, -.44)), ...[80, 168, 256].map(x => cube(2.4, 34, 3, "#5d6b74", x - 2, 62, 95, -.44))];
    const see = []; for (const x of [44, 132, 220]) { const d = new T.Mesh(new T.PlaneGeometry(84, 132), glass(.13)); d.position.set(x, 70, 86); d.rotation.x = -.44; d.renderOrder = 4; see.push(d); const s = new T.Mesh(new T.PlaneGeometry(7, 110), new T.MeshBasicMaterial({ color: "#fff", transparent: true, opacity: .2, depthWrite: false })); s.position.set(x - 24, 70, 87); s.rotation.set(-.44, 0, .16); s.renderOrder = 5; see.push(s); }
    return { parts: g, extra: see, slot: spots([69, 31, 0, "stand", 50], [13.6, 84, 0, "stand", 46]), tag: i => i < 3 ? [62, 62.4, -.55] : [7, 112.4, -.55], top: 136 };
  },
  freezer(c) {                       // فريزر آيس كريم: بيتفتح من فوق بإزاز بيتزحلق
    const w = "#ffffff", g = [cube(264, 54, 6, w, 132, 29, 3), cube(264, 48, 6, w, 132, 26, 107), cube(6, 52, 110, w, 3, 27, 55), cube(6, 52, 110, w, 261, 27, 55), cube(264, 5, 104, "#33424b", 132, 2.5, 55), cube(252, 2, 98, "#cfeefb", 132, 14, 55), cube(2, 32, 98, "#b9dcea", 90, 30, 55), cube(2, 32, 98, "#b9dcea", 174, 30, 55), cube(252, 32, 2, "#b9dcea", 132, 30, 56),
      cube(266, 4, 8, "#3d4a52", 132, 56, 4), cube(266, 4, 8, "#3d4a52", 132, 50, 107), cube(8, 4, 106, "#3d4a52", 3, 54, 55), cube(8, 4, 106, "#3d4a52", 261, 54, 55), cube(262, 15, 1, c, 132, 20, 110.6), cube(262, 3, 1.2, "#9fe4ff", 132, 32, 110.6), ...[0, 1, 2, 3, 4, 5, 6, 7].map(i => ball(2.2, "#ffffff", 20 + i * 32, 52, 7, [2.4, .6, 1], 0, 6)),
      cube(4, 62, 4, "#aeb9c0", 6, 86, 4), cube(4, 62, 4, "#aeb9c0", 258, 86, 4)];
    const lids = [0, 1].map(i => { const l = new T.Group(), p = new T.Mesh(new T.PlaneGeometry(130, 104), glass(.2)); p.rotation.x = -Math.PI / 2 + .04; p.renderOrder = 4; const s = new T.Mesh(new T.PlaneGeometry(10, 92), new T.MeshBasicMaterial({ color: "#fff", transparent: true, opacity: .3, depthWrite: false })); s.rotation.set(-Math.PI / 2 + .04, 0, .3); s.position.set(-30, .4, 0); s.renderOrder = 5; l.add(p, s, mesh([cube(130, 2, 3, "#7f8d96", 0, .5, 51, .04), cube(130, 2, 3, "#7f8d96", 0, 2, -51, .04), cube(3, 2, 104, "#7f8d96", 64, .6, 0, .04), cube(3, 2, 104, "#7f8d96", -64, .6, 0, .04), cube(4, 3, 26, "#d93a28", i ? -58 : 58, 3, 20)])); l.position.set(i ? 196 : 68, 57 + i * 2.5, 55); return l; });
    return { parts: g, extra: lids, lids, slot: spots([16, 32, -.95, "lean", 40], [16, 82, -.95, "lean", 40]), tag: i => i < 3 ? [64, 7, -.75] : [42, 112, -.45], top: 112, sign: 4 };
  },
  meat(c) {
    const st = "#dfe6ea", g = [cube(264, 74, 5, "#f4f8fa", 132, 37, 2.5), cube(264, 34, 110, "#f4f8fa", 132, 17, 55), cube(264, 8, 112, "#3d4a52", 132, 4, 55), cube(262, 14, 1.4, c, 132, 20, 110.6), cube(5, 60, 110, st, 2.5, 34, 55), cube(5, 60, 110, st, 261.5, 34, 55), cube(252, 2, 54, "#eafaff", 132, 52, 30, .24), cube(252, 2, 52, "#eafaff", 132, 37, 81, .24), cube(264, 4, 30, st, 132, 110, 14), cube(3, 40, 3, st, 4, 92, 4), cube(3, 40, 3, st, 260, 92, 4), cube(250, 1.6, 4, "#ffb3a8", 132, 107.5, 24)];
    for (let i = 0; i < 70; i++) { const a = (i * 47) % 250 + 7, b = (i * 31) % 96 + 8; g.push(cube(5, 3, 4, i % 2 ? "#ffffff" : "#d5f1fb", a, 59 - b * .21, b, i, i * 2, 0)); }
    const p = new T.Mesh(new T.PlaneGeometry(256, 40), glass(.16)); p.position.set(132, 56, 109); p.rotation.x = -.35; p.renderOrder = 4;
    return { parts: g, extra: [p], slot: spots([56, 32, -1.15, "lay", 48], [41, 82, -1.15, "lay", 46]), tag: i => i < 3 ? [64, 6, -.75] : [33, 112, -.5], top: 114, sign: 8 };
  },
  produce(c) {
    const wd = "#c98a4a", g = [cube(264, 92, 4, M.light(c, .7), 132, 46, 2), cube(264, 26, 104, "#8a5426", 132, 13, 55), cube(5, 60, 108, "#8a5426", 2.5, 30, 55), cube(5, 60, 108, "#8a5426", 261.5, 30, 55)];
    for (let i = 0; i < 6; i++) { const x = 216 - 84 * (i % 3), y = i < 3 ? 52 : 31, z = i < 3 ? 32 : 83; const k = [cube(81, 2, 48, wd, 0, 0, 0), cube(81, 9, 2, wd, 0, 4, 24), cube(81, 9, 2, M.dark(wd), 0, 4, -24), cube(2, 9, 48, M.dark(wd, .9), 40, 4, 0), cube(2, 9, 48, M.dark(wd, .9), -40, 4, 0), cube(78, 1, 45, "#5fae4a", 0, 1.4, 0)]; g.push(at(join(k), x, y, z, .36)); }
    return { parts: g, slot: spots([53, 32, .36, "heap", 42], [32, 83, .36, "heap", 42]), tag: i => i < 3 ? [45, 58, -.5] : [20, 110.5, -.5], top: 96 };
  },
};
const rnd = s => { let a = s; return () => (a = (a * 16807 + 11) % 2147483647) / 2147483647; };
function arrange(name, how, depth) {        // أماكن القطع في الخانة، اللي قدام الأول
  const [w, h, d] = M.size(name), out = [], r = rnd(M.hash(name) % 9999 + 1), q = new T.Quaternion(), e = new T.Euler(), v = new T.Vector3(), one = new T.Vector3(1, 1, 1);
  const put = (x, y, z, rx = 0, ry = 0, rz = 0, s = 1) => out.push(new T.Matrix4().compose(v.set(x, y, z), q.setFromEuler(e.set(rx, ry, rz)), one.setScalar(s)));
  if (how === "stand") {
    const s = Math.min(1, 47 / h), gap = w < 20 ? 1.2 : 2, nx = Math.max(1, Math.floor((80 + gap) / (w * s + gap))), ny = Math.max(1, Math.min(4, Math.floor(46 / (h * s + .3)))), nz = Math.max(1, Math.min(3, Math.floor((depth - 2) / (d * s + .8)))), px = Math.min(w * s * 1.2, 80 / nx);
    for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) put((i - (nx - 1) / 2) * px + (r() - .5), j * (h * s + .2), depth / 2 - 2 - d * s / 2 - k * (d * s + 1), 0, (r() - .5) * (M.loose(name) ? .5 : .1), 0, s);
  } else if (how === "lean") {       // أكياس آيس كريم مايلة ووشها لفوق
    const long = h > w, nx = Math.max(2, Math.floor(80 / (w + 1))), nz = 4;
    for (let k = 0; k < nz; k++) for (let i = 0; i < nx; i++) put((i - (nx - 1) / 2) * (80 / nx), 0 + (r() * 2), 17 - k * 9.5 + (long ? 0 : 3), 0, (r() - .5) * .12, (r() - .5) * .16, long ? .82 : .95);
  } else if (how === "lay") {
    const nx = Math.max(1, Math.floor(80 / (w + 1)) || 1), nz = Math.max(1, Math.floor(depth * 1.05 / (h + 1)) || 1), lie = M.loose(name);
    for (let j = 0; j < 4; j++) for (let k = 0; k < (lie ? 3 : nz); k++) for (let i = 0; i < nx; i++) lie ? put((i - (nx - 1) / 2) * (80 / nx), 14 - k * 14 + 0, j * 7, 1.1, (r() - .5) * .4, 0) : put((i - (nx - 1) / 2) * (80 / nx) + (r() - .5) * 2, -12 - (k - (nz - 1) / 2) * (h + 1), 1 + j * 5.2, 0, 0, (r() - .5) * .1);
  } else {
    const nx = Math.max(1, Math.floor(76 / (w * .92))), nz = Math.max(1, Math.floor(44 / (d * .9)));
    for (let j = 0; j < 3; j++) for (let k = 0; k < Math.max(1, nz - (j > 1 ? 1 : 0)); k++) for (let i = 0; i < Math.max(1, nx - j % 2); i++) put((i - (Math.max(1, nx - j % 2) - 1) / 2) * (76 / nx), 2 + j * h * .55, 20 - d * .42 - k * d * .92 - j * 2, (r() - .5) * .3, h > 24 ? (r() - .5) * .6 : (r() - .5) * 1.6, (r() - .5) * .3);
  }
  return out.slice(0, 30);
}
function drawTags(u) {               // بطايق السعر: الاسم والماركة والسعر
  const c = u.tagCanvas, x = c.getContext("2d"); x.clearRect(0, 0, 512, 384);
  u.s.items.forEach((p, i) => {
    const X = (i % 2) * 256, Y = Math.floor(i / 2) * 128, n = state.shelf[p], own = n !== undefined, next = state.next.includes(p), got = state.got.includes(p);
    x.fillStyle = next ? "#ffd23a" : got ? "#a9dfae" : !own ? "#b9c2c7" : n <= 0 ? "#ffc9c0" : "#ffffff"; x.beginPath(); x.roundRect(X + 2, Y + 2, 252, 84, 10); x.fill();
    const b = PRODUCTS[p].brand;
    if (own) { x.fillStyle = "#d93a28"; x.beginPath(); x.roundRect(X + 6, Y + 6, 60, 76, 8); x.fill(); M.word(x, n <= 0 ? "خلص" : String(PRODUCTS[p].price), X + 36, Y + 47, 52, 46, "#fff"); M.word(x, p, X + 160, Y + (b ? 32 : 48), 176, b ? 50 : 60, "#33202a"); if (b) M.word(x, b, X + 160, Y + 68, 176, 32, "#a62718"); }
    else { M.word(x, p, X + 128, Y + 32, 230, 44, "#4a555b"); M.word(x, "مش عندك", X + 128, Y + 68, 230, 30, "#4a555b"); }
  });
  u.tagTex.needsUpdate = true;
}
// ألوان أعلام بسيطة على يافطة القسم (من غير كتابة ولا رموز)
const FLAGS = { "من السعودية": ["#0b7a3b"], "من مصر": ["#ce1126", "#ffffff", "#15151c"], "من لبنان": ["#e0202a", "#ffffff", "#ffffff", "#e0202a"] };
function flagTex(l) { const c = M.canvas(96, 64), x = c.getContext("2d"); l.forEach((q, i) => { x.fillStyle = q; x.fillRect(0, i * 64 / l.length, 96, 64 / l.length + 1); }); x.strokeStyle = "#ffd23a"; x.lineWidth = 4; x.strokeRect(1, 1, 94, 62);
  if (l.length === 4) { x.fillStyle = "#0b7a3b"; for (const [y, w] of [[18, 7], [27, 11], [36, 15]]) { x.beginPath(); x.moveTo(48, y - 2); x.lineTo(48 + w, y + 10); x.lineTo(48 - w, y + 10); x.fill(); } x.fillRect(46, 44, 4, 5); }
  if (l.length === 1) { x.strokeStyle = "#ffffff"; x.beginPath(); x.moveTo(48, 52); x.lineTo(48, 26); x.stroke(); for (const d of [-1, 1]) for (const e of [-8, 0, 9]) { x.beginPath(); x.moveTo(48, 26); x.quadraticCurveTo(48 + d * 14, 16 + e * .6, 48 + d * 22, 26 + e); x.stroke(); } }
  return M.texture(c); }
function buildUnit(u) {
  const { s, g } = u, f = FIX[FIXTURES[s.name] || "shelf"](W.color(s)); u.f = f; u.built = true;
  g.add(mesh(f.parts)); if (f.extra) g.add(...f.extra);
  const sign = board(s.name, 150, 27, W.color(s), "#fff", "#ffd23a"); const fl = FLAGS[s.name]; if (fl) for (const x of [44, 220]) { const q = new T.Mesh(new T.PlaneGeometry(28, 19), flat(flagTex(fl))); q.position.set(x, f.top + 16, (f.sign || 20) + .5); g.add(q); } sign.position.set(132, f.top + 16, f.sign || 20); g.add(sign, mesh([cube(154, 29, 2, M.dark(W.color(s)), 132, f.top + 16, (f.sign || 20) - 1.6), ...[70, 194].map(x => cube(3, 14, 2, '#5b2a12', x, f.top + 1, (f.sign || 20) - 2))]));
  u.tagCanvas = M.canvas(512, 384); u.tagTex = M.texture(u.tagCanvas); const tm = flat(u.tagTex, { transparent: true });
  s.items.forEach((p, i) => {
    const [y, z, rx] = f.tag(i), geo = new T.PlaneGeometry(80, 27), uv = geo.attributes.uv, cx = i % 2, cy = Math.floor(i / 2);
    for (let k = 0; k < 4; k++) uv.setXY(k, (cx * 256 + uv.getX(k) * 256) / 512, 1 - (cy * 128 + (1 - uv.getY(k)) * 88) / 384);
    const t = new T.Mesh(geo, tm); t.position.set(216 - 84 * (i % 3), y, z + 1.4 + Math.sin(-rx) * 13); t.rotation.x = rx; t.renderOrder = 6; g.add(t);
  });
  s.items.forEach((p, i) => stockSlot(u, p, i)); drawTags(u);
}
async function stockSlot(u, p, i) {
  if (state.shelf[p] === undefined || slots[p]?.mesh) return;
  const sl = slots[p] = { mesh: null, n: 0 }, mat = await M.material(p), [x, y, z, tilt, how, depth] = u.f.slot(i), list = arrange(p, how, depth);
  const m = new T.InstancedMesh(M.geometry(p), mat, list.length); list.forEach((q, k) => m.setMatrixAt(k, q)); m.frustumCulled = false;
  const g = new T.Group(); g.position.set(x, y, z); g.rotation.x = how === "heap" ? tilt : tilt; g.add(m); u.g.add(g); sl.mesh = m; sl.max = list.length; refill(p);
}
function refill(p) { const s = slots[p], n = state.shelf[p] || 0; if (s?.mesh) s.mesh.count = n <= 0 ? 0 : Math.max(1, Math.round(Math.min(1, n / SHELF_MAX) * s.max)); }

/* ---------- المبنى ---------- */
function buildInside() {
  inside = new T.Scene(); inside.background = new T.Color("#0c5553"); inside.fog = null; lights(inside);
  const w = W.w, h = W.h, t = floorTex(); t.repeat.set(w / 110, h / 110);
  const fl = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshStandardMaterial({ map: t, roughness: .42, envMapIntensity: .35 })); fl.rotation.x = -Math.PI / 2; fl.position.set(w / 2, 0, h / 2); inside.add(fl);
  const wl = "#f3e3c3", teal = "#12807c", X = W.mid, parts = [cube(w, ROOF, 8, wl, w / 2, ROOF / 2, 36), cube(w, 8, 3, teal, w / 2, 196, 41), cube(w, 34, 2, teal, w / 2, 17, 41), cube(w, 4, 3, "#ffd23a", w / 2, 36, 41), ...[-4, w + 4].flatMap(x => [cube(8, ROOF, h, wl, x, ROOF / 2, h / 2), cube(10, 34, h, teal, x, 17, h / 2), cube(10, 4, h, "#ffd23a", x, 36, h / 2)]), cube(w, ROOF, 8, wl, w / 2, ROOF / 2, h + 4), cube(w, 34, 10, teal, w / 2, 17, h + 4), cube(w, 4, 10, "#ffd23a", w / 2, 36, h + 4)];
  // الباب الإزاز والشباك
  parts.push(cube(112, 150, 4, "#8a5426", X + 330, 75, 40), cube(48, 136, 3, "#a9dcea", X + 304, 70, 42), cube(48, 136, 3, "#a9dcea", X + 356, 70, 42), cube(4, 26, 5, "#ffd23a", X + 326, 70, 45), cube(4, 26, 5, "#ffd23a", X + 334, 70, 45));
  for (const x of [X + 560, X + 720]) parts.push(cube(124, 84, 4, "#8a5426", x, 96, 40), cube(114, 74, 3, "#a9dcea", x, 96, 42), cube(3, 74, 4, "#8a5426", x, 96, 43));
  // الكاونتر
  parts.push(cube(230, 46, 42, "#a9692d", X, 23, 226), cube(238, 5, 50, "#e9c48e", X, 48, 226), cube(226, 20, 1.4, teal, X, 24, 248), cube(226, 3, 1.6, "#ffd23a", X, 37, 248));
  // الكاشير: درج وشاشة وكيبورد
  parts.push(cube(48, 11, 34, "#4a555c", X + 78, 56, 226), cube(40, 6, 1, "#2b343a", X + 78, 56, 243.4), cube(34, 5, 15, "#dfe6ea", X + 78, 64, 234, .25), cube(4, 14, 4, "#4a555c", X + 78, 68, 216), cube(36, 24, 3, "#2b343a", X + 78, 82, 216, -.25), cube(31, 19, .6, "#57c7a0", X + 78, 82.4, 217.8, -.25));
  for (let i = 0; i < 10; i++) parts.push(cube(4, 2, 3.4, i % 4 ? "#ffffff" : "#d93a28", X + 66 + (i % 5) * 6, 67.6 - Math.floor(i / 5) * 1.2, 231 + Math.floor(i / 5) * 5, .25));
  // مكتب الكمبيوتر
  const D = W.pc.x; parts.push(cube(120, 5, 52, "#c98a4a", D, 42, 214), ...[-54, 54].map(x => cube(6, 42, 48, "#8a5426", D + x, 21, 214)), cube(54, 3, 18, "#e8eef1", D - 6, 46, 232), cube(9, 3, 13, "#e8eef1", D + 34, 46, 232), cube(20, 2, 14, "#4a555c", D - 6, 45.5, 208), cube(5, 12, 5, "#4a555c", D - 6, 51, 206), cube(66, 46, 5, "#2b343a", D - 6, 80, 206, -.18), cube(20, 38, 40, "#d5dde2", D + 44, 19, 214), ball(2, "#57c75e", D + 44, 32, 235, [1, 1, .4]));
  for (let r = 0; r < 3; r++) for (let k = 0; k < 9; k++) parts.push(cube(4.6, 1.4, 4, "#ffffff", D - 30 + k * 6, 48, 226.5 + r * 5.4));
  // المخزن: حيطان وأرفف حديد
  const S = W.store; parts.push(cube(6, 120, 214, "#d9c6a0", S.x2, 60, 148), cube(S.x2, 4, 200, "#a59a8c", S.x2 / 2, .4, 150), ...[26, S.x2 / 2, S.x2 - 22].flatMap((x, i) => (i === 1 ? [64] : [64, 118]).map(z => cube(5, 150, 5, "#2f6fb0", x, 75, z))));
  W.racks = [0, 1, 2].map(l => { const m = mesh([cube(S.x2 - 40, 4, 60, "#f08a1c", S.x2 / 2 + 2, 6 + l * 52, 91)]); inside.add(m); return m; });
  // طبلية الاستلام جنب الباب
  const P = W.pallet; for (let i = 0; i < 6; i++) parts.push(cube(216, 4, 13, "#d2a468", P.x, 9, 160 + i * 17)); for (const x of [-98, 0, 98]) parts.push(cube(12, 7, 100, "#a9753c", P.x + x, 3.5, 203));
  // السقف والكشافات
  const roof = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: "#e9e4da" })); roof.rotation.x = Math.PI / 2; roof.position.set(w / 2, ROOF, h / 2); inside.add(roof);
  const tubes = [], frame = []; for (let z = 150; z < h; z += 240) for (let x = 210; x < w; x += 370) { tubes.push(cube(150, 3, 22, "#ffffff", x, ROOF - 5, z)); frame.push(cube(160, 4, 32, "#c3ccd2", x, ROOF - 2, z)); }
  inside.add(new T.Mesh(join(tubes), new T.MeshBasicMaterial({ color: "#ffffff" }))); parts.push(...frame);
  const room = mesh(parts); inside.add(room); W.room = room;
  const say = (m, x, y, z, rx = 0) => { m.position.set(x, y, z); m.rotation.x = rx; inside.add(m); return m; };
  say(board("المخزن", 150, 30, "#2f6fb0", "#fff", "#ffd23a"), S.x2 / 2, 150, 44); say(board("استلام البضاعة", 150, 26, "#f08a1c"), P.x, 158, 43); say(board("موقع الجملة", 58, 38, "#1e6fd9", "#fff", "#ffd23a"), D - 6, 80.3, 209.2, -.18);
  W.sign = say(board(state.name || "بقالة", 250, 44, "#8d1d10", "#ffd23a", "#ffd23a"), X, 138, 43);
  for (const x of [X, D, P.x]) { const b = blob(x === X ? 290 : 200, 110); b.position.set(x, .4, 226); inside.add(b); }
  units = W.units.map(s => { const g = new T.Group(); g.position.set(wx(s, 0), 0, wz(s, 0)); if (s.flip) g.rotation.y = Math.PI; g.visible = false; const b = blob(330, 190, .42); b.position.set(132, .35, 62); g.add(b); inside.add(g); const u = { s, g, built: false }; unitOf[s.name] = u;
    s.items.forEach((p, i) => { const h = new T.Mesh(new T.BoxGeometry(84, i < 3 ? 62 : 58, 56), M.plain()); h.visible = false; h.position.set(wx(s, 216 - 84 * (i % 3)), i < 3 ? 88 : 30, wz(s, i < 3 ? 32 : 84)); h.userData = { p }; h.updateMatrixWorld(); hits.push(h); }); const k = new T.Mesh(new T.BoxGeometry(264, 126, 6), M.plain()); k.visible = false; k.position.set(s.x + 132, 63, wz(s, 3)); k.userData = { unit: s }; k.updateMatrixWorld(); hits.push(k); return u; });
  const hot = (x, y, z, a, b, c, data) => { const h = new T.Mesh(new T.BoxGeometry(a, b, c), M.plain()); h.visible = false; h.position.set(x, y, z); h.userData = data; h.updateMatrixWorld(); hits.push(h); };
  hot(D, 55, 214, 120, 110, 60, { pc: true }); hot(S.x2 / 2, 75, 110, S.x2, 150, 90, { store: true });
  keeper = P_.make(P_.KEEPER); keeper.userData.rate = 13.5; keeper.visible = false; keeper.userData.then = armsOnly; inside.add(keeper, cam);
  for (let i = 0; i < 4; i++) { const a = mesh([at(M.paint(new T.ConeGeometry(15, 24, 4), "#ffd23a"), 0, 0, 0, Math.PI), cube(9, 16, 9, "#ffd23a", 0, 18)]); a.visible = false; inside.add(a); arrows.push(a); }
}
const DECOR3D = {
  "لمبات": () => [0, 1, 2, 3, 4, 5, 6, 7, 8].map(i => [ball(4.4, ["#ffe23a", "#ff6a55", "#57c7f5", "#8fd35a"][i % 4], -120 + i * 30, 158 - Math.sin(i / 8 * Math.PI) * 14, 60), i < 8 ? tubeTo([-120 + i * 30, 162 - Math.sin(i / 8 * Math.PI) * 14, 60], [-90 + i * 30, 162 - Math.sin((i + 1) / 8 * Math.PI) * 14, 60], .5, "#33202a") : []]),
  "زرعة": () => [cyl(13, 9, 20, "#c8603a", -128, 10, 74), cyl(14, 14, 4, "#a84a28", -128, 20, 74), ...[0, 1, 2, 3, 4, 5, 6, 7].map(i => at(ball(6, i % 2 ? "#3d9a4b" : "#2a7536", 0, 0, 0, [.7, 2.8, .4]), -128 + Math.cos(i * .8) * 9, 40, 74 + Math.sin(i * .8) * 9, Math.sin(i * .8) * .5, 0, -Math.cos(i * .8) * .5))],
  "ميزان": () => [cube(26, 10, 20, "#d93a28", -66, 33, 80), cube(3, 10, 3, "#8f9aa1", -66, 42, 80), cyl(17, 13, 3, "#dfe6ea", -66, 48, 80), at(cyl(7, 7, 1, "#ffffff"), -66, 33, 90.4, Math.PI / 2)],
  "راديو": () => [cube(36, 22, 13, "#8a5426", 62, 39, 80), at(cyl(7, 7, 1, "#e9c48e"), 53, 38, 87, Math.PI / 2), cube(14, 6, 1, "#ffe9b0", 69, 43, 87), ball(2, "#ffd23a", 66, 34, 87), ball(2, "#ffd23a", 73, 34, 87), tubeTo([74, 50, 80], [84, 72, 80], .6, "#c3ccd2")],
  "فانوس": () => [cyl(1, 1, 16, "#8a5426", 0, 152, 76), at(M.paint(new T.ConeGeometry(11, 12, 6), "#c99a2a"), 0, 140, 76), cyl(9, 7, 20, "#ff6a3a", 0, 124, 76, 0, 0, 0, 6), ...[0, 1, 2, 3, 4, 5].map(i => cyl(.9, .9, 20, "#c99a2a", Math.cos(i * 1.047) * 9, 124, 76 + Math.sin(i * 1.047) * 9)), cyl(8, 10, 5, "#c99a2a", 0, 112, 76, 0, 0, 0, 6)],
  "قطة": () => [ball(10, "#e8a04a", 112, 11, 86, [.9, 1.15, 1]), ball(8, "#e8a04a", 112, 27, 90), at(M.paint(new T.ConeGeometry(3, 7, 4), "#c97a2a"), 107, 35, 90), at(M.paint(new T.ConeGeometry(3, 7, 4), "#c97a2a"), 117, 35, 90), ball(1.4, "#1c1c24", 109, 28, 97.4), ball(1.4, "#1c1c24", 115, 28, 97.4), ball(1.1, "#ff7d9c", 112, 25.5, 98), ball(5, "#fff3df", 112, 9, 94, [1, 1.3, .6]), tubeTo([120, 6, 82], [130, 22, 80], 2, "#c97a2a")],
  "تلاجة": () => [cube(42, 92, 34, "#c8141f", 150, 46, 74), cube(34, 70, 2, "#dff4fc", 150, 42, 92), cube(36, 12, 2, "#ffffff", 150, 84, 92), ...[0, 1, 2].flatMap(r => [cube(33, 1.4, 3, "#8fa4ae", 150, 14 + r * 22, 92.6), ...[0, 1, 2, 3].map(i => cyl(3.2, 3.2, 14, ["#ff7a14", "#16a04a", "#1746a8", "#f2d41a"][(i + r) % 4], 138.5 + i * 7.6, 22 + r * 22, 94))]), cube(2, 26, 3, "#ffffff", 169, 48, 93)],
};
function buildFront(o) {             // واجهة المحل من الشارع
  const key = JSON.stringify(o); if (key === builtFront) return; builtFront = key;
  outside = new T.Scene(); outside.background = new T.Color("#8fd3ea"); lights(outside, 2.6); outside.environment = inside.environment; outside.environmentIntensity = .7;
  const wl = "#e2b07a", p = [cube(900, 6, 260, "#b9ada0", 0, -3, 150), cube(900, 5, 500, "#6e6a70", 0, -9, 480), cube(900, 8, 8, "#8f867c", 0, -3, 282), cube(360, 330, 20, wl, 0, 165, 30), cube(190, 290, 24, "#d98a6a", -276, 145, 26), cube(190, 360, 24, "#c9a0a8", 276, 180, 26)];
  for (const [x, y, w] of [[-90, 262, 50], [0, 262, 50], [90, 262, 50], [-276, 210, 54], [-276, 90, 54], [276, 250, 54], [276, 110, 54]]) p.push(cube(w + 8, 66, 3, "#8a5426", x, y, 40), cube(w, 58, 3, "#57809a", x, y, 41), cube(w / 2 - 3, 58, 3, "#3d9a82", x - w / 2 - 6, y, 43, 0, .5), cube(w / 2 - 3, 58, 3, "#3d9a82", x + w / 2 + 6, y, 43, 0, -.5), cube(w + 16, 5, 12, "#f3e3c3", x, y - 36, 44));
  p.push(cube(300, 142, 4, "#8a5426", 0, 71, 41), cube(70, 130, 2, "#a9dcea", 0, 65, 43.6), cube(3, 130, 3, "#8a5426", 0, 65, 44), cube(3, 20, 4, "#ffd23a", -5, 64, 45), cube(3, 20, 4, "#ffd23a", 5, 64, 45));
  for (const s of [-1, 1]) p.push(cube(98, 92, 2, "#dff1f5", s * 92, 84, 43.4), cube(104, 34, 26, "#a9692d", s * 92, 14, 54), cube(108, 4, 30, "#e9c48e", s * 92, 29, 55));
  const c = AWNINGS[o.awning]; for (let i = 0; i < 12; i++) p.push(cube(25.5, 3, 62, i % 2 ? "#fff6e6" : c, -140 + i * 25.5, 158, 72, .42), cube(25.5, 15, 2, i % 2 ? "#fff6e6" : c, -140 + i * 25.5, 139, 100), at(M.paint(new T.CylinderGeometry(12.7, 12.7, 2, 12), i % 2 ? "#fff6e6" : c), -140 + i * 25.5, 132, 100, Math.PI / 2, 0, 0, [1, 1, .6]));
  p.push(cube(300, 54, 8, "#5b2a12", 0, 198, 46), cube(306, 5, 12, "#ffd23a", 0, 227, 46), cube(306, 5, 12, "#ffd23a", 0, 169, 46));
  outside.add(mesh(p)); for (const d of o.decor) outside.add(mesh(DECOR3D[d]().flat(3)));
  frontSign(o.shop); M.disposeOld?.();
  const k = P_.make(P_.KEEPER); k.position.set(0, 0, 92); k.scale.setScalar(.98); k.add(blob(60, 40, .5)); k.userData.setMood("happy"); outside.add(k); outside.userData.k = k;
  const show = [["بيبصي", -116, 31, 60], ["تيبسي", -84, 31, 58], ["زيت", -58, 31, 58], ["بسكوت", 62, 31, 60], ["شاي", 96, 31, 58], ["أولكير", 124, 31, 60]];
  show.forEach(async ([n, x, y, z]) => { const mat = await M.material(n), g = M.geometry(n), [w, h] = M.size(n), many = h < 24 ? 3 : 1; for (let j = 0; j < many; j++) for (const q of w < 20 ? [-8, 8] : [0]) { const b = new T.Mesh(g, mat); b.position.set(x + q, y + j * h, z); b.scale.setScalar(.85); outside.add(b); } });
}
function frontSign(text) {
  if (!outside) return; outside.userData.sign?.removeFromParent(); const s = board(text || "بقّال الحارة", 290, 50, "#5b2a12", "#ffd23a"); s.position.set(0, 198, 50.4); outside.add(s); outside.userData.sign = s;
}

/* ---------- صور صغيرة للمنتجات والوشوش ---------- */
const pics = {}, queue = []; let small, sScene, sCam, busy = false;
const img = (key, cls = "") => { if (!pics[key]) { if (pics[key] === undefined) { pics[key] = ""; queue.push(key); } work(); } return `<img class="t3 ${cls}" data-t="${esc3(key)}" alt="" draggable="false" ${pics[key] ? `src="${pics[key]}"` : ""}>`; };
const esc3 = s => s.replace(/"/g, "&quot;");
const show = key => { for (const e of document.querySelectorAll("img[data-t]")) if (e.dataset.t === key) e.src = pics[key]; };
async function work() {
  if (busy || !renderer) return; busy = true;
  if (!small) { small = setup(new T.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true }), 170, 170, 1); sScene = new T.Scene(); lights(sScene); sScene.environment = envFor(small); sScene.environmentIntensity = .8; sCam = new T.PerspectiveCamera(24, 1, 1, 2000); }
  while (queue.length) {
    const key = queue.shift(), [kind, a, b] = key.split(":"); let o;
    if (kind === "p") { o = new T.Mesh(M.geometry(a), await M.material(a)); o.rotation.y = -.42; }
    else if (kind === "b") { o = await M.crate(a); o.rotation.y = -.5; }
    else if (kind === "d") o = mesh(DECOR3D[a]().flat(3));
    else { await new Promise(q => P_.face(a === "keeper" ? P_.KEEPER : a, b || "ok", s => { pics[key] = s; q(); })); show(key); continue; }
    sScene.add(o); o.updateMatrixWorld(true); const bb = boxOf(o), c = bb.c, r = bb.r;
    { const d = r / Math.sin(12 * Math.PI / 180) * .93; sCam.position.set(c.x, c.y + d * .34, c.z + d * .94); sCam.lookAt(c); }
    small.render(sScene, sCam); pics[key] = small.domElement.toDataURL("image/webp", .9); sScene.remove(o);
    show(key);
    await new Promise(q => setTimeout(q, 0));
  }
  busy = false;
}
function boxOf(o) { const a = new T.Vector3(1e9, 1e9, 1e9), b = a.clone().negate(), v = new T.Vector3(); o.traverse(m => { if (!m.geometry || m.isInstancedMesh) return; const p = m.geometry.attributes.position; for (let i = 0; i < p.count; i += 2) { v.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld); a.min(v); b.max(v); } }); return { c: a.clone().add(b).multiplyScalar(.5), r: a.distanceTo(b) / 2 }; }

/* ---------- الكراتين في المحل ---------- */
let boxRun = 0;
async function setBoxes(atDoor, stored) {
  const run = ++boxRun, want = [...atDoor.map((n, i) => ({ n, i, where: "door" })), ...stored.map((n, i) => ({ n, i, where: "store" }))], made = [];
  for (const b of want) made.push(await M.crate(b.n)); if (run !== boxRun) return;
  for (const g of boxesAt) { g.removeFromParent(); hits = hits.filter(h => h.userData.g !== g); } boxesAt.length = 0;
  made.forEach((g, k) => { const { n, i, where } = want[k], S = W.store, P = W.pallet;
    if (where === "door") { const below = made.filter((_, j) => want[j].where === "door" && want[j].i < i && want[j].i % 3 === i % 3).reduce((a, q) => a + q.userData.H + 4, 0); g.position.set(P.x - 70 + (i % 3) * 70, 11 + below, 205); }
    else { const c = Math.floor((S.x2 - 44) / 5); g.position.set(24 + c / 2 + (i % 5) * c, 8 + Math.floor(i / 5) * 52, 92); g.scale.setScalar(Math.min(.95, c / (g.userData.W + 4), 46 / (g.userData.H + 5))); }
    inside.add(g); boxesAt.push(g); const h = new T.Mesh(new T.BoxGeometry(70, 50, 60), M.plain()); h.visible = false; h.position.set(g.position.x, g.position.y + 24, g.position.z); h.userData = { box: n, where, i, g }; h.updateMatrixWorld(); hits.push(h); });
}
async function carry(name) { carryBox?.removeFromParent(); carryBox = null; if (!name) return; const g = await M.crate(name); g.position.set(0, -50, -74); g.rotation.x = .12; g.scale.setScalar(.66); cam.add(g); carryBox = g; }
function openCarry() { if (carryBox && !carryBox.userData.open) { carryBox.userData.open = clock; carryBox.userData.goods.visible = true; } }
function flyTo(name, from, to, done) { M.material(name).then(mat => { const m = new T.Mesh(M.geometry(name), mat); inside.add(m); flying.push({ m, from, to, t: 0, done }); }); }
const slotPos = p => { const s = W.home[p], u = unitOf[s.name], i = s.items.indexOf(p), f = u.f ? u.f.slot(i) : [216 - 84 * (i % 3), 40, 60]; return new T.Vector3(wx(s, f[0]), f[1] + 12, wz(s, f[2])); };
const hands = () => new T.Vector3(0, -24, -44).applyMatrix4(cam.matrixWorld);

/* ---------- الواجهة ---------- */
const ray = new T.Raycaster(), ndc = new T.Vector2(), ground = new T.Vector3();
Shop3D = {
  img, slotPos,
  init(world) {
    W = world; state = { shelf: {}, next: [], got: [], name: "" };
    renderer = new T.WebGLRenderer({ antialias: true, powerPreference: "high-performance" }); renderer.domElement.id = "gl"; setup(renderer, 300, 300, Math.min(devicePixelRatio || 1, 2)); cam = new T.PerspectiveCamera(FOV, 1, 4, 4000);
    buildInside(); inside.environment = envFor(renderer); inside.environmentIntensity = .75; work();
  },
  attach(el, m) { if (host !== el || renderer.domElement.parentNode !== el) el.prepend(renderer.domElement); host = el; mode = m; this.fit(); },
  detach() { mode = ""; host = null; },
  fit() { if (!host) return; const w = host.clientWidth, h = host.clientHeight; if (!w || !h) return; renderer.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); },
  front(el, o) { buildFront(o); this.attach(el, "front"); }, frontSign,
  sync(shelf) { state.shelf = shelf; for (const u of units) if (u.built) { u.s.items.forEach((p, i) => { stockSlot(u, p, i); refill(p); }); drawTags(u); } },
  setName(n) { if (n === state.name) return; state.name = n; if (W.sign) { const s = board(n, 250, 44, "#8d1d10", "#ffd23a", "#ffd23a"); s.position.copy(W.sign.position); W.sign.removeFromParent(); inside.add(s); W.sign = s; } },
  marks(next, got) { const old = [...state.next, ...state.got]; state.next = next; state.got = got; for (const u of units) if (u.built && u.s.items.some(p => old.includes(p) || next.includes(p) || got.includes(p))) drawTags(u); },
  point(list) { arrows.forEach((a, i) => { a.visible = !!list[i]; if (list[i]) a.userData.at = list[i]; }); },
  setBoxes(a, b) { W.racks.forEach((m, i) => { m.visible = i < W.levels(); }); return setBoxes(a, b); }, carry, openCarry, flyTo, hands,
  took(p) { refill(p); flyTo(p, slotPos(p), hands()); const u = unitOf[W.home[p].name]; if (u.built) drawTags(u); },
  placed(p) { flyTo(p, hands(), slotPos(p), () => { refill(p); const u = unitOf[W.home[p].name]; if (u.built) drawTags(u); }); },
  guest(who) { if (guest) { const g = guest; guest = null; g.userData.leave = 1; leaving.push(g); } if (!who) return; guest = P_.make(who); guest.add(blob(50, 40, .5)); guest.position.set(W.mid + 320, 0, 74); guest.userData.to = [[W.mid + 150, 118], [W.mid, 180]]; inside.add(guest); },
  guestHead: () => (guest?.userData.height || 110) * .86,
  say(sec) { P_.say(guest, clock, sec); },
  guestMood(m, move) { guest?.userData.setMood(m); if (move && guest) guest.userData.move = { kind: move, t: 0 }; },
  pick(x, y) {
    ndc.set(x / host.clientWidth * 2 - 1, 1 - y / host.clientHeight * 2); ray.setFromCamera(ndc, cam); const h = ray.intersectObjects(hits, false)[0];
    const o = ray.ray, flat = Math.hypot(o.direction.x, o.direction.z), t = o.direction.y < -.03 ? Math.min(900 / flat, -o.origin.y / o.direction.y) : 350 / flat; ground.copy(o.direction).multiplyScalar(t).add(o.origin); return { ...(h ? h.object.userData : {}), x: ground.x, y: ground.z };
  },
  screen(v) { const p = v.clone().project(cam); return { x: (p.x + 1) / 2 * host.clientWidth, y: (1 - p.y) / 2 * host.clientHeight }; },
  frame(dt, me) {
    if (!host || !mode) return; clock += dt;
    cam.fov = mode === "front" ? FOV : 72; cam.updateProjectionMatrix();
    if (mode === "front") { const k = outside.userData.k; P_.animate(k, clock, false, false, clock % 9 < 5); const a = cam.aspect, d = Math.max(330 / 2 / (Math.tan(FOV / 2 * Math.PI / 180) * a), 270 / 2 / Math.tan(FOV / 2 * Math.PI / 180)); cam.position.set(Math.sin(clock * .25) * 26, 142, 70 + d); cam.lookAt(0, 146, 60); renderer.render(outside, cam); return; }
    // عين البقّال: المكان والاتجاه من game.js، وهزّة خفيفة مع المشي
    step += ((me.walking ? 1 : 0) - step) * Math.min(1, dt * 8); const bob = Math.sin(clock * 11) * 1.3 * step, fx = Math.sin(me.yaw), fz = Math.cos(me.yaw), c = Math.cos(me.pitch);
    cam.position.set(me.x - fz * Math.sin(clock * 5.5) * .8 * step, EYE + bob, me.y); cam.lookAt(cam.position.x + fx * c, cam.position.y + Math.sin(me.pitch), cam.position.z + fz * c); cam.updateMatrixWorld();
    const k = keeper; k.visible = !!carryBox && !!k.userData.ready; if (k.visible) { if (k.parent !== cam) cam.add(k); k.position.set(0, -112 + bob * .6, -16); k.rotation.y = Math.PI; P_.animate(k, clock, false, true); }
    if (carryBox) carryBox.position.y = -50 + bob * .6;
    for (const g of [guest, ...leaving]) if (g) {
      const to = g.userData.leave ? [[W.mid + 150, 110], [W.mid + 330, 60]][g.userData.leave - 1] : g.userData.to[0]; let walk = false;
      if (to) { const x = to[0] - g.position.x, z = to[1] - g.position.z, d = Math.hypot(x, z), s = (g.userData.leave ? 200 : 185) * dt; walk = true; g.rotation.y = Math.atan2(x, z); if (d <= s) { g.position.x = to[0]; g.position.z = to[1]; if (g.userData.leave) g.userData.leave++; else g.userData.to.shift(); } else { g.position.x += x / d * s; g.position.z += z / d * s; } }
      else if (g.userData.leave) { g.removeFromParent(); P_.dispose(g); leaving.splice(leaving.indexOf(g), 1); continue; } else g.rotation.y *= Math.max(0, 1 - dt * 10);
      P_.animate(g, clock, walk); const mv = g.userData.move; if (mv && !walk) { mv.t += dt; if (mv.kind === "hop") { g.position.y = Math.abs(Math.sin(mv.t * 9)) * 7 * Math.max(0, 1 - mv.t); } else g.position.x = W.mid + Math.sin(mv.t * 40) * 5 * Math.max(0, 1 - mv.t * 1.6); if (mv.t > 1) g.userData.move = null; }
    }
    for (const f of [...flying]) { f.t += dt / .36; const t = Math.min(1, f.t); f.m.position.lerpVectors(f.from, f.to, t); f.m.position.y += Math.sin(t * Math.PI) * 34; f.m.rotation.y = t * 3; if (t === 1) { f.m.removeFromParent(); flying.splice(flying.indexOf(f), 1); f.done?.(); } }
    if (carryBox?.userData.open) { const t = Math.min(1, (clock - carryBox.userData.open) / .4), l = carryBox.userData.lid; l.position.y = t * 40; l.rotation.z = t * 1.4; l.scale.setScalar(Math.max(.01, 1 - t)); l.visible = t < 1; }
    arrows.forEach((a, i) => { if (a.visible) { a.position.set(a.userData.at.x, (a.userData.at.h || 172) + Math.sin(clock * 6 + i) * 8, a.userData.at.y); a.rotation.y = clock * 2; } });
    let budget = 1; for (const u of units) {
      const x = u.s.x + 132 - me.x, z = u.s.y + 55 - me.y, d = Math.hypot(x, z); u.g.visible = d < 330 || x * fx + z * fz > d * .25; if (u.g.visible && !u.built && budget-- > 0) buildUnit(u);
      if (u.f?.lids && u.g.visible) { const near = d < 260; u.f.lids.forEach((l, i) => { const q = Math.min(1, dt * 6); l.position.z += ((near ? -6 : 55) - l.position.z) * q; l.rotation.x += ((near ? .9 : 0) - l.rotation.x) * q; l.position.y += ((near ? 92 : 57 + i * 2.5) - l.position.y) * q; }); } }
    renderer.render(inside, cam);
  },
};
// اللي بيبان من البقّال نفسه: دراعاته وإيديه بس
function armsOnly(k) {
  const g = k.userData.mesh.geometry, ix = g.index.array, sk = g.attributes.skinIndex.array, sw = g.attributes.skinWeight.array, arm = new Uint8Array(g.attributes.position.count), out = [];
  for (let v = 0; v < arm.length; v++) { let a = 0; for (let j = 0; j < 3; j++) if (sk[v * 4 + j] >= 3 && sk[v * 4 + j] <= 8) a += sw[v * 4 + j]; arm[v] = a > 170; }
  for (let i = 0; i < ix.length; i += 3) if (arm[ix[i]] && arm[ix[i + 1]] && arm[ix[i + 2]]) out.push(ix[i], ix[i + 1], ix[i + 2]); g.setIndex(out);
}
const leaving = []; let step = 0;
}
