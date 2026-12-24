// ---- Joi 6.5.3: l'omeostasi vista dalla pagina — GPL-3.0 ----
//
// Sta nella pagina (non nel worker). Accende il corpo di Physiomodel, tiene l'ultimo rapporto,
// scrive la riga della diagnostica, risponde alle domande sul corpo e salva/ricarica.
//
// I pezzi grossi (il modulo WebAssembly, le risorse dell'FMU, il codice del worker) stanno nei
// blocchi <script type="application/octet-stream" id="j653_…"> come tutto il resto della 6.5.
// Il worker nasce da un Blob fatto di: joicorpo_pagina.js + corpo.js + azioni.js + ctcs_hrrl.js +
// se_omeostatico.js + worker_omeostasi.js.
//
// Il corpo costa lo 0,22 per cento di un core a tempo reale, l'anello intero il 2,5 per cento:
// si accende da solo poco dopo la pagina e resta acceso. La scheda non in primo piano rallenta i
// timer del browser; il worker recupera al massimo RECUPERO secondi per volta e non corre mai piu'
// veloce del tempo vero.
'use strict';

const Joi653 = (function () {
  const el = (id) => document.getElementById(id);

  async function testoBlocco(id) {
    const e = el(id);
    if (!e) throw new Error('blocco ' + id + ' assente');
    const b = Uint8Array.from(atob(e.textContent.trim()), (c) => c.charCodeAt(0));
    if (e.dataset.gz !== '1') return new TextDecoder().decode(b);
    const s = new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'));
    return new TextDecoder().decode(await new Response(s).arrayBuffer());
  }

  // --- stato tenuto in pagina --------------------------------------------------------------------
  const S = {
    acceso: false, pronto: false, errore: null,
    t: 0, azione: null, indiceAzione: -1, spinta: null, J: null, sonno: 0,
    variabili: [], comportamenti: [], regolazioni: [], mancanti: [],
    grezzi: null, z: null, setPoint: null, peso: null, erroreSeMedio: null,
    decisioni: 0, conti: [], pesiAgente: null
  };
  let w = null, salvato = null, opz = {};

  // --- i nomi in italiano e le soglie per dire come sta ------------------------------------------
  const COME_SI_DICE = {
    temperatura: ['ho freddo', 'ho caldo'], glicemia: ['ho fame', 'sono sazia'],
    osmolarita: ['sono gonfia d\'acqua', 'ho sete'], pH: ['sono alcalina', 'sono acida'],
    pressione: ['ho la pressione bassa', 'ho la pressione alta'],
    ossigeno: ['mi manca il fiato', 'respiro bene'], lattato: ['', 'ho i muscoli pieni di lattato'],
    vescica: ['', 'devo fare pipi\''], liquidi: ['sono disidratata', 'sono gonfia'],
    sonno: ['', 'ho sonno']
  };
  const DETTO = { riposare: 'riposo', dormire: 'dormo', mangiare_carboidrati: 'mangio qualcosa di dolce',
    mangiare_proteine: 'mangio proteine', mangiare_grassi: 'mangio grassi', bere: 'bevo',
    camminare: 'cammino', correre: 'corro', coprirsi: 'mi copro', scoprirsi: 'mi scopro' };

  async function avvia(salvataggio, opzioni) {
    if (S.acceso) return;
    salvato = salvataggio || null; opz = opzioni || {};
    S.acceso = true;
    // Nella pagina di Joi questa viene chiamata dall'avvio, che sta PRIMA dei blocchi di dati (sono
    // al 73 per cento di un file da 382 MB): se il parser non li ha ancora letti, getElementById
    // torna null. Visto: «blocco j653_corpo_js assente». Si aspetta la fine del documento, e poi
    // ancora un momento, per non rubare l'avvio alla pagina.
    if (typeof document !== 'undefined' && document.readyState === 'loading')
      await new Promise((r) => document.addEventListener('DOMContentLoaded', r, { once: true }));
    const ritardo = opz.ritardo === undefined ? 1500 : opz.ritardo;
    if (ritardo) await new Promise((r) => setTimeout(r, ritardo));
    try {
      const parti = await Promise.all([testoBlocco('j653_corpo_js'), testoBlocco('j653_js'),
                                       testoBlocco('j653_worker_js')]);
      w = new Worker(URL.createObjectURL(new Blob([parti.join('\n')], { type: 'text/javascript' })));
      w.onmessage = (e) => ricevi(e.data);
      w.onerror = (e) => { S.errore = String(e.message || e); };
      const mappa = JSON.parse(await testoBlocco('j653_mappa'));
      w.postMessage({
        tipo: 'avvia', mappa, risorseB64: el('j653_risorse').textContent.trim(),
        passo: opz.passo || 1, decisione: opz.decisione || 600,
        eps: opz.eps === undefined ? 0.10 : opz.eps,
        dBrain: opz.dBrain === undefined ? VISTA : opz.dBrain,
        riscaldamento: opz.riscaldamento === undefined ? 600 : opz.riscaldamento,
        pesiAgente: salvato && salvato.pesiAgente ? salvato.pesiAgente : null
      });
    } catch (err) {
      S.errore = String(err && err.message || err);
    }
  }

  function ricevi(m) {
    if (m.tipo === 'errore') { S.errore = m.messaggio; return; }
    if (m.tipo === 'pronto') {
      S.pronto = true;
      S.variabili = m.variabili; S.comportamenti = m.comportamenti;
      S.regolazioni = m.regolazioni; S.mancanti = m.mancanti;
      S.conti = m.comportamenti.map(() => 0);
      w.postMessage({ tipo: 'parti' });
    }
    S.t = m.t; S.azione = m.azione; S.indiceAzione = m.indiceAzione;
    S.spinta = m.spinta; S.J = m.J; S.sonno = m.sonno;
    if (m.grezzi) { S.grezzi = m.grezzi; S.z = m.z; }
    if (m.tipo === 'decisione') {
      S.decisioni++;
      if (S.conti[m.indiceAzione] !== undefined) S.conti[m.indiceAzione]++;
      S.setPoint = m.setPoint; S.peso = m.peso; S.erroreSeMedio = m.erroreSeMedio;
    }
    if (m.tipo === 'stato' && m.agente) S.pesiAgente = m.agente;
    if (typeof S.alCambio === 'function') S.alCambio(m);
  }

  // --- la vista compressa dello stato del Brain -------------------------------------------------
  // La stessa proiezione casuale fissa del se' predittore della 6.5.2 (previsione65.js: stesso
  // generatore a contatore, stesso seme 65201, elementi +-1/sqrt(d)), cosi' il se' omeostatico
  // guarda il Brain attraverso la stessa finestra dell'altro se'. 512 numeri a ogni turno sarebbero
  // di piu' di tutto il resto dell'ingresso messo insieme; otto bastano (misurato nella 6.5.2).
  const VISTA = 8;
  let P = null, dP = 0;
  function proiezione(k, d) {
    const M = [];
    for (let i = 0; i < k; i++) {
      const r = new Float64Array(d);
      for (let j = 0; j < d; j++) {
        let h = (Math.imul(65201 ^ i, 0x9E3779B1) + Math.imul(j + 1, 0x85EBCA77)) >>> 0;
        h ^= h >>> 16; h = Math.imul(h, 0x85EBCA6B) >>> 0; h ^= h >>> 13;
        h = Math.imul(h, 0xC2B2AE35) >>> 0; h ^= h >>> 16;
        r[j] = (h & 1 ? 1 : -1) / Math.sqrt(d);
      }
      M.push(r);
    }
    return M;
  }

  // Lo stato del Brain: il se' omeostatico lo usa come contesto della previsione.
  function brain(stato) {
    if (!w || !S.pronto || !stato || !stato.length) return;
    const d = stato.length;
    if (!P || dP !== d) { P = proiezione(VISTA, d); dP = d; }
    const v = new Array(VISTA);
    for (let i = 0; i < VISTA; i++) { let a = 0; const r = P[i]; for (let j = 0; j < d; j++) a += r[j] * (stato[j] || 0); v[i] = a; }
    S.brain = v;
    w.postMessage({ tipo: 'brain', stato: v });
  }
  // Il se' «si predispone»: muove i guadagni veri di Physiomodel, fra meta' e il doppio.
  function predisponi(valori) { if (w && S.pronto) w.postMessage({ tipo: 'predisponi', valori }); }
  function ferma() { if (w && S.pronto) w.postMessage({ tipo: 'ferma' }); }
  function riparti() { if (w && S.pronto) w.postMessage({ tipo: 'parti' }); }

  // --- la riga della diagnostica, come J65P.linea() ------------------------------------------------
  function linea() {
    if (S.errore) return 'corpo fisiologico: errore — ' + S.errore;
    if (!S.acceso) return 'corpo fisiologico: spento';
    if (!S.pronto) return 'corpo fisiologico: sto accendendo Physiomodel…';
    const ore = (S.t / 3600);
    const fuori = S.z ? S.variabili.filter((n, i) => Math.abs(S.z[i]) > 1) : [];
    return `corpo fisiologico: ${ore.toFixed(2)} h di vita, ${S.decisioni} decisioni, ora ${S.azione}; ` +
      `pulsione ${S.spinta == null ? '—' : S.spinta.toFixed(2)}` +
      (fuori.length ? `; fuori posto: ${fuori.join(', ')}` : '; tutto a posto');
  }

  // --- rispondere a parole --------------------------------------------------------------------------
  function come() {
    if (!S.pronto || !S.z) return 'Il mio corpo si sta ancora accendendo.';
    const v = [];
    S.variabili.forEach((n, i) => {
      const d = COME_SI_DICE[n]; if (!d) return;
      const z = S.z[i];
      if (Math.abs(z) < 0.8) return;
      const t = z < 0 ? d[0] : d[1];
      if (t) v.push(t);
    });
    const che = DETTO[S.azione] || S.azione;
    if (!v.length) return `Sto bene: ${che}. (pulsione ${S.spinta.toFixed(2)}, ${(S.t / 3600).toFixed(1)} ore di vita)`;
    return `${v.join(', ')}. Per questo ${che}.`;
  }

  function dettaglio() {
    if (!S.pronto) return 'Il corpo non è ancora pronto.';
    const r = S.variabili.map((n, i) =>
      `  ${n}: ${S.grezzi[i].toPrecision(6)} (set point ${S.setPoint ? S.setPoint[i].toPrecision(6) : '—'}, scarto ${S.z[i].toFixed(2)}` +
      `, errore di previsione ${S.erroreSeMedio ? S.erroreSeMedio[i].toFixed(3) : '—'})`).join('\n');
    const c = S.comportamenti.map((n, i) => `${n}=${S.conti[i]}`).join(' ');
    return `Il mio corpo è Physiomodel intero: tutti i sistemi d'organi, in WebAssembly, a tempo reale.\n` +
      `${(S.t / 3600).toFixed(2)} ore di vita, ${S.decisioni} decisioni.\n${r}\nscelte: ${c}\n` +
      `Le regolazioni che posso muovere da sola: ${S.regolazioni.join(', ')}.`;
  }

  // La pagina si aspetta {atto, testo} come da joiCorpo65 e J65P.rispondi: una stringa nuda le fa
  // dare «Cannot read properties of undefined (reading 'charAt')». Visto sulla pagina vera.
  function rispondi(testo) {
    const t = (testo || '').toLowerCase();
    const r = (x) => ({ atto: 'corpo_fisiologico', testo: x });
    if (/\b(come stai|come ti senti|stai bene|che senti|come va il (tuo )?corpo)\b/.test(t)) return r(come());
    if (/\b(hai (fame|sete|sonno|freddo|caldo))\b/.test(t)) return r(come());
    if (/\b(com'è fatto il tuo corpo|il tuo corpo|la tua fisiologia|omeostasi|physiomodel)\b/.test(t)) return r(dettaglio());
    return null;
  }

  function serializza() {
    if (w && S.pronto) w.postMessage({ tipo: 'stato', pesi: true });   // arriva al prossimo giro
    return S.pesiAgente ? { pesiAgente: S.pesiAgente } : (salvato || null);
  }

  return { avvia, brain, predisponi, ferma, riparti, linea, rispondi, come, dettaglio,
           serializza, stato: S };
})();

if (typeof window !== 'undefined') window.Joi653 = Joi653;
