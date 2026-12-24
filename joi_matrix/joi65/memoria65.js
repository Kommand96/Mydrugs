/* Joi 6.5 — memoria65.js: la memoria associativa di Joi nei «neuroni» di tracce HRR, con il filtro di Kalman completo.
 *
 * Il modulo WebAssembly joi_hrr (C, GPL-3.0) tiene le tracce: 1024 componenti ciascuna. Qui:
 *  - SCRITTURA (a ogni turno, sempre): i fatti che l'utente racconta (memoria relazionale e dialogo della 6.4) e
 *    l'episodio del turno (quali parole sono state dette) diventano osservazioni y = <T, s⊛r⊛o> della traccia attiva,
 *    integrate con un passo di Kalman esatto a covarianza piena 1024 × 1024 (livello 3). Una correzione («non mi piace
 *    piu'») toglie l'osservazione vecchia in modo esatto, se e' ancora nella traccia attiva.
 *  - NEUROGENESI: quando il rumore di lettura dei fatti non registrati, ||m||^2 / 1024, supera la soglia, la traccia si
 *    chiude (ne resta la media: 1024 numeri) e se ne apre una nuova.
 *  - LETTURA BAYESIANA: lo slegamento in frequenza (livello 1: lo spettro di un simbolo ha modulo 1, l'inverso e' esatto)
 *    da' l'ampiezza di ogni candidato in ogni traccia; registrato: a ~ N(κ y, v), κ = 1/(1 + r); mai scritto:
 *    a ~ N(0, ||m||^2 / 1024). Fra le tracce (livello 2) un filtro di Kalman lungo la sequenza delle tracce segue il
 *    valore di un fatto nel tempo (rumore di processo fra una traccia e la successiva), e per gli episodi il rapporto di
 *    verosimiglianza fra «presente» e «assente» da' la probabilita' a posteriori. Le probabilita' riportate sono tarate
 *    (prove in joi_matrix/hrr).
 *  - SONNO: oblio della traccia attiva, scelta del rumore r per evidenza marginale, nuova fattorizzazione esatta.
 *  - CERVELLO: il termine a lungo termine della memoria del Brain (prima Wassoc, mai scritto: sempre zero) e' ora lo
 *    stato del Brain negli episodi che la memoria HRR riconosce nel messaggio in arrivo.
 * I testi mostrati quando Joi ricorda un episodio vengono dal registro dei turni (le prime parole del messaggio).
 */
(function (root) {
  'use strict';
  const D = 1024;
  const CFG = {
    alpha: 1, r: 0.05, rGriglia: [0.02, 0.05, 0.1, 0.25], oblio: 0.98,
    rumoreChiusura: 0.03,          // chiusura della traccia: deviazione standard della lettura di un fatto assente 0,17 (tarata sull'insieme A)
    vRegistrato: 0.002,            // varianza della lettura di un fatto registrato intorno a κ y (tarata: 0,0002-0,0005, con margine)
    prioreEpisodio: 0.002,         // probabilita' a priori che una parola qualsiasi sia in un episodio dato (tarata sull'insieme A)
    qProcesso: 1.0,                // rumore di processo del valore di un fatto fra due tracce successive
    maxParole: 8, guadagnoBrain: 0.5, maxEpisodiBrain: 5,
    pesoRisultato: 4,              // 6.5: peso dei «risultati della previsione» (un fatto raccontato pesa 1)
  };
  const RISULTATO = 'risultato_previsione';
  const MONOVALORE = new Set(['nome', 'luogo_residenza', 'luogo_lavoro']);
  const STOP = new Set(('a ad al allo ai agli alla alle con col coi da dal dallo dai dagli dalla dalle di del dello dei degli della delle in nel nello ' +
    'nei negli nella nelle su sul sullo sui sugli sulla sulle per tra fra il lo la i gli le un uno una e ed o od ma se che chi cui non piu più ' +
    'mi ti si ci vi ne me te lui lei noi voi loro mio mia miei mie tuo tua tuoi tue suo sua suoi sue nostro nostra vostro vostra questo questa ' +
    'questi queste quello quella quelli quelle cosa come dove quando perche perché quanto quanta quanti quante anche ancora gia già poi molto ' +
    'poco tanto tutto tutti tutte sono sei è e\' siamo siete era erano ho hai ha abbiamo avete hanno essere avere fare fatto fa faccio io tu ' +
    'joi ciao sì si no ok va bene grazie po pò proprio davvero cosi così allora quindi solo sempre mai qui qua là li lì oggi ieri domani ' +
    'ricordi ricorda ricordo parlato parlare parliamo detto dire dici dimmi sai sapere').split(/\s+/));
  const pulisci = t => String(t || '').toLowerCase().replace(/[’`´]/g, "'").normalize('NFC');
  const radice = w => w.length >= 4 ? w.replace(/(he|hi|i|e|a|o)$/, '') : w;
  function paroleContenuto(testo) {
    const out = [];
    for (let w of pulisci(testo).replace(/[^\p{L}\p{N}' ]+/gu, ' ').split(/\s+/)) {
      w = w.replace(/^[a-z]+'/, '');   // l'amico -> amico
      if (w.length < 3 || STOP.has(w) || /^\d+$/.test(w)) continue;
      const rr = radice(w);
      if (!out.includes(rr)) out.push(rr);
    }
    return out;
  }
  // seme a 64 bit di un simbolo: due hash a 32 bit indipendenti (FNV-1a e un mescolamento alla murmur)
  function semi(str) {
    let h1 = 0x811c9dc5, h2 = 0x9747b28c;
    for (let i = 0; i < str.length; i++) {
      const c = str.charCodeAt(i);
      h1 = Math.imul(h1 ^ c, 0x01000193);
      h2 = Math.imul(h2 ^ c, 0x5bd1e995); h2 ^= h2 >>> 13;
    }
    h2 = Math.imul(h2 ^ (h2 >>> 16), 0x85ebca6b); h2 = Math.imul(h2 ^ (h2 >>> 13), 0xc2b2ae35); h2 ^= h2 >>> 16;
    return [h1 >>> 0, h2 >>> 0];
  }
  const lnN = (x, mu, v) => -0.5 * Math.log(2 * Math.PI * v) - (x - mu) * (x - mu) / (2 * v);
  const Phi = z => 0.5 * (1 + erf(z / Math.SQRT2));
  function erf(x) { const s = Math.sign(x); x = Math.abs(x); const t = 1 / (1 + 0.3275911 * x);
    return s * (1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-x * x)); }

  function Memoria(W, cfg) {
    this.W = W; this.cfg = Object.assign({}, CFG, cfg || {});
    W._hrr_init(this.cfg.alpha, this.cfg.r);
    this.pS = W._hrr_semi() >> 2;
    this.b = [0, 1, 2, 3].map(i => W._hrr_buf(i));          // byte offset di 4 vettori di scambio
    this.pOut = W._malloc(4 * 4096); this.pD = W._malloc(8 * 16);
    this.indice = {};          // «soggetto|relazione» -> { oggetto: { tracce: [k...], w, sonno, turno } }
    this.episodi = [];         // { t, k, quando, testo, stato }
    this.tracce = [{ primoTurno: 0, nFatti: 0, nEpisodi: 0 }];
    this.nFatti = 0; this.nSonni = 0; this.turno = 0; this.registro = [];
    this.ultimaScrittura = { ms: 0, fatti: 0 };
  }
  const P = Memoria.prototype;
  P._carica = function (simboli) {
    const H = this.W.HEAPU32;
    for (let i = 0; i < simboli.length; i++) { const [lo, hi] = semi(simboli[i]); H[this.pS + 2 * i] = lo; H[this.pS + 2 * i + 1] = hi; }
  };
  P._fatto = function (s, p, o) { this._carica(['S:' + s, 'P:' + p, 'O:' + o]); this.W._hrr_fatto(3, this.b[0]); return this.b[0]; };
  P.kAttiva = function () { return this.W._hrr_ntracce() - 1; };
  P.kappa = function (k) { if (this.cfg.hebb) return 1; const r = k < this.W._hrr_n_chiuse() ? this.W.HEAPF64[(this.W._hrr_info_chiuse() >> 3) + 3 * k + 1] : this.W._hrr_r(); return 1 / (1 + this.cfg.alpha * r); };
  // un'osservazione nella traccia attiva; poi, se serve, neurogenesi
  P._scrivi = function (s, p, o, y, w) {
    const h = this._fatto(s, p, o);
    if (this.cfg.hebb) this.W._hrr_scrivi_hebb(h, y, w); else this.W._hrr_scrivi(h, y, w);
    this.nFatti++; this.tracce[this.tracce.length - 1].nFatti++;
    this.ultimaScrittura.fatti++;
  };
  P._forseChiudi = function () {
    const k = this.kAttiva();
    if (this.W._hrr_rumore(k) >= this.cfg.rumoreChiusura) {
      this.W._hrr_chiudi();
      this.tracce.push({ primoTurno: this.turno + 1, nFatti: 0, nEpisodi: 0 });
      return true;
    }
    return false;
  };
  // un fatto relazionale (soggetto, relazione, oggetto) con valore y in [-1, 1] e peso w
  // «non mi piace piu' la pizza»: la memoria relazionale della 6.4 legge l'oggetto «piu' la pizza»; qui e' «la pizza»
  const senzaPiu = o => String(o || '').trim().replace(/^(?:più|piu'?|ancora)\s+/i, '');
  P.scriviFatto = function (s, p, o, y, w) {
    const forma = senzaPiu(o);
    s = pulisci(s).trim(); p = pulisci(p).trim(); o = pulisci(forma).trim();
    if (!s || !p || !o) return;
    w = w || 1;
    const g = s + '|' + p, kA = this.kAttiva();
    const G = this.indice[g] || (this.indice[g] = {});
    const e = G[o];
    if (e && e.tracce[e.tracce.length - 1] === kA) {
      // il fatto e' gia' nella traccia attiva: se il valore cambia, l'osservazione vecchia si toglie in modo esatto
      const h = this._fatto(s, p, o);
      const aVecchio = this.W._hrr_ampiezza(kA, h) / this.kappa(kA);
      const yVecchio = Math.max(-1, Math.min(1, Math.round(aVecchio)));
      if (yVecchio !== y) {
        const wEff = e.w * Math.pow(this.cfg.oblio, this.nSonni - e.sonno);
        if (this.cfg.hebb) { this.W._hrr_rimuovi_hebb(h, yVecchio, wEff); this.nFatti--; this.tracce[kA].nFatti--; }
        else if (this.W._hrr_rimuovi(h, yVecchio, wEff) === 0) { this.nFatti--; this.tracce[kA].nFatti--; }
      }
    }
    this._scrivi(s, p, o, y, w);
    const rec = e || (G[o] = { tracce: [] });
    if (rec.tracce[rec.tracce.length - 1] !== kA) rec.tracce.push(kA);
    rec.w = w; rec.sonno = this.nSonni; rec.turno = this.turno; rec.forma = forma;
    // relazioni a un solo valore (nome, dove vivi, dove lavori): gli altri valori smettono di essere veri
    if (y > 0 && MONOVALORE.has(p)) for (const o2 of Object.keys(G)) if (o2 !== o && this.valoreFatto(s, p, o2).vero > 0.5) this.scriviFatto(s, p, o2, 0, w);
  };
  // 6.5: un «risultato della previsione» (il sé predittore, valutato da gnomon): fatto (soggetto, risultato_previsione,
  // oggetto) con valore y in [-1, 1] e peso alto (cfg.pesoRisultato: la precisione dell'osservazione nel filtro di Kalman e'
  // w / r). Nella traccia attiva il valore e' la media dei risultati: l'osservazione vecchia si toglie in modo esatto e si
  // scrive la nuova media; fra le tracce il filtro di Kalman 1-D di valoreFatto segue il valore nel tempo.
  P.scriviRisultato = function (s, o, y, w) {
    const p = RISULTATO;
    s = pulisci(s).trim(); o = pulisci(o).trim();
    if (!s || !o || !isFinite(y)) return null;
    y = Math.max(-1, Math.min(1, y)); w = w || this.cfg.pesoRisultato;
    const g = s + '|' + p, kA = this.kAttiva();
    const G = this.indice[g] || (this.indice[g] = {});
    const e = G[o];
    let n = 0, media = 0;
    if (e && e.tracce[e.tracce.length - 1] === kA && isFinite(e.yAtt)) {
      const h = this._fatto(s, p, o), wEff = e.w * Math.pow(this.cfg.oblio, this.nSonni - e.sonno);
      const tolto = this.cfg.hebb ? (this.W._hrr_rimuovi_hebb(h, e.yAtt, wEff), 0) : this.W._hrr_rimuovi(h, e.yAtt, wEff);
      if (tolto === 0) { this.nFatti--; this.tracce[kA].nFatti--; n = e.nAtt; media = e.yAtt; }
    }
    const yNuovo = (n * media + y) / (n + 1);
    this._scrivi(s, p, o, yNuovo, w);
    const rec = e || (G[o] = { tracce: [], nTot: 0 });
    if (rec.tracce[rec.tracce.length - 1] !== kA) rec.tracce.push(kA);
    const nPer = rec.nPer || {}; nPer[kA] = n + 1;
    Object.assign(rec, { w, sonno: this.nSonni, turno: this.turno, forma: o, yAtt: yNuovo, nAtt: n + 1, nTot: (rec.nTot || 0) + 1, nPer,
      classe: 'risultato della previsione' });
    this._forseChiudi();
    return yNuovo;
  };
  // valore di un risultato: ogni traccia in cui e' stato scritto ne tiene la media di n_k risultati (lettura z_k = a_k / κ_k);
  // fra le tracce la media e' pesata con n_k (una media vera di tutti i risultati, non un filtro che segue l'ultimo valore:
  // le tracce si chiudono ogni pochi turni). Varianza della lettura approssimata con v / Σ n_k.
  P.valoreRisultato = function (s, o) {
    s = pulisci(s).trim(); o = pulisci(o).trim();
    const e = (this.indice[s + '|' + RISULTATO] || {})[o];
    if (!e) return { noto: false, media: 0, varianza: 1, n: 0 };
    let sz = 0, sn = 0;
    const h = this._fatto(s, RISULTATO, o);
    for (const k of e.tracce) {
      const nk = (e.nPer && e.nPer[k]) || 1, z = this.W._hrr_ampiezza(k, h) / this.kappa(k);
      sz += nk * z; sn += nk;
    }
    return { noto: true, media: sn ? sz / sn : 0, varianza: this.cfg.vRegistrato / Math.max(sn, 1), n: e.nTot || 0 };
  };
  // l'episodio di un turno: ogni parola di contenuto e' un fatto (ep:t, contiene, parola) = 1
  P.scriviEpisodio = function (testo, stato) {
    const t = ++this.turno, k = this.kAttiva();
    const parole = paroleContenuto(testo).slice(0, this.cfg.maxParole);
    for (const w of parole) this._scrivi('ep:' + t, 'contiene', w, 1, 1);
    this.episodi.push({ t, k, quando: Date.now(), testo: String(testo).slice(0, 100), stato: stato ? Array.from(stato, x => +x.toFixed(4)) : null, n: parole.length });
    this.tracce[k].nEpisodi++;
    return parole.length;
  };
  // ampiezze dei candidati nella traccia k, slegando (soggetto, relazione)
  P._ampiezze = function (k, slega, candidati, pref) {
    this._carica(slega); this.W._hrr_slega(k, slega.length, this.b[1]);
    const out = new Float64Array(candidati.length);
    for (let i0 = 0; i0 < candidati.length; i0 += 4000) {
      const parte = candidati.slice(i0, i0 + 4000);
      this._carica(parte.map(c => pref + c));
      this.W._hrr_punteggi(this.b[1], parte.length, this.pOut);
      for (let i = 0; i < parte.length; i++) out[i0 + i] = this.W.HEAPF32[(this.pOut >> 2) + i];
    }
    return out;
  };
  // valore di un fatto: Kalman 1-D lungo le tracce in cui e' stato scritto (livello 2)
  P.valoreFatto = function (s, p, o) {
    s = pulisci(s).trim(); p = pulisci(p).trim(); o = pulisci(senzaPiu(o)).trim();
    const e = (this.indice[s + '|' + p] || {})[o];
    if (!e) return { noto: false, vero: 0, falso: 0, ritirato: 0, media: 0, varianza: 1 };
    let mu = 0, V = 1;
    for (let i = 0; i < e.tracce.length; i++) {
      const k = e.tracce[i];
      if (i) V += this.cfg.qProcesso;
      const h = this._fatto(s, p, o), a = this.W._hrr_ampiezza(k, h), kap = this.kappa(k);
      const vOss = (this.cfg.hebb ? Math.max(this.W._hrr_rumore(k), 1e-4) : this.cfg.vRegistrato) / (kap * kap);
      const z = a / kap, g = V / (V + vOss);
      mu += g * (z - mu); V *= 1 - g;
    }
    const sd = Math.sqrt(V);
    const vero = 1 - Phi((0.5 - mu) / sd), falso = Phi((-0.5 - mu) / sd);
    return { noto: true, vero, falso, ritirato: Math.max(0, 1 - vero - falso), media: mu, varianza: V };
  };
  // tutti gli oggetti noti per (soggetto, relazione), con il loro valore
  P.oggetti = function (s, p) {
    const G = this.indice[pulisci(s) + '|' + pulisci(p)] || {};
    return Object.keys(G).map(o => Object.assign({ oggetto: G[o].forma || o }, this.valoreFatto(s, p, o)));
  };
  // probabilita' a posteriori che le parole siano nell'episodio, per ogni episodio (rapporto di verosimiglianza)
  P.cercaEpisodi = function (parole, escludiTurno) {
    const nT = this.W._hrr_ntracce(), per = new Map();
    const lp0 = Math.log(this.cfg.prioreEpisodio), lq0 = Math.log(1 - this.cfg.prioreEpisodio);
    for (let k = 0; k < nT; k++) {
      const ep = this.episodi.filter(e => e.k === k && e.t !== escludiTurno);
      if (!ep.length) continue;
      const kap = this.kappa(k), s2 = Math.max(this.W._hrr_rumore(k), 1e-4), v = this.cfg.hebb ? s2 : this.cfg.vRegistrato;
      for (const w of parole) {
        const a = this._ampiezze(k, ['P:contiene', 'O:' + w], ep.map(e => 'ep:' + e.t), 'S:');
        ep.forEach((e, i) => {
          const l1 = lp0 + lnN(a[i], kap, v), l0 = lq0 + lnN(a[i], 0, s2);
          const p = 1 / (1 + Math.exp(l0 - l1));
          const r = per.get(e.t) || { e, p: [] }; r.p.push(p); per.set(e.t, r);
        });
      }
    }
    return [...per.values()].map(({ e, p }) => ({ episodio: e, tutte: p.reduce((x, y) => x * y, 1), media: p.reduce((x, y) => x + y, 0) / p.length, p }));
  };
  // il termine a lungo termine per il Brain: stato medio negli episodi che la memoria riconosce nel messaggio
  P.ricordoPerBrain = function (testo, d) {
    const parole = paroleContenuto(testo).slice(0, 6);
    if (!parole.length || !this.episodi.length) return null;
    const ris = this.cercaEpisodi(parole).filter(x => x.media > 0.5 && x.episodio.stato && x.episodio.stato.length === d)
      .sort((a, b) => b.media - a.media).slice(0, this.cfg.maxEpisodiBrain);
    if (!ris.length) { this.ultimoRicordo = null; return null; }
    const out = new Array(d).fill(0); let sw = 0;
    for (const x of ris) { sw += x.media; for (let i = 0; i < d; i++) out[i] += x.media * x.episodio.stato[i]; }
    this.ultimoRicordo = { turni: ris.map(x => x.episodio.t), familiarita: ris[0].media };
    return out.map(v => this.cfg.guadagnoBrain * v / sw);
  };
  // sonno: oblio, scelta di r per evidenza, fattorizzazione esatta; restituisce righe per il registro del sonno
  P.sonno = function () {
    if (this.cfg.hebb) { this.nSonni++; return []; }
    const W = this.W, g = this.cfg.rGriglia, pr = W._malloc(8 * g.length), po = W._malloc(8 * (2 + g.length));
    W.HEAPF64.set(g, pr >> 3);
    const t0 = (typeof performance !== 'undefined' ? performance : Date).now();
    const rVecchio = W._hrr_r();
    const best = W._hrr_sonno(this.cfg.oblio, pr, g.length, po);
    const ms = (typeof performance !== 'undefined' ? performance : Date).now() - t0;
    const out = Array.from(W.HEAPF64.subarray(po >> 3, (po >> 3) + 2 + g.length));
    W._free(pr); W._free(po);
    this.nSonni++;
    const ev = g.map((r, i) => 'r=' + r + ': ' + (isFinite(out[2 + i]) ? out[2 + i].toFixed(1) : '—'));
    const rec = { sonno: this.nSonni, rPrima: rVecchio, r: out[0], deriva: out[1], ms: Math.round(ms), evidenze: out.slice(2), scelta: best };
    this.registro.push(rec); if (this.registro.length > 50) this.registro.shift();
    this._forseChiudi();
    return ['memoria HRR: oblio ×' + this.cfg.oblio + ' della traccia attiva; rumore r scelto per evidenza marginale: ' + out[0] + ' (log-evidenze ' + ev.join(', ') + ')'
      + '; nuova fattorizzazione di Cholesky esatta (deriva di quella aggiornata in linea: ' + out[1].toExponential(1) + ') in ' + Math.round(ms) + ' ms'];
  };
  P.statistiche = function () {
    const W = this.W, nT = W._hrr_ntracce();
    return { tracce: nT, chiuse: W._hrr_n_chiuse(), neuroni: nT * D, fatti: this.nFatti, episodi: this.episodi.length,
      relazioni: Object.values(this.indice).reduce((s, g) => s + Object.keys(g).length, 0),
      rumoreAttiva: W._hrr_rumore(nT - 1), r: W._hrr_r(), sonni: this.nSonni, ultimaScrittura: this.ultimaScrittura };
  };
  // ---------------------------------------------------------------- salvataggio
  P.serializza = function () {
    const W = this.W, st = W._malloc(8 * 8); W._hrr_stato(st);
    const stato = Array.from(W.HEAPF64.subarray(st >> 3, (st >> 3) + 7)); W._free(st);
    const nC = W._hrr_n_chiuse();
    return {
      versione: 1, stato,
      G: new Float32Array(W.HEAPF32.buffer.slice(W._hrr_ptr_G(), W._hrr_ptr_G() + 4 * D * D)),
      b: new Float64Array(W.HEAPF64.buffer.slice(W._hrr_ptr_b(), W._hrr_ptr_b() + 8 * D)),
      chiuse: nC ? new Float32Array(W.HEAPF32.buffer.slice(W._hrr_media(0), W._hrr_media(0) + 4 * D * nC)) : new Float32Array(0),
      infoChiuse: nC ? Array.from(W.HEAPF64.subarray(W._hrr_info_chiuse() >> 3, (W._hrr_info_chiuse() >> 3) + 3 * nC)) : [],
      indice: this.indice, episodi: this.episodi, tracce: this.tracce, nFatti: this.nFatti, nSonni: this.nSonni, turno: this.turno, registro: this.registro,
    };
  };
  P.ripristina = function (s) {
    if (!s || s.versione !== 1) return false;
    const W = this.W;
    W._hrr_init(s.stato[0], s.stato[1]);
    W.HEAPF32.set(s.G instanceof Float32Array ? s.G : new Float32Array(s.G), W._hrr_ptr_G() >> 2);
    W.HEAPF64.set(s.b instanceof Float64Array ? s.b : new Float64Array(s.b), W._hrr_ptr_b() >> 3);
    const st = W._malloc(8 * 8); W.HEAPF64.set(s.stato, st >> 3); W._hrr_imposta_stato(st); W._free(st);
    W._hrr_rifattorizza();
    const ch = s.chiuse instanceof Float32Array ? s.chiuse : new Float32Array(s.chiuse || []);
    const nC = ch.length / D, pm = W._malloc(4 * D);
    for (let k = 0; k < nC; k++) { W.HEAPF32.set(ch.subarray(k * D, (k + 1) * D), pm >> 2); W._hrr_aggiungi_chiusa(pm, s.infoChiuse[3 * k], s.infoChiuse[3 * k + 1], s.infoChiuse[3 * k + 2]); }
    W._free(pm);
    Object.assign(this, { indice: s.indice || {}, episodi: s.episodi || [], tracce: s.tracce || [], nFatti: s.nFatti || 0, nSonni: s.nSonni || 0, turno: s.turno || 0, registro: s.registro || [] });
    return true;
  };

  // ---------------------------------------------------------------- dialogo: domande sulla memoria
  const pct = p => Math.round(100 * p) + '%';
  const tracceTxt = n => n === 1 ? '1 traccia olografica' : n + ' tracce olografiche';
  const elenco = a => a.length <= 1 ? (a[0] || '') : a.slice(0, -1).join(', ') + ' e ' + a[a.length - 1];
  const RE = {
    gusti: /^(?:ti ricordi |ricordi |sai |te lo ricordi )?(?:cosa|che cosa|che cose|quali cose) (non )?mi (?:piace|piacciono)(?: fare)?$/,
    luogo: /^(?:ti ricordi |ricordi |sai )?dove (vivo|abito|lavoro)(?: io)?$/,
    studio: /^(?:ti ricordi |ricordi |sai )?(?:cosa|che cosa) studio$/,
    me: /^(?:cosa|che cosa) (?:ti ricordi|ricordi|sai) di me$/,
    te: /^(?:cosa|che cosa) (?:ti ricordi|ricordi|sai) di te(?: stessa)?$/,
    episodio: /^(?:ti ricordi (?:quando|se|che|di quando) |ricordi (?:quando|se) )?(?:noi )?(?:ti )?(?:ho|abbiamo|avevamo|avevo) (?:già |gia |mai )?(?:parlato|detto qualcosa) (?:di|del|dello|della|dei|degli|delle|dell'|d'|su|sul|sulla|sui|sugli|sulle) ?(.{2,60})$/,
    episodio2: /^(?:cosa|che cosa) ti (?:ho|avevo) detto (?:di|del|dello|della|dei|degli|delle|dell'|su|sul|sulla|sui|sugli|sulle) ?(.{2,60})$/,
    stat: /^(?:com'è fatta|come funziona|quanto è grande|com'è) la tua memoria$|^quant[ie] (?:ricordi|cose ricordi|memoria) hai$/,
  };
  const DESC = { gradimento: 'ti piace', nome: 'ti chiami', luogo_residenza: 'vivi a', luogo_lavoro: 'lavori a', studio: 'studi', possesso: 'hai',
    descrizione: 'sei', preferenza: 'preferisci' };
  P.rispondi = function (testo) {
    const t = pulisci(testo).replace(/[?!.;:,«»"()]/g, ' ').replace(/\s+/g, ' ').trim();
    let m;
    if ((m = t.match(RE.gusti))) {
      const neg = !!m[1], L = this.oggetti('utente', 'gradimento');
      const si = L.filter(x => (neg ? x.falso : x.vero) > 0.5).sort((a, b) => (neg ? b.falso - a.falso : b.vero - a.vero));
      if (!si.length) return { atto: 'memoria', testo: neg ? 'Non mi hai ancora detto cosa non ti piace, o non lo ritrovo nella memoria.' : 'Non mi hai ancora detto cosa ti piace, o non lo ritrovo nella memoria.' };
      return { atto: 'memoria', testo: (neg ? 'Non ti piace ' : 'Ti piace ') + elenco(si.slice(0, 6).map(x => x.oggetto + ' (' + pct(neg ? x.falso : x.vero) + ')')) + '. Le percentuali sono la probabilità a posteriori che il ricordo sia giusto.' };
    }
    if ((m = t.match(RE.luogo)) || (m = t.match(RE.studio))) {
      const rel = m[1] === 'lavoro' ? 'luogo_lavoro' : m[1] ? 'luogo_residenza' : 'studio';
      const L = this.oggetti('utente', rel).filter(x => x.vero > 0.5).sort((a, b) => b.vero - a.vero);
      if (!L.length) return { atto: 'memoria', testo: 'Non me l\'hai detto, o non lo ritrovo nella memoria.' };
      return { atto: 'memoria', testo: 'Mi hai detto che ' + DESC[rel] + ' ' + L[0].oggetto + ' (ne sono sicura al ' + pct(L[0].vero) + ').' };
    }
    if (RE.me.test(t) || RE.te.test(t)) {
      const chi = RE.te.test(t) ? 'joi' : 'utente', parti = [];
      for (const g of Object.keys(this.indice)) {
        const [s, p] = g.split('|'); if (s !== chi) continue;
        for (const x of this.oggetti(s, p)) {
          if (x.vero > 0.5) parti.push((chi === 'utente' ? (DESC[p] || p) : p.replace(/_/g, ' ')) + ' ' + x.oggetto);
          else if (x.falso > 0.5) parti.push((chi === 'utente' ? 'non ' + (DESC[p] || p) : 'non ' + p) + ' ' + x.oggetto);
        }
      }
      const st = this.statistiche();
      if (!parti.length) return { atto: 'memoria', testo: chi === 'utente' ? 'Di te ricordo le nostre conversazioni (' + st.episodi + ' turni), ma non mi hai ancora raccontato fatti su di te.' : 'Non ho ancora ricordi su di me.' };
      return { atto: 'memoria', testo: (chi === 'utente' ? 'Ricordo che ' : 'Di me ricordo: ') + elenco(parti.slice(0, 10)) + '. Lo tengo in ' + tracceTxt(st.tracce) + ' da 1024 neuroni.' };
    }
    if ((m = t.match(RE.episodio)) || (m = t.match(RE.episodio2))) {
      const arg = m[1].trim(), parole = paroleContenuto(arg);
      if (!parole.length) return null;
      const ris = this.cercaEpisodi(parole, this.turno + 1).filter(x => x.tutte > 0.5).sort((a, b) => b.episodio.t - a.episodio.t);
      if (!ris.length) return { atto: 'memoria', testo: 'Non mi sembra che ne abbiamo parlato: nella memoria non ritrovo «' + arg + '».' };
      const ult = ris.slice(0, 3).map(x => 'al turno ' + x.episodio.t + ' («' + x.episodio.testo + (x.episodio.testo.length >= 100 ? '…' : '') + '», ' + pct(x.tutte) + ')');
      return { atto: 'memoria', testo: 'Sì, ne abbiamo parlato ' + (ris.length > 1 ? ris.length + ' volte, l\'ultima ' : '') + elenco(ult) + '.' };
    }
    if (RE.stat.test(t)) {
      const s = this.statistiche();
      return { atto: 'memoria', testo: 'La mia memoria associativa è fatta di ' + tracceTxt(s.tracce) + ' da 1024 neuroni (' + s.neuroni.toLocaleString('it-IT') + ' in tutto): '
        + s.fatti + ' osservazioni, ' + s.episodi + ' turni, ' + s.relazioni + ' fatti su di te e su di me. Ogni ricordo è sparso su tutti i neuroni di una traccia; quando una traccia è troppo piena se ne apre una nuova. Scrivo con un filtro di Kalman completo e ricordo con l\'inferenza bayesiana.' };
    }
    return null;
  };

  // ---------------------------------------------------------------- un turno della pagina
  // fatti: record della memoria relazionale (subject, predicate, object, polarity); dialogo: Dialogo64 dopo il turno
  P.dopoTurno = function (testo, fatti, dialogo, statoBrain) {
    const t0 = (typeof performance !== 'undefined' ? performance : Date).now();
    this.ultimaScrittura = { ms: 0, fatti: 0 };
    const visti = new Set();
    for (const f of fatti || []) {
      if (!f || !f.subject || !f.predicate || !f.object) continue;
      const k = f.predicate + '|' + pulisci(senzaPiu(f.object));
      visti.add(k);
      this.scriviFatto(f.subject, f.predicate, f.object, f.polarity < 0 ? -1 : 1, 1);
    }
    if (dialogo && dialogo.turno) {
      for (const [lista, y] of [[dialogo.piaceri, 1], [dialogo.nonPiaceri, -1]])
        for (const x of (lista || []).filter(x => x.turno === dialogo.turno))
          if (!visti.has('gradimento|' + pulisci(senzaPiu(x.cosa)))) this.scriviFatto('utente', 'gradimento', x.cosa, y, 1);
    }
    this.scriviEpisodio(testo, statoBrain);
    this._forseChiudi();
    this.ultimaScrittura.ms = (typeof performance !== 'undefined' ? performance : Date).now() - t0;
  };
  P.nascita = function (fattiJoi) { for (const [p, o] of fattiJoi) this.scriviFatto('joi', p, o, 1, 1); };

  root.Memoria65 = { Memoria, CFG, paroleContenuto, semi };
  if (typeof module !== 'undefined') module.exports = root.Memoria65;
})(typeof window !== 'undefined' ? window : globalThis);
