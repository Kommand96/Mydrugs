// ---- Joi 6.5: gnomon65.js — la parte di gnomon-forecast 1.4.0 che usa il sé predittore, riscritta in JavaScript — GPL-3.0 ----
// Fonte: gnomon-forecast 1.4.0 (TensorLink-AI, Apache-2.0; la wheel è in joi65/vendor/). Comportamento riprodotto:
//  - gnomon.models: last_value (ultimo valore ripetuto) e historical_mean (statistics.mean della storia: media
//    correttamente arrotondata, qui con una somma razionale esatta in BigInt);
//  - gnomon.forecast_adapter.point_error_metrics: n, mae = fsum(|e| / n), rmse = hypot(e / sqrt(n)), bias = fsum(e / n)
//    (fsum e hypot correttamente arrotondate, come math.fsum e math.hypot di Python 3.13);
//  - gnomon.ledger.TemporalLedger, in memoria e a sola aggiunta: esecuzioni, valori reali con revisioni (vale l'ultima
//    revisione per istante), valutazioni (stato complete / partial / pending), confronto fra esecuzioni sulla stessa richiesta;
//  - joi65/previsione65.py (l'adattatore di Joi su gnomon): stessa interfaccia, stessi numeri.
// La prova di parità (prove/parita_gnomon65.js) passa le stesse sequenze a questo modulo e al gnomon vero in Python e
// controlla che tutti i numeri coincidano bit per bit.
const Gnomon65 = (function () {
  'use strict';
  // ------------------------------------------------------------ aritmetica esatta (come math.fsum e statistics.mean)
  const SCALA = 1074n;   // ogni double finito è un intero per 2^-1074
  const vista = new DataView(new ArrayBuffer(8));
  function esatto(x) {   // x = N · 2^-1074, N BigInt
    vista.setFloat64(0, x);
    const hi = vista.getUint32(0), lo = vista.getUint32(4);
    const segno = hi >>> 31, esp = (hi >>> 20) & 0x7ff;
    let m = (BigInt(hi & 0xfffff) << 32n) | BigInt(lo);
    let N = esp === 0 ? m : ((m | (1n << 52n)) << BigInt(esp - 1));
    return segno ? -N : N;
  }
  const bitlen = a => a.toString(2).length;
  function razionale(N, D) {   // N / D (D > 0) arrotondato al double più vicino, pari in caso di parità
    if (N === 0n) return 0;
    const neg = N < 0n; let a = neg ? -N : N;
    let s = 53 - (bitlen(a) - bitlen(D));
    let t, r;
    for (;;) {
      const num = s >= 0 ? a << BigInt(s) : a, den = s >= 0 ? D : D << BigInt(-s);
      t = num / den; r = num - t * den;
      if (t >= (1n << 53n)) { s--; continue; }
      if (t < (1n << 52n)) { s++; continue; }
      const dueR = 2n * r;
      if (dueR > den || (dueR === den && (t & 1n))) t += 1n;
      break;
    }
    if (s > 1000 || s < -1000) return (neg ? -1 : 1) * Number(a) / Number(D);   // fuori dall'uso di Joi
    const v = Number(t) * Math.pow(2, -s);
    return neg ? -v : v;
  }
  const UNO = 1n << SCALA;
  function fsum(xs) { let S = 0n; for (const x of xs) S += esatto(x); return razionale(S, UNO); }
  function isqrt(a) {   // parte intera della radice quadrata di un BigInt >= 0 (Newton)
    if (a < 2n) return a;
    let x = 1n << BigInt(Math.ceil(bitlen(a) / 2)), y;
    for (;;) { y = (x + a / x) >> 1n; if (y >= x) return x; x = y; }
  }
  const dueA = k => k >= -1000 ? Math.pow(2, k) : Math.pow(2, k + 500) * Math.pow(2, -500);
  // come math.hypot di Python 3.13: radice della somma esatta dei quadrati, arrotondata correttamente
  function hypot(xs) {
    let S = 0n; for (const x of xs) { const N = esatto(x); S += N * N; }   // somma dei quadrati, in unità di 2^-2148
    if (S === 0n) return 0;
    const k = Math.max(0, Math.ceil((112 - bitlen(S)) / 2));
    const A = S << BigInt(2 * k), q = isqrt(A), e = bitlen(q) - 53;      // sqrt(S) = q · 2^-k (più una frazione)
    let t = q >> BigInt(e); const resto = q & ((1n << BigInt(e)) - 1n), meta = 1n << BigInt(e - 1);
    if (resto > meta || (resto === meta && (q * q !== A || (t & 1n)))) t += 1n;
    return Number(t) * dueA(e - k - 1074);
  }
  function media(xs) { let S = 0n; for (const x of xs) S += esatto(x); return razionale(S, UNO * BigInt(xs.length)); }

  // ------------------------------------------------------------ gnomon.models e point_error_metrics
  const MODELLI = {
    last_value: (h, oriz) => new Array(oriz).fill(h[h.length - 1]),
    historical_mean: (h, oriz) => new Array(oriz).fill(media(h)),
  };
  function metriche(coppie) {
    const e = coppie.map(([p, a]) => p - a);
    if (!e.length) return { n: 0, mae: null, rmse: null, bias: null };
    const n = e.length;
    return { n, mae: fsum(e.map(x => Math.abs(x) / n)), rmse: hypot(e.map(x => x / Math.sqrt(n))), bias: fsum(e.map(x => x / n)) };
  }

  // ------------------------------------------------------------ registro a sola aggiunta (TemporalLedger, in memoria)
  function Registro(stato) {
    const s = stato || {};
    // nel salvataggio le richieste stanno a parte (una per previsione, condivisa dai tre fornitori) e le esecuzioni le citano
    if (s.richieste) s.esecuzioni = (s.esecuzioni || []).map(e => Object.freeze(Object.assign({}, e, { richiesta: s.richieste[e.richiesta] })));
    this.esecuzioni = s.esecuzioni || [];   // { id, fornitore, revisione, richiesta, punto: [..] }
    this.reali = s.reali || [];             // { serie, istante, valore, revisione }
    this.valutazioni = s.valutazioni || []; // { esecuzione, stato, n, mae, rmse, bias }
    this.prossimo = s.prossimo || 1;
  }
  Registro.prototype.registra = function (fornitore, revisione, richiesta, punto) {
    const ex = Object.freeze({ id: 'x' + (this.prossimo++), fornitore, revisione, richiesta, punto: Object.freeze(punto.slice()) });
    this.esecuzioni.push(ex);
    return ex;
  };
  Registro.prototype.aggiungiReale = function (serie, istante, valore) {
    const prec = this.reali.filter(r => r.serie === serie && r.istante === istante);
    if (prec.some(r => r.valore === valore)) return;   // stesso valore: nessuna nuova revisione (come l'identità di gnomon)
    this.reali.push(Object.freeze({ serie, istante, valore, revisione: prec.length }));
  };
  Registro.prototype._realiPer = function (serie) {
    const m = new Map();
    for (const r of this.reali) if (r.serie === serie && (!m.has(r.istante) || m.get(r.istante).revisione < r.revisione)) m.set(r.istante, r);
    return m;
  };
  Registro.prototype._esecuzione = function (id) {
    for (let i = this.esecuzioni.length - 1; i >= 0; i--) if (this.esecuzioni[i].id === id) return this.esecuzioni[i];
    throw new Error('esecuzione sconosciuta: ' + id);
  };
  Registro.prototype._coppie = function (ex) {
    const R = this._realiPer(ex.richiesta.serie);
    return ex.richiesta.istantiFuturi.map((t, i) => R.has(t) ? [ex.punto[i], R.get(t).valore] : null).filter(Boolean);
  };
  Registro.prototype.valuta = function (id) {
    const ex = this._esecuzione(id), c = this._coppie(ex), oriz = ex.richiesta.istantiFuturi.length;
    const v = Object.freeze(Object.assign({ esecuzione: id, stato: c.length === oriz ? 'complete' : c.length ? 'partial' : 'pending' }, metriche(c)));
    this.valutazioni.push(v);
    return v;
  };
  Registro.prototype.confronta = function (ids) {
    const exs = ids.map(id => this._esecuzione(id)), r0 = exs[0].richiesta;
    if (exs.some(e => e.richiesta !== r0 && JSON.stringify(e.richiesta) !== JSON.stringify(r0))) throw new Error('confronto: richieste diverse');
    return { modelli: exs.map(e => ({ esecuzione: e.id, fornitore: e.fornitore, revisione: e.revisione, mae: metriche(this._coppie(e)).mae })) };
  };
  Registro.prototype.esporta = function () {
    const richieste = [], indice = new Map();
    const esecuzioni = this.esecuzioni.map(e => {
      if (!indice.has(e.richiesta)) { indice.set(e.richiesta, richieste.length); richieste.push(e.richiesta); }
      return Object.assign({}, e, { richiesta: indice.get(e.richiesta) });
    });
    return { richieste, esecuzioni, reali: this.reali, valutazioni: this.valutazioni, prossimo: this.prossimo };
  };
  // il registro tiene le ultime maxEsecuzioni esecuzioni (con i loro reali e valutazioni); i totali restano nel previsore
  Registro.prototype.sfoltisci = function (maxEsecuzioni) {
    if (this.esecuzioni.length <= maxEsecuzioni) return;
    this.esecuzioni = this.esecuzioni.slice(-maxEsecuzioni);
    const vivi = new Set(this.esecuzioni.map(e => e.id)), istanti = new Set(this.esecuzioni.map(e => e.richiesta.istantiFuturi[0]));
    this.valutazioni = this.valutazioni.filter(v => vivi.has(v.esecuzione));
    this.reali = this.reali.filter(r => istanti.has(r.istante));
  };

  // ------------------------------------------------------------ il previsore di Joi (stessa interfaccia di previsione65.py)
  const RIFERIMENTI = ['last_value', 'historical_mean'];
  const STORIA_MAX = 32, MAX_ESECUZIONI = 1500;   // le ultime 100 previsioni (5 serie × 3 fornitori); circa 0,6 MB nel salvataggio
  const T0 = Date.UTC(2026, 0, 1);
  // come datetime.isoformat() di Python per un istante UTC a secondi interi: 2026-01-01T00:00:01+00:00
  const istante = n => new Date(T0 + 1000 * n).toISOString().replace('.000Z', '+00:00');
  const fin = x => typeof x === 'number' && isFinite(x);

  function Previsore(stato) {
    const s = stato || {};
    this.orologio = s.orologio || 0;
    this.storie = s.storie || {};
    this.attese = s.attese || {};
    this.totali = s.totali || {};
    this.L = new Registro(s.registro);
  }
  Previsore.prototype.prevedi = function (d) {
    this.L.sfoltisci(MAX_ESECUZIONI);
    this.orologio += 1;
    const quando = istante(this.orologio), out = {};
    this.attese = {};
    for (const [serie, punto] of Object.entries(d.punti)) {
      if (!fin(punto)) continue;
      const st = this.storie[serie] && this.storie[serie].length ? this.storie[serie] : [+((d.neutri || {})[serie] || 0)];
      const richiesta = Object.freeze({ serie: 'joi/' + serie, storia: Object.freeze(st.slice(-STORIA_MAX)), istantiFuturi: Object.freeze([quando]) });
      const esecuzioni = {}, punti = {};
      const fornitori = [['joi_se', 'se-lineare-1', [punto]]].concat(RIFERIMENTI.map(f => [f, 'gnomon-1.4.0', MODELLI[f](richiesta.storia, 1)]));
      for (const [f, rev, p] of fornitori) { const ex = this.L.registra(f, rev, richiesta, p); esecuzioni[f] = ex.id; punti[f] = ex.punto[0]; }
      this.attese[serie] = { istante: quando, esecuzioni, punti };
      out[serie] = punti;
    }
    return { istante: quando, previsioni: out };
  };
  Previsore.prototype.osserva = function (d) {
    const scale = d.scale || {}, out = {};
    for (const [serie, y] of Object.entries(d.reali)) {
      const att = this.attese[serie]; delete this.attese[serie];
      if (!fin(y)) continue;
      if (att) {
        this.L.aggiungiReale('joi/' + serie, att.istante, y);
        const valutazioni = {};
        for (const [f, id] of Object.entries(att.esecuzioni)) valutazioni[f] = this.L.valuta(id);
        const confronto = this.L.confronta(Object.values(att.esecuzioni));
        const err = {}; for (const m of confronto.modelli) err[m.fornitore] = m.mae;
        const tot = this.totali[serie] || (this.totali[serie] = { n: 0, err: Object.fromEntries(Object.keys(err).map(f => [f, 0])) });
        tot.n += 1;
        for (const [f, e] of Object.entries(err)) tot.err[f] = (tot.err[f] || 0) + e;
        let rif = RIFERIMENTI[0];
        for (const f of RIFERIMENTI) if (tot.err[f] < tot.err[rif]) rif = f;   // come min(): a parità vince il primo
        const sommaRif = tot.err[rif];
        out[serie] = {
          reale: y, punti: att.punti, errori: err, stato_valutazione: valutazioni.joi_se.stato, riferimento: rif,
          vantaggio: Math.max(-1, Math.min(1, (err[rif] - err.joi_se) / (+(scale[serie] || 1) || 1))),
          abilita_cumulata: sommaRif > 0 ? 1 - tot.err.joi_se / sommaRif : 0, n: tot.n,
        };
      }
      (this.storie[serie] || (this.storie[serie] = [])).push(y);
      this.storie[serie] = this.storie[serie].slice(-STORIA_MAX);
    }
    return out;
  };
  Previsore.prototype.riassunto = function () {
    const r = {};
    for (const [serie, tot] of Object.entries(this.totali)) {
      const n = Math.max(tot.n, 1), mae = {};
      for (const [f, e] of Object.entries(tot.err)) mae[f] = e / n;
      const rif = Math.min(...RIFERIMENTI.filter(f => f in mae).map(f => mae[f]));
      r[serie] = { n: tot.n, mae, abilita: rif > 0 ? 1 - mae.joi_se / rif : 0 };
    }
    return { serie: r, orologio: this.orologio, esecuzioni: this.L.esecuzioni.length, reali: this.L.reali.length, valutazioni: this.L.valutazioni.length };
  };
  Previsore.prototype.esporta = function () {
    return { versione: 1, orologio: this.orologio, storie: this.storie, attese: this.attese, totali: this.totali,
      registro: this.L.esporta() };
  };
  Previsore.importa = function (s) { return s && s.versione === 1 ? new Previsore(s) : null; };

  const API = { Previsore, Registro, metriche, fsum, media, hypot, MODELLI, RIFERIMENTI, istante, versione: 'gnomon-forecast 1.4.0 (sottoinsieme riscritto in JavaScript)' };
  if (typeof module !== 'undefined') module.exports = API;
  return API;
})();
