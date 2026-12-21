// Prova di parità: le caratteristiche, i vettori di contesto e le prime 5 risposte di sft655.js
// devono coincidere con il riferimento Python (parita_rif.py) sugli stessi pesi quantizzati.
// Uso: node parita.js <cartella esportata> <casi.json>
const fs = require('fs'), zlib = require('zlib'), path = require('path');
require(path.join(__dirname, '..', 'js', 'sft655.js'));
const S = globalThis.JoiSFT;
const [cart, casiP] = process.argv.slice(2);
S.usaModello(S.daBuffer(new Uint8Array(zlib.gunzipSync(fs.readFileSync(path.join(cart, 'modello.bin.gz'))))));
const casi = JSON.parse(fs.readFileSync(casiP, 'utf8'));
const lingue = [...new Set(casi.map(c => c.L))];
for (const L of lingue) S._bancaDa(L, JSON.parse(zlib.gunzipSync(fs.readFileSync(path.join(cart, `banca_${L}.json.gz`))).toString('utf8')),
  new Uint8Array(zlib.gunzipSync(fs.readFileSync(path.join(cart, `vettori_${L}.bin.gz`)))));
// i vettori di risposta calcolati qui (senza blocco precalcolato) devono coincidere con quelli di Python
let maxR = 0;
for (const L of lingue) { const c = casi.find(x => x.L === L); const B = S._banche[L];
  c.rif_r.idx.forEach((i, n) => { const v = S.risposta(B.testi[i]); for (let j = 0; j < v.length; j++) maxR = Math.max(maxR, Math.abs(v[j] - c.rif_r.r[n][j])); }); }
let featDiv = 0, maxDiff = 0, top1 = 0, top5 = 0, n = 0, maxCos = 0, maxPg = 0;
for (const c of casi) {
  const f = S.caratteristiche(c.u).sort((a, b) => a - b);
  if (JSON.stringify(f) !== JSON.stringify(c.feat)) { featDiv++; if (featDiv < 4) console.log('caratteristiche diverse:', JSON.stringify(c.u)); }
  const v = S.contesto(c.u, c.p);
  for (let i = 0; i < v.length; i++) maxDiff = Math.max(maxDiff, Math.abs(v[i] - c.c[i]));
  if (c.pg != null) maxPg = Math.max(maxPg, Math.abs(S.probProblematica(v) - c.pg));
  const B = S._banche[c.L], k = v.length, sc = [];
  for (let i = 0; i < B.testi.length; i++) { let s = 0; for (let j = 0; j < k; j++) s += v[j] * B.Q[i * k + j]; sc.push([s * B.S[i], i]); }
  sc.sort((a, b) => b[0] - a[0] || a[1] - b[1]);
  const t = sc.slice(0, 5).map(x => x[1]);
  // pareggi quasi esatti (differenza < 1e-5) possono scambiare l'ordine: contano come uguali
  const ok1 = t[0] === c.top[0] || Math.abs(sc[0][0] - c.cos[0]) < 1e-5 && Math.abs(c.cos[0] - c.cos[1]) < 1e-5;
  top1 += ok1 ? 1 : 0; top5 += JSON.stringify(t) === JSON.stringify(c.top) ? 1 : 0; n++;
  maxCos = Math.max(maxCos, Math.abs(sc[0][0] - c.cos[0]));
}
const ris = { casi: n, diff_max_vettori_risposta: maxR, caratteristiche_diverse: featDiv, diff_max_contesto: maxDiff, diff_max_coseno_primo: maxCos, prima_uguale: top1, prime5_uguali: top5, diff_max_cancello: maxPg };
console.log(JSON.stringify(ris));
process.exit(featDiv === 0 && top1 === n && maxDiff < 1e-4 && maxR < 1e-4 && maxPg < 1e-4 ? 0 : 1);
