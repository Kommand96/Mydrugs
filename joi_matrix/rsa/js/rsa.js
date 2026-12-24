/* Joi 6.5.4 — rsa.js: il modello Rational Speech Acts, intero come nel handout di Chris Potts
 * («Introduction to the Rational Speech Acts model», Ling 130a/230a, Stanford, inverno 2022), che a sua volta
 * segue Frank & Goodman 2012 (Science 336:998) e Goodman & Frank 2016 (Trends in Cognitive Sciences 20:818).
 * Il codice è nostro, GPL-3.0; del handout ci sono solo le equazioni.
 *
 * Un gioco di riferimento è (R, M, ⟦·⟧, P, C) più la razionalità α:
 *   R  stati (referenti, mondi);          M  messaggi;
 *   ⟦·⟧ M → R → {0,1} (qui anche in [0,1], per i lessici graduati: con 0/1 è il caso del handout);
 *   P  prior sugli stati;                  C  M → ℝ≤0, costo dei messaggi (si SOMMA alla log-probabilità).
 *
 *   (2) P_Lit(r|m) = ⟦m⟧(r)·P(r) / Σ_r' ⟦m⟧(r')·P(r')
 *   (3) P_S(m|r)   = exp(α·(log P_Lit(r|m) + C(m))) / Σ_m' exp(α·(log P_Lit(r|m') + C(m')))
 *   (4) P_L(r|m)   = P_S(m|r)·P(r) / Σ_r' P_S(m|r')·P(r')
 *
 * Due vie indipendenti, che le prove confrontano:
 *   rsa()   le equazioni (2)–(4) in spazio logaritmico, con log-sum-exp;
 *   passi() le tabelle del handout, una operazione alla volta (porta dentro il prior, normalizza le righe,
 *           trasponi, log − costo ed esponenziale, normalizza, trasponi, prior, normalizza): esempi (9)–(14),
 *           (16)–(22), (27)–(34). Restituisce anche ogni tabella intermedia, per mostrarle.
 *
 * Convenzioni che il handout lascia implicite, scritte qui:
 *   * un messaggio falso per uno stato (P_Lit = 0) ha log = −∞ per QUALUNQUE α, anche α = 0: è la massima di
 *     Qualità («tutti gli agenti danno probabilità 0 agli enunciati falsi»). Senza questa regola α = 0 darebbe
 *     0·(−∞) = NaN; con questa, la figura 4 parte da 0,667, come nel handout.
 *   * un messaggio vero di nessuno stato ha la riga di P_Lit tutta a 0; uno stato di cui nessun messaggio è vero
 *     ha la riga di P_S tutta a 0 (il parlante non ha niente di vero da dire). Non si inventano numeri.
 *
 * Estensioni fuori dal handout, separate e dichiarate:
 *   profondita(g, n)        la ricorsione L0 → S1 → L1 → S2 → L2 … ; n = 1 è il handout.
 *   parlanteCredenza(g, b)  il parlante che non conosce lo stato ma ne ha una credenza b(r) (Goodman & Stuhlmüller
 *                           2013): P_S(m|b) ∝ exp(α·(Σ_r b(r)·log P_Lit(r|m) + C(m))). Con b concentrata su r è la (3).
 */
(function (root) {
  'use strict';
  const NI = -Infinity;

  function logSommaEsp(v) {
    let m = NI;
    for (const x of v) if (x > m) m = x;
    if (m === NI) return NI;
    let s = 0;
    for (const x of v) s += Math.exp(x - m);
    return m + Math.log(s);
  }
  const lg = (x) => (x > 0 ? Math.log(x) : NI);
  const trasponi = (A) => (A.length ? A[0].map((_, j) => A.map((r) => r[j])) : []);
  function normalizzaRighe(A) {
    return A.map((r) => { const s = r.reduce((a, x) => a + x, 0); return s > 0 ? r.map((x) => x / s) : r.map(() => 0); });
  }

  // ---------------------------------------------------------------- il gioco
  function gioco(o) {
    const stati = o.stati, messaggi = o.messaggi;
    const R = stati.length, M = messaggi.length;
    const lessico = o.lessico.map((r) => r.slice());
    if (lessico.length !== M || lessico.some((r) => r.length !== R)) throw new Error('il lessico deve essere |M|×|R|');
    if (lessico.some((r) => r.some((x) => !(x >= 0 && x <= 1)))) throw new Error('⟦·⟧ deve stare in [0,1]');
    const prior = o.prior ? o.prior.slice() : stati.map(() => 1 / R);
    const sp = prior.reduce((a, x) => a + x, 0);
    if (prior.length !== R || prior.some((x) => !(x >= 0)) || !(sp > 0)) throw new Error('prior non valido');
    const costi = o.costi ? o.costi.slice() : messaggi.map(() => 0);
    if (costi.length !== M || costi.some((x) => !(x <= 0))) throw new Error('i costi stanno in ℝ≤0 (handout, (1e))');
    const alfa = o.alfa === undefined ? 1 : o.alfa;
    if (!(alfa >= 0)) throw new Error('α ≥ 0');
    return { stati: stati.slice(), messaggi: messaggi.slice(), lessico, prior: prior.map((x) => x / sp), costi, alfa };
  }

  // ---------------------------------------------------------------- via 1: le equazioni in spazio logaritmico
  function letterale(g) {                       // (2): righe = messaggi, colonne = stati
    return g.lessico.map((riga) => {
      const lw = riga.map((v, r) => lg(v) + lg(g.prior[r]));
      const z = logSommaEsp(lw);
      return lw.map((x) => (z === NI || x === NI ? 0 : Math.exp(x - z)));
    });
  }
  function parlante(g, L) {                     // (3): righe = stati, colonne = messaggi
    L = L || letterale(g);
    return g.stati.map((_, r) => {
      const u = g.messaggi.map((_, m) => { const l = lg(L[m][r]); return l === NI ? NI : g.alfa * (l + g.costi[m]); });
      const z = logSommaEsp(u);
      return u.map((x) => (z === NI || x === NI ? 0 : Math.exp(x - z)));
    });
  }
  function ascoltatore(g, S) {                  // (4): righe = messaggi, colonne = stati
    S = S || parlante(g);
    return g.messaggi.map((_, m) => {
      const lw = g.stati.map((_, r) => lg(S[r][m]) + lg(g.prior[r]));
      const z = logSommaEsp(lw);
      return lw.map((x) => (z === NI || x === NI ? 0 : Math.exp(x - z)));
    });
  }
  function rsa(g) {
    const L0 = letterale(g), S1 = parlante(g, L0), L1 = ascoltatore(g, S1);
    return { L0, S1, L1 };
  }
  function profondita(g, n) {                   // estensione: L0, S1, L1, S2, L2, …, Sn, Ln
    const out = { L: [letterale(g)], S: [null] };
    for (let k = 1; k <= n; k++) { out.S[k] = parlante(g, out.L[k - 1]); out.L[k] = ascoltatore(g, out.S[k]); }
    return out;
  }
  function parlanteCredenza(g, b, L) {          // estensione: il parlante con una credenza b sugli stati
    L = L || letterale(g);
    const u = g.messaggi.map((_, m) => {
      let e = 0;
      for (let r = 0; r < b.length; r++) {
        if (!(b[r] > 0)) continue;
        const l = lg(L[m][r]);
        if (l === NI) return NI;               // Qualità: non dire ciò che potrebbe essere falso
        e += b[r] * l;
      }
      return g.alfa * (e + g.costi[m]);
    });
    const z = logSommaEsp(u);
    return u.map((x) => (z === NI || x === NI ? 0 : Math.exp(x - z)));
  }

  // ---------------------------------------------------------------- via 2: le tabelle del handout, passo per passo
  function passi(g) {
    const t = [];
    const annota = (nome, A, righe, colonne) => t.push({ nome, A: A.map((r) => r.slice()), righe, colonne });
    const M = g.messaggi, R = g.stati;
    let A = g.lessico.map((r) => r.slice());
    annota('il lessico ⟦·⟧', A, M, R);
    const piatto = g.prior.every((x) => Math.abs(x - g.prior[0]) < 1e-15);
    if (!piatto) { A = A.map((r) => r.map((v, j) => v * g.prior[j])); annota('porta dentro il prior', A, M, R); }
    A = normalizzaRighe(A); annota('normalizza le righe: P_Lit', A, M, R);
    const L0 = A;
    A = trasponi(A); annota('trasponi', A, R, M);
    const conCosti = g.costi.some((c) => c !== 0);
    if (conCosti || g.alfa !== 1) {
      A = A.map((r) => r.map((v, m) => (v > 0 ? Math.exp(g.alfa * (Math.log(v) + g.costi[m])) : 0)));
      annota('logaritmo, somma il costo, moltiplica per α, esponenziale', A, R, M);
    }
    A = normalizzaRighe(A); annota('normalizza le righe: P_S', A, R, M);
    const S1 = A;
    A = trasponi(A); annota('trasponi', A, M, R);
    if (!piatto) { A = A.map((r) => r.map((v, j) => v * g.prior[j])); annota('porta dentro il prior', A, M, R); }
    A = normalizzaRighe(A); annota('normalizza le righe: P_L', A, M, R);
    return { L0, S1, L1: A, tabelle: t };
  }

  // ---------------------------------------------------------------- per mostrare
  function tabella(A, righe, colonne, cifre) {
    cifre = cifre === undefined ? 2 : cifre;
    const f = (x) => (x === 0 ? '0' : x.toFixed(cifre));
    const c0 = Math.max(...righe.map((x) => String(x).length));
    const larg = colonne.map((c, j) => Math.max(String(c).length, ...A.map((r) => f(r[j]).length)));
    const pad = (s, n) => ' '.repeat(Math.max(0, n - String(s).length)) + s;
    const testa = pad('', c0) + '  ' + colonne.map((c, j) => pad(c, larg[j])).join('  ');
    return [testa].concat(A.map((r, i) => pad(righe[i], c0) + '  ' + r.map((x, j) => pad(f(x), larg[j])).join('  '))).join('\n');
  }
  const argmax = (v) => { let b = 0; for (let i = 1; i < v.length; i++) if (v[i] > v[b]) b = i; return b; };

  // la tabella 3.3 del handout
  const GRICE = [
    ['Qualità', 'tutti gli agenti danno probabilità 0 agli enunciati falsi'],
    ['Quantità', 'il parlante preferisce gli enunciati informativi'],
    ['Modo', 'la funzione di costo C'],
    ['Relazione', "l'RSA di base non la tratta direttamente, ma il prior sui referenti aiuta"],
  ];

  root.JoiRSA = { gioco, letterale, parlante, ascoltatore, rsa, passi, profondita, parlanteCredenza,
    tabella, argmax, trasponi, normalizzaRighe, logSommaEsp, GRICE, versione: '6.5.4' };
  if (typeof module !== 'undefined' && module.exports) module.exports = root.JoiRSA;
})(typeof window !== 'undefined' ? window : globalThis);
