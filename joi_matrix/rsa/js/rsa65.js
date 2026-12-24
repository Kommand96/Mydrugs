/* Joi 6.5.4 — rsa65.js (Joi654): il modello RSA nella conversazione. GPL-3.0.
 *
 *  1. Il gioco delle facce: i giochi di riferimento del handout di Potts (cappello, occhiali, baffi), giocati davvero.
 *     Joi ascoltatrice: tu dici una parola, Joi indovina la faccia con L1 e spiega perché (le alternative che non hai
 *     detto). Joi parlante: Joi pensa a una faccia, sceglie la parola con S1, tu indovini. Si possono cambiare α, i
 *     costi e il prior, e vedere i calcoli passo per passo come nelle tabelle del handout.
 *  2. Le implicature scalari: «alcuni», «spesso», «possibile», «bello», «mi piace»… alla lettera (L0) e come si
 *     capiscono di solito (L1). Scale con semantica a limite inferiore (Horn 1972), prior piatto, costi 0, α = 1:
 *     esattamente il caso semplificato del handout (paragrafo 3.2), niente di tarato.
 *  3. I gusti con il loro grado: «mi piace X» / «mi piace molto X» / «adoro X» vengono letti con L1 sulla scala del
 *     gradimento e ricordati; «quanto mi piace X?» risponde con quello che Joi ha capito.
 *  4. Le proprie scelte: «perché hai detto probabilmente?» spiega il parlante delle risposte sì/no (rsa_mondo.js).
 */
(function (root) {
  'use strict';
  const RSA = root.JoiRSA, MONDO = root.JoiRSAMondo;
  const cifra = (x, n) => (x === 0 ? '0' : x.toFixed(n === undefined ? 2 : n).replace('.', ','));
  const pc = (x) => Math.round(100 * x) + ' %';
  const ORD = ['prima', 'seconda', 'terza', 'quarta'];
  // in JavaScript \b non conosce le lettere accentate: «sì», «così», «perché» finirebbero senza confine
  const FINE = "(?![a-z0-9àèéìíòóù'])";
  const ORD_RE = [/\b(prima|1|uno|la 1)\b/, /\b(seconda|2|due)\b/, /\b(terza|3|tre)\b/, /\b(quarta|4|quattro)\b/];

  function norma(t) {
    return String(t || '').toLowerCase().replace(/[’`´]/g, "'").replace(/[«»"“”]/g, ' ')
      .replace(/[.!;:,]+/g, ' ').replace(/\s+/g, ' ').trim();
  }
  // generatore riproducibile (mulberry32)
  function casuale(seme) {
    let a = seme >>> 0;
    return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }

  // ================================================================ 1. il gioco delle facce
  const TRATTI = [
    { k: 'cappello', art: 'il cappello', re: /\bcappell[oi]\b/ },
    { k: 'occhiali', art: 'gli occhiali', re: /\bocchial[ie]\b/ },
    { k: 'baffi', art: 'i baffi', re: /\bbaff[oi]\b/ },
  ];
  // la prima scena è la figura 1 del handout; quella delle pagine 10–13 con prior piatto è simmetrica (nessuna
  // implicatura), quindi non si gioca: dopo la prima, scene generate che ne hanno sempre una
  const SCENE_HANDOUT = [
    [['occhiali'], ['occhiali', 'cappello']],
  ];
  const G = {
    attivo: false, ruolo: null, scena: null, alfa: 1, costi: { cappello: 0, occhiali: 0, baffi: 0 }, prior: null,
    attesa: null, bersaglio: null, parola: null, indovinata: null, n: 0,
    punti: { joiIndovina: 0, joiTenta: 0, tuIndovini: 0, tuTenti: 0 }, rnd: casuale(Date.now() & 0xffffffff),
  };

  function descriviFaccia(f) {
    const a = f.map((k) => TRATTI.find((t) => t.k === k).art);
    return a.length === 1 ? 'ha ' + a[0] : 'ha ' + a.slice(0, -1).join(', ') + ' e ' + a[a.length - 1];
  }
  function giocoDi(scena) {
    return RSA.gioco({
      stati: scena.map((_, i) => ORD[i]), messaggi: TRATTI.map((t) => t.k),
      lessico: TRATTI.map((t) => scena.map((f) => (f.includes(t.k) ? 1 : 0))),
      prior: G.prior && G.prior.length === scena.length ? G.prior : null,
      costi: TRATTI.map((t) => -G.costi[t.k]), alfa: G.alfa,
    });
  }
  // una scena è interessante se c'è una parola ambigua alla lettera che il ragionamento pragmatico scioglie
  function interessante(scena) {
    const x = RSA.rsa(giocoDi(scena));
    return x.L0.some((r, m) => {
      const veri = r.filter((v) => v > 0).length;
      if (veri < 2) return false;
      const l1 = x.L1[m].slice().sort((a, b) => b - a);
      return l1[0] - l1[1] > 0.05;
    });
  }
  function nuovaScena() {
    if (G.n < SCENE_HANDOUT.length) return SCENE_HANDOUT[G.n].map((f) => f.slice());
    const sottoinsiemi = [['cappello'], ['occhiali'], ['baffi'], ['cappello', 'occhiali'], ['cappello', 'baffi'], ['occhiali', 'baffi'], ['cappello', 'occhiali', 'baffi']];
    for (let prova = 0; prova < 500; prova++) {
      const n = G.rnd() < 0.5 ? 2 : 3, s = [];
      while (s.length < n) { const c = sottoinsiemi[Math.floor(G.rnd() * sottoinsiemi.length)]; if (!s.some((x) => x.join() === c.join())) s.push(c.slice()); }
      if (interessante(s)) return s;
    }
    return SCENE_HANDOUT[0].map((f) => f.slice());
  }
  function testoScena() {
    return 'Ci sono ' + (G.scena.length === 2 ? 'due' : 'tre') + ' facce. ' +
      G.scena.map((f, i) => 'La ' + ORD[i] + ' ' + descriviFaccia(f) + '.').join(' ');
  }
  function impostazioni() {
    const c = TRATTI.filter((t) => G.costi[t.k]).map((t) => '«' + t.k + '» costa ' + cifra(G.costi[t.k], 1));
    return 'α = ' + cifra(G.alfa, 1) + (c.length ? ', ' + c.join(', ') : ', costi 0') +
      (G.prior ? ', prior ' + G.prior.map((p) => cifra(p)).join(' / ') : ', prior piatto');
  }
  function iniziaTurno(ruolo) {
    G.scena = nuovaScena(); G.n++;
    if (G.prior && G.prior.length !== G.scena.length) G.prior = null;
    G.ruolo = ruolo; G.indovinata = null;
    if (ruolo === 'ascolto') {
      G.attesa = 'parola';
      return testoScena() + '\nPensa a una delle facce e indicamela con una parola sola: cappello, occhiali o baffi. Io indovino quale intendi.';
    }
    const g = giocoDi(G.scena), S = RSA.parlante(g);
    const pr = G.prior || G.scena.map(() => 1 / G.scena.length);
    let u = G.rnd(), b = 0; for (; b < pr.length - 1 && u > pr[b]; b++) u -= pr[b];
    G.bersaglio = b;
    const migliori = S[b].map((v, m) => [v, m]).filter(([v]) => v >= Math.max(...S[b]) - 1e-12);
    G.parola = migliori[Math.floor(G.rnd() * migliori.length)][1];
    G.attesa = 'ipotesi';
    return testoScena() + '\nHo in mente una di queste facce. La mia parola è: «' + TRATTI[G.parola].k + '». Quale faccia intendo?';
  }
  function riga(nome, v, stati) { return nome + ' → ' + v.map((x, i) => stati[i] + ' ' + cifra(x)).join(' · '); }

  function joiAscolta(m) {
    const g = giocoDi(G.scena), x = RSA.rsa(g), L0 = x.L0[m], L1 = x.L1[m];
    const parola = TRATTI[m].k;
    if (L0.every((v) => v === 0)) return 'Nessuna faccia ha ' + TRATTI[m].art + ': scegli un\'altra parola (cappello, occhiali o baffi).';
    const b = RSA.argmax(L1), pareggio = L1.filter((v) => Math.abs(v - L1[b]) < 1e-9).length > 1;
    G.indovinata = b; G.parola = m; G.attesa = 'conferma';
    let t = pareggio
      ? 'Non posso distinguere: «' + parola + '» va bene allo stesso modo per ' + L1.map((v, i) => (Math.abs(v - L1[b]) < 1e-9 ? 'la ' + ORD[i] : null)).filter(Boolean).join(' e ') + '. Tiro a indovinare: la ' + ORD[b] + '.'
      : 'Dico la ' + ORD[b] + ' (' + pc(L1[b]) + ').';
    const veri = L0.map((v, i) => (v > 0 ? i : -1)).filter((i) => i >= 0);
    if (veri.length > 1 && !pareggio) {
      t += ' Alla lettera «' + parola + '» va bene per ' + veri.map((i) => 'la ' + ORD[i]).join(' e ') +
        ' (' + veri.map((i) => cifra(L0[i])).join(' e ') + ')';
      // perché una delle due vince: chi pensa a ciascuna faccia quanto spesso direbbe proprio questa parola
      const perche = veri.map((i) => {
        const s = x.S1[i], alt = TRATTI.map((q, k) => (k !== m && G.scena[i].includes(q.k) ? '«' + q.k + '»' : null)).filter(Boolean);
        return s[m] > 1 - 1e-9 ? 'la ' + ORD[i] + ' si può indicare solo con «' + parola + '»'
          : 'chi pensa alla ' + ORD[i] + ' dice «' + parola + '» il ' + pc(s[m]) + ' delle volte' + (alt.length ? ' (può dire anche ' + alt.join(' o ') + ')' : '');
      });
      t += ', ma ' + perche.join(', mentre ') + '.';
    }
    return t + ' Ho indovinato?';
  }
  function giudicaConferma(t) {
    let giusta = null;
    const ord = ORD_RE.findIndex((re, i) => i < G.scena.length && re.test(t));
    if (new RegExp('^(s[iì]|esatto|giusto|esattamente|brava|bravo|hai indovinato|indovinato|certo|proprio quella|corretto)' + FINE).test(t)) giusta = G.indovinata;
    else if (ord >= 0) giusta = ord;
    else if (/^no\b/.test(t)) { G.attesa = 'quale'; return 'Peccato. Quale era? (la prima, la seconda' + (G.scena.length > 2 ? ', la terza' : '') + ')'; }
    else return null;
    G.punti.joiTenta++;
    let r;
    if (giusta === G.indovinata) { G.punti.joiIndovina++; r = 'Bene! '; }
    else {
      const x = RSA.rsa(giocoDi(G.scena));
      r = 'Ah, era la ' + ORD[giusta] + '. Per me «' + TRATTI[G.parola].k + '» la indicava al ' + pc(x.L1[G.parola][giusta]) +
        ': un parlante che ragiona come me l\'avrebbe scelta per la ' + ORD[giusta] + ' solo il ' + pc(x.S1[giusta][G.parola]) + ' delle volte. ';
    }
    r += 'Siamo a ' + G.punti.joiIndovina + ' su ' + G.punti.joiTenta + ' per me.\n\nOra tocca a me parlare. ';
    return r + iniziaTurno('parlo');
  }
  function tuIndovini(t) {
    const ord = ORD_RE.findIndex((re, i) => i < G.scena.length && re.test(t));
    if (ord < 0) return null;
    const g = giocoDi(G.scena), x = RSA.rsa(g), m = G.parola, b = G.bersaglio;
    G.punti.tuTenti++;
    let r = ord === b ? (G.punti.tuIndovini++, 'Sì, era la ' + ORD[b] + '! ') : 'No, era la ' + ORD[b] + '. ';
    r += 'Ho detto «' + TRATTI[m].k + '» perché, per la ' + ORD[b] + ', è la parola con cui un ascoltatore che prende le parole alla lettera la trova meglio: ' +
      riga('P_S(· | ' + ORD[b] + ')', x.S1[b], TRATTI.map((q) => q.k)) + '. ';
    const lit = x.L0[m];
    if (lit.filter((v) => v > 0).length > 1) r += 'Alla lettera era ambigua (' + riga('L0', lit, g.stati) + '); ragionando su di me si capiva meglio (' + riga('L1', x.L1[m], g.stati) + '). ';
    r += 'Tu sei a ' + G.punti.tuIndovini + ' su ' + G.punti.tuTenti + '.\n\nOra tocca a te parlare. ';
    return r + iniziaTurno('ascolto');
  }
  function calcoli() {
    const g = giocoDi(G.scena), p = RSA.passi(g);
    const parti = ['I calcoli di questa scena (' + impostazioni() + '), come nelle tabelle del handout:'];
    for (const tab of p.tabelle) parti.push('· ' + tab.nome + ':\n' + tab.A.map((r, i) => '   ' + riga(tab.righe[i], r, tab.colonne)).join('\n'));
    return parti.join('\n');
  }
  function numero(s) { const v = parseFloat(String(s).replace(',', '.')); return Number.isFinite(v) ? v : null; }
  function regola(t) {
    let m;
    if ((m = t.match(/\b(?:alfa|alpha|α)\s*(?:a|=|uguale a)?\s*(\d+(?:[.,]\d+)?)\b/))) {
      const a = numero(m[1]); if (a === null || a < 0 || a > 50) return 'α deve stare fra 0 e 50.';
      G.alfa = a; return 'Fatto: ' + impostazioni() + '. ' + (a > 1 ? 'Più α è alto, più il parlante sceglie la parola più informativa e più forte è l\'implicatura (paragrafo 6).' : a < 1 ? 'Con α basso il parlante sceglie quasi a caso fra le parole vere e l\'implicatura si indebolisce.' : '');
    }
    if ((m = t.match(/\b(cappell[oi]|occhial[ie]|baff[oi])\b.*\bcost[ai]\s*(\d+(?:[.,]\d+)?)/)) || (m = t.match(/\bcosto (?:di |del |degli |dei )?(cappell[oi]|occhial[ie]|baff[oi])\s*(?:a|=)?\s*(\d+(?:[.,]\d+)?)/))) {
      const k = TRATTI.find((q) => q.re.test(m[1])).k, c = numero(m[2]);
      if (c === null || c < 0 || c > 50) return 'Il costo è un numero fra 0 e 50 (nel handout è negativo: −6 vuol dire costo 6).';
      G.costi[k] = c; return 'Fatto: ' + impostazioni() + '. Una parola che costa molto smette di fare concorrenza a quelle che la implicano, e l\'implicatura sparisce (paragrafo 5).';
    }
    if ((m = t.match(/\bprior\s+((?:\d+(?:[.,]\d+)?\s*(?:\/|e|\s)\s*)+\d+(?:[.,]\d+)?)/))) {
      const v = m[1].split(/\s*(?:\/|e|\s)\s*/).map(numero).filter((x) => x !== null);
      if (v.length !== G.scena.length || v.some((x) => x < 0)) return 'Servono ' + G.scena.length + ' numeri non negativi, uno per faccia.';
      const s = v.reduce((a, x) => a + x, 0); if (!(s > 0)) return 'Il prior non può essere tutto zero.';
      G.prior = v.map((x) => x / s); return 'Fatto: ' + impostazioni() + '. Una faccia poco probabile in partenza attira meno le parole ambigue (paragrafo 7).';
    }
    if (/\b(azzera|ripristina|torna a)\b.*\b(impostazioni|parametri|valori|handout)\b/.test(t)) {
      G.alfa = 1; G.costi = { cappello: 0, occhiali: 0, baffi: 0 }; G.prior = null; return 'Fatto: ' + impostazioni() + '.';
    }
    return null;
  }
  function gioco(t) {
    if (/\b(giochiamo|gioco|giocare|giochi)\b.*\b(facce|faccine|riferimento|rsa|indovin\w*)\b|\b(gioco delle facce|gioco di riferimento)\b/.test(t) && !/\b(basta|smettiamo|fine|finito|esci)\b/.test(t)) {
      G.attivo = true;
      return 'Giochiamo con i giochi di riferimento del modello RSA (Frank & Goodman 2012): con una parola sola bisogna farsi capire, e ci si riesce meglio se si ragiona su che cosa l\'altro avrebbe detto al posto nostro. Puoi dire «mostrami i calcoli», «alfa 4», «il cappello costa 6», «prior 0,3 0,7», «tocca a te», «basta giocare».\n\n' + iniziaTurno('ascolto');
    }
    if (!G.attivo) return null;
    if (/\b(basta|smettiamo|fine del gioco|finiamo|esci dal gioco|non gioco più|stop)\b/.test(t)) {
      G.attivo = false; G.attesa = null;
      return 'Va bene, smettiamo. Io ho indovinato ' + G.punti.joiIndovina + ' volte su ' + G.punti.joiTenta + ', tu ' + G.punti.tuIndovini + ' su ' + G.punti.tuTenti + '.';
    }
    if (/\b(calcoli|tabelle|conti|passaggi)\b/.test(t)) return calcoli();
    if (/\bpunt(i|eggio)\b/.test(t)) return 'Io ' + G.punti.joiIndovina + ' su ' + G.punti.joiTenta + ', tu ' + G.punti.tuIndovini + ' su ' + G.punti.tuTenti + '. ' + impostazioni() + '.';
    const r = regola(t); if (r) return r;
    if (/\b(tocca a te|descrivi(?:mene)? una|parla tu|scegli tu|pensa(?:ci)? tu)\b/.test(t)) return iniziaTurno('parlo');
    if (/\b(tocca a me|indovina tu|parlo io|scelgo io|nuova scena|un'altra|altra scena)\b/.test(t)) return iniziaTurno('ascolto');
    if (/\b(scena|facce)\b.*\?|\bcome sono le facce\b|\bripeti\b/.test(t)) return testoScena();
    if (G.attesa === 'parola') {
      const ms = TRATTI.map((q, i) => (q.re.test(t) ? i : -1)).filter((i) => i >= 0);
      if (ms.length === 1) return joiAscolta(ms[0]);
      if (ms.length > 1) return 'Una parola sola, è il bello del gioco: cappello, occhiali o baffi.';
    }
    if (G.attesa === 'conferma' || G.attesa === 'quale') { const r2 = giudicaConferma(t); if (r2) return r2; }
    if (G.attesa === 'ipotesi') { const r3 = tuIndovini(t); if (r3) return r3; }
    // dentro il gioco, una parola del gioco nel momento sbagliato: si richiama la regola invece di uscire dal gioco
    const quante = G.scena ? G.scena.length : 2;
    const ord = ORD_RE.some((re, i) => i < quante && re.test(t)), tratto = TRATTI.some((q) => q.re.test(t));
    if (G.attesa === 'ipotesi' && tratto) return 'Adesso la parola l\'ho detta io («' + TRATTI[G.parola].k + '»): dimmi quale faccia intendo: ' + (quante > 2 ? 'la prima, la seconda o la terza' : 'la prima o la seconda') + '.';
    if (G.attesa === 'parola' && ord && t.split(' ').length <= 3) return 'Non dirmi quale: indicamela con una parola sola, cappello, occhiali o baffi, e indovino io.';
    // una risposta breve che non è una mossa del gioco («no», «boh»): si ricorda che cosa si aspetta, invece di
    // lasciarla al resto di Joi; le frasi lunghe («come stai?») escono dal gioco come sempre
    if (t.split(' ').length <= 2 && !/\?/.test(t)) {
      if (G.attesa === 'ipotesi') return 'La parola è «' + TRATTI[G.parola].k + '». Quale faccia intendo: ' + (quante > 2 ? 'la prima, la seconda o la terza' : 'la prima o la seconda') + '? (O «basta giocare».)';
      if (G.attesa === 'parola') return 'Pensa a una faccia e dimmi una parola sola: cappello, occhiali o baffi. (O «basta giocare».)';
    }
    return null;
  }

  // ================================================================ 2. le implicature scalari
  // semantica a limite inferiore: ogni parola è vera dal suo grado in su (Horn 1972); «nessuno», «mai»,
  // «impossibile» sono veri solo nel grado 0. Prior piatto, costi 0, α = 1: il caso del paragrafo 3.2.
  function scala(nome, stati, parole) {
    const messaggi = parole.map((p) => p.k);
    const lessico = parole.map((p) => stati.map((_, i) => (p.da === 0 ? (i === 0 ? 1 : 0) : (i >= p.da ? 1 : 0))));
    return { nome, stati, parole, g: RSA.gioco({ stati, messaggi, lessico }) };
  }
  const SCALE = [
    scala('quantità', ['nessuno', 'pochi', 'molti ma non tutti', 'tutti'], [
      { k: 'nessuno', da: 0, re: /\b(nessuno|nessuna|nessun)\b/ }, { k: 'alcuni', da: 1, re: /\b(alcuni|alcune|qualche)\b/ },
      { k: 'molti', da: 2, re: /\b(molti|molte|tanti|tante)\b/ }, { k: 'tutti', da: 3, re: /\b(tutti|tutte)\b/ }]),
    scala('frequenza', ['mai', 'ogni tanto', 'spesso ma non sempre', 'sempre'], [
      { k: 'mai', da: 0, re: /\bmai\b/ }, { k: 'a volte', da: 1, re: /\b(a volte|qualche volta|ogni tanto|talvolta)\b/ },
      { k: 'spesso', da: 2, re: /\bspesso\b/ }, { k: 'sempre', da: 3, re: /\bsempre\b/ }]),
    scala('certezza', ['impossibile', 'possibile ma non probabile', 'probabile ma non certo', 'certo'], [
      { k: 'impossibile', da: 0, re: /\bimpossibile\b/ }, { k: 'possibile', da: 1, re: /\bpossibile\b/ },
      { k: 'probabile', da: 2, re: /\bprobabile\b/ }, { k: 'certo', da: 3, re: /\b(certo|sicuro|sicuramente|certamente)\b/ }]),
    scala('giudizio', ['carino', 'bello', 'bellissimo'], [
      { k: 'carino', da: 0.5, re: /\bcarin[oaie]\b/ }, { k: 'bello', da: 1, re: /\bbell[oaie]\b/ }, { k: 'bellissimo', da: 2, re: /\bbellissim[oaie]\b/ }]),
    scala('gradimento', ['poco', 'abbastanza', 'molto', 'moltissimo'], [
      { k: "mi piace un po'", da: 0.5, re: /\bmi piac(e|ciono) un po'?|\bmi piac(e|ciono) un poco\b/ }, { k: 'mi piace', da: 1, re: /\bmi piac(e|ciono)\b/ },
      { k: 'mi piace molto', da: 2, re: /\bmi piac(e|ciono) (molto|tanto)\b/ }, { k: 'adoro', da: 3, re: /\b(adoro|amo|mi piac(e|ciono) (tantissimo|moltissimo|da morire|un sacco))\b/ }]),
  ];
  // «carino» e «mi piace un po'» sono veri in ogni grado della loro scala: da = 0,5 → dal grado 0 in su
  for (const s of SCALE) for (const [m, p] of s.parole.entries()) if (p.da === 0.5) s.g.lessico[m] = s.stati.map(() => 1);
  for (const s of SCALE) s.x = RSA.rsa(s.g);

  function trovaScala(t) {
    // la parola di scala che compare per prima nella frase («se dico spesso intendo sempre?» chiede di «spesso»);
    // a pari inizio, la più lunga («mi piace un po'» e non «mi piace»)
    let migl = null;
    for (const s of SCALE) for (const [m, p] of s.parole.entries()) {
      const x = p.re.exec(t);
      if (x && (!migl || x.index < migl.i || (x.index === migl.i && x[0].length > migl.l))) migl = { s, m, i: x.index, l: x[0].length };
    }
    return migl;
  }
  function spiegaParola(s, m) {
    const p = s.parole[m], L0 = s.x.L0[m], L1 = s.x.L1[m], b = RSA.argmax(L1);
    const veri = s.stati.filter((_, i) => L0[i] > 0);
    let t = '«' + p.k + '», alla lettera, è vero ' + (veri.length === 1 ? 'solo se è «' + veri[0] + '»' : 'in ' + veri.length + ' casi: ' + veri.map((v) => '«' + v + '»').join(', ')) + '.';
    if (veri.length === 1) t += ' Non c\'è niente da escludere, quindi nessuna implicatura: si capisce proprio quello.';
    else t += ' ';
    if (veri.length > 1) {
      const forti = s.parole.filter((q, i) => i > m && q.da > p.da).map((q) => '«' + q.k + '»');
      t += 'Ma di solito si capisce «' + s.stati[b] + '» (' + pc(L1[b]) + ' contro ' + pc(L0[b]) + ' alla lettera)' +
        (forti.length ? ': se fosse di più, chi parla avrebbe detto ' + forti.join(' o ') : '') + '. È un\'implicatura scalare: ' +
        s.stati.map((st, i) => st + ' ' + pc(L1[i])).join(', ') + '.';
    }
    return t;
  }
  function implicature(t) {
    const dom = /\b(cosa|che cosa|che) (vuol dire|significa|intendi|intendo|capisci|si capisce|s'intende)\b|\bse (dico|dicessi|uno dice|qualcuno dice)\b|\bimplicatur\w*\b/.test(t);
    if (!dom) return null;
    const q = trovaScala(t);
    if (!q) {
      if (/\bimplicatur\w*\b/.test(t)) return 'Un\'implicatura scalare è ciò che si capisce senza che venga detto: «alcuni» alla lettera vuol dire «almeno uno», ma si capisce «non tutti», perché chi intendeva «tutti» avrebbe detto «tutti». Il modello RSA la ricava così: un ascoltatore immagina un parlante che sceglie la parola più informativa fra quelle vere. Chiedimi per esempio «cosa vuol dire alcuni?», «cosa capisci se dico spesso?».';
      return null;
    }
    return spiegaParola(q.s, q.m);
  }

  // ================================================================ 3. i gusti con il loro grado
  const GUSTI = [];
  const GRAD = SCALE.find((s) => s.nome === 'gradimento');
  function pulisciCosa(c) { return c.replace(/^(?:il|lo|la|i|gli|le|l'|un|uno|una|un')\s*/, '').replace(/\s+(un po'?|un poco|molto|tanto|tantissimo|moltissimo|da morire|un sacco)$/, '').trim(); }
  function osservaGusto(t) {
    if (/\?/.test(t) || /\bnon\b/.test(t)) return null;
    const re = /^(?:io )?(mi piac(?:e|ciono)(?: (?:un po'?|un poco|molto|tanto|tantissimo|moltissimo|da morire|un sacco))?|adoro|amo) (.{2,60})$/;
    let m = t.match(re);
    if (!m) return null;
    let frase = m[1], cosa = m[2];
    const coda = cosa.match(/\s+(un po'?|un poco|molto|tanto|tantissimo|moltissimo|da morire|un sacco)$/);
    if (coda) frase += ' ' + coda[1];
    let g = 1;
    if (/\b(adoro|amo|tantissimo|moltissimo|da morire|un sacco)\b/.test(frase)) g = 3;
    else if (/\b(molto|tanto)\b/.test(frase)) g = 2;
    else if (/\bun po'?\b|\bun poco\b/.test(frase)) g = 0;
    const testo = cosa.replace(/\s+(un po'?|un poco|molto|tanto|tantissimo|moltissimo|da morire|un sacco)$/, '').trim();
    cosa = pulisciCosa(cosa);
    if (!cosa) return null;
    const v = { cosa, testo, parola: GRAD.parole[g].k, L1: GRAD.x.L1[g].slice(), t: Date.now() };
    const i = GUSTI.findIndex((x) => x.cosa === cosa);
    if (i >= 0) GUSTI.splice(i, 1);
    GUSTI.push(v); if (GUSTI.length > 60) GUSTI.shift();
    return v;
  }
  function quantoMiPiace(t) {
    const m = t.match(/\bquanto (?:mi piac(?:e|ciono)|ti ho detto che mi piac(?:e|ciono)|amo|adoro) (.{2,60}?)\s*\??$/);
    if (!m) return null;
    const cosa = pulisciCosa(m[1].replace(/\?/g, '').trim());
    const v = GUSTI.slice().reverse().find((x) => x.cosa === cosa || x.cosa.includes(cosa) || cosa.includes(x.cosa));
    if (!v) return 'Non mi hai ancora detto quanto ti piace ' + cosa + '.';
    const b = RSA.argmax(v.L1);
    const forte = GRAD.parole.findIndex((p) => p.k === v.parola) < GRAD.parole.length - 1;
    return 'Mi hai detto «' + v.parola + ' ' + (v.testo || v.cosa) + '». Lo capisco come «' + GRAD.stati[b] + '» (' + pc(v.L1[b]) + ')' +
      (forte ? ', non come il massimo: se fosse così avresti detto «adoro» (' + pc(v.L1[3]) + ')' : '') + '.';
  }

  // ================================================================ 4. le proprie scelte
  function proprieScelte(t) {
    if (!new RegExp('\\bperch[eé] (hai detto|dici|hai risposto|rispondi)\\b.*\\b(probabilmente|non (ne )?sei sicura|non lo sai|s[iì]|no|così)' + FINE + '|\\bquanto (eri|sei) sicura\\b|\\bcome scegli (le parole|cosa dire|come rispondere)\\b').test(t)) return null;
    const u = MONDO && MONDO.ultimo();
    const generale = 'Quando rispondo sì o no sul mondo, ho una credenza tarata (la probabilità che sia vero) e scelgo fra «sì», «probabilmente sì», «non ne sono sicura», «probabilmente no» e «no» con il parlante del modello RSA: la parola che fa arrivare chi mi ascolta più vicino a ciò che credo, meno un piccolo costo per le risposte più lunghe (α = 3).';
    if (!u) return generale + ' Non ho ancora risposto a una domanda così in questa conversazione.';
    const E = MONDO.ENUNCIATI, i = E.findIndex((e) => e.k === u.u), cr = MONDO.ascoltatoreCredenza(u.alfa)[i];
    return 'L\'ultima volta credevo che fosse vero al ' + pc(u.p) + '. Il parlante RSA dava: ' +
      E.map((e, k) => '«' + e.testo + '» ' + pc(u.distrib[k])).join(', ') + '. Ho detto «' + E[i].testo + '», la più probabile. ' +
      'Chi sente «' + E[i].testo + '» e ragiona su di me capisce che la mia sicurezza sta fra ' + pc(cr.da) + ' e ' + pc(cr.a) + ' (in media ' + pc(cr.media) + ').';
  }
  function cosaEia(t) {
    if (!/\b(cos'è|cosa è|che cos'è|cos è|spiegami|parlami de?l?) (il modello |l')?(rsa|rational speech acts?)\b|\bcome (mi )?capisci (quello che dico|cosa intendo|le mie parole)\b/.test(t)) return null;
    return 'Il modello Rational Speech Acts (Frank & Goodman 2012) è un modo di capire e di parlare ragionando sull\'altro. Un ascoltatore letterale prende le parole per quello che dicono; un parlante sceglie la parola che porta quell\'ascoltatore al punto giusto, meno il suo costo, con una razionalità α; l\'ascoltatore pragmatico ragiona su quel parlante: «se intendeva l\'altra cosa, avrebbe detto un\'altra parola». Si lega alle massime di Grice: ' +
      RSA.GRICE.map(([a, b]) => a + ' = ' + b).join('; ') + '. Lo uso per scegliere come risponderti sì o no, per capire «alcuni», «spesso», «mi piace», e nel gioco delle facce: dimmi «giochiamo alle facce».';
  }

  // ================================================================ la pagina
  const r = (testo, atto) => ({ atto: atto || 'rsa', testo });
  function rispondi(testo) {
    const t = norma(testo);
    let x;
    if ((x = gioco(t))) return r(x, 'rsa_gioco');
    if ((x = cosaEia(t))) return r(x);
    if ((x = proprieScelte(t))) return r(x);
    if ((x = quantoMiPiace(t))) return r(x, 'rsa_gusti');
    if ((x = implicature(t))) return r(x, 'rsa_implicatura');
    osservaGusto(t);   // non consuma il turno: «mi piace X» resta al dialogo della 6.4
    return null;
  }
  function linea() {
    const u = MONDO && MONDO.ultimo();
    return 'gioco delle facce: ' + (G.attivo ? 'in corso (' + impostazioni() + ')' : 'fermo') + ' · Joi indovina ' + G.punti.joiIndovina + '/' + G.punti.joiTenta +
      ' · tu ' + G.punti.tuIndovini + '/' + G.punti.tuTenti + ' · gusti con grado: ' + GUSTI.length +
      (u ? ' · ultima risposta sì/no: «' + u.u + '» con credenza ' + cifra(u.p) : '');
  }
  function serializza() { return { punti: { ...G.punti }, gusti: GUSTI.slice(-60), n: G.n }; }
  function avvia(s) {
    try {
      if (s && s.punti) Object.assign(G.punti, s.punti);
      if (s && Array.isArray(s.gusti)) { GUSTI.length = 0; for (const v of s.gusti) if (v && v.cosa && Array.isArray(v.L1)) GUSTI.push(v); }
      if (s && s.n) G.n = Math.max(G.n, s.n | 0);
    } catch (e) { console.warn('rsa654', e); }
  }
  function _seme(n) { G.rnd = casuale(n); }
  // per il ramo della pagina che risponde nelle altre lingue: «adoro la pizza» è uguale in italiano, spagnolo e
  // portoghese, e nel gioco «no» o «esatto» possono sembrare di un'altra lingua
  const osserva = (testo) => osservaGusto(norma(testo));
  const inGioco = () => G.attivo;
  root.Joi654 = { rispondi, osserva, inGioco, linea, serializza, avvia, SCALE, GUSTI, _stato: G, _seme };
})(typeof window !== 'undefined' ? window : globalThis);
