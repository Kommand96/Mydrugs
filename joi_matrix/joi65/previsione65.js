// ---- Joi 6.5: il sé come modello di predizione (al posto di WpredSelf) — GPL-3.0 ----
// Prima (6.1–6.5) il Brain aveva WpredSelf: una matrice d × d che prevedeva lo stato successivo del Brain dal precedente. Il suo
// errore si vedeva solo nella diagnostica, e non serviva a nulla (prova di ablazione: nessun effetto possibile).
// Ora il sé di Joi è un modello di predizione di ciò che la sua risposta provocherà:
//  1. PREVISIONE. Dopo ogni risposta (e dopo essersi «sentita parlare»), Joi legge il proprio stato: lo stato del Brain,
//     il registro e il ramo della risposta. Da qui, con una lettura lineare V · x, prevede quattro grandezze del turno dopo:
//       esito           reazione esplicita dell'utente alla risposta: +1 approva, −1 corregge o contesta, 0 nessuna;
//       eco             quota delle parole di contenuto della risposta che l'utente riprende nel messaggio dopo (0–1);
//       coinvolgimento  log(1 + parole) del messaggio dopo;
//       sorpresa        l'errore di previsione dell'ingresso del Brain sul messaggio dopo (predErrIn);
//       emozione        valenza emotiva del messaggio dopo (−1 … +1) letta col lessico del dialogo della 6.4.
//  2. ANALISI E VALUTAZIONE CON GNOMON. La previsione va a gnomon-forecast 1.4.0 (Apache-2.0), nella parte che serve qui
//     riscritta in JavaScript (gnomon65.js; prima girava il Python vero dentro Pyodide, ora c'è una prova di parità che dà
//     gli stessi numeri bit per bit): gnomon la registra nel suo registro a sola aggiunta come esecuzione del fornitore
//     «joi_se», insieme a due riferimenti (ultimo valore, media storica) sulla stessa richiesta; al messaggio dopo aggiunge
//     i valori reali, valuta ogni esecuzione (errore assoluto) e le confronta (adattatore di riferimento: previsione65.py).
//  3. APPRENDIMENTO NEI NEURONI. L'errore aggiorna la lettura V (regola delta normalizzata, NLMS): il sé impara a prevedere.
//  4. MEMORIA HRR. I risultati finali vanno nella memoria associativa olografica come fatti della relazione
//     «risultato_previsione» (classe «risultato della previsione»), con peso alto (4 contro 1 di un fatto raccontato):
//       (previsione:<serie>, risultato_previsione, vantaggio)  = di quanto il sé sbaglia meno del riferimento di gnomon con
//                                                               l'errore cumulato più basso (errore assoluto, in unità della scala);
//       (stile:<tratto>,    risultato_previsione, accoglienza) = come è stata accolta una risposta con quel tratto di stile:
//                           registro (conversazionale, naturale, aforisma), lunghezza (breve ≤ 9 parole, media ≤ 12, lunga),
//                           forma (domanda, affermazione); solo per le risposte del ramo di recupero, le uniche in cui
//                           lo stile è una scelta;
//       (ramo:<gruppo>,     risultato_previsione, accoglienza) = idem per il tipo di risposta (recupero, diretta, conferma).
//  5. STILE. Nella scelta fra le frasi già pertinenti, ogni frase candidata vale il prodotto, sui suoi tre tratti, di
//     1 + 0,3 × (accoglienza media letta dalla memoria HRR), per i tratti con almeno 3 risultati: lo stile di Joi si sposta
//     verso ciò che è stato accolto meglio.
// L'accoglienza è una regola scritta a mano (non tarata): se c'è una reazione esplicita, esito + 0,3 × emozione; altrimenti
// 0,6 × emozione + 0,4 se l'utente riprende parole della risposta (−0,2 se non ne riprende nessuna). La reazione esplicita
// usa le espressioni del dialogo della 6.4 per lingua (correzione, grazie, complimento) e, in italiano, quelle di questo file.
const J65P = (function () {
  const SERIE = ['esito', 'eco', 'coinvolgimento', 'sorpresa', 'emozione'];
  const NEUTRI = { esito: 0, eco: 0, coinvolgimento: 1.5, sorpresa: 1, emozione: 0 };
  const LIMITI = { esito: [-1, 1], eco: [0, 1], coinvolgimento: [0, 6], sorpresa: [0, 10], emozione: [-1, 1] };
  const REGISTRI = ['conversazionale', 'naturale', 'aforisma'];
  const GRUPPI = { retrieved: 'recupero', nomaterial: 'recupero', stub: 'recupero', dialogo: 'diretta', mondo: 'diretta', knowledge: 'diretta',
    'knowledge-abstain': 'diretta', calc: 'diretta', command: 'diretta', derived: 'diretta', ack: 'conferma', estero: 'diretta' };
  const NOMI_GRUPPI = ['recupero', 'diretta', 'conferma'];
  // vista: dimensione della vista compressa dello stato del Brain letta dal sé (6.5.2). Con 512 neuroni la lettura V · x aveva
  // circa 530 pesi per serie e imparava troppo lentamente nei turni di una conversazione (prova del ciclo, 6.5.1)
  const CFG = { mu: 0.05, guadagnoStile: 0.3, minRisultati: 3, vista: 8 };
  const LUNGHEZZE = ['breve', 'media', 'lunga'];
  // i tratti di stile di una frase: registro, lunghezza, forma
  function tratti(testo, registro) {
    const n = String(testo || '').split(/\s+/).filter(Boolean).length;
    // soglie di lunghezza: terzili delle risposte recuperate in una prova di 160 turni (9 e 12 parole)
    return { registro: REGISTRI.includes(registro) ? registro : 'naturale', lunghezza: n <= 9 ? 'breve' : n <= 12 ? 'media' : 'lunga',
      forma: /[?？]\s*$/.test(String(testo || '').trim()) ? 'domanda' : 'affermazione' };
  }
  const chiaviStile = t => ['registro:' + t.registro, 'lunghezza:' + t.lunghezza, 'forma:' + t.forma];
  const clip = (x, a, b) => Math.max(a, Math.min(b, x));

  // ------------------------------------------------------------ misure del turno dopo
  const POS = /^(?:s[iì]+|esatto|esattamente|giusto|vero|certo|certamente|perfetto|ottimo|bene|brava|bravo|bello|bellissimo|interessante|hai ragione|d'accordo|sono d'accordo|grazie|mi piace|che bello|wow|ok(?:ay)?|sicuro|proprio cos[iì])(?![\p{L}\p{N}])/u;   // \b di JS non vede le lettere accentate («sì»)
  const NEG = /^(?:no+(?![\p{L}\p{N}])|non [eè] vero|non [eè] cos[iì]|sbagliato|sbagli|hai sbagliato|non hai capito|ma che dici|che dici|non c'entra|non ha senso|non capisco|cosa\?|eh\?|boh(?![\p{L}\p{N}])|ma cosa|non mi hai risposto|non hai risposto|non mi piace come)/u;
  // il lessico del dialogo della 6.4 (dialogo64.js), per lingua: correzione, grazie, complimento, gioia, tristezza
  const senzaPunt = t => String(t || '').toLowerCase().replace(/[’`´]/g, "'").replace(/[?!.;:,«»"()¿¡„“”]/g, ' ').replace(/\s+/g, ' ').trim();
  function lessico(lingua) {
    const D = typeof Dialogo64 !== 'undefined' ? Dialogo64 : null;
    return D && D.LINGUE ? D.LINGUE[lingua || 'it'] || D.LINGUE.it : null;
  }
  function esito(testo, feedback, lingua) {
    if (feedback && feedback < 0) return -1;
    const L = lessico(lingua), t = senzaPunt(testo);
    if (L && L.correzione && L.correzione.test(t)) return -1;
    if (!lingua || lingua === 'it') {
      const u = String(testo || '').toLowerCase().replace(/[’`´]/g, "'").trim();
      if (NEG.test(u)) return -1;
      if (POS.test(u)) return 1;
    }
    if (L && ((L.grazie && L.grazie.test(t)) || (L.complimento && L.complimento.test(t)))) return 1;
    return 0;
  }
  // valenza emotiva del messaggio in [-1, 1], come la legge il dialogo della 6.4: eventi raccontati (gioia +1, tristezza −1)
  // più, in italiano, il lessico emotivo (0,6 · tanh(1,2 · (positive − negative − rabbia)))
  function emozione(testo, lingua) {
    const L = lessico(lingua);
    if (!L || typeof joiDialogo !== 'function') return 0;
    try { const v = joiDialogo().emozione(senzaPunt(testo), L); return isFinite(v) ? clip(v, -1, 1) : 0; } catch (e) { return 0; }
  }
  function misure(testo, rispostaPrec, diag, feedback, lingua) {
    const pc = Memoria65.paroleContenuto;
    const r = pc(rispostaPrec || ''), u = new Set(pc(testo));
    const parole = String(testo || '').split(/\s+/).filter(Boolean).length;
    return {
      esito: esito(testo, feedback, lingua),
      eco: r.length ? r.filter(w => u.has(w)).length / r.length : 0,
      coinvolgimento: Math.log(1 + parole),
      sorpresa: diag && isFinite(diag.predErrIn) ? diag.predErrIn : NEUTRI.sorpresa,
      emozione: emozione(testo, lingua),
    };
  }
  // accoglienza (regola scritta a mano, non tarata): la reazione esplicita domina e l'emozione la sfuma; senza reazione esplicita
  // contano l'emozione del messaggio e se l'utente riprende parole della risposta
  const accoglienza = m => clip(m.esito !== 0 ? m.esito + 0.3 * (m.emozione || 0) : 0.6 * (m.emozione || 0) + (m.eco > 0 ? 0.4 : -0.2), -1, 1);

  // ------------------------------------------------------------ il sé come modello di predizione (nei neuroni)
  // 6.5.2: vista compressa dello stato. Proiezione casuale fissa P (k × d), elementi ±1/√d da un generatore a contatore con seme
  // fisso: la stessa a ogni ricarica, la norma dello stato si conserva in media (lemma di Johnson-Lindenstrauss).
  function proiezione(k, d) {
    const P = [];
    for (let i = 0; i < k; i++) {
      const r = new Float64Array(d);
      for (let j = 0; j < d; j++) {
        let h = (Math.imul(65201 ^ i, 0x9E3779B1) + Math.imul(j + 1, 0x85EBCA77)) >>> 0;
        h ^= h >>> 16; h = Math.imul(h, 0x85EBCA6B) >>> 0; h ^= h >>> 13; h = Math.imul(h, 0xC2B2AE35) >>> 0; h ^= h >>> 16;
        r[j] = (h & 1 ? 1 : -1) / Math.sqrt(d);
      }
      P.push(r);
    }
    return P;
  }
  function SePredittore(d, k) {
    this.d = d; this.k = k && k < d ? k : d; this.P = this.k < d ? proiezione(this.k, d) : null;
    this.n = this.k + REGISTRI.length + NOMI_GRUPPI.length + LUNGHEZZE.length + 2;
    // ogni serie parte prevedendo il suo valore neutro (il peso del termine costante)
    this.V = SERIE.map(s => { const v = new Array(this.n).fill(0); v[this.n - 1] = NEUTRI[s]; return v; });
    this.turni = 0; this.errMedio = SERIE.map(() => 0);
  }
  // x = [vista dello stato del Brain (P · s, o s stesso se k = d), registro, gruppo del ramo, lunghezza, domanda, 1]
  SePredittore.prototype.caratteristiche = function (stato, t, ramo) {
    const x = new Array(this.n).fill(0);
    if (this.P) for (let i = 0; i < this.k; i++) { let v = 0; const r = this.P[i]; for (let j = 0; j < this.d; j++) v += r[j] * (stato[j] || 0); x[i] = v; }
    else for (let i = 0; i < this.d; i++) x[i] = stato[i] || 0;
    let o = this.k;
    const r = REGISTRI.indexOf(t.registro); if (r >= 0) x[o + r] = 1; o += REGISTRI.length;
    x[o + NOMI_GRUPPI.indexOf(GRUPPI[ramo] || 'recupero')] = 1; o += NOMI_GRUPPI.length;
    x[o + LUNGHEZZE.indexOf(t.lunghezza)] = 1; o += LUNGHEZZE.length;
    x[o] = t.forma === 'domanda' ? 1 : 0;
    x[this.n - 1] = 1;
    return x;
  };
  SePredittore.prototype.prevedi = function (x) {
    const p = {};
    SERIE.forEach((s, k) => { let v = 0; for (let i = 0; i < this.n; i++) v += this.V[k][i] * x[i]; p[s] = clip(v, LIMITI[s][0], LIMITI[s][1]); });
    return p;
  };
  // regola delta normalizzata: V_k += mu (y_k - p_k) x / (|x|^2 + 1)
  SePredittore.prototype.impara = function (x, previsti, reali) {
    const nx = x.reduce((a, v) => a + v * v, 0) + 1;
    const err = {};
    SERIE.forEach((s, k) => {
      if (!isFinite(reali[s])) return;
      const e = reali[s] - previsti[s]; err[s] = e;
      for (let i = 0; i < this.n; i++) this.V[k][i] += CFG.mu * e * x[i] / nx;
      this.errMedio[k] = this.turni ? 0.9 * this.errMedio[k] + 0.1 * Math.abs(e) : Math.abs(e);
    });
    this.turni++;
    return err;
  };
  SePredittore.prototype.serializza = function () { return { d: this.d, k: this.k, V: this.V, turni: this.turni, errMedio: this.errMedio }; };
  SePredittore.prototype.ripristina = function (s) {
    if (!s || s.d !== this.d || (s.k || s.d) !== this.k || !Array.isArray(s.V) || !s.V.length || s.V.length > SERIE.length || s.V[0].length !== this.n) return false;
    // un salvataggio con meno serie (prima di «emozione»): le serie nuove partono dal loro valore neutro
    this.V = s.V.concat(this.V.slice(s.V.length));
    if (Array.isArray(s.errMedio)) s.errMedio = s.errMedio.concat(this.errMedio.slice(s.errMedio.length)); this.turni = s.turni || 0; this.errMedio = s.errMedio || this.errMedio; return true;
  };

  // ------------------------------------------------------------ gnomon (gnomon65.js: il sottoinsieme di gnomon-forecast 1.4.0 riscritto in JS)
  let previsore = null, errore = null, msAvvio = 0;
  // salvataggi della versione con Pyodide (versione 1): il registro SQLite non si legge più, ma orologio, storie e totali
  // cumulati hanno la stessa forma e si conservano
  function daPyodide(g) {
    try {
      const s = typeof g.stato === 'string' ? JSON.parse(g.stato) : g.stato;
      return new Gnomon65.Previsore({ orologio: s.orologio || 0, storie: s.storie || {}, totali: s.totali || {} });
    } catch (e) { return null; }
  }
  function avviaGnomon(salvato) {
    const t0 = performance.now();
    previsore = null;
    const g = salvato && salvato.gnomon;
    if (g) {
      try { previsore = salvato.versione === 2 ? Gnomon65.Previsore.importa(g) : daPyodide(g); }
      catch (e) { console.warn('gnomon: registro salvato non leggibile, ne apro uno nuovo', e); }
    }
    if (!previsore) previsore = new Gnomon65.Previsore();
    msAvvio = Math.round(performance.now() - t0);
    return previsore;
  }

  // ------------------------------------------------------------ stato della pagina
  let se = null, attesa = null, ultimo = null, seSalvato = null;
  const storico = [];   // ultimi risultati (per la diagnostica e le misure)
  function assicura() {
    const d = typeof brain !== 'undefined' && brain ? brain.d : 0;
    if (!d) return null;
    if (!se || se.d !== d || se.k !== Math.min(CFG.vista || d, d)) {
      se = new SePredittore(d, CFG.vista); attesa = null;
      if (seSalvato) { if (!se.ripristina(seSalvato)) console.warn('sé predittore: la dimensione del Brain è cambiata, riparte'); seSalvato = null; }
    }
    return se;
  }
  function avvia(salvato) {
    seSalvato = salvato && salvato.se || null; se = null; errore = null;
    try { avviaGnomon(salvato); } catch (e) { errore = e; previsore = null; console.warn('gnomon non disponibile', e); }
    return Promise.resolve(previsore);
  }

  // inizio del turno dopo: valori reali, valutazione di gnomon, apprendimento, memoria HRR
  function osserva(testo, diag, feedback, lingua) {
    const s = assicura();
    if (!s || !attesa) return null;
    const a = attesa; attesa = null;
    const reali = misure(testo, a.risposta, diag, feedback, lingua);
    const err = s.impara(a.x, a.previsti, reali);
    let valutazione = null;
    if (previsore && a.gnomon) {
      try { valutazione = previsore.osserva({ reali, scale: Object.fromEntries(SERIE.map(k => [k, LIMITI[k][1] - LIMITI[k][0]])) }); }
      catch (e) { console.warn('gnomon: valutazione non riuscita', e); }
    }
    const acc = accoglienza(reali), hrr = [];
    const M = typeof joiMemoria65 !== 'undefined' ? joiMemoria65 : null;
    if (M) {
      try {
        // lo stile impara solo dalle risposte in cui l'ha scelto (il ramo di recupero); le altre hanno il testo fissato dal ramo
        if (a.ramo === 'retrieved') for (const c of chiaviStile(a.tratti)) hrr.push(['stile:' + c, 'accoglienza', M.scriviRisultato('stile:' + c, 'accoglienza', acc)]);
        hrr.push(['ramo:' + (GRUPPI[a.ramo] || 'recupero'), 'accoglienza', M.scriviRisultato('ramo:' + (GRUPPI[a.ramo] || 'recupero'), 'accoglienza', acc)]);
        if (valutazione) for (const k of SERIE) if (valutazione[k]) hrr.push(['previsione:' + k, 'vantaggio', M.scriviRisultato('previsione:' + k, 'vantaggio', valutazione[k].vantaggio)]);
      } catch (e) { console.warn('memoria HRR: risultato della previsione', e); }
    }
    // l'errore del sé (media degli errori assoluti, ciascuno nella scala della sua serie) prende il posto di predErrSelf
    const erroreSe = SERIE.reduce((t, k) => t + (isFinite(err[k]) ? Math.abs(err[k]) / (LIMITI[k][1] - LIMITI[k][0]) : 0), 0) / SERIE.length;
    if (typeof brain !== 'undefined' && brain) brain.predErrSelf = erroreSe;
    ultimo = { turno: s.turni, registro: a.registro, tratti: a.tratti, ramo: a.ramo, previsti: a.previsti, reali, errori: err, erroreSe, accoglienza: acc, valutazione, hrr };
    storico.push(ultimo); if (storico.length > 200) storico.shift();
    return ultimo;
  }
  // dopo la risposta: il sé prevede, gnomon registra la previsione e i riferimenti
  function prevedi(risposta, registro, ramo) {
    const s = assicura();
    if (!s) return null;
    const t = tratti(risposta, registro), x = s.caratteristiche(brain.s, t, ramo), previsti = s.prevedi(x);
    let g = null;
    if (previsore) {
      try { g = previsore.prevedi({ punti: Object.assign({}, previsti), neutri: NEUTRI }); }
      catch (e) { console.warn('gnomon: previsione non registrata', e); }
    }
    attesa = { x, previsti, risposta, registro: t.registro, tratti: t, ramo, gnomon: g };
    return attesa;
  }
  // moltiplicatore di stile, dalla memoria HRR: per un tratto («registro:naturale») o per una frase candidata (tutti i suoi tratti)
  function fattoreTratto(c) {
    const M = typeof joiMemoria65 !== 'undefined' ? joiMemoria65 : null;
    if (!M || !M.valoreRisultato) return 1;
    try {
      const v = M.valoreRisultato('stile:' + c, 'accoglienza');
      return v.noto && v.n >= CFG.minRisultati ? 1 + CFG.guadagnoStile * clip(v.media, -1, 1) : 1;
    } catch (e) { return 1; }
  }
  function fattoreStile(registro, testo) {
    if (!CFG.guadagnoStile) return 1;
    return chiaviStile(tratti(testo || '', registro)).reduce((f, c) => f * fattoreTratto(c), 1);
  }
  function serializza() {
    let gn = null;
    if (previsore) try { gn = previsore.esporta(); } catch (e) { console.warn('gnomon: salvataggio', e); }
    return { versione: 2, se: se ? se.serializza() : seSalvato, gnomon: gn };
  }
  function riassunto() { return previsore ? previsore.riassunto() : null; }
  function linea() {
    const st = errore ? 'gnomon non disponibile (' + (errore.message || errore) + ')' : previsore ? 'gnomon 1.4.0 (in JavaScript, parità bit per bit col Python), avviato in ' + msAvvio + ' ms' : 'gnomon non avviato';
    if (!se || !se.turni) return st + ' · nessuna previsione valutata ancora';
    const R = riassunto(), u = ultimo;
    const ab = R ? SERIE.filter(k => R.serie[k]).map(k => k + ' ' + (R.serie[k].abilita >= 0 ? '+' : '') + R.serie[k].abilita.toFixed(2)).join(', ') : '—';
    return st + ' · ' + se.turni + ' previsioni valutate · abilità rispetto al riferimento migliore: ' + ab
      + (u ? ' · ultimo turno: previsto eco ' + u.previsti.eco.toFixed(2) + ' / reale ' + u.reali.eco.toFixed(2) + ', esito ' + u.previsti.esito.toFixed(2) + ' / ' + u.reali.esito + ', emozione ' + u.previsti.emozione.toFixed(2) + ' / ' + u.reali.emozione.toFixed(2)
        + ', accoglienza ' + u.accoglienza.toFixed(2) + ' (' + chiaviStile(u.tratti).join(', ') + ')' : '')
      + ' · stile: ' + [...REGISTRI.map(r => 'registro:' + r), ...LUNGHEZZE.map(l => 'lunghezza:' + l), 'forma:domanda', 'forma:affermazione']
        .map(c => c.split(':')[1] + ' ×' + fattoreTratto(c).toFixed(2)).join(', ');
  }
  // dialogo: «come vanno le tue previsioni?»
  const RE_DOM = /^(?:come vanno|come stanno andando|quanto sono buone|quanto sono precise) le tue previsioni$|^(?:sai|riesci a) prevedere (?:cosa|come) (?:ti )?(?:dirò|rispondo|risponderò|reagisco|reagirò)$|^come funziona il tuo s[eé] predittore$/;
  function rispondi(testo) {
    const t = String(testo || '').toLowerCase().replace(/[?!.;:,«»"()]/g, ' ').replace(/\s+/g, ' ').trim();
    if (!RE_DOM.test(t)) return null;
    const R = riassunto();
    if (!se || !se.turni) return { atto: 'previsione', testo: 'Dopo ogni mia risposta provo a prevedere come reagirai: se mi darai ragione o mi correggerai, quante mie parole riprenderai, quanto scriverai, quanto mi sorprenderai e con che umore mi risponderai. Non ho ancora previsioni valutate.' };
    const ab = R ? SERIE.filter(k => R.serie[k]).map(k => k + ' ' + Math.round(100 * R.serie[k].abilita) + '%') : [];
    return { atto: 'previsione', testo: 'Dopo ogni risposta prevedo come reagirai, e gnomon confronta la mia previsione con quello che succede davvero e con due previsioni di riferimento. '
      + 'Finora ho ' + se.turni + ' previsioni valutate' + (ab.length ? '; la mia abilità rispetto al riferimento migliore (0% = come lui, più alto = meglio) è: ' + ab.join(', ') : '') + '. '
      + 'Ogni risultato lo metto nella mia memoria olografica, e uso come sono state accolte le mie risposte per scegliere lo stile.' };
  }
  return { avvia, osserva, prevedi, fattoreStile, fattoreTratto, tratti, serializza, riassunto, linea, rispondi, misure, esito, emozione, accoglienza, SePredittore, SERIE, CFG,
    stato: () => ({ pronto: !!previsore, errore: errore ? String(errore.message || errore) : null, msAvvio, turni: se ? se.turni : 0, ultimo, storico,
      attesa: attesa ? { registro: attesa.registro, tratti: attesa.tratti, ramo: attesa.ramo, previsti: attesa.previsti, gnomon: !!attesa.gnomon } : null }) };
})();
