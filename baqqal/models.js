/* مجسّمات الـ3D: تغليف المنتجات، الحاجات السايبة، والكراتين. الوحدة = وحدة خريطة المحل. */
let MODELS;
{
const T = THREE, ART = 256 / 264, WHITE = [.992, .5];
const geos = {}, mats = {}, glyphImgs = {};
const col = c => new T.Color(c);
const dark = (c, k = .78) => "#" + col(c).multiplyScalar(k).getHexString();
const light = (c, k = .35) => "#" + col(c).lerp(col("#ffffff"), k).getHexString();
const lum = c => { const x = parseInt(c.slice(1), 16); return ((x >> 16) * .3 + (x >> 8 & 255) * .59 + (x & 255) * .11) / 255; };
const hash = s => [...s].reduce((h, c) => (h * 31 + c.charCodeAt(0)) >>> 0, 7);

/* ---------- أدوات الهندسة ---------- */
// كل مجسّم قطعة واحدة: اللون في الرؤوس، والرسمة المطبوعة في خامة المنتج
function paint(g, c) {
  g = g.index ? g.toNonIndexed() : g; const n = g.attributes.position.count, a = new Float32Array(n * 3), uv = new Float32Array(n * 2), k = col(c);
  for (let i = 0; i < n; i++) { a.set([k.r, k.g, k.b], i * 3); uv.set(WHITE, i * 2); }
  g.setAttribute("color", new T.BufferAttribute(a, 3)); g.setAttribute("uv", new T.BufferAttribute(uv, 2)); return g;
}
function art(g) {                    // وش عليه الرسمة كاملة
  g = g.index ? g.toNonIndexed() : g; const uv = g.attributes.uv, n = uv.count;
  for (let i = 0; i < n; i++) uv.setX(i, uv.getX(i) * ART);
  g.setAttribute("color", new T.BufferAttribute(new Float32Array(n * 3).fill(1), 3)); return g;
}
const at = (g, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, s = 1) => {
  const m = new T.Matrix4().compose(new T.Vector3(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(rx, ry, rz)), Array.isArray(s) ? new T.Vector3(...s) : new T.Vector3(s, s, s)); return g.applyMatrix4(m);
};
const join = l => T.mergeGeometries(l.flat().map(g => g.index ? g.toNonIndexed() : g));
const cube = (w, h, d, c, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => at(paint(new T.BoxGeometry(w, h, d), c), x, y, z, rx, ry, rz);
const cyl = (r1, r2, h, c, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, seg = 14) => at(paint(new T.CylinderGeometry(r1, r2, h, seg), c), x, y, z, rx, ry, rz);
const ball = (r, c, x = 0, y = 0, z = 0, s = [1, 1, 1], rz = 0, seg = 12) => at(paint(new T.SphereGeometry(r, seg, Math.ceil(seg * .7)), c), x, y, z, 0, 0, rz, s);
const spin = (pts, c, x = 0, y = 0, z = 0, seg = 16) => at(paint(new T.LatheGeometry(pts.map(p => new T.Vector2(...p)), seg), c), x, y, z);
const ring = (r, t, c, x = 0, y = 0, z = 0, rx = Math.PI / 2, ry = 0, rz = 0, arc = Math.PI * 2) => at(paint(new T.TorusGeometry(r, t, 6, 16, arc), c), x, y, z, rx, ry, rz);
const tubeTo = (a, b, r, c) => { const d = new T.Vector3().subVectors(new T.Vector3(...b), new T.Vector3(...a)), g = paint(new T.CapsuleGeometry(r, d.length(), 3, 8), c);
  g.applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), d.clone().normalize())); return g.translate((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2); };
// ليبل ملفوف حوالين إزازة أو علبة: الرسمة على نصّين، نص قدام ونص ورا
function wrap(r1, r2, y1, y2, seg = 9) {
  const pos = [], nor = [], uv = [], idx = [];
  for (let h = 0; h < 2; h++) { const b = pos.length / 3; for (let i = 0; i <= seg; i++) { const t = h * Math.PI - Math.PI / 2 + i / seg * Math.PI, s = Math.sin(t), c = Math.cos(t);
    pos.push(s * r1, y1, c * r1, s * r2, y2, c * r2); nor.push(s, 0, c, s, 0, c); uv.push(i / seg, 0, i / seg, 1); if (i < seg) { const k = b + i * 2; idx.push(k, k + 2, k + 1, k + 1, k + 2, k + 3); } } }
  const g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(pos, 3)); g.setAttribute("normal", new T.Float32BufferAttribute(nor, 3)); g.setAttribute("uv", new T.Float32BufferAttribute(uv, 2)); g.setIndex(idx); return art(g);
}
function carton(w, h, d, c, top = c) {   // علبة كرتون: الرسمة قدام وورا
  const f = at(art(new T.PlaneGeometry(w, h)), 0, h / 2, d / 2 + .06), b = at(art(new T.PlaneGeometry(w, h)), 0, h / 2, -d / 2 - .06, 0, Math.PI);
  return [cube(w, h, d, dark(c, .86), 0, h / 2), cube(w, .3, d, light(top, .15), 0, h), f, b];
}
// كيس منفوخ باللحامين فوق وتحت، وتجعيد طالع من اللحام
function pillow(w, h, d, side) {
  const N = 10, M = 14, out = [];
  for (const s of [1, -1]) {
    const g = new T.PlaneGeometry(w, h, side ? M : N, side ? N : M), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i) / w * 2, y = p.getY(i) / h * 2, a = side ? y : x, b = side ? x : y, ax = Math.abs(a), ay = Math.abs(b), seal = ay > .9;
      const k = seal ? 0 : Math.pow(1 - Math.pow(ax, 2.6), .55) * Math.pow(1 - Math.pow(ay / .92, 5), .55) * (side ? 1 : 1 - .1 * b), near = Math.max(0, ay - .42) / .5;
      p.setZ(i, d / 2 * k + .25 + (seal ? Math.sin(a * 16) * .25 : Math.sin(a * 15 + s) * .75 * near * k + Math.sin(a * 4 + b * 5) * .4 * k));
      const pinch = 1 - .1 * Math.pow(Math.max(0, 1 - ay), .6) * (ax > .5 ? 1 : .6); if (side) p.setY(i, p.getY(i) * pinch); else p.setX(i, p.getX(i) * pinch);
    }
    g.computeVertexNormals(); if (s < 0) g.rotateY(Math.PI); out.push(art(g).translate(0, h / 2, 0));
  }
  return out;
}
// كيس واقف زي كيس الرز والسكر: مليان من تحت ومقفول ومطوي من فوق
function sack(w, h, d, c) {
  const N = 10, M = 11, out = [];
  for (const s of [1, -1]) {
    const g = new T.PlaneGeometry(w, h, N, M), p = g.attributes.position, uv = g.attributes.uv;
    for (let i = 0; i < p.count; i++) {
      const u = p.getX(i) / w * 2, a = Math.sign(u) * (1 - Math.pow(1 - Math.abs(u), 1.9)), t = p.getY(i) / h + .5, ax = Math.abs(a);
      const side = Math.pow(Math.max(0, 1 - Math.pow(ax, 9)), .5), up = t > .9 ? 0 : t > .7 ? Math.pow(Math.cos((t - .7) / .2 * Math.PI / 2), .7) : t < .08 ? .86 + t * 1.75 : 1;
      p.setX(i, a * w / 2 * (1 - .05 * Math.sin(t * Math.PI))); uv.setX(i, (a + 1) / 2);
      p.setZ(i, d / 2 * side * up + .2 + (t > .55 && t < .9 ? Math.sin(a * 13) * .6 * side * up : Math.sin(a * 3 + t * 7) * .3 * side * up));
    }
    g.computeVertexNormals(); if (s < 0) g.rotateY(Math.PI); out.push(art(g).translate(0, h / 2, 0));
  }
  out.push(cube(w * .96, 2.2, 1.8, dark(c, .8), 0, h - 1.4)); return out;
}
// لمعة وتجعيد مطبوعين على الكيس عشان يبان نايلون مش ورق
function foil(x, W, H, name, side, soft) {
  let a = hash(name) % 9973 + 1; const r = () => (a = (a * 16807 + 11) % 2147483647) / 2147483647, L = side ? W : H, B = side ? H : W;
  x.save(); if (side) { x.translate(W, 0); x.rotate(Math.PI / 2); }          // من هنا الكيس كأنه واقف: B عرض و L طول
  const e = x.createLinearGradient(0, 0, B, 0); for (const [t, c] of [[0, "rgba(0,0,0,.34)"], [.1, "rgba(0,0,0,.08)"], [.2, "rgba(255,255,255,.3)"], [.3, "rgba(255,255,255,0)"], [.78, "rgba(0,0,0,0)"], [1, "rgba(0,0,0,.36)"]]) e.addColorStop(t, c); x.globalAlpha = soft ? .6 : 1; x.fillStyle = e; x.fillRect(0, 0, B, L);
  for (const end of soft ? [0] : [0, 1]) for (let i = 0; i < 15; i++) {
    const x0 = (i + r() * .8) / 15 * B, len = L * (.1 + r() * .15), y0 = end ? L * .93 : L * .07, y1 = end ? y0 - len : y0 + len, x1 = x0 + (B / 2 - x0) * .12 + (r() - .5) * 12, w = 2 + r() * 5;
    for (const [c, o] of [["rgba(0,0,0,.2)", 0], ["rgba(255,255,255,.42)", w * .8]]) { x.fillStyle = c; x.beginPath(); x.moveTo(x0 - w / 2 + o, y0); x.lineTo(x0 + w / 2 + o, y0); x.lineTo(x1 + o, y1); x.fill(); }
  }
  x.globalAlpha = 1;
  for (const y0 of soft ? [0] : [0, L * .93]) { x.fillStyle = "rgba(255,255,255,.22)"; x.fillRect(0, y0, B, L * .07); x.fillStyle = "rgba(0,0,0,.2)"; for (let i = 0; i < B; i += 6) x.fillRect(i, y0, 2.4, L * .07); x.fillRect(0, y0 ? y0 : L * .07, B, 2); }
  x.restore();
}

/* ---------- أشكال التغليف: [عرض، طول، عمق، الهندسة] ---------- */
const rx = (w, h) => [w, h];
const SHAPES = {
  box: [27, 35, 13, c => carton(27, 35, 13, c)],
  bigbox: [34, 45, 13, c => carton(34, 45, 13, c)],
  cube: [21, 21, 20, c => carton(21, 21, 20, c)],
  match: [25, 15, 15, c => carton(25, 15, 15, c)],
  brick: [30, 15, 17, c => carton(30, 15, 17, c)],
  long: [40, 12, 12, c => carton(40, 12, 12, c)],
  book: [32, 42, 4, c => carton(32, 42, 4, c, "#ffffff")],
  blister: [24, 41, 5, c => carton(24, 41, 2.5, c)],
  tissue: [36, 18, 19, c => [carton(36, 16, 19, c), at(paint(new T.ConeGeometry(7, 9, 5), "#ffffff"), 0, 19, 0), at(paint(new T.ConeGeometry(4, 7, 4), "#eef4f8"), 3, 19, 1, 0, 0, -.5)]],
  carton: [21, 44, 15, (c, k) => [carton(21, 32, 15, c), at(paint(new T.CylinderGeometry(1.2, 10.6, 9, 4, 1), dark(c, .93)), 0, 36.5, 0, 0, Math.PI / 4, 0, [1.4, 1, 1]), cube(20, 4, 1.5, c, 0, 42), cyl(3, 3, 3, k, 4, 37, 5, .9)]],
  bag: [34, 44, 19, () => pillow(34, 44, 19)],
  sack: [28, 40, 17, c => sack(28, 40, 17, c)],
  bigbag: [42, 46, 24, () => pillow(42, 46, 24)],
  loaf: [40, 28, 24, c => [pillow(38, 27, 24, true), cube(1, 20, 9, c, 20, 13)]],
  flow: [40, 19, 12, () => pillow(40, 19, 12, true)],
  bar: [40, 13, 7, () => pillow(40, 13, 7, true)],
  icepack: [22, 46, 11, () => pillow(22, 46, 11)],
  can: [20, 27, 20, () => [wrap(10, 10, 1.5, 25.5), cyl(10.3, 10.3, 1.6, "#cfd6da", 0, 1), cyl(10.3, 10.3, 1.6, "#cfd6da", 0, 26), cyl(8.8, 8.8, .5, "#eef1f3", 0, 26.9)]],
  short: [26, 13, 26, (c, k) => [wrap(12.7, 12.7, 1, 11), cyl(13, 13, 1.4, "#cfd6da", 0, .8), cyl(13, 13, 1.4, "#cfd6da", 0, 11.6), cyl(11.4, 11.4, .4, c, 0, 12.4)]],
  tubecan: [17, 45, 17, (c, k) => [wrap(8.2, 8.2, 1, 41), cyl(8.5, 8.5, 1.4, "#cfd6da", 0, .8), cyl(8.7, 8.7, 4, light(c, .6), 0, 43)]],
  soda: [15, 30, 15, (c) => [wrap(7.3, 7.3, 3, 26), cyl(7.3, 5.6, 2.6, "#c3cbd0", 0, 1.6), cyl(5.6, 7.3, 2.4, c, 0, 27.2), cyl(5.9, 5.9, .9, "#d8dee2", 0, 28.6), ball(1.5, "#9aa7b0", 0, 29.2, 1, [1, .3, 1.6])]],
  pet: [16, 46, 16, (c, k) => [spin([[0, 0], [7, .4], [7.8, 3], [7.8, 9], [7.2, 11], [7.8, 13], [7.8, 30], [6.8, 34], [3.2, 40], [3, 43]], light(c, .15)), wrap(8, 8, 13, 29), cyl(3.7, 3.7, 4, k === "#ffffff" ? dark(c) : k, 0, 44)]],
  oil: [21, 47, 21, (c, k) => [spin([[0, 0], [9.5, .4], [10.3, 3], [9.4, 18], [10.3, 32], [6, 38], [3.6, 41]], "#ffd84a"), wrap(10.4, 10.4, 8, 29), cyl(4.4, 4.4, 5, k, 0, 43.5)]],
  tub: [26, 18, 26, (c, k) => [wrap(10.5, 12.4, .5, 14), cyl(10.5, 10.5, .5, c, 0, .3), cyl(13.2, 13.2, 2.2, k, 0, 15.2), cyl(11.8, 11.8, .6, light(k, .25), 0, 16.5)]],
  jar: [22, 30, 22, (c, k) => [spin([[0, 0], [9.6, .4], [10.6, 2.5], [10.6, 20], [8.6, 24]], c), wrap(10.8, 10.8, 5, 19), cyl(9.4, 9.4, 5.4, k === "#ffffff" ? "#e9edef" : k, 0, 26.4, 0, 0, 0, 0, 18)]],
  sauce: [18, 45, 13, (c, k) => [at(spin([[0, 0], [7.6, .4], [8.6, 4], [7.4, 18], [8.4, 28], [5, 34], [3, 36]], c), 0, 0, 0, 0, 0, 0, [1, 1, .72]), at(wrap(8.5, 8.5, 6, 27), 0, 0, 0, 0, 0, 0, [1, 1, .74]), cyl(1.4, 4, 8, k === "#ffffff" ? "#ffffff" : k, 0, 40)]],
  spice: [14, 30, 14, (c, k) => [cyl(6.6, 6.6, 20, c, 0, 10.5), wrap(6.8, 6.8, 2, 19), cyl(6.9, 6.9, 7, k === "#ffffff" ? "#d8402c" : k, 0, 24.6)]],
  pump: [19, 46, 14, (c, k) => [at(spin([[0, 0], [8.4, .4], [9.2, 3], [9.2, 24], [6, 30], [3, 32]], c), 0, 0, 0, 0, 0, 0, [1, 1, .74]), at(wrap(9.3, 9.3, 4, 24), 0, 0, 0, 0, 0, 0, [1, 1, .76]), cyl(3.4, 3.4, 4, dark(k, .95), 0, 34), cyl(1.1, 1.1, 6, "#dfe6ea", 0, 39), cube(5, 2.6, 11, dark(k, .95), 0, 42.5, 3)]],
  jug: [27, 43, 15, (c, k) => [cube(25, 27, 13, c, 0, 13.5), at(art(new T.PlaneGeometry(23, 24)), 0, 13.5, 6.8), at(art(new T.PlaneGeometry(23, 24)), 0, 13.5, -6.8, 0, Math.PI), at(paint(new T.CylinderGeometry(4, 15, 8, 4, 1), c), 0, 31, 0, 0, Math.PI / 4, 0, [1.15, 1, .6]), tubeTo([-3, 36, 0], [9, 30, 0], 1.8, dark(c, .9)), cyl(3.8, 3.8, 5, k, -4, 37.5)]],
  spray: [20, 46, 13, (c, k) => [at(spin([[0, 0], [8.4, .4], [9, 3], [8.6, 22], [4, 30], [3, 33]], c), 0, 0, 0, 0, 0, 0, [1, 1, .7]), at(wrap(9.1, 9.1, 4, 21), 0, 0, 0, 0, 0, 0, [1, 1, .74]), cube(7, 6, 6, k, 0, 37), cube(13, 5, 5, k, -3, 42), cube(2, 8, 3, "#ffffff", -5, 36, 0, 0, 0, .35)]],
  roll: [19, 36, 19, (c, k) => [wrap(9, 9, 1, 35), cyl(9, 9, .6, c, 0, 35), cyl(3, 3, .8, "#d9c6a0", 0, 35.3), cyl(9, 9, .6, c, 0, .7)]],
  tray: [38, 27, 7, c => [cube(38, 27, 4, "#f2f5f7", 0, 13.5, -1), at(art(new T.PlaneGeometry(36, 25)), 0, 13.5, 2.4), cube(37, 1.4, 5, "#dfe6ea", 0, .7, .3), cube(37, 1.4, 5, "#ffffff", 0, 26.3, .3)]],
  conepack: [19, 46, 19, (c, k) => [wrap(.8, 9, 1, 34), at(spin([[9, 0], [9.3, 2], [8, 6], [4, 10], [0, 11]], light(c, .25)), 0, 34, 0), cyl(9.4, 9.4, 1.6, k === "#ffffff" ? "#e6bd5a" : k, 0, 34)]],
};

/* ---------- الطباعة على العبوة ---------- */
const canvas = (w, h) => { const c = document.createElement("canvas"); c.width = w; c.height = h; return c; };
const texture = c => { const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t; };
function glyphImg(g) {
  if (!g || !GLYPHS[g]) return Promise.resolve(null);
  return glyphImgs[g] ??= new Promise(ok => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = "data:image/svg+xml;utf8," + encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="160" height="160" viewBox="0 0 80 80">${GLYPHS[g]}</svg>`); });
}
function word(x, text, cx, cy, max, size, fill, stroke, rot = 0) {
  x.save(); x.translate(cx, cy); x.rotate(rot); x.font = `${size}px Lalezar, Tahoma`; const w = x.measureText(text).width, s = Math.min(1, max / w);
  x.scale(s, s); x.textAlign = "center"; x.textBaseline = "middle"; x.direction = "rtl";
  if (stroke) { x.lineJoin = "round"; x.lineWidth = size * .2; x.strokeStyle = stroke; x.strokeText(text, 0, 0); } x.fillStyle = fill; x.fillText(text, 0, 0); x.restore();
}
function label(name, img) {
  const [shape, c1, c2, g] = PACKS[name], S = SHAPES[shape], round = ["can", "short", "tubecan", "soda", "pet", "oil", "tub", "jar", "sauce", "spice", "pump", "spray", "roll", "conepack"].includes(shape);
  const lab = { can: [31, 24], short: [40, 10], tubecan: [26, 40], soda: [23, 23], pet: [25, 16], oil: [33, 21], tub: [36, 14], jar: [34, 14], sauce: [27, 21], spice: [21, 17], pump: [29, 20], spray: [29, 17], roll: [28, 34], conepack: [22, 33], jug: [23, 24], carton: [21, 32], tray: [36, 25] }[shape] || S;
  const W = 256, asp = clampN(lab[1] / lab[0], .3, 2), H = Math.round(256 * asp / 8) * 8, c = canvas(264, H), x = c.getContext("2d");
  x.fillStyle = "#fff"; x.fillRect(0, 0, 264, H);
  const grad = x.createLinearGradient(0, 0, W, H); grad.addColorStop(0, light(c1, .18)); grad.addColorStop(.5, c1); grad.addColorStop(1, dark(c1, .88)); x.fillStyle = grad; x.fillRect(0, 0, W, H);
  const v = hash(name) % 3, brand = PRODUCTS[name].brand || name, sub = PRODUCTS[name].brand ? name : "", wide = H < 170, ink = lum(c1) > .62 ? (lum(c2) > .62 ? "#33202a" : c2) : (lum(c2) < .45 ? "#ffffff" : c2);
  x.save(); x.beginPath(); x.rect(0, 0, W, H); x.clip();
  if (shape === "tray") {            // طبق فوم متغلف: اللحمة باينة من البلاستيك
    x.fillStyle = "#eef2f4"; x.fillRect(0, 0, W, H); if (img) for (const [a, b] of [[10, -4], [110, -4], [60, 34]]) x.drawImage(img, a, b, 138, 138);
    x.fillStyle = "rgba(255,255,255,.22)"; x.beginPath(); x.moveTo(20, 0); x.lineTo(70, 0); x.lineTo(10, H); x.lineTo(-40, H); x.fill();
    x.fillStyle = c1; x.fillRect(0, H - 54, W, 54); word(x, brand, 128, H - 25, 235, 46, "#fff"); x.restore(); return c;
  }
  const o = lum(c2) > .8 && lum(c1) > .8 ? dark(c2, .8) : c2;
  x.fillStyle = o; x.globalAlpha = lum(c1) > .8 ? .95 : .9;
  if (v === 0) { x.beginPath(); x.moveTo(0, H * .72); x.bezierCurveTo(W * .35, H * .56, W * .6, H * .95, W, H * .7); x.lineTo(W, H); x.lineTo(0, H); x.fill(); }
  else if (v === 1) { x.beginPath(); x.ellipse(W / 2, H * 1.02, W * .72, H * .4, 0, 0, 7); x.fill(); }
  else { x.beginPath(); x.moveTo(W, H * .5); x.lineTo(W, H); x.lineTo(0, H); x.lineTo(0, H * .86); x.fill(); }
  x.globalAlpha = 1;
  if (wide) {
    const s = Math.min(H * .96, 120); if (img) x.drawImage(img, 14, (H - s) / 2, s, s);
    word(x, brand, img ? 128 + s / 2 - 4 : 128, H / 2 + 4, img ? 222 - s : 220, Math.min(H * .72, 92), ink, lum(ink) > .5 ? dark(c1, .55) : "#ffffff");
  } else {
    const s = Math.min(W * .74, H * .5), y = round ? .3 : .27;
    if (img) { if (v !== 2) { x.fillStyle = "rgba(255,255,255,.88)"; x.beginPath(); x.arc(128, H * .66, s * .52, 0, 7); x.fill(); } x.drawImage(img, 128 - s / 2, H * .66 - s / 2, s, s); }
    else word(x, "★", 128, H * .74, 90, 60, ink);
    word(x, brand, 128, H * y, round ? 200 : ["bag", "sack", "bigbag", "icepack"].includes(shape) ? 186 : 226, Math.min(88, H * .3), ink, lum(ink) > .5 ? dark(c1, .5) : "#ffffff", v === 2 ? -.1 : 0);
    if (sub && H > 250) { x.fillStyle = dark(c1, .7); x.globalAlpha = .85; x.fillRect(40, H - 46, 176, 36); x.globalAlpha = 1; word(x, sub, 128, H - 26, 160, 30, "#fff"); }
  }
  if (["bag", "bigbag", "icepack", "sack"].includes(shape)) foil(x, W, H, name, false, shape === "sack"); else if (shape === "flow" || shape === "bar") foil(x, W, H, name, true);
  x.restore(); return c;
}
const clampN = (v, a, b) => Math.max(a, Math.min(b, v));

/* ---------- الحاجات السايبة ---------- */
const LEAF = "#3d9a4b", DLEAF = "#2a7536";
const fruit = (r, c, stem = "#6b4426") => [spin([[0, -r * .8], [r * .6, -r * .85], [r, -r * .1], [r * .85, r * .6], [r * .35, r * .82], [0, r * .6]], c, 0, r * .85), cyl(.6, .6, 4, stem, 0, r * 1.7)];
// ورقة مدبّبة مطوية على العرق، من الوشين. الطرف ناحية ‎+x
function leaf(len, wid, c, x, y, z, ry, tilt) {
  const e = [[0, 0], [.18, .62], [.42, 1], [.7, .72], [1, 0]], pos = [], V = (k, s) => [e[k][0] * len, Math.sin(e[k][0] * 2.6) * len * .12 + (s ? e[k][1] * wid * .22 : 0), s * e[k][1] * wid / 2];
  for (const s of [1, -1]) for (let k = 0; k < 4; k++) { const a = V(k, 0), b = V(k, s), d = V(k + 1, s), f = V(k + 1, 0); for (const t of [[a, b, d], [a, d, f]]) { if (t[0] === t[1] || (k === 0 && t[1] === b) || (k === 3 && t[2] === f)) continue; pos.push(...(s > 0 ? t : [t[0], t[2], t[1]]).flat()); pos.push(...(s > 0 ? [t[0], t[2], t[1]] : t).flat()); } }
  const g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(pos, 3)); g.setAttribute("uv", new T.Float32BufferAttribute(new Float32Array(pos.length / 3 * 2), 2)); g.computeVertexNormals();
  return at(paint(g, c), x, y, z, 0, ry, tilt);
}
// حزمة أعواد مربوطة من تحت، وعلى كل عود أزواج ورق قصاد بعض زي النعناع الحقيقي
function sprigs(c, o) {
  const out = [], tints = [c, dark(c, .82), light(c, .16), dark(c, .92)];
  for (let i = 0; i < o.n; i++) {
    const a = i * 2.4, r = Math.sqrt((i + .4) / o.n), lean = .1 + r * o.open, H = o.h * (1 - r * .18 - (i % 3) * .04), X = Math.cos(a), Z = Math.sin(a), on = t => [X * (1 + Math.sin(lean) * H * t), H * t * Math.cos(lean), Z * (1 + Math.sin(lean) * H * t)];
    const [mx, my, mz] = on(.5); out.push(at(paint(new T.CylinderGeometry(.35, .5, H, 4), o.stem), mx, my, mz, Z * lean, 0, -X * lean));
    for (let k = 0; k < o.pairs; k++) { const t = o.from + (1 - o.from) * k / o.pairs, [x, y, z] = on(t), q = a + k * 1.57 + i, L = o.leaf * (1 - .32 * t); for (const d of [0, Math.PI]) out.push(leaf(L, L * o.fat, tints[(i + k) % 4], x, y, z, q + d, .25 + t * .45)); }
    const [x, y, z] = on(1); for (let d = 0; d < 4; d++) out.push(leaf(o.leaf * .6, o.leaf * .6 * o.fat, tints[(d + 2) % 4], x, y, z, a + d * 1.57, .8));
  }
  return out;
}
const LOOSE = {
  mint: [20, 28, 20, () => [sprigs("#3c9a45", { n: 9, h: 25, open: .3, pairs: 5, from: .36, leaf: 7.2, fat: .62, stem: "#6f8f4a" }), cyl(2.9, 2.9, 2, "#d93a28", 0, 6.5)]],
  eggs: [38, 14, 26, () => [cube(38, 5, 26, "#b9a58e", 0, 2.5), ...[-12, 0, 12].flatMap(x => [-7, 6].map(z => ball(5.6, (x + z) % 2 ? "#f2d4b2" : "#e9bf95", x, 8, z, [1, 1.25, 1])))]],
  baladi: [32, 8, 32, () => [spin([[0, 0], [14, .8], [16, 2.6], [13, 5], [0, 6]], "#d9a35f"), ball(5, "#b87a3a", 4, 4.3, 3, [1, .3, 1]), ball(4, "#f0cf9a", -5, 4.5, -3, [1, .3, 1])]],
  fino: [40, 12, 14, () => [at(paint(new T.CapsuleGeometry(6, 26, 4, 10), "#dd9a48"), 0, 6, 0, 0, 0, Math.PI / 2, [1, 1, 1.05]), cube(22, 1.6, 3, "#f7dca6", 0, 11.2, 0)]],
  lolly: [16, 40, 8, () => [cyl(1, 1, 26, "#ffffff", 0, 13), at(paint(new T.CylinderGeometry(9, 9, 4, 18), "#ff5a8a"), 0, 31, 0, Math.PI / 2), ring(5.5, 1.1, "#ffffff", 0, 31, 2, 0), ring(2, 1, "#ffe23a", 0, 31, 2, 0)]],
  tomato: [19, 17, 19, () => [spin([[0, 0], [5, .2], [9, 5], [8.6, 11], [4, 14], [0, 12.6]], "#e0301e"), ...[0, 1, 2, 3, 4].map(i => at(paint(new T.ConeGeometry(1.6, 7, 4), LEAF), Math.cos(i * 1.257) * 3, 13.6, Math.sin(i * 1.257) * 3, Math.sin(i * 1.257) * 1.3, 0, -Math.cos(i * 1.257) * 1.3))]],
  cucumber: [34, 9, 9, () => [at(paint(new T.CapsuleGeometry(4.2, 25, 4, 9), "#3f8a35"), 0, 4.4, 0, 0, 0, Math.PI / 2), cube(20, .7, 1.2, "#8ec46a", 0, 8.3, 1)]],
  carrot: [38, 10, 10, () => [at(paint(new T.ConeGeometry(5, 28, 10), "#f27a1a"), 0, 5, 0, 0, 0, Math.PI / 2), ball(4, LEAF, 17, 6, 0, [1.3, .8, .9], 0, 6), ball(3, DLEAF, 20, 7, 2, [1.4, .7, .7], 0, 6)]],
  onion: [18, 20, 18, () => [spin([[0, 0], [3, .2], [8.6, 5], [8, 11], [3, 15], [1, 20], [0, 20]], "#c98a3a"), spin([[0, 0], [3, .3], [8.7, 5.2]], "#a8641f")]],
  garlic: [15, 17, 15, () => [0, 1, 2, 3, 4].map(i => ball(4.4, "#fbf6ea", Math.cos(i * 1.257) * 3, 5.5, Math.sin(i * 1.257) * 3, [1, 1.3, 1])).concat(cyl(.9, 2.6, 7, "#efe4cc", 0, 13))],
  zucchini: [34, 11, 11, () => [at(paint(new T.CapsuleGeometry(5, 21, 4, 9), "#7db04a"), 0, 5, 0, 0, 0, Math.PI / 2), cyl(2, 2.4, 4, "#4e7a2c", 17, 5, 0, 0, 0, Math.PI / 2)]],
  bell: [19, 21, 19, () => [spin([[0, 1], [4, 0], [7.4, 3], [9, 10], [8, 16], [3.5, 17], [0, 15]], "#33a13c"), cyl(1.1, 1.5, 6, "#2a7536", 0, 18)]],
  eggplant: [19, 30, 18, () => [spin([[0, 0], [5, .8], [8.6, 7], [7.4, 15], [4.4, 23], [0, 26]], "#3a1a4f"), at(paint(new T.ConeGeometry(5.5, 6, 6), LEAF), 0, 25), cyl(1, 1.2, 5, LEAF, 0, 29)]],
  cabbage: [28, 24, 28, () => [ball(12.5, "#a6d27a", 0, 12), ...[0, 1, 2, 3, 4, 5].map(i => ball(9, i % 2 ? "#7fb955" : "#8fc763", Math.cos(i * 1.05) * 6, 8.5, Math.sin(i * 1.05) * 6, [1, 1, 1]))]],
  lettuce: [20, 32, 20, () => [0, 1, 2, 3, 4, 5, 6].map(i => at(ball(6, i % 2 ? "#78bd46" : "#9ad45f", 0, 0, 0, [.9, 2.2, .45]), Math.cos(i * .9) * 4, 15, Math.sin(i * .9) * 4, 0, Math.PI / 2 - i * .9, 0)).concat(ball(5, "#cfeaa0", 0, 20, 0, [1, 2, 1]))],
  greens: [22, 30, 20, () => [sprigs("#2f8436", { n: 10, h: 27, open: .32, pairs: 4, from: .4, leaf: 10, fat: .46, stem: "#9a5a4a" }), cyl(3.2, 3.2, 2.2, "#e9c05a", 0, 7)]],
  okra: [22, 8, 12, () => [[-4, 0], [0, 3], [4, -1]].map(([z, r]) => [at(paint(new T.ConeGeometry(2.6, 18, 5), "#6fae3c"), r, 3, z, 0, 0, Math.PI / 2), cyl(2.2, 2.8, 2, "#4e8a2c", r - 9, 3, z, 0, 0, Math.PI / 2)])],
  apple: [18, 19, 18, () => [fruit(9, "#d3202a"), at(ball(3, LEAF, 0, 0, 0, [1.5, .3, .8]), 3.5, 17, 0, 0, 0, .4)]],
  banana: [32, 15, 15, () => [-.32, 0, .32].map((t, k) => at(join([ring(15, 3, "#ffd62e", 0, 0, 0, 0, 0, Math.PI * 1.15, 2.2), ball(2, "#5b3a12", 15 * Math.cos(Math.PI * 1.15), 15 * Math.sin(Math.PI * 1.15), 0)]), 0, 18, k * 4 - 4, t))],
  orange: [18, 17, 18, () => [ball(8.6, "#ff8f1a", 0, 8.4), ball(1.2, DLEAF, 0, 16.8)]],
  melon: [44, 32, 32, () => [ball(16, "#2f8a3c", 0, 16, 0, [1.3, 1, 1], 0, 16), ...[0, 1, 2, 3, 4, 5].map(i => at(paint(new T.TorusGeometry(15.9, .9, 4, 24), "#1d5b2a"), 0, 16, 0, i * Math.PI / 6, 0, 0, [1.31, 1, 1]))]],
  grapes: [20, 26, 18, () => [...[[0, 3, 0], [-3.5, 8, 1], [3.5, 8, 2], [0, 8, -4], [-6, 13, 0], [0, 13, 4], [6, 13, 0], [-6, 18, 2], [0, 18, 5], [6, 18, 2], [0, 18, -4]].map((p, i) => ball(4.2, i % 2 ? "#7a2f8a" : "#8f45a0", ...p, [1, 1, 1], 0, 8)), cyl(.9, .9, 7, "#6b4426", 0, 23)]],
  strawberry: [13, 15, 13, () => [spin([[0, 0], [3, 2], [6.3, 8], [5, 12], [0, 12.5]], "#e0202f"), ball(3.6, LEAF, 0, 12.6, 0, [1.3, .4, 1.3], 0, 6)]],
  mango: [24, 18, 18, () => [ball(9, "#ffb01f", 0, 9, 0, [1.35, 1, 1]), ball(7.4, "#f07a2a", 4, 11.4, 0, [1.1, .85, .9]), cyl(.8, .8, 3, "#6b4426", -9, 14)]],
  pomegranate: [20, 24, 20, () => [ball(10, "#c8303a", 0, 10), at(paint(new T.CylinderGeometry(4, 2.4, 5, 6, 1), "#a8202e"), 0, 21)]],
  lemon: [19, 14, 14, () => [ball(6.6, "#ffe12e", 0, 6.6, 0, [1.25, 1, 1]), ball(2, "#ffe12e", 8.6, 6.6, 0)]],
  guava: [17, 19, 17, () => [fruit(8.6, "#cfdc5a")]],
  peach: [18, 18, 18, () => [ball(8.8, "#ffb06a", 0, 8.6), ball(7.6, "#f0705a", 3, 10.4, 1, [.95, .9, .95]), at(ball(3, LEAF, 0, 0, 0, [1.6, .3, .8]), 3, 17, 0)]],
  date: [14, 9, 9, () => [ball(3.9, "#6b2f14", 0, 4, 0, [1.7, 1, 1]), ball(1.6, "#d9b46a", -6.4, 4, 0)]],
  fish: [40, 12, 13, () => [at(ball(6.4, "#9fb8c8", 0, 0, 0, [2.3, 1, .7]), 0, 6, 0), ball(5.6, "#e6eef2", 0, 4.6, .6, [2.3, .7, .75]), at(paint(new T.ConeGeometry(6, 9, 4), "#7f9cb0"), 18, 6, 0, 0, 0, Math.PI / 2, [1, 1, .4]), at(paint(new T.ConeGeometry(4, 8, 4), "#7f9cb0"), 0, 12, 0, 0, 0, .4, [1, 1, .3]), ball(1.3, "#1c1c24", -10.4, 7.4, 3.6)]],
  broom: [22, 50, 10, () => [cyl(1.3, 1.3, 36, "#c98345", 0, 31), cube(18, 5, 6, "#1e6fd9", 0, 13.5), at(paint(new T.CylinderGeometry(9, 11, 12, 8), "#f0c24a"), 0, 6, 0, 0, 0, 0, [1, 1, .4])]],
  bucket: [30, 30, 30, () => [at(paint(new T.CylinderGeometry(14, 10.5, 24, 18, 1, true), "#d93a28"), 0, 12), cyl(10.6, 10.6, 1, "#b52a1c", 0, .6), ring(14, 1.1, "#ff6a55", 0, 24), ring(13.4, .7, "#dfe6ea", 0, 24, 0, .5, 0, 0, Math.PI)]],
  sponge: [26, 12, 16, () => [cube(26, 7, 16, "#ffd23a", 0, 3.5), cube(26, 3, 16, "#2f9a3e", 0, 8.5)]],
  steel: [18, 15, 18, () => [0, 1, 2, 3, 4, 5, 6].map(i => at(paint(new T.TorusGeometry(6, 1.5, 5, 10), i % 2 ? "#a9b4bb" : "#d3dade"), 0, 7.5, 0, i * .7, i * 1.1, i * .4))],
  squeegee: [30, 50, 8, () => [cyl(1.3, 1.3, 42, "#57a8c9", 0, 29), cube(28, 4, 5, "#1e4fb8", 0, 7), cube(28, 5, 1.6, "#1c1c24", 0, 2.5)]],
  babybottle: [15, 38, 15, () => [cyl(7, 7, 22, "#eaf6fb", 0, 11), cyl(7.1, 7.1, 10, "#ffffff", 0, 6), cyl(7.5, 7.5, 5, "#ff9dc4", 0, 24.5), spin([[5, 0], [3, 3], [2, 6], [2.2, 8], [0, 9.5]], "#f0c48a", 0, 27), ball(1.6, "#57a8c9", 0, 14, 6.6, [1, 1, .3])]],
  football: [25, 25, 25, () => [ball(12, "#ffffff", 0, 12, 0, [1, 1, 1], 0, 18), ...[[0, 1, 0], [.9, .45, 0], [.28, .45, .85], [-.72, .45, .53], [-.72, .45, -.53], [.28, .45, -.85], [.72, -.45, .53], [-.28, -.45, .85], [-.9, -.45, 0], [-.28, -.45, -.85], [.72, -.45, -.53]].map(p => { const d = new T.Vector3(...p).normalize(), g = paint(new T.CircleGeometry(4, 5), "#1c1c24"); g.applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 0, 1), d)); return g.translate(d.x * 12, 12 + d.y * 12, d.z * 12); })]],
  balloons: [30, 48, 20, () => [["#e2442f", -8, 32, 0], ["#1e6fd9", 8, 32, 0], ["#ffd23a", 0, 41, 2]].map(([c, x, y, z]) => [ball(7.6, c, x, y, z, [1, 1.18, 1]), tubeTo([x, y - 9, z], [0, 2, 0], .35, "#ffffff")]).concat(cube(8, 3, 8, "#7a4ab0", 0, 1.5))],
  candle: [20, 34, 12, () => [[-5, 25, "#fff6e0"], [5, 21, "#ffe0e6"]].map(([x, h, c]) => [cyl(4, 4, h, c, x, h / 2), cyl(.4, .4, 3, "#33202a", x, h + 1.5), ball(1.9, "#ffb01f", x, h + 4.4, 0, [1, 1.7, 1])])],
  thread: [20, 18, 14, () => [["#d93a28", -5], ["#1e6fd9", 5]].map(([c, x]) => [cyl(4, 4, 11, c, x, 7.5), cyl(5, 5, 1.6, "#e9c896", x, 1), cyl(5, 5, 1.6, "#e9c896", x, 14)]).concat(cyl(.35, .35, 17, "#dfe6ea", 0, 9, 6, 0, 0, .5))],
  teapot: [36, 30, 24, () => [ball(11, "#c8d2d8", 0, 11, 0, [1, .95, 1], 0, 16), cyl(6, 7, 2, "#aab6bd", 0, 21), ball(2, "#33202a", 0, 24), tubeTo([9, 9, 0], [18, 20, 0], 2, "#c8d2d8"), ring(7, 1.3, "#33202a", -12, 12, 0, 0, 0, Math.PI / 2, Math.PI)]],
  kanaka: [34, 20, 18, () => [spin([[0, 0], [8, .4], [8.4, 3], [5.6, 11], [7, 16]], "#c98345"), cyl(5.6, 5.6, .5, "#3a1d0c", 0, 13), tubeTo([7, 14, 0], [24, 18, 0], 1.3, "#5b3413")]],
  glass: [17, 24, 17, () => [at(paint(new T.CylinderGeometry(7, 5.6, 21, 16, 1, true), "#d5edf5"), 0, 10.5), cyl(5.6, 5.6, 2, "#b5dbe8", 0, 1), cyl(6.3, 6, 12, "#a8401f", 0, 8), ring(7, .6, "#ffffff", 0, 21)]],
  plates: [36, 14, 36, () => [0, 1, 2, 3].map(i => spin([[0, 0], [9, .3], [16.5, 3.4], [16.5, 4.2], [9, 1.4], [0, 1.2]], i % 2 ? "#ffffff" : "#e3edf2", 0, i * 2.6)).concat(ring(14, .5, "#1e6fd9", 0, 11.2), cyl(9, 9, .4, "#f4f8fa", 0, 9.1))],
  pot: [40, 24, 30, () => [cyl(14, 13.4, 15, "#c3ccd2", 0, 7.5, 0, 0, 0, 0, 20), cyl(14.6, 14.6, 1.6, "#e3e9ec", 0, 16), spin([[14, 0], [10, 3], [0, 4.6]], "#d8dfe3", 0, 16.5), ball(2.2, "#33202a", 0, 22.6), ring(3.4, 1.2, "#33202a", 16, 11, 0, 0), ring(3.4, 1.2, "#33202a", -16, 11, 0, 0)]],
};

/* ---------- واجهة المنتج ---------- */
const loose = n => PACKS[n][0] === "loose";
const size = n => loose(n) ? LOOSE[PACKS[n][1]] : SHAPES[PACKS[n][0]];
function geometry(n) { const p = PACKS[n]; return geos[n] ??= loose(n) ? join(LOOSE[p[1]][3]().flat(3)) : join([SHAPES[p[0]][3](p[1], p[2])].flat(3)); }
let env = null, plainMat;
const plain = () => plainMat ??= new T.MeshStandardMaterial({ vertexColors: true, roughness: .5, envMapIntensity: .5 });
async function material(n) {
  if (loose(n)) return plain();
  return mats[n] ??= (async () => {
    const [shape, , , g] = PACKS[n], img = await glyphImg(g), shiny = ["soda", "flow", "bar", "icepack", "tray", "conepack", "bag"].includes(shape);
    return new T.MeshStandardMaterial({ map: texture(label(n, img)), vertexColors: true, roughness: shiny ? .28 : .45, metalness: shape === "soda" ? .25 : 0, envMapIntensity: shiny ? .75 : .5 });
  })();
}

/* ---------- كراتين التوريد ---------- */
const WRAPPED = ["soda", "pet", "can", "oil", "jar", "carton", "sauce", "jug", "pump", "spray", "short", "tubecan", "tub"];   // كرتونة واطية وفوقها بلاستيك شفاف
const KRAFT = "#c79a63";
const boxKind = n => { const f = FIXTURES[Object.keys(SECTIONS).find(s => SECTIONS[s].includes(n))]; return f === "freezer" || f === "meat" ? "foam" : f === "produce" ? "crate" : !loose(n) && WRAPPED.includes(PACKS[n][0]) ? "wrap" : "kraft"; };
function printBox(n, w, h, img, foam) {      // وش الكرتونة: اسم الشركة ولونها
  const c = canvas(256, Math.round(256 * h / w)), x = c.getContext("2d"), H = c.height, p = PACKS[n], c1 = loose(n) ? "#0c5553" : lum(p[1]) > .85 ? p[2] : p[1], brand = PRODUCTS[n].brand || n;
  x.fillStyle = foam ? "#f4f8fa" : KRAFT; x.fillRect(0, 0, 256, H);
  if (!foam) { x.fillStyle = "rgba(90,55,20,.07)"; for (let i = 0; i < 256; i += 6) x.fillRect(i, 0, 2, H); }
  x.fillStyle = lum(c1) > .85 ? "#1f6fc4" : c1; x.fillRect(0, H * .2, 256, H * .5); word(x, brand, img ? 100 : 128, H * .47, img ? 175 : 230, H * .42, "#fff");
  if (img) { x.fillStyle = "#fff"; x.beginPath(); x.arc(216, H * .45, H * .21, 0, 7); x.fill(); x.drawImage(img, 216 - H * .18, H * .27, H * .36, H * .36); }
  x.fillStyle = "#3b2417"; x.font = `${Math.round(H * .13)}px Lalezar, Tahoma`; x.textBaseline = "middle"; x.direction = "rtl"; x.textAlign = "right"; x.fillText(foam ? "يحفظ مبرّد" : `${n}   ${BOX_COUNT} قطع`, 248, H * .86);
  for (let i = 0; i < 16; i++) x.fillRect(10 + i * 4, H * .78, 1 + i % 3, H * .16); return texture(c);
}
async function crate(n) {             // group فيه lid: اللي بيتشال لما الكرتونة تتفتح
  const g = new T.Group(), kind = boxKind(n), [pw, ph, pd] = size(n), geo = geometry(n), mat = await material(n), img = loose(n) ? null : await glyphImg(PACKS[n][3]);
  const lid = new T.Group(), goods = new T.Group(); g.add(lid, goods); let W = 62, D = 46, H = 40;
  const fill = (nx, nz, y, sx, sz) => { const m = new T.InstancedMesh(geo, mat, nx * nz), q = new T.Matrix4(); let k = 0; for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) m.setMatrixAt(k++, q.makeTranslation((i - (nx - 1) / 2) * sx, y, (j - (nz - 1) / 2) * sz)); goods.add(m); };
  const lam = o => new T.MeshStandardMaterial({ roughness: .8, envMapIntensity: .35, ...o }), face = (w, h, tex, x, y, z, ry) => { const m = new T.Mesh(new T.PlaneGeometry(w, h), lam({ map: tex })); m.position.set(x, y, z); m.rotation.y = ry; return m; };
  if (kind === "wrap") {
    const nx = Math.max(3, Math.floor(60 / (pw + .6))), nz = Math.max(2, Math.floor(44 / (pd + .6))); W = nx * (pw + .6) + 3; D = nz * (pd + .6) + 3; H = ph + 5;
    fill(nx, nz, 2, pw + .6, pd + .6); const tex = printBox(n, W, 12, null);
    g.add(new T.Mesh(join([cube(W, 2, D, KRAFT, 0, 1), cube(W, 12, 1, KRAFT, 0, 6, D / 2), cube(W, 12, 1, KRAFT, 0, 6, -D / 2), cube(1, 12, D, KRAFT, W / 2, 6), cube(1, 12, D, KRAFT, -W / 2, 6)]), plain()), face(W, 12, tex, 0, 6, D / 2 + .7, 0), face(W, 12, tex, 0, 6, -D / 2 - .7, Math.PI));
    const film = new T.MeshStandardMaterial({ color: "#ffffff", transparent: true, opacity: .2, roughness: .06, metalness: .1, envMapIntensity: 2.2, side: T.DoubleSide, depthWrite: false }), fg = new T.BoxGeometry(W + 1.6, ph, D + 1.6, 8, 5, 6), p = fg.attributes.position;
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), r = Math.sin(x * 1.3) * Math.cos(z * 1.1) * .8 + Math.sin(y * .9 + x) * .5, t = y > ph * .3 ? .96 : 1; p.setXYZ(i, x * t + r * .4, y + (y > 0 ? r : 0), z * t + r * .4); } fg.computeVertexNormals();
    const shell = new T.Mesh(fg, film); shell.position.y = 3 + ph / 2; shell.renderOrder = 3; lid.add(shell);
    const streak = new T.Mesh(join([cube(1.2, ph * .7, .2, "#fff", -W * .36, 4 + ph / 2, D / 2 + 1.6, 0, 0, .12), cube(.7, ph * .5, .2, "#fff", -W * .28, 4 + ph / 2, D / 2 + 1.6, 0, 0, .12), cube(W * .5, .2, 1.1, "#fff", W * .08, 4.2 + ph, D * .2, 0, .25)]), new T.MeshBasicMaterial({ color: "#fff", transparent: true, opacity: .55 })); lid.add(streak);
  } else if (kind === "crate") {
    H = 26; W = 60; D = 42; const c = hash(n) % 2 ? "#2f7fb8" : "#c98345", bars = []; for (const y of [3, 10, 17]) bars.push(cube(W, 4.6, 1.6, c, 0, y, D / 2), cube(W, 4.6, 1.6, c, 0, y, -D / 2), cube(1.6, 4.6, D, c, W / 2, y), cube(1.6, 4.6, D, c, -W / 2, y)); g.add(new T.Mesh(join([...bars, cube(W, 2, D, dark(c), 0, 1)]), plain()));
    fill(Math.max(1, Math.floor(54 / (pw * .9))), Math.max(1, Math.floor(38 / (pd * .9))), 12, pw * .9, pd * .9);
  } else {
    const foam = kind === "foam", c = foam ? "#f4f8fa" : KRAFT; H = foam ? 36 : 42; const tex = printBox(n, W, H, img, foam);
    g.add(new T.Mesh(join([cube(W, 1.5, D, c, 0, .8), cube(W, H, 1.5, c, 0, H / 2, D / 2), cube(W, H, 1.5, c, 0, H / 2, -D / 2), cube(1.5, H, D, dark(c, .93), W / 2, H / 2), cube(1.5, H, D, dark(c, .93), -W / 2, H / 2)]), plain()), face(W, H, tex, 0, H / 2, D / 2 + .9, 0), face(W, H, tex, 0, H / 2, -D / 2 - .9, Math.PI), face(D, H, tex, W / 2 + .9, H / 2, 0, Math.PI / 2), face(D, H, tex, -W / 2 - .9, H / 2, 0, -Math.PI / 2));
    const s = Math.min(1, 34 / ph); goods.scale.setScalar(s); fill(Math.max(1, Math.floor(56 / s / (pw + 1))), Math.max(1, Math.floor(40 / s / (pd + 1))), 3 / s, pw + 1, pd + 1); goods.visible = false;
    lid.add(new T.Mesh(join(foam ? [cube(W + 2, 5, D + 2, "#ffffff", 0, H + 2.5), cube(W + 2.4, 5.4, 7, "#2f9fe0", 0, H + 2.5)] : [cube(W, 1.4, D / 2, light(KRAFT, .12), 0, H + .7, D / 4), cube(W, 1.4, D / 2, light(KRAFT, .06), 0, H + .7, -D / 4), cube(W + .6, .6, 7, "#e9dcb4", 0, H + 1.5), cube(.5, 10, 7, "#e9dcb4", W / 2 + 1.2, H - 4), cube(.5, 10, 7, "#e9dcb4", -W / 2 - 1.2, H - 4)]), plain()));
  }
  g.userData = { name: n, W, H, D, lid, goods }; return g;
}

MODELS = { geometry, material, size, loose, crate, plain, canvas, texture, word, glyphImg, lum, light, dark, hash, join, cube, cyl, ball, spin, ring, tubeTo, at, paint, art, boxKind };
}
