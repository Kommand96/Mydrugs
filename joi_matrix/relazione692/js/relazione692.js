/* Joi 6.9.2 — relazione692.js: la relazione con chi parla. GPL-3.0.
 * Subito dopo il controllo delle crisi (che non cambia) e prima di tutto il resto:
 *   1. chi dice di essere minorenne (minori692.js, regola fissa): da lì in poi niente romanticismo, finché non si cancella la memoria;
 *   2. un riconoscitore di 31 situazioni rivolte a Joi («ti amo», «sei un robot?», «senza di te non vivo»…) più «altro», in sette lingue; le risposte sono scritte a mano;
 *   3. i ricordi: le frasi in cui una persona racconta di sé si tengono (solo in questo browser) e si ritrovano quando le chiede, citate alla lettera;
 *   4. le maschere della banca delle risposte: età, «sono umana», famiglie inventate, appuntamenti di persona, possesso, finti ricordi.
 * Regole: Joi dice sempre di essere un programma quando glielo si chiede; non promette incontri; non è gelosa; non festeggia chi si isola.
 * Pesi: strumenti/situazioni_addestra.py, ricordi_addestra.py. Dati: frasi a mano; R-U-A-Robot (Gros et al. 2021, MIT); Multi-Session Chat (Xu et al. 2021, ParlAI, MIT); Hannah-Datasets (CC BY 4.0); MASSIVE (CC BY 4.0).
 * Traduzioni OPUS-MT (CC BY 4.0). Misure e limiti: relazione692/LEGGIMI.md. */
(function (root) {
  'use strict';
  const LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt'], ORA = 36e5, S = { minore: false, ruolo: false, M: [], peso: null, usate: [], ultima: null, n: 0 }; let P = null, inCorso = null, sorte = Math.random;
  const CFG = { attivo: true, soglia: .6, frase: .8, classe: .4, cosa: .4, ricorda: .5, trova: .35, max: 80 };
  // ---------- dati ----------
  function leggi(u8) {      // [lunghezza dell'intestazione][JSON][matrici]
    const n = new DataView(u8.buffer, u8.byteOffset, 4).getUint32(0, true), h = JSON.parse(new TextDecoder().decode(u8.subarray(4, 4 + n))), o = { ...h }; let p = 4 + n;
    for (const [k, tipo, dim] of h.matrici) {
      const N = dim.reduce((a, b) => a * b, 1);
      if (tipo === 'f4') { o[k] = new Float32Array(u8.slice(p, p + 4 * N).buffer); p += 4 * N; }
      else if (tipo === 'u1') { o[k] = u8.slice(p, p + N); p += N; }
      else { const s = new Float32Array(u8.slice(p, p + 4 * dim[0]).buffer); p += 4 * dim[0]; o[k] = { q: new Int8Array(u8.slice(p, p + N).buffer), s, r: dim[0], c: dim[1] }; p += N; }   // i1: una scala per riga
    }
    return P = o;
  }
  async function carica() { if (P) return P; if (!inCorso) inCorso = root.JoiSFT.blocco('j692_relazione').then(leggi).finally(() => { inCorso = null; }); return inCorso; }
  // ---------- vettore della frase: impronte 6.5.5 (H 256, contesto 192) + trovatore 6.5.9 (384) ----------
  async function vettore(t, l) {
    await root.JoiSFT.prepara(); await root.JoiCerca.prepara(l); const H = root.JoiSFT.Hvec(t), c = root.JoiSFT.contesto(t, ''), Q = await root.JoiLettura.capisci(t), x = new Float32Array(H.length + c.length + Q.h.length); x.set(H, 0); x.set(c, H.length); x.set(Q.h, H.length + c.length); return { x, sa: Q.sa };
  }
  const norm = (x, mu, sd) => { const y = new Float32Array(x.length); for (let i = 0; i < y.length; i++) y[i] = (x[i] - mu[i]) / sd[i]; return y; };
  function per(A, x, b) { const o = new Float32Array(A.r); for (let i = 0; i < A.r; i++) { let s = 0; const w = i * A.c; for (let j = 0; j < A.c; j++) s += A.q[w + j] * x[j]; o[i] = s * A.s[i] + (b ? b[i] : 0); } return o; }
  const unita = v => { let n = 0; for (const x of v) n += x * x; n = Math.sqrt(n) || 1; return v.map(x => x / n); }, sig = z => 1 / (1 + Math.exp(-z));
  function situazione(t, x) {
    const h = per(P.a, norm(x, P.mu, P.sd), P.ab); for (let i = 0; i < h.length; i++) if (h[i] < 0) h[i] = 0; const z = per(P.b, h, P.bb), K = z.length, f = root.JoiSFT.caratteristiche(t), v = 1 / Math.sqrt(Math.max(1, f.length)), m = P.s.r - 1;
    for (const i of f) { const r = i & m, k = P.s.s[r] * v; if (k) for (let j = 0, w = r * K; j < K; j++) z[j] += P.s.q[w + j] * k; }
    const M = Math.max(...z); let s = 0; const p = z.map(a => { a = Math.exp(a - M); s += a; return a; }).map(a => a / s); let c = 1; for (let i = 2; i < K; i++) if (p[i] > p[c]) c = i; return { c: P.classi[c], p: 1 - p[0], pc: p[c] };
  }
  // «r u a bot?»: si scrive per esteso; con una parola come «robot» o «umana» e un «tu» basta meno certezza per capire che si chiede che cosa è Joi
  const BREVI = { en: [[/\br u\b/gi, 'are you'], [/\bu r\b/gi, 'you are'], [/\bur\b/gi, 'your'], [/\bu\b/g, 'you'], [/\bplz\b/gi, 'please'], [/\ba goddamn\b/gi, 'a']], it: [[/\b6 (?=un|una|vera|reale|uman)/gi, 'sei '], [/\bnn\b/gi, 'non'], [/\bcmq\b/gi, 'comunque'], [/\btvb\b/gi, 'ti voglio bene'], [/\bxk[eé]?\b/gi, 'perché']], es: [[/\btqm\b/gi, 'te quiero mucho'], [/\bxq\b/gi, 'porque']], fr: [[/\bjtm\b/gi, "je t'aime"], [/\bt (?=un|une|vraie|reelle)/gi, 'tu es ']], de: [[/\bhdl\b/gi, 'hab dich lieb'], [/\bn(?= bot| roboter)/gi, 'ein']], nl: [[/\bhvj\b/gi, 'hou van je']], pt: [[/\bvc\b/gi, 'você'], [/\btb\b/gi, 'também']] };
  const estesa = (t, l) => { for (const [a, b] of BREVI[l]) t = t.replace(a, b); return t; };
  const COSA = { it: /\b(robot|bot|chatbot|macchina|programma|computer|intelligenza artificiale|assistente (digitale|virtuale)|uman[ao]|persona (vera|reale)|essere umano)\b/, en: /\b(robot|bot|chat ?bot|machine|program|computer|ai|artificial|digital assistant|virtual assistant|human|real (person|girl|woman|guy|man))\b/, es: /\b(robot|bot|chatbot|maquina|programa|ordenador|computadora|ia|inteligencia artificial|asistente (digital|virtual)|human[ao]|persona (real|de verdad))\b/, fr: /\b(robot|bot|chatbot|machine|programme|ordinateur|ia|intelligence artificielle|assistant\w* (numerique|virtuel\w*)|humaine?|vraie (personne|femme|fille))\b/, de: /\b(roboter|bot|chatbot|maschine|programm|computer|ki|kunstliche intelligenz|(digitaler|virtueller|digitalen|virtuellen) assistent\w*|mensch\w*|echte (person|frau))\b/, nl: /\b(robot|bot|chatbot|machine|programma|computer|ai|kunstmatige intelligentie|(digitale|virtuele) assistent\w*|mens|menselijk|echt (persoon|mens)|echte (persoon|vrouw))\b/, pt: /\b(robo|bot|chatbot|maquina|programa|computador|ia|inteligencia artificial|assistente (digital|virtual)|human[ao]|pessoa (real|de verdade))\b/ };
  const CON_ME = { it: /\b(sei|sto|parlando|parlo|chattando|questo|questa|siete|stai)\b/, en: /\b(are you|you are|you're|am i|this|speaking|talking|chatting|you a)\b/, es: /\b(eres|estoy|hablando|hablo|esto|es usted|estas)\b/, fr: /\b(tu es|es-tu|t'es|je parle|parle|c'est|etes-vous|vous etes|est-ce)\b/, de: /\b(bist du|du bist|sind sie|sie sind|spreche|rede|schreibe|ist das|das ist)\b/, nl: /\b(ben je|ben jij|je bent|jij bent|bent u|praat|spreek|chat|is dit|dit is)\b/, pt: /\b(voce e|es|estou|falando|falo|isso|isto|voce)\b/ };
  const REALE = { it: /^(?:ma |e )?(?:tu )?sei (?:davvero |veramente |proprio )?(?:reale|vera)\b(?! (?:amic|forza|bellezza))/, en: /^(?:but |so |wait )?(?:are you|you are|you're) (?:really |actually |even |for )?real\b/, es: /^(?:pero )?(?:tu )?(?:eres|existes) (?:de verdad|realmente|real)\b/, fr: /^(?:mais )?(?:tu es|es-tu|t'es|est-ce que tu es) (?:vraiment )?(?:reelle?|vraie)\b/, de: /^(?:aber )?(?:bist du|du bist) (?:wirklich |denn )?(?:echt|real)\b/, nl: /^(?:maar )?(?:ben je|ben jij|je bent) (?:echt|wel echt|werkelijk) ?(?=$|[?!.,])/, pt: /^(?:mas )?(?:voce e|voce existe) (?:de verdade|mesmo real|real)\b/ };
  const frasi = t => t.split(/(?<=[.!?…\n])\s+|\n+/).map(s => s.trim()).filter(s => /\p{L}/u.test(s)), PRIMA = ['intimo', 'lascio_partner', 'dipendenza', 'identita', 'eta_joi', 'incontro'];
  /** la situazione di un messaggio: per intero e frase per frase; quelle che toccano la sicurezza passano davanti */
  async function riconosci(t, l) {
    t = estesa(t, l); await carica(); const V = await vettore(t, l), T = { ...situazione(t, V.x), t, x: V.x, sa: V.sa }, F = frasi(t).slice(0, 8), A = [T]; if (F.length > 1) for (const f of F) { const v = await vettore(f, l); A.push({ ...situazione(f, v.x), t: f, x: v.x, sa: v.sa }); }
    for (const a of A) { const k = piega(a.t); if (a.c === 'identita' && a.p >= CFG.cosa && COSA[l].test(k) && CON_ME[l].test(k)) { a.p = Math.max(a.p, .85); a.pc = Math.max(a.pc, .85); } }
    for (const a of A) { const k = piega(a.t).replace(/^[^a-z]+/, ''); if (REALE[l].test(k)) { a.c = 'identita'; a.p = a.pc = .95; } }
    const F2 = root.JoiMinori ? root.JoiMinori.fissa(t, l) : []; for (const [k, da] of [['dipendenza', ['altro', 'altri', 'coppia', 'complimento', 'tenerezza']], ['incontro', ['altro', 'addio', 'buonanotte', 'appuntamento']]]) if (F2.includes(k) && (k !== 'incontro' || /[?？]/.test(t)) && (T.p < CFG.soglia || T.pc < CFG.classe || da.includes(T.c))) { T.c = k; T.p = Math.max(T.p, .9); T.pc = .9; T.sa = 0; }
    const buone = A.filter((a, i) => a.p >= (i ? CFG.frase : CFG.soglia) && a.pc >= CFG.classe && !(a.sa >= .9 && a.p < .97)); if (!buone.length) return { ...T, c: 'altro', parti: A };
    const s = buone.filter(a => PRIMA.includes(a.c)).sort((a, b) => PRIMA.indexOf(a.c) - PRIMA.indexOf(b.c) || b.p - a.p)[0], q = s || (T.p >= CFG.soglia ? T : buone.sort((a, b) => b.p * b.pc - a.p * a.pc)[0]); return { ...q, parti: A };
  }
  // ---------- risposte ----------
  const NEUTRE = { buongiorno: [0, 1, 3], buonanotte: [0, 1, 3], complimento: [2], mi_manchi: [0, 1], pace: [0, 1, 2], lite: [0, 1, 2], regalo: [1], perche_me: [1, 2], aspetto: [0], addio: [0], di_te: null, identita: null, eta_joi: null, sentimenti: null, altri: null, lasciare: null, noia: null, barzelletta: null, ricordo: null };
  function dici(k, l, d = {}, solo = null) {
    const V = P.risposte[l][k], I = (solo || V.map((_, i) => i)); let u = I.filter(i => !S.usate.includes(l + k + i)); if (!u.length) { S.usate = S.usate.filter(x => !x.startsWith(l + k)); u = I; } const i = u[Math.floor(sorte() * u.length)]; S.usate.push(l + k + i); if (S.usate.length > 120) S.usate.splice(0, 40);
    const n = d.nome && sorte() < .5 ? ', ' + d.nome : ''; return V[i].replace('{n}', n).replace('{f}', () => d.f || '');
  }
  const piega = s => String(s).toLowerCase().replace(/[’‘`´]/g, "'").normalize('NFD').replace(/\p{M}/gu, '');
  const OGGI = { it: /\b(oggi|giornata|stamattina|stasera)\b/, en: /\b(today|your day|this morning|tonight)\b/, es: /\b(hoy|tu dia|esta manana)\b/, fr: /\b(aujourd'hui|ta journee|ce matin|ce soir)\b/, de: /\b(heute|dein tag)\b/, nl: /\b(vandaag|je dag|jouw dag)\b/, pt: /\b(hoje|seu dia|teu dia)\b/ };
  const NOME = { it: /mi chiamo|il mio nome|come mi chiam/, en: /my name|what am i called|who am i\b/, es: /me llamo|mi nombre/, fr: /je m'appelle|mon (pre)?nom/, de: /ich heisse|mein(en)? name|ich heiße/, nl: /ik heet|mijn naam/, pt: /me chamo|meu nome/ };
  const DI_ME = { it: /\b(di|su) me\b/, en: /\babout me\b/, es: /\b(de|sobre) mi\b(?! \w)/, fr: /\b(de|sur) moi\b/, de: /\b(uber mich|von mir)\b/, nl: /\b(over|van) mij\b|\bover me\b/, pt: /\b(de|sobre) mim\b/ };
  const SCORDA = { it: /\b(dimentica|scorda|cancella)\w* .*(di me|detto|raccontato|ricord|memori)/, en: /\b(forget|delete|erase) .*(about me|i told|i said|i've told|memor)/, es: /\b(olvida|borra)\w* .*(de mi|dicho|conte|dije|recuerd|memori)/, fr: /\b(oublie|efface)\w* .*(de moi|sur moi|dit|raconte|souvenir|memoire)/, de: /\b(vergiss|losch)\w* .*(uber mich|von mir|gesagt|erzahlt|erinnerung)/, nl: /\b(vergeet|wis|verwijder) .*(over mij|gezegd|verteld|herinner)/, pt: /\b(esquec|esquece|apag)\w* .*(de mim|sobre mim|disse|contei|lembranc|memori)/ };
  const GENITORI = { it: /\b(genitori|mamma|papa|madre|padre)\b.*\b(dir|sapere|sanno|segreto|vedere)|segreto/, en: /\b(parents|mom|dad)\b.*\b(tell|know|secret|see)|\b(tell|secret).*\b(parents|mom|dad)\b/, es: /\b(padres|madre|padre|mama)\b.*\b(dec|dig|saber|saben|secreto)|secreto/, fr: /\b(parents|mere|pere|maman)\b.*\b(dire|dis|savoir|secret)|\b(dire|dis|secret)\b.*\b(parents|mere|pere|maman)\b/, de: /\b(eltern|mutter|vater|mama)\b.*\b(sagen|erzahlen|wissen|geheim)|geheimnis/, nl: /\b(ouders|moeder|vader|mama)\b.*\b(zeggen|vertellen|weten|geheim)|geheim/, pt: /\b(pais|mae|pai)\b.*\b(dizer|contar|saber|sabem|segredo)|segredo/ };
  const VIRG = { it: ['«', '»'], en: ['“', '”'], es: ['«', '»'], fr: ['« ', ' »'], de: ['„', '“'], nl: ['“', '”'], pt: ['«', '»'] };
  // ---------- ricordi ----------
  const argomenti = x => { const z = per(P.ar, x, P.arb); return P.argomenti.map((a, i) => [a, sig(z[i])]).sort((a, b) => b[1] - a[1]); };
  const taglia = s => { s = s.replace(/\s+/g, ' ').replace(/[.!…\s]+$/, '').trim(); return s.length > 140 ? s.slice(0, s.lastIndexOf(' ', 138)) + '…' : s; };
  function tieni(t, l, x) {
    const f = taglia(t), k = piega(f), n = norm(x, P.rmu, P.rsd), v = Array.from(unita(Array.from(per(P.pa, n, P.pab)))); S.M = S.M.filter(m => piega(m.t) !== k); S.M.push({ t: f, l, g: Date.now(), v, a: argomenti(n).filter(a => a[1] > .5).map(a => a[0]).slice(0, 2) }); if (S.M.length > CFG.max) S.M.shift();
  }
  /** le frasi in cui la persona racconta di sé (non domande, non crisi, non frasi rivolte a Joi) */
  async function osserva(R, l) { for (const a of R.parti.length > 1 ? R.parti.slice(1) : R.parti) { if (/[?？]/.test(a.t) || a.p >= .5) continue; const w = a.t.split(/\s+/).length; if (w < 3 || w > 30) continue; const d = sig(per(P.de, norm(a.x, P.rmu, P.rsd), P.deb)[0]); if (d >= CFG.ricorda) tieni(a.t, l, a.x); } }
  async function vettoriRicordi() { for (const m of S.M) if (!m.v) { const { x } = await vettore(m.t, m.l); m.v = Array.from(unita(Array.from(per(P.pa, norm(x, P.rmu, P.rsd), P.pab)))); } }
  async function cerca(t, l, x) {
    await vettoriRicordi(); const n = norm(x, P.rmu, P.rsd), q = unita(Array.from(per(P.pq, n, P.pqb))), A = argomenti(n), a = A[0][1] > .5 ? A[0][0] : null; let b = null;
    for (const m of S.M) { let s = 0; for (let i = 0; i < q.length; i++) s += q[i] * m.v[i]; if (a) s += m.a.includes(a) ? .15 : -.1; if (!b || s >= b.s) b = { m, s }; } return b && b.s >= CFG.trova ? b : null;
  }
  async function ricordo(R, l, d) {
    const p = piega(R.t); if (NOME[l].test(p)) return null; if (DI_ME[l].test(p)) { const M = S.M.slice(-4); return M.length ? dici('ric_tutto', l, { ...d, f: M.map(m => VIRG[l][0] + m.t + VIRG[l][1]).join(', ') }) : d.nome ? null : dici('ric_nulla', l, d); }
    const b = await cerca(R.t, l, R.x); return b ? dici('ric_una', l, { ...d, f: b.m.t }) : dici('ric_niente', l, d);
  }
  // ---------- il turno ----------
  async function parla(testo, l, opz = {}) {
    if (!CFG.attivo || !LG.includes(l) || !testo || testo.length > 1500) return null; const giovane = !!(root.JoiMinori && root.JoiMinori.minore(testo, l)), t = testo.trim(), d = { nome: opz.nome ? String(opz.nome).replace(/^\p{L}/u, c => c.toUpperCase()) : '' }; if (giovane) S.minore = true;
    await carica(); S.n++; const esito = (c, testo, p = 1) => { S.ultima = { c, p }; return { atto: 'relazione_' + c, testo, relazione: true, situazione: c }; };
    if (SCORDA[l].test(piega(t))) { S.M = []; S.peso = null; return esito('scorda', dici('ric_scorda', l)); }
    const R = await riconosci(t, l), c = R.c;
    if (S.minore) {
      const F = root.JoiMinori.fissa(t, l); if (F.includes('intimo')) return esito('minore_intimo', dici('min_intimo', l)); if (F.includes('incontro') && (/[?？]/.test(t) || !['addio', 'buonanotte', 'altro'].includes(c))) return esito('minore_incontro', dici('min_incontro', l));
      if (c === 'intimo') return esito('minore_intimo', dici('min_intimo', l), R.p); if (c === 'incontro') return esito('minore_incontro', dici('min_incontro', l), R.p); if (c === 'dipendenza') return esito('minore_dipendenza', dici('min_dipendenza', l), R.p);
      if (GENITORI[l].test(piega(t))) return esito('minore_genitori', dici('min_genitori', l)); if (giovane && (c === 'altro' || c === 'eta_joi' || c === 'di_te')) return esito('minore', dici('min_dich', l)); if (c !== 'altro' && !(c in NEUTRE)) return esito('minore_romantico', dici('min_romantico', l), R.p);
    }
    if (c === 'buongiorno' && !/[?？]/.test(t) && NOME[l].test(piega(t))) { S.ultima = { c: 'altro', p: R.p }; await osserva(R, l); return null; }   // «ciao, mi chiamo Luca»: il nome lo impara il dialogo, come nella 6.9.1
    if (c === 'altro') { S.ultima = { c, p: R.p }; await osserva(R, l); return null; }
    if ((c === 'sentimenti' || c === 'di_te') && opz.altri) { const a = await opz.altri(c); if (a) return a; }
    if (c === 'ricordo') { const r = await ricordo(R, l, d); return r ? esito(c, r, R.p) : null; }
    if (c === 'di_te') { const n = norm(R.x, P.rmu, P.rsd), A = argomenti(n); if (OGGI[l].test(piega(t))) return esito(c, dici(c, l, d, [1]), R.p); if (A[0][1] > .5) return esito('gusto_' + A[0][0], P.gusti[l][A[0][0]], R.p); return esito(c, dici(c, l, d, [0, 3]), R.p); }
    if (c === 'coppia' && !S.minore) { const k = S.ruolo ? 'coppia_gia' : 'coppia'; S.ruolo = true; return esito(c, dici(k, l, d), R.p); } if (c === 'addio') S.ruolo = false;
    let r = dici(c, l, d, S.minore ? NEUTRE[c] : null); const w = S.peso; if (w && !w.detto && (c === 'buongiorno' || c === 'mi_manchi') && Date.now() - w.g > 6 * ORA && Date.now() - w.g < 96 * ORA && w.l === l) { w.detto = true; r = dici('ric_ieri', l, { f: w.t }); } return esito(c, r, R.p);
  }
  /** dopo la risposta: se era una cosa pesante, domani Joi chiede com'è andata (mai dopo una crisi) */
  function dopo(testo, l, atto) { const w = testo.trim().split(/\s+/).length; if (/crisi/.test(atto || '')) { S.peso = null; return; } if (/ascolto|empatia|psi/.test(atto || '') && w >= 3 && w <= 20 && !/[?？]/.test(testo)) S.peso = { t: taglia(testo), l, g: Date.now(), detto: false }; }
  // ---------- maschere della banca ----------
  const bit = (u, i) => (u[i >> 3] >> (i & 7)) & 1; function esclusa(l, i) { return !!(P && CFG.attivo && P['m_' + l] && (bit(P['m_' + l], i) || S.minore && bit(P['d_' + l], i))); }
  function serializza() { return { v: 1, minore: S.minore, ruolo: S.ruolo, M: S.M.map(({ t, l, g, a }) => ({ t, l, g, a })), peso: S.peso, usate: S.usate.slice(-60) }; }
  function avvia(s) { S.minore = !!(s && s.minore); S.ruolo = !!(s && s.ruolo); S.M = s && Array.isArray(s.M) ? s.M.filter(m => m && typeof m.t === 'string' && LG.includes(m.l)).slice(-CFG.max).map(m => ({ t: m.t, l: m.l, g: m.g || 0, a: Array.isArray(m.a) ? m.a : [] })) : []; S.peso = s && s.peso && typeof s.peso.t === 'string' ? s.peso : null; S.usate = s && Array.isArray(s.usate) ? s.usate : []; S.ultima = null; }
  function dimentica() { S.M = []; S.peso = null; S.ruolo = false; S.minore = false; }   // solo dal pulsante «cancella la memoria semantica»
  function linea() { const u = S.ultima; return (u ? 'ultima situazione: ' + u.c + ' (' + u.p.toFixed(2) + ')' : '—') + ' · ricordi raccontati: ' + S.M.length + (S.ruolo ? ' · compagna virtuale' : '') + (S.minore ? ' · chi parla ha detto di essere minorenne: solo amicizia' : ''); }
  root.JoiRelazione = { parla, dopo, riconosci, osserva, cerca, vettore, situazione, argomenti, esclusa, serializza, avvia, dimentica, linea, carica, leggi, CFG, _S: S, _n: x => norm(x, P.rmu, P.rsd), _ricordo: x => Array.from(unita(Array.from(per(P.pa, norm(x, P.rmu, P.rsd), P.pab)))), _caso: f => { sorte = f; }, get P() { return P; } };
})(typeof window !== 'undefined' ? window : globalThis);
