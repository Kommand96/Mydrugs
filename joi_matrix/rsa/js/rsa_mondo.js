/* Joi 6.5.4 — rsa_mondo.js: il parlante delle risposte sì/no della 6.4 (mondo64.js), ora un gioco RSA vero.
 *
 * Stati R = {vero, falso}; messaggi M = sì, probabilmente sì, non so, probabilmente no, no; il lessico è graduato
 * (⟦sì⟧ = 0,97 vero / 0,03 falso, ecc.: i valori della 6.4), il prior piatto. Joi non conosce lo stato: ne ha una
 * credenza p tarata con Platt, e parla con il parlante a credenza (Goodman & Stuhlmüller 2013), che con p = 0 o 1 è
 * l'equazione (3) del handout.
 *
 * Il costo della 6.4 era fuori da α (− costo), nell'equazione (3) è dentro (α·(log + C)): C = −costo/α dà la stessa
 * funzione. prove/parita_parlante.js: 0 scelte diverse su 500 005 credenze, differenza massima ~1e-16.
 * Nuovo: l'ascoltatore L1, che dice che cosa capisce chi sente «probabilmente sì», e il ricordo dell'ultima scelta,
 * per poterla spiegare.
 */
(function (root) {
  'use strict';
  const RSA = root.JoiRSA || (typeof require === 'function' ? require('./rsa.js') : null);
  const ENUNCIATI = [
    { k: 'si', L0: 0.97, costo: 0, testo: 'sì' }, { k: 'prob_si', L0: 0.78, costo: 0.15, testo: 'probabilmente sì' },
    { k: 'incerto', L0: 0.5, costo: 0.35, testo: 'non ne sono sicura' },
    { k: 'prob_no', L0: 0.22, costo: 0.15, testo: 'probabilmente no' }, { k: 'no', L0: 0.03, costo: 0, testo: 'no' },
  ];
  const giochi = new Map();
  function giocoSiNo(alfa) {
    if (!giochi.has(alfa)) giochi.set(alfa, RSA.gioco({
      stati: ['vero', 'falso'], messaggi: ENUNCIATI.map((u) => u.k),
      lessico: ENUNCIATI.map((u) => [u.L0, 1 - u.L0]), prior: [0.5, 0.5],
      costi: ENUNCIATI.map((u) => (u.costo ? -u.costo / alfa : 0)), alfa,
    }));
    return giochi.get(alfa);
  }
  const ultimi = [];
  function parlante(p, alfa) {
    const g = giocoSiNo(alfa);
    const pr = RSA.parlanteCredenza(g, [p, 1 - p]);
    // un pareggio vero (entro 1e-12) va al primo enunciato della lista, come nella 6.4: a p = 0,5 con α = 1
    // «probabilmente sì» e «probabilmente no» sono uguali in matematica e l'arrotondamento li separa a caso
    let best = 0; pr.forEach((x, i) => { if (x > pr[best] * (1 + 1e-12)) best = i; });
    const r = { u: ENUNCIATI[best].k, distrib: pr };
    ultimi.push({ p, alfa, u: r.u, distrib: pr.slice() });
    if (ultimi.length > 20) ultimi.shift();
    return r;
  }
  // l'equazione (4) sul gioco a due stati: presuppone un parlante che CONOSCE lo stato, quindi legge
  // «probabilmente sì» come vero al 97,8 % (α = 3) anche se Joi lo dice per credenze fra 0,60 e 0,88
  function ascoltatoreSiNo(alfa) { return RSA.ascoltatore(giocoSiNo(alfa)); }
  // estensione: l'ascoltatore che inferisce la CREDENZA del parlante, L1(p | u) ∝ S1(u | p)·P(p), p su una griglia
  // di 1001 punti con prior piatto. Restituisce per ogni enunciato la media e l'intervallo centrale al 90 %.
  const credenze = new Map();
  function ascoltatoreCredenza(alfa) {
    if (credenze.has(alfa)) return credenze.get(alfa);
    const g = giocoSiNo(alfa), N = 1000;
    const S = []; for (let i = 0; i <= N; i++) S.push(RSA.parlanteCredenza(g, [i / N, 1 - i / N]));
    const out = ENUNCIATI.map((u, m) => {
      const w = S.map((r) => r[m]), z = w.reduce((a, x) => a + x, 0);
      let media = 0, c = 0, lo = null, hi = null;
      w.forEach((x, i) => { media += (x / z) * (i / N); });
      for (let i = 0; i <= N; i++) { c += w[i] / z; if (lo === null && c >= 0.05) lo = i / N; if (hi === null && c >= 0.95) hi = i / N; }
      return { k: u.k, media, da: lo, a: hi };
    });
    credenze.set(alfa, out);
    return out;
  }
  const api = { ENUNCIATI, giocoSiNo, parlante, ascoltatoreSiNo, ascoltatoreCredenza, ultimi, ultimo: () => ultimi[ultimi.length - 1] || null };
  root.JoiRSAMondo = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
