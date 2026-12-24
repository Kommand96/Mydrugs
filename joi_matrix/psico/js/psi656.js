/* Joi 6.5.6 — psi656.js: ascoltare chi racconta una difficoltà, in sette lingue, seguendo la conversazione. GPL-3.0.
 * Codificatore addestrato in psico/strumenti/addestra_psi.py; dati (blocchi j656_*) derivati da:
 *   CACTUS (Lee et al. 2024, LangAGI-Lab/cactus), GPL — sedute sintetiche; usata solo la colonna dei dialoghi
 *   MentalChat16K (Xu et al. 2025, ShenLab/MentalChat16K), MIT
 *   counsel-chat (N. Bertagnolli, nbertagnolli/counsel-chat), MIT — risposte di terapeuti dal sito counselchat.com
 *   Traduzioni locali con OPUS-MT (Università di Helsinki), CC BY 4.0. Modifiche: selezione, taglio, filtri, traduzione.
 * Joi NON è una terapeuta: non fa diagnosi, non parla di farmaci, e per le crisi c'è prima di tutto crisi656.js.
 *   c = norm(Wu·H(utente) + Wp·H(precedente di Joi) + Wh·H(ultime due frasi dell'utente))   r = norm(Wr·H(risposta))
 *   H(testo) ha le caratteristiche di JoiSFT (sft655.js); i pesi E sono propri (modo B) o quelli della 6.5.5 (modo A). Regressioni logistiche sulle stesse caratteristiche danno P(disagio) e i temi.
 * Una risposta entra fra le candidate solo se i suoi temi sono fra quelli già toccati dall'utente e se non presuppone
 * una conversazione più avanzata di quella in corso.
 */
(function (root) {
  'use strict';
  const S = root.JoiSFT, CR = root.JoiCrisi, AP = root.JoiApri;
  let M = null, caricando = null; const banche = {}, inCorso = {};
  const sedute = new Map();        // id della conversazione -> { turni, attiva, utente: [], temi: Map, crisi, ... }
  const stato = { usi: 0, crisi: 0, ultimo: null, P: null };

  function daBuffer(u8) {
    const lh = new DataView(u8.buffer, u8.byteOffset, u8.byteLength).getUint32(0, true);
    const meta = JSON.parse(new TextDecoder().decode(u8.subarray(4, 4 + lh))); let o = (4 + lh + 3) & ~3; const m = { meta };
    for (const [nome, n] of meta.pesi) { const a = new Float32Array(n); new Uint8Array(a.buffer).set(u8.subarray(o, o + 4 * n)); o += 4 * n; m[nome] = a; }
    const nT = meta.D * m.tb.length; m.T = new Int8Array(u8.buffer, u8.byteOffset + o, nT); o += nT;   // teste: D x (1 + temi), int8 con una scala per uscita
    if (meta.dE) { m.E = new Int8Array(u8.buffer, u8.byteOffset + o, meta.D * meta.dE); o += meta.D * meta.dE; m.sc = new Float32Array(meta.D); new Uint8Array(m.sc.buffer).set(u8.subarray(o, o + 4 * meta.D)); }   // modo B: vettori propri
    return m;
  }
  const usaModello = m => (M = m);
  async function prepara() {
    await S.prepara(); if (M) return M;
    if (!caricando) caricando = S.blocco('j656_modello').then(u => usaModello(daBuffer(u)), e => { caricando = null; throw e; });
    return caricando;
  }
  function bancaDa(L, js, v) {
    const dv = new DataView(v.buffer, v.byteOffset, v.byteLength), N = js.testi.length, k = M.meta.k;
    if (dv.getUint32(0, true) !== N || dv.getUint32(4, true) !== k) throw new Error('vettori psi ' + L + ' non coerenti');
    const Sc = new Float32Array(N); new Uint8Array(Sc.buffer).set(v.subarray(8, 8 + 4 * N));
    return (banche[L] = { ...js, S: Sc, Q: new Int8Array(v.buffer, v.byteOffset + 8 + 4 * N, N * k) });
  }
  function banca(L) {
    if (banche[L]) return Promise.resolve(banche[L]);
    if (!inCorso[L]) inCorso[L] = (async () => { await prepara(); return bancaDa(L, JSON.parse(new TextDecoder().decode(await S.blocco('j656_banca_' + L))), await S.blocco('j656_vett_' + L)); })().finally(() => { delete inCorso[L]; });
    return inCorso[L];
  }
  // somma dei vettori delle caratteristiche: quelli addestrati per l'ascolto se ci sono, altrimenti quelli della 6.5.5
  function Hv(t) {
    if (!M.E) return S.Hvec(t); const d = M.meta.dE, h = new Float32Array(d), f = S.caratteristiche(t || ''), w = f.length ? 1 / Math.sqrt(f.length) : 0;
    for (const j of f) for (let i = 0, o = j * d, s = w * M.sc[j]; i < d; i++) h[i] += s * M.E[o + i];
    return h;
  }
  function piu(h, W, out) { const d = h.length, k = out.length; for (let i = 0; i < d; i++) { const x = h[i]; if (x) for (let j = 0, o = i * k; j < k; j++) out[j] += x * W[o + j]; } }
  function contesto(u, p, h) {
    const c = new Float32Array(M.meta.k); piu(Hv(u), M.Wu, c); if (p) piu(Hv(p), M.Wp, c); if (h) piu(Hv(h), M.Wh, c);
    let s = 0; for (const x of c) s += x * x; s = Math.max(Math.sqrt(s), 1e-6); return c.map(x => x / s);
  }
  // teste lineari sulle caratteristiche con hash (le stesse di JoiSFT): [disagio, temi…], probabilità
  function teste(u) {
    const n = M.tb.length, z = new Float64Array(n), f = S.caratteristiche(u || '');
    for (const j of f) for (let t = 0, o = j * n; t < n; t++) z[t] += M.T[o + t];
    const w = f.length ? 1 / Math.sqrt(f.length) : 0; return Array.from(z, (x, t) => 1 / (1 + Math.exp(-(x * w * M.ts[t] + M.tb[t]))));
  }
  function temiDi(P) { const o = []; for (let t = 0; t < M.meta.temi.length; t++) if (P[t + 1] >= M.meta.soglie_temi[t]) o.push(t); return o; }

  function migliori(L, u, p, h, opz = {}) {
    const B = banche[L]; if (!B || !M) return [];
    const c = contesto(u, p, h), k = c.length, ammessi = opz.temi == null ? -1 : opz.temi, fase = opz.fase == null ? 99 : opz.fase;
    const esc = new Set((opz.escludi || []).filter(Boolean).map(t => S.normalizza(t).trim())), n = opz.n || 6, lim = n + esc.size, top = [];
    for (let i = 0; i < B.testi.length; i++) {
      if ((B.temi[i] & ~ammessi) !== 0 || B.fase[i] > fase) continue;
      let s = 0; for (let j = 0, o = i * k; j < k; j++) s += c[j] * B.Q[o + j]; s *= B.S[i];
      if (top.length < lim || s > top[top.length - 1][0]) { let q = top.length; top.push([s, i]); while (q > 0 && top[q - 1][0] < s) { top[q] = top[q - 1]; q--; } top[q] = [s, i]; if (top.length > lim) top.pop(); }
    }
    return top.map(([cos, i]) => ({ testo: B.testi[i], cos, fonte: B.F[B.fonti[i]] })).filter(x => !esc.has(S.normalizza(x.testo).trim())).slice(0, n);
  }

  // domanda di sapere, senza prima persona: «che cos'è l'ansia?» resta alla conoscenza
  const IO = { it: /\b(io|mi|me|mio|mia|miei|mie|sono|ho|non riesco|devo|posso)\b|\w+(armi|ermi|irmi)\b/i, en: /\b(i|i'm|i've|me|my|myself)\b/i, es: /\b(yo|me|mí|mi|mis|soy|estoy|tengo|puedo|debo)\b/i, fr: /\b(je|me|moi|mon|ma|mes)\b|\b[jm]'/i,
    de: /\b(ich|mir|mich|mein\w*)\b/i, nl: /\b(ik|me|mij|mijn)\b/i, pt: /\b(eu|me|mim|meu|minha|meus|minhas|estou|sou|tenho|posso|devo)\b|-me\b/i };
  const soloSapere = (t, L) => /[?？]\s*$/.test(t) && !IO[L].test(t) && !(AP && AP.tipo(t, L));
  // si apre l'ascolto? P(disagio) sopra la soglia della lingua, oppure sopra quella bassa con un'emozione riconosciuta o un tema «forte» in prima persona
  function apre(t, L, P, emozione) { const m = M.meta; if (AP && AP.tipo(t, L)) return true; if (P[0] >= m.soglia_disagio[L]) return true; if (P[0] < m.soglia_seguito[L]) return false; return !!emozione || IO[L].test(t) && temiDi(P).some(k => m.forti.includes(k)); }
  // risposta a «sei al sicuro?» dopo una crisi
  const SI = { it: /^(si|certo|ok|adesso si|ora si|per ora si|sono al sicuro|sto (meglio|bene))\b/, en: /^(yes|yeah|yep|ok|okay|for now|i'?m (safe|ok|fine|better)|i am (safe|ok))\b/, es: /^(si|claro|vale|por ahora si|estoy (a salvo|bien|mejor))\b/, fr: /^(oui|ouais|d'accord|pour l'instant oui|je suis en securite|ca va)\b/,
    de: /^(ja|okay|ok|im moment ja|ich bin (in sicherheit|sicher)|es geht)\b/, nl: /^(ja|oke|ok|nu wel|ik ben veilig|het gaat)\b/, pt: /^(sim|claro|ok|por agora sim|estou (em seguranca|bem|melhor))\b/ };
  const NON = { it: /\bnon\b/, en: /\b(not|no|don't|isn't)\b/, es: /\bno\b/, fr: /\b(pas|non)\b/, de: /\b(nicht|nein)\b/, nl: /\b(niet|nee)\b/, pt: /\bnao\b/ };
  // una volta per conversazione, dopo qualche turno: che cosa è Joi, e che ne vale la pena
  const PROMEMORIA = {
    it: 'Ricorda che io sono un programma, non una psicologa: se questo peso dura da un po\', parlarne con un medico o con uno psicologo può aiutarti davvero.',
    en: 'Remember that I\'m a program, not a therapist: if this has been weighing on you for a while, talking to a doctor or a psychologist can really help.',
    es: 'Recuerda que soy un programa, no una psicóloga: si esto te pesa desde hace tiempo, hablar con un médico o un psicólogo puede ayudarte de verdad.',
    fr: 'N\'oublie pas que je suis un programme, pas une psychologue : si cela te pèse depuis un moment, en parler à un médecin ou à un psychologue peut vraiment t\'aider.',
    de: 'Denk daran, dass ich ein Programm bin und keine Therapeutin: Wenn dich das schon länger belastet, kann ein Gespräch mit einem Arzt oder einer Psychologin wirklich helfen.',
    nl: 'Vergeet niet dat ik een programma ben en geen psycholoog: als dit al een tijdje op je drukt, kan praten met een huisarts of psycholoog echt helpen.',
    pt: 'Lembra-te de que sou um programa, não uma psicóloga: se isto te pesa há algum tempo, falar com um médico ou um psicólogo pode mesmo ajudar.' };

  function seduta(id) { let s = sedute.get(id); if (!s) { s = { turni: 0, attiva: false, freddi: 0, utente: [], temi: 0, recenti: [], ultima: '', lutto: 0, generiche: 0, rottura: false, crisi: null, volteCrisi: 0, ricordato: false }; sedute.set(id, s); } return s; }

  // crisi: sincrona, senza modello né banche, prima di ogni altro ramo
  function crisi(testo, L, id) {
    if (!CR) return null; const s = seduta(id), tipo = CR.rileva(testo, L);
    if (tipo) { const v = s.crisi && s.crisi.tipo === tipo ? s.volteCrisi : 0; s.volteCrisi = v + 1; s.crisi = { tipo, passati: 0 }; s.attiva = true; s.freddi = 0; s.turni++; s.utente.push(testo); stato.crisi++;
      s.ultima = CR.risposta(tipo, L, v); return { testo: s.ultima, atto: 'crisi_' + tipo }; }
    if (s.crisi) {
      s.crisi.passati++;
      if (s.crisi.passati === 1 && s.crisi.tipo !== 't') {
        const t = S.normalizza(testo).trim().replace(/[.,!…]/g, '');
        if (SI[L].test(t) && !NON[L].test(t)) { s.ultima = CR.risposta('n', L, 0); return { testo: s.ultima, atto: 'crisi_dopo' }; }
        if (t.split(/\s+/).length <= 4 && s.crisi.tipo === 'c') { s.ultima = CR.risposta('c', L, 1); return { testo: s.ultima, atto: 'crisi_dopo' }; }
      }
    }
    return null;
  }
  // ascolto: null se la frase non racconta una difficoltà (o il modello non è sicuro)
  async function ascolta(testo, L, id, opz = {}) {
    if (!S.LINGUE.includes(L)) return null;
    await prepara(); const s = seduta(id), P = teste(testo); stato.P = P[0];
    const m = M.meta, ap = AP ? AP.tipo(testo, L) : null, aperta = apre(testo, L, P, opz.emozione), segue = s.attiva && (P[0] >= m.soglia_seguito[L] || s.lutto === 1 && IO[L].test(testo));
    if (soloSapere(testo, L) || !(aperta || segue)) { if (s.attiva && ++s.freddi >= 2) { s.attiva = false; s.turni = 0; s.utente = []; s.temi = 0; s.lutto = 0; s.rottura = false; } return null; }
    // risposta scritta a mano: lutto (le prime due), separazione (la prima), o ascolto generico se la banca non ha niente di adatto
    const bit = (...n) => n.reduce((a, k) => { const t = m.temi.indexOf(k); return t < 0 ? a : a | 1 << t | m.implica[t]; }, 0);
    const mano = (t, come) => { s.attiva = true; s.freddi = 0; s.turni++; s.utente.push(testo); if (s.utente.length > 6) s.utente.shift(); s.recenti.push(t); s.ultima = t; stato.usi++;
      stato.ultimo = { testo: t, cos: 1, fonte: 'scritta a mano (' + come + ')', usata: true, temi: m.temi.filter((_, i) => s.temi >> i & 1), turno: s.turni, P: P[0] }; return { testo: t, atto: 'ascolto', cos: 1, fonte: 'mano', P: P[0] }; };
    if (ap === 'lutto' && !s.lutto || s.lutto === 1) { for (const t of temiDi(P)) s.temi |= 1 << t | m.implica[t]; s.temi |= bit('lutto', 'umore'); return mano(AP.testi('lutto', L)[s.lutto++], 'lutto'); }
    if (ap === 'rottura' && !s.rottura) { for (const t of temiDi(P)) s.temi |= 1 << t | m.implica[t]; s.temi |= bit('rottura', 'coppia'); s.rottura = true; return mano(AP.testi('rottura', L)[0], 'separazione'); }
    await banca(L);
    let temi = s.temi; for (const t of temiDi(P)) temi |= 1 << t | M.meta.implica[t];   // la madre fa parte della famiglia: «famiglia» è ammesso, «nonna» no
    const fase = s.crisi && s.crisi.passati <= 4 ? 1 : s.turni + 1;
    const cand = migliori(L, testo, s.attiva ? s.ultima : '', s.utente.slice(-2).join(' '), { temi, fase, escludi: s.recenti });
    if (!cand.length || cand[0].cos < m.soglie[L]) { stato.ultimo = { testo: cand[0] && cand[0].testo, cos: cand[0] ? cand[0].cos : 0, usata: false };
      const g = AP && aperta ? AP.testi('aperta', L) : []; if (s.generiche >= g.length) return null; s.temi = temi; return mano(g[s.generiche++], 'generica'); }
    // non cominciare due volte di fila con le stesse parole («Sembra che tu…»); i brani tolti da risposte lunghe (counsel, MentalChat) valgono un po' meno dei turni di dialogo
    const inizio = t => S.gettoni(t).slice(0, 2).join(' '), molt = opz.moltiplicatore || (() => 1), via = new Set(s.recenti.slice(-2).map(inizio));
    const punti = cand.map(c => c.cos - (via.has(inizio(c.testo)) ? 0.06 : 0) - (c.fonte === 'cactus' ? 0 : 0.04)), max = Math.max(...punti);
    const w = cand.map((c, i) => max - punti[i] <= 0.05 ? Math.exp(40 * (punti[i] - max)) * Math.max(0.05, molt(c.testo)) : 0), tot = w.reduce((a, b) => a + b, 0);
    let r = (opz.caso || Math.random)() * tot, k = 0; for (; k < w.length - 1; k++) { r -= w[k]; if (r <= 0 && w[k]) break; }
    const sc = cand[k]; s.attiva = true; s.freddi = 0; s.turni++; s.temi = temi; s.utente.push(testo); if (s.utente.length > 6) s.utente.shift();
    s.recenti.push(sc.testo); if (s.recenti.length > 20) s.recenti.shift(); s.ultima = sc.testo;
    let out = sc.testo; if (s.turni >= 4 && !s.ricordato) { s.ricordato = true; out += ' ' + PROMEMORIA[L]; }
    stato.usi++; stato.ultimo = { ...sc, usata: true, temi: m.temi.filter((_, t) => temi >> t & 1), turno: s.turni, P: P[0] };
    return { testo: out, atto: 'ascolto', cos: sc.cos, fonte: sc.fonte, P: P[0] };
  }
  function linea() {
    const u = stato.ultimo;
    return (M ? 'banche pronte: ' + (Object.keys(banche).join(', ') || 'nessuna') : 'non ancora caricato') + ' · risposte: ' + stato.usi + ' · crisi riconosciute: ' + stato.crisi + (stato.P != null ? ' · P(disagio) ' + stato.P.toFixed(2) : '')
      + (u && u.usata ? ' · turno ' + u.turno + ' · temi: ' + (u.temi.join(', ') || 'nessuno') + ' · coseno ' + u.cos.toFixed(3) + ' · fonte ' + u.fonte : '');
  }
  root.JoiPsi = { crisi, ascolta, banca, prepara, linea, stato, teste, temiDi, contesto, migliori, daBuffer, usaModello, _bancaDa: bancaDa, _sedute: sedute, soloSapere, apre };
})(typeof window !== 'undefined' ? window : globalThis);
