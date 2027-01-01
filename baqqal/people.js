/* الناس: مجسّمات حقيقية (Microsoft Rocketbox، رخصة MIT) متلبّسة للحارة. كل شخصية ملف في people/ بيتحمّل وقت ما تيجي. */
let PEOPLE;
{
const T = THREE, SCALE = .64, got = {}, wait = {}, faces = {}, root = (document.currentScript?.src || "").replace(/people\.js.*$/, "") + "people/";
const MOODS = ["happy", "worry", "mad", "talk", "blink"], PAR = [-1, 0, 1, 1, 3, 4, 1, 6, 7, 0, 9, 10, 0, 12, 13];
const B = { hips: 0, spine: 1, head: 2, armL: 3, foreL: 4, armR: 6, foreR: 7, legL: 9, shinL: 10, footL: 11, legR: 12, shinR: 13, footR: 14 };

// الملف بينادي الدالة دي أول ما يتحمّل
window.PEOPLE_LOAD = (i, d, b64, img) => {
  const s = atob(b64), a = new Uint8Array(s.length); for (let k = 0; k < s.length; k++) a[k] = s.charCodeAt(k);
  let o = 0; const cut = (C, n) => { const r = new C(a.buffer, o, n); o += n * C.BYTES_PER_ELEMENT; return r; };
  const q = cut(Uint16Array, d.v * 3), uv = cut(Uint16Array, d.v * 2), ix = cut(Uint16Array, d.f * 3), mi = cut(Uint16Array, d.m), nr = cut(Int8Array, d.v * 3), si = cut(Uint8Array, d.v * 3), sw = cut(Uint8Array, d.v * 3), ao = cut(Uint8Array, d.v), mo = cut(Int8Array, d.m * 15);
  const pos = new Float32Array(d.v * 3), skI = new Uint8Array(d.v * 4), skW = new Uint8Array(d.v * 4), col = new Uint8Array(d.v * 3);
  for (let k = 0; k < d.v; k++) for (let j = 0; j < 3; j++) { pos[k * 3 + j] = q[k * 3 + j] * d.s + d.o[j]; skI[k * 4 + j] = si[k * 3 + j]; skW[k * 4 + j] = sw[k * 3 + j]; col[k * 3 + j] = ao[k]; }
  const g = new T.BufferGeometry();
  g.setAttribute("normal", new T.BufferAttribute(nr, 3, true)); g.setAttribute("uv", new T.BufferAttribute(uv, 2, true)); g.setAttribute("color", new T.BufferAttribute(col, 3, true));
  g.setAttribute("skinIndex", new T.BufferAttribute(skI, 4)); g.setAttribute("skinWeight", new T.BufferAttribute(skW, 4, true)); g.setIndex(new T.BufferAttribute(ix, 1));
  const im = new Image(), t = new T.Texture(im); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4;
  im.onload = () => { t.needsUpdate = true; got[i] = { d, g, pos, mi, mo, mat: new T.MeshStandardMaterial({ map: t, vertexColors: true, roughness: .78, envMapIntensity: .8, alphaTest: .42, side: T.DoubleSide }) }; (wait[i] || []).forEach(f => f(got[i])); delete wait[i]; };
  im.src = img;
};
const load = who => new Promise(ok => {
  const i = PEOPLE_INDEX[who] ?? 0; if (got[i]) return ok(got[i]); if (wait[i]) return wait[i].push(ok);
  wait[i] = [ok]; const s = document.createElement("script"); s.src = root + String(i).padStart(2, "0") + ".js"; s.onerror = () => { delete wait[i]; s.remove(); setTimeout(() => load(who).then(ok), 3000); }; document.head.append(s);
});

function fill(p, D) {                // الجسم وصل: ركّب العضم
  const u = p.userData, d = D.d, J = d.j, bones = PAR.map(() => new T.Bone()), g = new T.BufferGeometry();
  for (const k in D.g.attributes) g.setAttribute(k, D.g.attributes[k]); g.setIndex(D.g.index); g.setAttribute("position", new T.BufferAttribute(D.pos.slice(), 3)); g.attributes.position.setUsage(35048);
  PAR.forEach((q, i) => { const b = bones[i], o = q < 0 ? [0, 0, 0] : [J[q * 3], J[q * 3 + 1], J[q * 3 + 2]]; b.position.set(J[i * 3] - o[0], J[i * 3 + 1] - o[1], J[i * 3 + 2] - o[2]); if (q >= 0) bones[q].add(b); });
  const m = new T.SkinnedMesh(g, D.mat), body = new T.Group(); body.scale.setScalar(SCALE); body.add(bones[0], m); bones[0].updateMatrixWorld(true); m.bind(new T.Skeleton(bones), new T.Matrix4()); m.frustumCulled = false;
  p.add(body); Object.assign(u, { D, mesh: m, bones, y0: bones[0].position.y, height: d.h * SCALE, ready: true }); mix(p); u.then?.(p);
}
function mix(p) {                    // ملامح الوش: خليط من المود والكلام والرمش
  const { D, mesh, w } = p.userData; if (!D) return; const a = mesh.geometry.attributes.position, n = D.mi.length, k = D.d.ms;
  for (let i = 0; i < n; i++) { const v = D.mi[i] * 3; for (let c = 0; c < 3; c++) { let s = 0; for (let m = 0; m < 5; m++) if (w[m]) s += w[m] * D.mo[(m * n + i) * 3 + c]; a.array[v + c] = D.pos[v + c] + s * k; } }
  a.needsUpdate = true;
}
function make(who) {
  const p = new T.Group(), u = p.userData = { who, w: [.45, 0, 0, 0, 0], want: [.45, 0, 0], talk: 0, seed: Math.random() * 9, height: 110, mood: "ok", walk: 0 };
  u.setMood = m => { u.mood = m; u.want = { ok: [.45, 0, 0], happy: [1.6, 0, 0], worry: [0, 1.35, 0], mad: [0, 0, 1.35] }[m] || [.45, 0, 0]; };
  if (got[PEOPLE_INDEX[who]]) fill(p, got[PEOPLE_INDEX[who]]); else load(who).then(D => fill(p, D)); return p;
}
function animate(p, t, walking, carry, wave) {
  const u = p.userData; if (!u.bones) return; const b = i => u.bones[B[i]], d = u.D.d, dt = Math.min(.1, Math.max(0, t - (u.t ?? t))), q = t + u.seed; u.t = t;
  u.walk += ((walking ? 1 : 0) - u.walk) * Math.min(1, dt * 9); u.carry = (u.carry || 0) + ((carry ? 1 : 0) - (u.carry || 0)) * Math.min(1, dt * 9); u.wave = (u.wave || 0) + ((wave ? 1 : 0) - (u.wave || 0)) * Math.min(1, dt * 6);
  const k = u.walk, c = u.carry, wv = u.wave, old = d.old ? 1 : 0, ph = t * (u.rate || (old ? 7 : 8.5)) + u.seed, s = Math.sin(ph), L = (d.robe ? .34 : .52) * (old ? .7 : 1) * k, br = Math.sin(q * 1.7), sw = Math.sin(q * .62) * (1 - k);
  const leg = (S, v, vv) => { b("leg" + S).rotation.x = -v * L; const kn = Math.max(0, vv) * L * 1.35 + .05 * k; b("shin" + S).rotation.x = kn; b("foot" + S).rotation.x = Math.max(-.3, v * L - kn) * .5; };
  leg("L", s, -Math.cos(ph) * -1); leg("R", -s, Math.cos(ph) * -1);
  u.bones[0].position.y = u.y0 - k * (d.robe ? .9 : 1.8) * (1 - Math.cos(ph * 2)) * .5; u.bones[0].rotation.set(0, s * .07 * k, sw * .012); b("spine").rotation.set(d.old + br * .007 - c * .05, -s * .1 * k + sw * .03, -sw * .02);
  const cane = u.hold, sp = br * .012;
  b("armL").rotation.set(s * .42 * k * (1 - c) - 1.0 * c, 0, .02 + sp + .02 * c); b("foreL").rotation.set(-.16 * k - c * .42, 0, -.1 * c);
  b("armR").rotation.set((-s * .42 * k * (cane ? .4 : 1)) * (1 - c) - 1.0 * c - wv * .2, 0, -.02 - sp - wv * 1.75); b("foreR").rotation.set(-.16 * k - c * .42, 0, .1 * c - wv * (.75 + Math.sin(t * 7) * .32));
  const look = Math.sin(q * .43) * Math.sin(q * .27) * .2 * (1 - k); b("head").rotation.set(-d.old * .85 + Math.sin(q * 1.1) * .018 + (u.talk > t ? Math.sin(t * 5.3) * .035 : 0), look + (u.talk > t ? Math.sin(t * 2.1) * .06 : 0), sw * .03);
  // الوش
  let ch = false; for (let i = 0; i < 3; i++) { const v = u.want[i], n = u.w[i] + (v - u.w[i]) * Math.min(1, dt * 8 || 1); if (Math.abs(n - u.w[i]) > .002) { u.w[i] = n; ch = true; } }
  const tk = u.talk > t ? Math.max(0, .5 + .5 * Math.sin(t * 17) * Math.sin(t * 6.1 + 1)) * 1.1 : 0, bt = (q * .31) % 1, bl = bt < .05 ? Math.sin(bt / .05 * Math.PI) : 0;
  if (Math.abs(tk - u.w[3]) > .03 || (!tk && u.w[3])) { u.w[3] = tk; ch = true; } if (Math.abs(bl - u.w[4]) > .05 || (!bl && u.w[4])) { u.w[4] = bl; ch = true; } if (ch) mix(p);
}
function dispose(p) { const u = p.userData; u.then = null; if (u.mesh) { u.mesh.skeleton.dispose(); ["normal", "uv", "color", "skinIndex", "skinWeight"].forEach(k => u.mesh.geometry.deleteAttribute(k)); u.mesh.geometry.setIndex(null); u.mesh.geometry.dispose(); } }

/* صورة وش الشخصية للكروت والقوايم */
let R, S, C;
function face(who, mood, ok) {
  const key = who + ":" + mood; if (faces[key]) return ok(faces[key]);
  load(who).then(D => {
    if (!R) {
      R = new T.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true }); R.setSize(220, 220, false); R.toneMapping = T.NeutralToneMapping; S = new T.Scene(); C = new T.PerspectiveCamera(20, 1, 1, 500);
      S.add(new T.HemisphereLight("#ffffff", "#c9a98a", 2.1)); const l = new T.DirectionalLight("#fff1de", 2.2); l.position.set(-.6, .8, .9); S.add(l);
    }
    const p = make(who); p.userData.setMood(mood); [0, 1, 2].forEach(i => { p.userData.w[i] = p.userData.want[i]; }); mix(p); S.add(p); const e = D.d.eye, y = e[1] * SCALE; C.position.set(-9, y + 2, 76); C.lookAt(0, y - 1.5, 0); R.render(S, C);
    faces[key] = R.domElement.toDataURL("image/webp", .85); p.removeFromParent(); dispose(p); ok(faces[key]);
  });
}
PEOPLE = { make, load, animate, dispose, face, KEEPER: "صاحب المحل", say(p, t, sec) { if (p) p.userData.talk = t + sec; } };
}
