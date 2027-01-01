// ---- Joi 6.5.3: CTCS-HRRL — Continuous Time Continuous Space Homeostatic Regulated RL — GPL-3.0 ----
//
// Metodo di Naoto Yoshida, Hoshinori Kanazawa, Yasuo Kuniyoshi e altri (IEEE TNNLS), qui riscritto in
// JavaScript sulle stesse formule del codice di riferimento (Transition_function: nets.py,
// hyperparam.py, algorithm.py, agent.py). Niente PyTorch: le due reti sono percettroni a due strati
// nascosti con la retropropagazione scritta a mano, perche' serve anche il gradiente rispetto
// all'ingresso (dJ/dzeta), che e' il cuore del metodo.
//
// Idea. L'agente non insegue una ricompensa: insegue l'omeostasi. Lo stato zeta e' lo stato interno
// (le variabili fisiologiche, come scarto dal loro set point x*) piu' lo stato esterno. La «spinta»
// (drive) e' la distanza dal set point: d(zeta) = ||x* - x||. L'agente sceglie l'azione che minimizza
//
//      d(zeta + dt * f(zeta,a))  +  (dJ/dzeta) . f(zeta,a)
//
// cioe' la spinta che avra' subito dopo piu' la variazione della spinta scontata attesa per il resto
// della vita. Net_f impara la dinamica dzeta/dt dall'esperienza; Net_J impara J, la spinta scontata
// attesa, con l'equazione di Hamilton-Jacobi-Bellman in tempo continuo:
//
//      d(zeta) + (dJ/dzeta) . f  =  -ln(gamma) * J(zeta)
//
// In Joi la dinamica vera NON e' simulata da Net_f: e' Physiomodel (corpo.js). Net_f resta, perche'
// serve a scegliere l'azione prima di provarla, ma impara dal corpo vero, e lo scarto fra la sua
// previsione e il corpo e' una misura onesta di quanto l'agente conosce se stesso.
'use strict';

(function (radice) {

  // --- utilita' ---------------------------------------------------------------------------------
  const randn = (() => {           // Box-Muller con riserva
    let riserva = null;
    return () => {
      if (riserva !== null) { const v = riserva; riserva = null; return v; }
      let u = 0, v = 0;
      while (u === 0) u = Math.random();
      while (v === 0) v = Math.random();
      const r = Math.sqrt(-2 * Math.log(u)), t = 2 * Math.PI * v;
      riserva = r * Math.sin(t);
      return r * Math.cos(t);
    };
  })();

  // --- uno strato denso con Adam ----------------------------------------------------------------
  class Denso {
    constructor(nIn, nOut) {
      this.nIn = nIn; this.nOut = nOut;
      this.W = new Float64Array(nOut * nIn);
      this.b = new Float64Array(nOut);
      // inizializzazione di PyTorch per nn.Linear: U(-1/sqrt(nIn), 1/sqrt(nIn))
      const a = 1 / Math.sqrt(nIn);
      for (let i = 0; i < this.W.length; i++) this.W[i] = (Math.random() * 2 - 1) * a;
      for (let i = 0; i < nOut; i++) this.b[i] = (Math.random() * 2 - 1) * a;
      this.gW = new Float64Array(nOut * nIn); this.gb = new Float64Array(nOut);
      this.mW = new Float64Array(nOut * nIn); this.vW = new Float64Array(nOut * nIn);
      this.mb = new Float64Array(nOut); this.vb = new Float64Array(nOut);
      this.passi = 0;
    }
    avanti(x, y) {
      const { nIn, nOut, W, b } = this;
      y = y || new Float64Array(nOut);
      for (let o = 0; o < nOut; o++) {
        let s = b[o], base = o * nIn;
        for (let i = 0; i < nIn; i++) s += W[base + i] * x[i];
        y[o] = s;
      }
      return y;
    }
    // dy -> dx, e accumula i gradienti dei pesi
    indietro(x, dy, dx) {
      const { nIn, nOut, W, gW, gb } = this;
      dx = dx || new Float64Array(nIn);
      dx.fill(0);
      for (let o = 0; o < nOut; o++) {
        const g = dy[o]; if (g === 0) continue;
        const base = o * nIn;
        gb[o] += g;
        for (let i = 0; i < nIn; i++) { gW[base + i] += g * x[i]; dx[i] += g * W[base + i]; }
      }
      return dx;
    }
    azzeraGradienti() { this.gW.fill(0); this.gb.fill(0); }
    adam(lr, b1 = 0.9, b2 = 0.999, eps = 1e-8) {
      this.passi++;
      const c1 = 1 - Math.pow(b1, this.passi), c2 = 1 - Math.pow(b2, this.passi);
      const agg = (p, g, m, v) => {
        for (let i = 0; i < p.length; i++) {
          m[i] = b1 * m[i] + (1 - b1) * g[i];
          v[i] = b2 * v[i] + (1 - b2) * g[i] * g[i];
          p[i] -= lr * (m[i] / c1) / (Math.sqrt(v[i] / c2) + eps);
        }
      };
      agg(this.W, this.gW, this.mW, this.vW);
      agg(this.b, this.gb, this.mb, this.vb);
    }
    stato() { return { W: Array.from(this.W), b: Array.from(this.b) }; }
    carica(s) { this.W.set(s.W); this.b.set(s.b); }
  }

  // --- normalizzazione di strato (LayerNorm), come in Net_J --------------------------------------
  class NormaStrato {
    constructor(n) {
      this.n = n; this.g = new Float64Array(n).fill(1); this.be = new Float64Array(n);
      this.gg = new Float64Array(n); this.gbe = new Float64Array(n);
      this.mg = new Float64Array(n); this.vg = new Float64Array(n);
      this.mbe = new Float64Array(n); this.vbe = new Float64Array(n);
      this.passi = 0; this.eps = 1e-5;
    }
    avanti(x, c) {
      const n = this.n;
      let m = 0; for (let i = 0; i < n; i++) m += x[i]; m /= n;
      let s = 0; for (let i = 0; i < n; i++) { const d = x[i] - m; s += d * d; } s /= n;
      const inv = 1 / Math.sqrt(s + this.eps);
      const xc = new Float64Array(n), y = new Float64Array(n);
      for (let i = 0; i < n; i++) { xc[i] = (x[i] - m) * inv; y[i] = this.g[i] * xc[i] + this.be[i]; }
      if (c) { c.xc = xc; c.inv = inv; }
      return y;
    }
    indietro(c, dy) {
      const n = this.n, { xc, inv } = c;
      const dxc = new Float64Array(n);
      let s1 = 0, s2 = 0;
      for (let i = 0; i < n; i++) {
        this.gg[i] += dy[i] * xc[i]; this.gbe[i] += dy[i];
        dxc[i] = dy[i] * this.g[i];
        s1 += dxc[i]; s2 += dxc[i] * xc[i];
      }
      const dx = new Float64Array(n);
      for (let i = 0; i < n; i++) dx[i] = inv * (dxc[i] - s1 / n - xc[i] * s2 / n);
      return dx;
    }
    azzeraGradienti() { this.gg.fill(0); this.gbe.fill(0); }
    adam(lr, b1 = 0.9, b2 = 0.999, eps = 1e-8) {
      this.passi++;
      const c1 = 1 - Math.pow(b1, this.passi), c2 = 1 - Math.pow(b2, this.passi);
      const agg = (p, g, m, v) => {
        for (let i = 0; i < p.length; i++) {
          m[i] = b1 * m[i] + (1 - b1) * g[i];
          v[i] = b2 * v[i] + (1 - b2) * g[i] * g[i];
          p[i] -= lr * (m[i] / c1) / (Math.sqrt(v[i] / c2) + eps);
        }
      };
      agg(this.g, this.gg, this.mg, this.vg);
      agg(this.be, this.gbe, this.mbe, this.vbe);
    }
    stato() { return { g: Array.from(this.g), be: Array.from(this.be) }; }
    carica(s) { this.g.set(s.g); this.be.set(s.be); }
  }

  const relu = (x) => { const y = new Float64Array(x.length); for (let i = 0; i < x.length; i++) y[i] = x[i] > 0 ? x[i] : 0; return y; };
  const dRelu = (pre, dy) => { const d = new Float64Array(pre.length); for (let i = 0; i < pre.length; i++) d[i] = pre[i] > 0 ? dy[i] : 0; return d; };

  // --- Net_J: la spinta scontata attesa ---------------------------------------------------------
  // fc1 -> LayerNorm -> ReLU -> fc2 -> LayerNorm -> ReLU -> fc3 -> softplus
  class ReteJ {
    constructor(nZeta, nNeuroni) {
      this.fc1 = new Denso(nZeta, nNeuroni);
      this.fc2 = new Denso(nNeuroni, nNeuroni);
      this.fc3 = new Denso(nNeuroni, 1);
      this.n1 = new NormaStrato(nNeuroni);
      this.n2 = new NormaStrato(nNeuroni);
    }
    avanti(z) {
      const c = { z, c1: {}, c2: {} };
      c.a1 = this.fc1.avanti(z);
      c.b1 = this.n1.avanti(c.a1, c.c1);
      c.h1 = relu(c.b1);
      c.a2 = this.fc2.avanti(c.h1);
      c.b2 = this.n2.avanti(c.a2, c.c2);
      c.h2 = relu(c.b2);
      c.a3 = this.fc3.avanti(c.h2);
      // softplus, stabile per argomenti grandi
      const u = c.a3[0];
      c.J = u > 30 ? u : Math.log1p(Math.exp(u));
      c.dJdu = 1 / (1 + Math.exp(-u));   // sigmoide
      this.cache = c;
      return c.J;
    }
    // Retropropaga dL/dJ: accumula i gradienti dei pesi e restituisce dL/dzeta.
    indietro(c, dLdJ) {
      const d3 = new Float64Array(1); d3[0] = dLdJ * c.dJdu;
      const dh2 = this.fc3.indietro(c.h2, d3);
      const db2 = dRelu(c.b2, dh2);
      const da2 = this.n2.indietro(c.c2, db2);
      const dh1 = this.fc2.indietro(c.h1, da2);
      const db1 = dRelu(c.b1, dh1);
      const da1 = this.n1.indietro(c.c1, db1);
      return this.fc1.indietro(c.z, da1);
    }
    // Solo il gradiente rispetto all'ingresso, senza toccare i gradienti dei pesi.
    gradienteIngresso(z) {
      this.avanti(z);
      const c = this.cache;
      const salva = [this.fc1, this.fc2, this.fc3, this.n1, this.n2].map(s => [s.gW || s.gg, s.gb || s.gbe]);
      const copie = salva.map(([a, b]) => [Float64Array.from(a), Float64Array.from(b)]);
      const g = this.indietro(c, 1);
      salva.forEach(([a, b], i) => { a.set(copie[i][0]); b.set(copie[i][1]); });
      return g;
    }
    strati() { return [this.fc1, this.fc2, this.fc3, this.n1, this.n2]; }
  }

  // --- Net_f: la dinamica dzeta/dt ---------------------------------------------------------------
  // fc1 -> ReLU -> dropout -> fc2 -> ReLU -> dropout -> fc3
  class ReteF {
    constructor(nZeta, nAzioni, nNeuroni, dropout) {
      this.nZeta = nZeta; this.nAzioni = nAzioni; this.dropout = dropout;
      this.fc1 = new Denso(nZeta + nAzioni, nNeuroni);
      this.fc2 = new Denso(nNeuroni, nNeuroni);
      this.fc3 = new Denso(nNeuroni, nZeta);
      this.addestra = true;
    }
    ingresso(z, azione) {
      const x = new Float64Array(this.nZeta + this.nAzioni);
      x.set(z); x[this.nZeta + azione] = 1;
      return x;
    }
    _masc(n) {
      if (!this.addestra || this.dropout <= 0) return null;
      const m = new Float64Array(n), s = 1 / (1 - this.dropout);
      for (let i = 0; i < n; i++) m[i] = Math.random() < this.dropout ? 0 : s;
      return m;
    }
    avanti(z, azione) {
      const x = this.ingresso(z, azione);
      const c = { x };
      c.a1 = this.fc1.avanti(x); c.h1 = relu(c.a1);
      c.m1 = this._masc(c.h1.length);
      if (c.m1) for (let i = 0; i < c.h1.length; i++) c.h1[i] *= c.m1[i];
      c.a2 = this.fc2.avanti(c.h1); c.h2 = relu(c.a2);
      c.m2 = this._masc(c.h2.length);
      if (c.m2) for (let i = 0; i < c.h2.length; i++) c.h2[i] *= c.m2[i];
      c.f = this.fc3.avanti(c.h2);
      this.cache = c;
      return c.f;
    }
    indietro(c, df) {
      const dh2 = this.fc3.indietro(c.h2, df);
      if (c.m2) for (let i = 0; i < dh2.length; i++) dh2[i] *= c.m2[i];
      const da2 = dRelu(c.a2, dh2);
      const dh1 = this.fc2.indietro(c.h1, da2);
      if (c.m1) for (let i = 0; i < dh1.length; i++) dh1[i] *= c.m1[i];
      const da1 = dRelu(c.a1, dh1);
      this.fc1.indietro(c.x, da1);
    }
    strati() { return [this.fc1, this.fc2, this.fc3]; }
  }

  // --- l'agente ----------------------------------------------------------------------------------
  //
  // zeta e' normalizzato: ogni variabile omeostatica entra come (valore - set point) / scala, cosi'
  // che una temperatura in kelvin e una glicemia in mmol/l pesino allo stesso modo. La spinta usa
  // gli stessi numeri, con i pesi dichiarati dal se'.
  class AgenteCTCS {
    // variabili: [{nome, scala, peso}], con il set point tenuto a parte (lo sposta il se').
    constructor({ variabili, nEsterne = 0, azioni, dt = 1, gamma = 0.99, nNeuroni = 128,
                  dropout = 0.15, lrJ = 1e-3, lrF = 1e-3, eps = 0.30, esponente = 1,
                  pesoPerdita = 100, pesoSegno = 10000 }) {
      this.variabili = variabili;
      this.nOmeo = variabili.length;
      this.nEsterne = nEsterne;
      this.nZeta = this.nOmeo + nEsterne;
      this.azioni = azioni;              // nomi, solo per leggibilita'
      this.nAzioni = azioni.length;
      this.dt = dt; this.gamma = gamma; this.eps = eps;
      this.esponente = esponente;        // 1: la norma dell'articolo; 2: il quadrato del codice
      this.pesoPerdita = pesoPerdita; this.pesoSegno = pesoSegno;
      this.lrJ = lrJ; this.lrF = lrF;
      this.J = new ReteJ(this.nZeta, nNeuroni);
      this.f = new ReteF(this.nZeta, this.nAzioni, nNeuroni, dropout);
      this.setPoint = Float64Array.from(variabili.map(v => v.setPoint));
      this.scala = Float64Array.from(variabili.map(v => v.scala));
      this.peso = Float64Array.from(variabili.map(v => v.peso));
      this.zeta = new Float64Array(this.nZeta);
      this.storia = [];
    }

    // Da valori fisiologici grezzi a zeta (scarti normalizzati); esterne gia' normalizzate.
    componi(valori, esterne) {
      const z = new Float64Array(this.nZeta);
      for (let i = 0; i < this.nOmeo; i++) z[i] = (valori[i] - this.setPoint[i]) / this.scala[i];
      if (esterne) for (let i = 0; i < this.nEsterne; i++) z[this.nOmeo + i] = esterne[i];
      return z;
    }

    // La spinta: distanza pesata dal set point. esponente 1 = ||.||, 2 = ||.||^2.
    spinta(z) {
      let s = 0;
      for (let i = 0; i < this.nOmeo; i++) { const d = z[i]; s += this.peso[i] * d * d; }
      return this.esponente === 2 ? s : Math.pow(s, this.esponente / 2);
    }

    // Punteggio HJB di un'azione: spinta subito dopo + variazione della spinta scontata attesa.
    punteggio(z, azione) {
      const addestrava = this.f.addestra;
      this.f.addestra = false;                       // niente dropout quando si sceglie
      const f = this.f.avanti(z, azione);
      this.f.addestra = addestrava;
      const zDopo = new Float64Array(this.nZeta);
      for (let i = 0; i < this.nZeta; i++) zDopo[i] = z[i] + this.dt * f[i];
      const g = this.J.gradienteIngresso(z);
      let futuro = 0;
      for (let i = 0; i < this.nZeta; i++) futuro += g[i] * f[i];
      return { punti: this.spinta(zDopo) + futuro, f, immediata: this.spinta(zDopo), futura: futuro };
    }

    // Sceglie: con probabilita' eps a caso fra le ammesse, altrimenti il punteggio piu' basso.
    scegli(z, ammesse) {
      const lista = ammesse && ammesse.length ? ammesse : this.azioni.map((_, i) => i);
      if (Math.random() < this.eps) return { azione: lista[Math.floor(Math.random() * lista.length)], esplora: true };
      let migliore = lista[0], punteggio = Infinity, dettagli = null;
      for (const a of lista) {
        const p = this.punteggio(z, a);
        if (p.punti < punteggio) { punteggio = p.punti; migliore = a; dettagli = p; }
      }
      return { azione: migliore, esplora: false, punteggio, dettagli };
    }

    // Impara da una transizione vera del corpo: z -> zDopo avendo fatto azione in dt secondi.
    impara(z, azione, zDopo) {
      const dt = this.dt;
      // --- Net_f: previsione della dinamica
      this.f.addestra = true;
      const f = this.f.avanti(z, azione);
      const c = this.f.cache;
      const deltaVero = new Float64Array(this.nZeta), prevista = new Float64Array(this.nZeta);
      for (let i = 0; i < this.nZeta; i++) { deltaVero[i] = zDopo[i] - z[i]; prevista[i] = z[i] + dt * f[i]; }
      let perdita = 0, perditaSegno = 0;
      const df = new Float64Array(this.nZeta);
      const epsilon = 1e-6;
      for (let i = 0; i < this.nOmeo; i++) {           // i pesi valgono sulla parte omeostatica
        const diff = zDopo[i] - prevista[i];
        perdita += this.pesoPerdita * diff * diff;
        df[i] += this.pesoPerdita * 2 * diff * (-dt);  // d/df di w*(zDopo - (z+dt f))^2
      }
      for (let i = 0; i < this.nZeta; i++) {           // penalita' sul segno, come nel codice originale
        if (Math.abs(deltaVero[i]) < epsilon) {
          perditaSegno += Math.abs(f[i]);
          df[i] += this.pesoSegno * Math.sign(f[i]);
        } else if (-f[i] * deltaVero[i] > 0) {
          perditaSegno += -f[i] * deltaVero[i];
          df[i] += this.pesoSegno * (-deltaVero[i]);
        }
      }
      perditaSegno *= this.pesoSegno;
      for (const s of this.f.strati()) s.azzeraGradienti();
      this.f.indietro(c, df);
      for (const s of this.f.strati()) s.adam(this.lrF);

      // --- Net_J: residuo di Hamilton-Jacobi-Bellman
      //     d(zDopo) + (dJ/dzeta).f = -ln(gamma) J(zeta)
      const Jz = this.J.avanti(z);
      const cJ = this.J.cache;
      const g = this.J.gradienteIngresso(z);
      let deriva = 0;
      for (let i = 0; i < this.nZeta; i++) deriva += g[i] * f[i];
      const immediata = this.spinta(zDopo);
      const scontata = -Math.log(this.gamma) * Jz;
      const residuo = immediata + deriva - scontata;
      // Come nel codice di riferimento, il gradiente passa per il solo J(zeta) del termine scontato.
      for (const s of this.J.strati()) s.azzeraGradienti();
      this.J.avanti(z);
      this.J.indietro(this.J.cache, 2 * residuo * (Math.log(this.gamma)));
      for (const s of this.J.strati()) s.adam(this.lrJ);

      return { perditaF: perdita, perditaSegno, residuoJ: residuo * residuo,
               spintaImmediata: immediata, deriva, scontata, J: Jz, f: Float64Array.from(f) };
    }

    stato() {
      return {
        J: this.J.strati().map(s => s.stato()),
        f: this.f.strati().map(s => s.stato()),
        setPoint: Array.from(this.setPoint), peso: Array.from(this.peso)
      };
    }
    carica(s) {
      this.J.strati().forEach((x, i) => x.carica(s.J[i]));
      this.f.strati().forEach((x, i) => x.carica(s.f[i]));
      if (s.setPoint) this.setPoint.set(s.setPoint);
      if (s.peso) this.peso.set(s.peso);
    }
  }

  radice.JoiCTCS = { AgenteCTCS, ReteJ, ReteF, Denso, NormaStrato };

})(typeof self !== 'undefined' ? self : globalThis);

if (typeof module !== 'undefined' && module.exports) module.exports = globalThis.JoiCTCS;
