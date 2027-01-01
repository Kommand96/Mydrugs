/* Joi 6.9.7 — la stanza simulata: ciò che Joi può guardare. GPL-3.0.
 * Luminanze vere (cd/m²): la finestra segue l'ora, la lampada si accende la sera. Nessuna immagine dal mondo di chi usa la pagina: è tutta disegnata qui.
 * La stessa stanza si disegna per chi guarda la scheda e, otto volte per fotogramma (2 occhi × 4 campi), per gli occhi di Joi. */
'use strict';
const JoiStanza = (function () {
  const CLASSI = ['palla', 'cubo', 'tazza', 'libro', 'lampada', 'pianta', 'tavolo', 'sedia', 'finestra', 'porta', 'quadro', 'bottiglia', 'mela', 'orologio', 'tappeto', 'altro'];
  const PARETI = { x0: -4, x1: 4, y0: -5, y1: 2.6, h: 2.7 }, FIN = { x: -4, y: -1.6, z: 1.45, ly: 1.7, lz: 1.35 };   // Joi parte da (0, 0) e guarda verso −y; la finestra è nella parete alla sua destra (x negativo)
  const mat = (r, g, b) => [r, g, b];      // riflettanze lineari
  /** le cose della stanza: ogni cosa ha una classe, un posto (al centro della base) e dei pezzi [forma, centro, mezze misure, colore, giro z] */
  function arredo(caso) {
    const u = caso || (() => .5), c = (a, b) => a + (b - a) * u(), scegli = v => v[Math.min(v.length - 1, Math.floor(u() * v.length))], F = !!caso;
    const COL = [mat(.62, .06, .05), mat(.06, .16, .55), mat(.08, .38, .10), mat(.70, .48, .04), mat(.62, .22, .03), mat(.35, .06, .38), mat(.72, .70, .66), mat(.05, .05, .055), mat(.03, .35, .38), mat(.65, .28, .33)];
    const col = d => F ? scegli(COL).map(x => Math.min(.9, x * c(.75, 1.2))) : d, O = [];
    const cosa = (classe, p, pezzi, extra) => { O.push(Object.assign({ classe, p, pezzi, giro: 0 }, extra || {})); return O[O.length - 1]; };
    const legno = F ? scegli([mat(.32, .19, .10), mat(.18, .10, .055), mat(.5, .36, .22), mat(.6, .58, .55)]) : mat(.32, .19, .10);
    const tx = F ? c(-2.6, 2.6) : 1.35, ty = F ? c(-3.8, -2.2) : -2.7, tz = F ? c(.68, .8) : .74, lx = F ? c(.4, .7) : .6, ly = F ? c(.3, .45) : .38;
    cosa('tavolo', [tx, ty, 0], [['cubo', [0, 0, tz - .018], [lx, ly, .018], legno], ...[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([a, b]) => ['cubo', [a * (lx - .05), b * (ly - .05), tz / 2 - .018], [.024, .024, tz / 2 - .018], legno])]);
    const sul = () => [tx + c(-.8, .8) * lx, ty + c(-.7, .7) * ly, tz]; const posti = []; const libero = (r) => { for (let k = 0; k < 40; k++) { const p = sul(); if (posti.every(q => Math.hypot(q[0] - p[0], q[1] - p[1]) > q[3] + r)) { posti.push([...p, r]); return p; } } return sul(); };
    const ta = F ? libero(.07) : [tx - .32, ty + .16, tz], li = F ? libero(.14) : [tx + .05, ty + .1, tz], bo = F ? libero(.06) : [tx + .42, ty - .12, tz], me = F ? libero(.06) : [tx - .12, ty - .16, tz];
    const cT = col(mat(.72, .70, .66)); cosa('tazza', ta, [['cilindro', [0, 0, .05], [.041, .041, .05], cT], ['cilindro', [0, 0, .0985], [.035, .035, .002], mat(.05, .025, .012)], ['toro', [.052, 0, .05], [.024, .008, .024], cT]], { giro: c(-3, 3) });
    const cL = col(mat(.06, .16, .55)); cosa('libro', li, [['cubo', [0, 0, .017], [.075, .108, .017], cL], ['cubo', [.004, 0, .017], [.073, .105, .0145], mat(.75, .72, .62)]], { giro: F ? c(-3, 3) : .4 });
    const cB = col(mat(.03, .22, .08)); cosa('bottiglia', bo, [['cilindro', [0, 0, .1], [.036, .036, .1], cB], ['cono', [0, 0, .225], [.036, .036, .025], cB], ['cilindro', [0, 0, .275], [.0135, .0135, .03], cB], ['cilindro', [0, 0, .31], [.0145, .0145, .008], mat(.6, .55, .4)]]);
    const cM = F ? scegli([mat(.55, .04, .03), mat(.28, .42, .05), mat(.65, .42, .06)]) : mat(.55, .04, .03); cosa('mela', me, [['sfera', [0, 0, .036], [.038, .038, .036], cM], ['cilindro', [.002, 0, .078], [.0018, .0018, .009], mat(.12, .07, .03)]]);
    const cS = F ? scegli([legno, ...COL.slice(0, 3)]) : legno, sg = F ? c(-3, 3) : -.35, sp = F ? [tx + c(-.4, .4), ty + ly + c(.45, .8), 0] : [tx - .2, ty + .72, 0]; cosa('sedia', sp, [['cubo', [0, 0, .44], [.2, .2, .018], cS], ['cubo', [0, .19, .7], [.2, .014, .2], cS], ...[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([a, b]) => ['cubo', [a * .18, b * .18, .21], [.016, .016, .21], cS])], { giro: sg });
    const px = F ? c(-3.4, 3.4) : -2.6, py = F ? c(-4.5, -3.6) : -4.1, H = F ? c(.8, 1.3) : 1.05, foglie = []; { let s = 7; const r = F ? u : () => (s = (s * 16807) % 2147483647) / 2147483647; for (let k = 0; k < 26; k++) { const a = r() * 6.283, h = .45 + r() * .55, d = .05 + .28 * r() * (1.2 - Math.abs(h - .7)); foglie.push(['sfera', [d * Math.cos(a), d * Math.sin(a), H * h], [.11, .035, .06].map(x => x * (.8 + .5 * r())), mat(.05 + .04 * r(), .20 + .12 * r(), .035), a]); } }
    cosa('pianta', [px, py, 0], [['cono', [0, 0, .15], [.17, .17, .15], F ? col(mat(.42, .17, .08)) : mat(.42, .17, .08), 0, 1], ['cilindro', [0, 0, H * .4], [.014, .014, H * .36], mat(.16, .1, .05)], ...foglie]);
    const la = F ? [c(-3.4, 3.4), c(-4.6, -3.4), 0] : [2.95, -4.1, 0], hl = F ? c(1.35, 1.65) : 1.5; cosa('lampada', la, [['cilindro', [0, 0, .012], [.14, .14, .012], mat(.08, .08, .08)], ['cilindro', [0, 0, hl / 2], [.011, .011, hl / 2], mat(.08, .08, .08)], ['cono', [0, 0, hl], [.19, .19, .14], mat(.75, .68, .55), 0, 0, 1]], { luce: [la[0], la[1], hl] });
    const pl = F ? [c(-2.2, 2.2), c(-3.4, -1.2), 0] : [-.75, -1.9, 0], R = F ? c(.09, .16) : .12; cosa('palla', [pl[0], pl[1], R], [['sfera', [0, 0, 0], [R, R, R], col(mat(.62, .06, .05))]], { mobile: 1, raggio: R });
    const cu = F ? [c(-2.4, 2.4), c(-3.6, -1.3), 0] : [-1.65, -2.75, 0], K = F ? c(.12, .24) : .17; cosa('cubo', cu, [['cubo', [0, 0, K], [K, K, K], col(mat(.70, .48, .04))]], { giro: F ? c(-3, 3) : .5, mobile: 1, raggio: K });
    cosa('tappeto', F ? [c(-1.5, 1.5), c(-3, -1.5), 0] : [-.3, -2.1, 0], [['cubo', [0, 0, .004], [F ? c(.7, 1.1) : .95, F ? c(.5, .8) : .7, .004], F ? col(mat(.35, .08, .07)).map(x => x * .7) : mat(.27, .07, .06)]]);
    cosa('finestra', [FIN.x + .02, FIN.y, FIN.z], [['luce', [0, 0, 0], [.004, FIN.ly / 2, FIN.lz / 2], mat(1, 1, 1)], ['cubo', [.012, 0, 0], [.014, .022, FIN.lz / 2], mat(.72, .72, .7)], ['cubo', [.012, 0, FIN.lz / 2 + .03], [.02, FIN.ly / 2 + .06, .03], mat(.72, .72, .7)], ['cubo', [.012, 0, -FIN.lz / 2 - .03], [.03, FIN.ly / 2 + .06, .03], mat(.72, .72, .7)], ['cubo', [.012, FIN.ly / 2 + .03, 0], [.02, .03, FIN.lz / 2 + .06], mat(.72, .72, .7)], ['cubo', [.012, -FIN.ly / 2 - .03, 0], [.02, .03, FIN.lz / 2 + .06], mat(.72, .72, .7)]]);
    const cP = F ? scegli([mat(.55, .5, .42), legno, mat(.2, .28, .36)]) : mat(.42, .27, .15), pd = F ? c(-3, 0) : -1.2; cosa('porta', [PARETI.x1 - .03, pd, 1.02], [['cubo', [0, 0, 0], [.02, .42, 1.02], cP], ['sfera', [-.045, -.34, -.02], [.022, .022, .022], mat(.6, .5, .25)], ['cubo', [0, .46, .02], [.03, .035, 1.05], mat(.66, .64, .6)], ['cubo', [0, -.46, .02], [.03, .035, 1.05], mat(.66, .64, .6)]]);
    const qx = F ? c(-2.4, .4) : -.55, tinte = [0, 1, 2, 3].map(() => F ? scegli(COL) : null); const T = F ? tinte : [mat(.70, .48, .04), mat(.06, .16, .55), mat(.62, .06, .05), mat(.72, .70, .66)];
    cosa('quadro', [qx, PARETI.y0 + .025, F ? c(1.45, 1.7) : 1.6], [['cubo', [0, 0, 0], [.42, .018, .3], mat(.10, .06, .04)], ['cubo', [0, .008, 0], [.38, .014, .26], T[3]], ['cubo', [-.16, .012, .05], [.14, .012, .13], T[0]], ['cubo', [.14, .012, -.1], [.18, .012, .09], T[1]], ['sfera', [.17, .02, .11], [.07, .006, .07], T[2]]]);
    const oz = F ? c(1.8, 2.1) : 2.0, ox = F ? qx + c(1.2, 2.2) : 1.5; cosa('orologio', [ox, PARETI.y0 + .03, oz], [['disco', [0, 0, 0], [.16, .02, .16], mat(.05, .05, .055)], ['disco', [0, .012, 0], [.143, .012, .143], mat(.8, .8, .78)], ['lancetta', [0, .026, 0], [.006, .002, .075], mat(.03, .03, .03), 0, 'ore'], ['lancetta', [0, .028, 0], [.004, .002, .115], mat(.03, .03, .03), 0, 'minuti']]);
    return { cose: O, muro: F ? scegli([mat(.62, .60, .55), mat(.55, .60, .62), mat(.66, .58, .48), mat(.45, .52, .45)]) : mat(.62, .60, .55), pavimento: F ? scegli([mat(.30, .19, .11), mat(.38, .36, .33), mat(.22, .16, .12)]) : mat(.30, .19, .11) };
  }
  // ---------- le forme, a triangoli
  function forme() {
    const V = [], I = [], F = {}, tri = (nome, f) => { const a = I.length, b = V.length / 6; f(b); F[nome] = [a, I.length - a]; }, v = (p, n) => { V.push(...p, ...n); };
    tri('cubo', b => { let k = 0; for (const [a, s] of [[0, 1], [0, -1], [1, 1], [1, -1], [2, 1], [2, -1]]) { const n = [0, 0, 0]; n[a] = s; const u = (a + 1) % 3, w = (a + 2) % 3; for (const [x, y] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const p = [0, 0, 0]; p[a] = s; p[u] = x; p[w] = y; v(p, n); } I.push(b + k, b + k + 1, b + k + 2, b + k, b + k + 2, b + k + 3); k += 4; } });
    tri('sfera', b => { const M = 28, P = 16; for (let i = 0; i <= P; i++) for (let j = 0; j <= M; j++) { const t = Math.PI * i / P, f = 2 * Math.PI * j / M, p = [Math.sin(t) * Math.cos(f), Math.sin(t) * Math.sin(f), Math.cos(t)]; v(p, p); } for (let i = 0; i < P; i++) for (let j = 0; j < M; j++) { const a = b + i * (M + 1) + j; I.push(a, a + M + 1, a + 1, a + 1, a + M + 1, a + M + 2); } });
    const giro = (nome, r0, r1, tappi) => tri(nome, b => { const M = 28; let k = 0; const nz = (r0 - r1) / 2, q = Math.hypot(1, nz); for (let j = 0; j <= M; j++) { const f = 2 * Math.PI * j / M, c = Math.cos(f), s = Math.sin(f); v([r0 * c, r0 * s, -1], [c / q, s / q, nz / q]); v([r1 * c, r1 * s, 1], [c / q, s / q, nz / q]); k += 2; } for (let j = 0; j < M; j++) { const a = b + 2 * j; I.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); } if (tappi) for (const [z, r] of [[-1, r0], [1, r1]]) { const c0 = b + k; v([0, 0, z], [0, 0, z]); k++; for (let j = 0; j <= M; j++) { const f = 2 * Math.PI * j / M; v([r * Math.cos(f), r * Math.sin(f), z], [0, 0, z]); k++; } for (let j = 0; j < M; j++) I.push(c0, c0 + 1 + j, c0 + 2 + j); } });
    giro('cilindro', 1, 1, 1); giro('cono', 1, .375, 1); giro('conoinv', .72, 1, 1); giro('paralume', 1, .62, 0);
    tri('disco', b => { const M = 36; let k = 0; for (const s of [1, -1]) { v([0, s, 0], [0, s, 0]); const c0 = b + k++; for (let j = 0; j <= M; j++) { const f = 2 * Math.PI * j / M; v([Math.cos(f), s, Math.sin(f)], [0, s, 0]); k++; } for (let j = 0; j < M; j++) I.push(c0, c0 + 1 + j, c0 + 2 + j); } const c1 = b + k; for (let j = 0; j <= M; j++) { const f = 2 * Math.PI * j / M, n = [Math.cos(f), 0, Math.sin(f)]; v([n[0], -1, n[2]], n); v([n[0], 1, n[2]], n); } for (let j = 0; j < M; j++) { const a = c1 + 2 * j; I.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } });
    tri('toro', b => { const M = 18, P = 8; for (let i = 0; i <= M; i++) for (let j = 0; j <= P; j++) { const a = 2 * Math.PI * i / M, f = 2 * Math.PI * j / P, r = 1 + .28 * Math.cos(f); v([r * Math.cos(a), .28 * 3 * Math.sin(f), r * Math.sin(a)], [Math.cos(f) * Math.cos(a), Math.sin(f), Math.cos(f) * Math.sin(a)]); } for (let i = 0; i < M; i++) for (let j = 0; j < P; j++) { const a = b + i * (P + 1) + j; I.push(a, a + P + 1, a + 1, a + 1, a + P + 1, a + P + 2); } });
    tri('lancetta', b => { let k = 0; for (const s of [1, -1]) { for (const [x, z] of [[-1, -.15], [1, -.15], [1, 1], [-1, 1]]) v([x, s, z], [0, s, 0]); I.push(b + k, b + k + 1, b + k + 2, b + k, b + k + 2, b + k + 3); k += 4; } });
    F.luce = F.cubo; return { V: new Float32Array(V), I: new Uint32Array(I), F };
  }
  // ---------- luce: quanta ne entra a quest'ora, quanta ne fa la lampada
  function luci(ora, lampada, modo) {
    const h = modo === 'giorno' ? 12 : modo === 'sera' ? 21 : modo === 'buio' ? 2 : ora, s = Math.sin(Math.PI * (h - 6.5) / 12.5), alt = h > 6.5 && h < 19 ? s : -Math.min(1, Math.min(Math.abs(h - 6.5), Math.abs(h - 19), Math.abs(h - 24 - 6.5)) / 1.6);
    // luminanza del cielo (cd/m²): da 4000 a mezzogiorno a 0,003 di notte, passando per il crepuscolo
    const cielo = alt > 0 ? 40 + 3960 * alt : 40 * Math.pow(10, -4.1 * Math.min(1, -alt)), caldo = Math.max(0, 1 - Math.abs(alt) * 3);
    const accesa = lampada === undefined || lampada === null ? (modo ? modo === 'sera' : h >= 18.5 && h < 23.5 || h >= 6 && h < 7) : lampada;
    return { cielo, colCielo: [1 + .25 * caldo, 1 - .05 * caldo, 1.05 - .45 * caldo], lampada: accesa ? 1 : 0, lumen: 1100, colLampada: [1.55, .95, .42] };   // riferite alla luminanza 1
  }
  const VS = `#version 300 es
layout(location=0) in vec3 aP; layout(location=1) in vec3 aN;
uniform mat4 uVP; uniform vec3 uC, uS, uO, uQ; uniform vec4 uG; out vec3 vP, vN, vL;
void main() {
  vec3 p = aP * uS, n = aN / max(uS, vec3(1e-6)); float g = uQ.x; // lancette: giro attorno a y
  if (g != 0.0) { p = vec3(cos(g) * p.x + sin(g) * p.z, p.y, -sin(g) * p.x + cos(g) * p.z); }
  p = vec3(uG.x * p.x - uG.y * p.y, uG.y * p.x + uG.x * p.y, p.z) + uC; n = vec3(uG.x * n.x - uG.y * n.y, uG.y * n.x + uG.x * n.y, n.z);
  p = vec3(uG.z * p.x - uG.w * p.y, uG.w * p.x + uG.z * p.y, p.z) + uO; n = vec3(uG.z * n.x - uG.w * n.y, uG.w * n.x + uG.z * n.y, n.z);
  vP = p; vN = n; vL = aP; gl_Position = uVP * vec4(p, 1.0);
}`;
  const LUCE_GLSL = `
uniform vec3 uCielo, uLamp, uLampP, uAmb; uniform vec4 uOmb[12]; uniform int uNomb; uniform vec4 uFin; uniform float uTuttaScala;
// illuminamento di un rettangolo di luce diffusa (Lambert): somma sugli spigoli del poligono; la parte sotto l'orizzonte della superficie si taglia per approssimazione
float spigolo(vec3 a, vec3 b, vec3 n) { float c = clamp(dot(a, b), -0.99999, 0.99999), t = acos(c); vec3 k = cross(a, b); float s = length(k); return s < 1e-6 ? 0.0 : t * dot(k / s, n); }
float finestra(vec3 p, vec3 n) { if (p.x < uFin.x + 0.001) return 0.0; vec3 A[4]; A[0] = vec3(uFin.x, uFin.y - ${(FIN.ly / 2).toFixed(3)}, uFin.z - ${(FIN.lz / 2).toFixed(3)}); A[1] = A[0] + vec3(0.0, ${FIN.ly.toFixed(3)}, 0.0); A[2] = A[1] + vec3(0.0, 0.0, ${FIN.lz.toFixed(3)}); A[3] = A[0] + vec3(0.0, 0.0, ${FIN.lz.toFixed(3)});
  for (int i = 0; i < 4; i++) { vec3 d = A[i] - p; float h = dot(d, n); if (h < 0.0) d -= n * h; d += n * 1e-4; A[i] = d / max(length(d), 1e-5); } float s = 0.0; for (int i = 0; i < 4; i++) s += spigolo(A[i], A[(i + 1) & 3], n); return abs(s) * 0.5; }
// quanto è chiuso il punto vicino alle cose e agli angoli: ombre morbide di contatto
float contatto(vec3 p, vec3 n) { float o = 1.0; for (int i = 0; i < uNomb; i++) { vec3 d = vec3(uOmb[i].xy - p.xy, 0.0); float z = uOmb[i].z - p.z; if (z < -0.02 || n.z < 0.5) continue; float r = max(uOmb[i].w, 0.01), q = dot(d.xy, d.xy) / (r * r), k = 1.0 / (1.0 + 6.0 * max(z, 0.0) / r); o *= 1.0 - 0.62 * k * exp(-q * (1.2 + k)); }
  vec3 w = vec3(min(p.x - ${PARETI.x0.toFixed(1)}, ${PARETI.x1.toFixed(1)} - p.x), min(p.y - (${PARETI.y0.toFixed(1)}), ${PARETI.y1.toFixed(1)} - p.y), min(p.z, ${PARETI.h.toFixed(1)} - p.z)); vec3 a = 1.0 - 0.28 * exp(-max(w, 0.0) / 0.16) * (1.0 - abs(n)); return o * a.x * a.y * a.z; }
vec3 illumina(vec3 p, vec3 n, float sF, float sL) {      // illuminamento diviso π, per colore: moltiplicato per la riflettanza dà cd/m²
  vec3 e = uCielo * finestra(p, n) / 3.14159 * sF; vec3 d = uLampP - p; float r2 = dot(d, d); d /= sqrt(r2);
  e += uLamp * (max(dot(n, d), 0.0) * 0.55 + 0.05) / (4.0 * 3.14159 * max(r2, 0.04)) / 3.14159 * (0.35 + 0.65 * smoothstep(0.25, 0.75, abs(d.z))) * sL;   // il paralume manda la luce soprattutto in alto e in basso
  return (e + uAmb) * contatto(p, n);
}`;
  const FS = `#version 300 es
precision highp float; in vec3 vP, vN, vL; uniform vec3 uCol, uCam; uniform float uEsp; uniform int uTipo; uniform float uId; uniform vec3 uCieloC;
${LUCE_GLSL}
uniform highp sampler2DShadow uOmbra; uniform mat4 uLuceVP; uniform int uOmbreDa;      // l'ombra di Joi: 1 dalla finestra, 2 dalla lampada, 0 nessuna
float ombra(vec3 p, vec3 n) { vec4 h = uLuceVP * vec4(p + n * 0.01, 1.0); vec3 s = h.xyz / h.w * 0.5 + 0.5; if (any(lessThan(s, vec3(0.0))) || any(greaterThan(s, vec3(1.0)))) return 1.0; float o = 0.0; for (int i = -2; i <= 2; i++) for (int j = -2; j <= 2; j++) o += texture(uOmbra, vec3(s.xy + vec2(i, j) * (uOmbreDa == 1 ? 0.007 : 0.0025), s.z - 0.002)); return o / 25.0; }
out vec4 o;
float caso(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void main() {
  if (uId > 0.0) { o = vec4(uId); return; }      // per le prove: che cosa c'è davvero in quel punto
  vec3 n = normalize(vN); if (dot(n, uCam - vP) < 0.0) n = -n; vec3 c = uCol, L;
  if (uTipo == 1) { vec2 q = vec2(vP.x / 0.12, vP.y / 1.1); float r = floor(q.x); q.y += 0.37 * r; float t = caso(vec2(r, floor(q.y))); vec2 f = fract(q); float g = smoothstep(0.0, 0.025, f.x) * smoothstep(1.0, 0.975, f.x) * smoothstep(0.0, 0.004, f.y); c *= (0.78 + 0.44 * t) * (0.55 + 0.45 * g) * (0.95 + 0.05 * sin(vP.y * 60.0 + 9.0 * t + 6.0 * sin(vP.x * 25.0))); }      // listoni di legno
  if (uTipo == 3) c *= 0.94 + 0.06 * step(0.5, fract(vP.z * 9.0 + 0.5 * floor(vP.x * 9.0)));
  if (uTipo == 2) { float z = clamp(vP.z / 2.7, 0.0, 1.0); float a = clamp(vL.z * 0.5 + 0.5, 0.0, 1.0); L = uCieloC * mix(vec3(0.75, 0.85, 0.7) * 0.35, mix(vec3(1.0), vec3(0.8, 0.95, 1.25), a), smoothstep(0.28, 0.34, a + 0.04 * sin(vP.y * 7.0) + 0.02 * sin(vP.y * 23.0))); }      // fuori: prato e cielo
  else { float q = uOmbreDa > 0 ? ombra(vP, n) : 1.0; L = c * illumina(vP, n, uOmbreDa == 1 ? mix(0.35, 1.0, q) : 1.0, uOmbreDa == 2 ? mix(0.2, 1.0, q) : 1.0); }
  if (uTipo == 4) L += uLamp * vec3(1.0, 0.92, 0.8) * 1.15;                       // il paralume acceso
  if (isnan(L.r + L.g + L.b) || isinf(L.r + L.g + L.b)) L = c * uAmb;
  o = vec4(L * uEsp, distance(uCam, vP)); if (uTuttaScala > 0.0) { vec3 x = L * uTuttaScala; x = x * (2.51 * x + 0.03) / (x * (2.43 * x + 0.59) + 0.14); o = vec4(pow(clamp(x, 0.0, 1.0), vec3(1.0 / 2.2)), 1.0); }
}`;
  class Stanza {
    constructor(gl, compila, caso) {
      this.gl = gl; const G = forme(); this.F = G.F; this.pr = compila(VS, FS); this.vao = gl.createVertexArray(); gl.bindVertexArray(this.vao); const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, G.V, gl.STATIC_DRAW);
      gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 24, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 24, 12); const i = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, i); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, G.I, gl.STATIC_DRAW); gl.bindVertexArray(null);
      this.arreda(caso); this.ora = 12; this.modo = null; this.lampada = null; this.aggiorna();
    }
    arreda(caso) { const A = arredo(caso); this.cose = A.cose; this.muro = A.muro; this.pavimento = A.pavimento; this.palla = A.cose.find(x => x.classe === 'palla'); }
    aggiorna() {      // la luce che rimbalza: flusso medio che entra, diviso per ciò che le superfici assorbono
      const l = this.L = luci(this.ora, this.lampada, this.modo), A = 2 * (8 * 7.6 + 8 * 2.7 + 7.6 * 2.7), rho = .45, Ff = l.cielo * Math.PI * FIN.ly * FIN.lz * .5, Fl = l.lampada * l.lumen, k = rho / (1 - rho) / A / Math.PI;
      this.amb = [0, 1, 2].map(c => k * (Ff * l.colCielo[c] + Fl * l.colLampada[c]) * [1.05, 1, .92][c] + .0004); this.lux = Math.PI * (.2126 * this.amb[0] + .7152 * this.amb[1] + .0722 * this.amb[2]) * 1.6;
    }
    /** luce diretta (illuminamento diviso π) che arriva in un punto dalla finestra e dalla lampada, su una superficie rivolta verso di loro */
    diretta(p) { const l = this.L, dx = Math.max(.1, p[0] - FIN.x), r2 = dx * dx + (p[1] - FIN.y) ** 2 + (p[2] - FIN.z) ** 2, A = FIN.ly * FIN.lz, la = this.cose.find(x => x.luce); let e = l.cielo * A * dx / Math.sqrt(r2) / (Math.PI * r2 + A); if (la) { const d2 = Math.max(.04, (p[0] - la.luce[0]) ** 2 + (p[1] - la.luce[1]) ** 2 + (p[2] - la.luce[2]) ** 2); e += l.lampada * l.lumen * .5 / (4 * Math.PI * d2) / Math.PI; } return e; }
    /** uniform di luce, anche per la pelle di Joi */
    luce(U) {
      const gl = this.gl, l = this.L, la = this.cose.find(x => x.luce), O = []; for (const c of this.cose) { const r = { palla: c.raggio * 1.05, cubo: c.raggio * 1.5, pianta: .26, sedia: .3, lampada: .17, tazza: .06, bottiglia: .055, mela: .05, tavolo: .62 }[c.classe]; if (r) O.push([c.p[0], c.p[1], c.classe === 'tavolo' ? .7 : c.classe === 'sedia' ? .42 : c.classe === 'palla' ? c.p[2] - c.raggio : c.p[2], r]); } if (this.piedi) O.push(...this.piedi); O.length = Math.min(12, O.length);
      gl.uniform3fv(U.uCielo, l.colCielo.map(x => x * l.cielo)); gl.uniform3fv(U.uLamp, l.colLampada.map(x => x * l.lampada * l.lumen)); gl.uniform3fv(U.uLampP, la.luce); gl.uniform3fv(U.uAmb, this.amb); gl.uniform4fv(U.uOmb, O.flat()); gl.uniform1i(U.uNomb, O.length); gl.uniform4fv(U.uFin, [FIN.x + .02, FIN.y, FIN.z, 0]);
    }
    /** scala: null per gli occhi (cd/m² e distanza), un numero per lo schermo */
    disegna(VP, cam, scala, dietro, id) {
      const gl = this.gl, U = this.pr.U, l = this.L; gl.useProgram(this.pr.p); gl.uniformMatrix4fv(U.uVP, false, VP); gl.uniform3fv(U.uCam, cam); gl.uniform1f(U.uEsp, 1); gl.uniform1f(U.uTuttaScala, scala || 0); this.luce(U); gl.uniform3fv(U.uCieloC, l.colCielo.map(x => x * l.cielo)); gl.uniform1f(U.uId, id ? CLASSI.length : 0); gl.uniform1i(U.uOmbra, 5); gl.uniform1i(U.uOmbreDa, this.ombra ? this.ombra.da : 0); if (this.ombra) { gl.activeTexture(gl.TEXTURE5); gl.bindTexture(gl.TEXTURE_2D, this.ombra.tex); gl.uniformMatrix4fv(U.uLuceVP, false, this.ombra.VP); } gl.bindVertexArray(this.vao);
      const pezzo = (f, c, s, col, tipo, g, G, O, q) => { gl.uniform3fv(U.uC, c); gl.uniform3fv(U.uS, s); gl.uniform3fv(U.uCol, col); gl.uniform1i(U.uTipo, tipo); gl.uniform4f(U.uG, Math.cos(g), Math.sin(g), Math.cos(G), Math.sin(G)); gl.uniform3fv(U.uO, O); gl.uniform3f(U.uQ, q || 0, 0, 0); const [a, n] = this.F[f]; gl.drawElements(gl.TRIANGLES, n, gl.UNSIGNED_INT, 4 * a); };
      const P = PARETI, mx = (P.x0 + P.x1) / 2, my = (P.y0 + P.y1) / 2, lx = (P.x1 - P.x0) / 2, ly = (P.y1 - P.y0) / 2, e = .05, z = [0, 0, 0]; const fuori = (a, b) => dietro && (a * cam[0] > a * b);      // dall'esterno le pareti davanti non coprono la vista
      pezzo('cubo', [mx, my, -e], [lx, ly, e], this.pavimento, 1, 0, 0, z);
      if (!(dietro && cam[2] > P.h)) pezzo('cubo', [mx, my, P.h + e], [lx, ly, e], [.78, .77, .74], 0, 0, 0, z);
      const nasc = {}; const muro = (n, via, c, s) => { if (dietro && via) { nasc[n] = 1; return; } pezzo('cubo', c, s, this.muro, 0, 0, 0, z); };
      muro('x0', cam[0] < P.x0, [P.x0 - e, my, P.h / 2], [e, ly, P.h / 2]); muro('x1', cam[0] > P.x1, [P.x1 + e, my, P.h / 2], [e, ly, P.h / 2]); muro('y0', cam[1] < P.y0, [mx, P.y0 - e, P.h / 2], [lx, e, P.h / 2]); muro('y1', cam[1] > P.y1, [mx, P.y1 + e, P.h / 2], [lx, e, P.h / 2]);
      for (const c of this.cose) {
        if (c.classe === 'finestra' && nasc.x0 || c.classe === 'porta' && nasc.x1 || (c.classe === 'quadro' || c.classe === 'orologio') && nasc.y0) continue; if (this.senza && this.senza.has(c.classe)) continue;
        if (id) gl.uniform1f(U.uId, 1 + CLASSI.indexOf(c.classe));
        for (const [f, p, s, col, g, x, acceso] of c.pezzi) pezzo(f === 'cono' && x === 1 ? 'conoinv' : f === 'cono' && acceso ? 'paralume' : f, p, s, acceso && l.lampada ? col : col, f === 'luce' ? 2 : acceso ? 4 : 0, f === 'lancetta' ? 0 : g || 0, c.giro || 0, c.p, f === 'lancetta' ? -(x === 'ore' ? (this.ora % 12) / 12 : this.ora % 1) * 2 * Math.PI : 0);
      }
      gl.bindVertexArray(null);
    }
    /** gli ingombri sul pavimento, per non attraversare i mobili: [classe, x, y, raggio] */
    ingombri() { return this.cose.filter(c => ['tavolo', 'sedia', 'pianta', 'lampada', 'cubo', 'palla'].includes(c.classe)).map(c => [c.classe, c.p[0], c.p[1], { tavolo: .72, sedia: .32, pianta: .4, lampada: .22 }[c.classe] || c.raggio * 1.4]); }
  }
  return { Stanza, CLASSI, PARETI, FINESTRA: FIN, LUCE_GLSL, arredo, luci };
})();
if (typeof module !== 'undefined' && module.exports) module.exports = JoiStanza;
