// Prova di parità fra gnomon65.js (gnomon riscritto in JavaScript) e il gnomon vero (wheel 1.4.0, Python nativo).
// Uso: node parita_gnomon65.js [python] [turni] [semi]  — GPL-3.0
// Genera sequenze pseudo-casuali di turni (previsione, valori reali, salvataggi e ricaricamenti, serie che mancano, valori
// uguali, estremi), le passa a entrambi e confronta ogni numero: la parità è richiesta bit per bit (differenza 0).
'use strict';
const fs = require('fs'), path = require('path'), os = require('os'), { execFileSync } = require('child_process');
const G = require('../gnomon65.js');
const PY = process.argv[2] || 'python3', TURNI = +process.argv[3] || 400, SEMI = (process.argv[4] || '1,2,3').split(',').map(Number);
function rng(s) { return () => { s = (s * 1103515245 + 12345) % 2147483648; return s / 2147483648; }; }
const SERIE = { esito: [-1, 1, 0], eco: [0, 1, 0], coinvolgimento: [0, 6, 1.5], sorpresa: [0, 10, 1], emozione: [-1, 1, 0] };
function passi(seme) {
  const r = rng(seme), P = [], ar = [];
  const v = (lo, hi) => { const u = r(); return u < 0.1 ? lo : u < 0.2 ? hi : u < 0.25 ? 0 : lo + (hi - lo) * r(); };
  for (let i = 0; i < 40; i++) {   // aritmetica: valori di scale molto diverse, cancellazioni, ripetizioni
    const n = 1 + Math.floor(r() * 12), xs = [];
    for (let j = 0; j < n; j++) xs.push((r() - 0.5) * Math.pow(10, Math.floor(r() * 32) - 16) * (r() < 0.1 ? 1e15 : 1));
    if (i % 5 === 0) xs.push(-xs[0], 0.1, 0.2, 0.3);
    ar.push(xs);
  }
  for (let t = 0; t < TURNI; t++) {
    const punti = {}, reali = {}, neutri = {}, scale = {};
    for (const [s, [lo, hi, ne]] of Object.entries(SERIE)) {
      neutri[s] = ne; scale[s] = hi - lo;
      if (r() < 0.95) punti[s] = v(lo, hi);
      if (r() < 0.95) reali[s] = r() < 0.15 ? Math.round(v(lo, hi)) : v(lo, hi);
    }
    if (r() < 0.9) P.push({ op: 'prevedi', arg: { punti, neutri } });
    P.push({ op: 'osserva', arg: { reali, scale } });
    if (t % 50 === 17) P.push({ op: 'riassunto' });
    if (t % 97 === 41) P.push({ op: 'salva' });
  }
  P.push({ op: 'riassunto' });
  return { aritmetica: ar, passi: P };
}
function lato_js(d) {
  const out = { aritmetica: [], passi: [] };
  for (const xs of d.aritmetica) out.aritmetica.push({ fsum: G.fsum(xs), media: G.media(xs), metriche: G.metriche(xs.map((x, i) => [x, xs[xs.length - 1 - i]])) });
  let P = new G.Previsore();
  for (const p of d.passi) {
    if (p.op === 'prevedi') out.passi.push(P.prevedi(JSON.parse(JSON.stringify(p.arg))));
    else if (p.op === 'osserva') out.passi.push(P.osserva(JSON.parse(JSON.stringify(p.arg))));
    else if (p.op === 'riassunto') { const r = P.riassunto(); out.passi.push({ serie: r.serie, orologio: r.orologio }); }
    else if (p.op === 'salva') { P = G.Previsore.importa(JSON.parse(JSON.stringify(P.esporta()))); out.passi.push({ salvato: true }); }
  }
  return out;
}
// confronto profondo: stesse chiavi, stesse stringhe, numeri identici (Object.is, con 1 e 1.0 uguali come in JSON)
function confronta(a, b, via, diff) {
  if (typeof a === 'number' && typeof b === 'number') {
    if (!(a === b || (isNaN(a) && isNaN(b)))) diff.push({ via, js: a, py: b, d: Math.abs(a - b) });
    return 1;
  }
  if (a === null || b === null || typeof a !== 'object' || typeof b !== 'object') { if (a !== b) diff.push({ via, js: a, py: b }); return 1; }
  const k = new Set([...Object.keys(a), ...Object.keys(b)]); let n = 0;
  for (const c of k) {
    if (!(c in a) || !(c in b)) { diff.push({ via: via + '.' + c, manca: c in a ? 'py' : 'js' }); continue; }
    n += confronta(a[c], b[c], via + '.' + c, diff);
  }
  return n;
}
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'parita65-')), esito = { turni: TURNI, semi: [], ok: true };
for (const seme of SEMI) {
  const d = passi(seme), fin = path.join(dir, 'p' + seme + '.json'), fout = path.join(dir, 'o' + seme + '.json');
  fs.writeFileSync(fin, JSON.stringify(d));
  let t = Date.now(); execFileSync(PY, [path.join(__dirname, 'parita_gnomon65.py'), fin, fout], { stdio: 'inherit' }); const msPy = Date.now() - t;
  t = Date.now(); const js = lato_js(d); const msJs = Date.now() - t;
  const py = JSON.parse(fs.readFileSync(fout, 'utf8')), diff = [];
  const n = confronta({ a: js.aritmetica, p: js.passi }, { a: py.aritmetica, p: py.passi }, '', diff);
  const valutate = js.passi.reduce((s, o) => s + Object.values(o).filter(x => x && x.errori).length, 0);
  esito.semi.push({ seme, passi: d.passi.length, valutazioni: valutate, valori_confrontati: n, differenze: diff.length, prime: diff.slice(0, 5), ms_python: msPy, ms_js: msJs });
  if (diff.length) esito.ok = false;
  console.log('seme', seme, 'passi', d.passi.length, 'valutazioni', valutate, 'valori', n, 'differenze', diff.length, 'ms py/js', msPy, msJs);
  if (diff.length) console.log(diff.slice(0, 5));
}
fs.writeFileSync(path.join(__dirname, 'parita_gnomon65.json'), JSON.stringify(esito, null, 1));
console.log(esito.ok ? 'PARITÀ: tutti i valori identici' : 'PARITÀ FALLITA');
process.exit(esito.ok ? 0 : 1);
