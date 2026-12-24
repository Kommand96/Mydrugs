// Joi 6.5.4: il parlante delle risposte sì/no (mondo64.js, 6.4) riscritto sopra il modello RSA generale.
// Vecchio: S1(u|p) ∝ exp(α·(p·log L0(sì|u) + (1−p)·log L0(no|u)) − costo)       (costo FUORI da α)
// Nuovo:   l'equazione (3) del handout con la credenza (Goodman & Stuhlmüller 2013), costo DENTRO α: C = −costo/α.
// Si confrontano scelta e distribuzione su 100 001 credenze e sui valori di α 1, 2, 3 (quello usato), 4, 6.
'use strict';
const R = require('../js/rsa.js');
const S = require('../js/rsa_mondo.js');
// copiato alla lettera dalla pagina 6.5.3, righe 1871–1882 della parte testuale
const ENUNCIATI = [
  { k: 'si', L0: 0.97, costo: 0 }, { k: 'prob_si', L0: 0.78, costo: 0.15 }, { k: 'incerto', L0: 0.5, costo: 0.35 },
  { k: 'prob_no', L0: 0.22, costo: 0.15 }, { k: 'no', L0: 0.03, costo: 0 },
];
function vecchio(p, alfa) {
  const sc = ENUNCIATI.map(u => alfa * (p * Math.log(u.L0) + (1 - p) * Math.log(1 - u.L0)) - u.costo);
  const m = Math.max(...sc), z = sc.reduce((a, x) => a + Math.exp(x - m), 0);
  const pr = sc.map(x => Math.exp(x - m) / z);
  let best = 0; pr.forEach((x, i) => { if (x > pr[best]) best = i; });
  return { u: ENUNCIATI[best].k, distrib: pr };
}
let diverse = 0, dmax = 0, n = 0;
const soglie = {};
for (const alfa of [1, 2, 3, 4, 6]) {
  let prima = null;
  for (let i = 0; i <= 100000; i++) {
    const p = i / 100000, a = vecchio(p, alfa), b = S.parlante(p, alfa);
    n++;
    if (a.u !== b.u) diverse++;
    for (let k = 0; k < 5; k++) dmax = Math.max(dmax, Math.abs(a.distrib[k] - b.distrib[k]));
    if (alfa === 3 && a.u !== prima) { soglie[p.toFixed(5)] = a.u; prima = a.u; }
  }
}
console.log(`credenze provate: ${n}; scelte diverse: ${diverse}; differenza massima nelle distribuzioni: ${dmax.toExponential(2)}`);
console.log('con α = 3 (quello della pagina) Joi passa da un enunciato all\'altro a queste credenze:', soglie);
const L1 = S.ascoltatoreSiNo(3);
console.log('ascoltatore pragmatico L1(vero | enunciato), α = 3:', Object.fromEntries(S.ENUNCIATI.map((u, i) => [u.k, +L1[i][0].toFixed(4)])));
console.log('ascoltatore della credenza (estensione), α = 3:', S.ascoltatoreCredenza(3).map(x => `${x.k}: media ${x.media.toFixed(3)}, 90 % in [${x.da}, ${x.a}]`));
process.exit(diverse === 0 && dmax < 1e-12 ? 0 : 1);
