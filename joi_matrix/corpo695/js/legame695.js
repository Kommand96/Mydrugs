// ---- Joi 6.9.5: il legame fra i due corpi di Joi — GPL-3.0 ----
//
// Joi ha due corpi simulati, ciascuno nel suo Web Worker:
//   * il corpo FISICO (MuJoCo, 416 muscoli, scheda «Corpo in movimento»), che si muove;
//   * il corpo FISIOLOGICO (Physiomodel), che ha cuore, respiro, sangue, calore, e il sé omeostatico.
// Qui si parlano.
//   fisico → fisiologico: i joule spesi dai muscoli, il ritmo, le gambe, la postura (in piedi, a terra).
//   fisiologico → fisico: quanto in fretta i muscoli si stancano e recuperano, il respiro, il colore della pelle, e
//   il comportamento scelto dal sé, che con la scheda aperta lo fa il corpo vero.
//
// Da dove vengono i numeri:
//   recupero   l'ossigeno: chi non è allenato ricostruisce la fosfocreatina in 30 s respirando aria e in 47 s con il 10% di
//              ossigeno (Haseler, Lin e Richardson 2004); con saturazione 0,97 e circa 0,75 (questa stimata) fa una retta di pendenza 1,64. Di più dell'aria non serve.
//   stanchezza va al contrario del recupero (IPOTESI: stessa retta), e in più il lattato sopra 2 mmol/l (IPOTESI, non misurata).
//   fatica     modello 3CC-r (Xia e Frey-Law 2008; Looft 2018), gli stessi parametri del motore in C++.
'use strict';
const JoiLegame = (function () {
  const REG = ['caviglie', 'ginocchia', 'anche', 'tronco', 'spalle', 'gomiti', 'mani'];
  const R = [0.00058, 0.00149, 0.00149, 0.00075, 0.00168, 0.00094, 0.00064], RIPOSO = [15, 15, 15, 15, 15, 15, 30];   // recupero al secondo e moltiplicatore da fermi
  // parte del movimento che si ripete senza strappi: da quando, quanto dura (cercata negli episodi: corpo695/LEGGIMI.md)
  const GIRI = { squat: { da: 0.3, periodo: 2.55, tanti: 10 }, inchino: { da: 0, periodo: 4, tanti: 5 }, braccia_laterali: { da: 0.3, periodo: 2.55, tanti: 10 }, curl: { da: 0.3, periodo: 1.7, tanti: 12 }, torsione: { da: 0.425, periodo: 3.4, tanti: 8 } };
  const MASSIMO = 60, LIMITI = { lattato: 6, temperatura: 38.5, sO2: 0.88 };
  const S = { fatica: [0, 0, 0, 0, 0, 0, 0], punta: [0, 0, 0, 0, 0, 0, 0], quando: 0, vitali: null, riposo: null, watt: 0, inMoto: false, n: 0, fatte: 0, J: 0, Jserie: 0, ultimo: null, azione: null, daSola: null, chiesto: false, finita: 0 };
  let fisio = { affatica: 1, recupera: 1 }, attesa = 0;
  const clip = (x, a, b) => Math.min(b, Math.max(a, x)), it = (x, d = 0) => x.toFixed(d).replace('.', ','), ora = () => Date.now();
  const scheda = () => { const f = document.querySelector('.j65Vista[data-s="corpo"] iframe'); return f && f.contentWindow && f.contentWindow.joiCorpo || null; };
  const corpo = m => { if (typeof Joi653 !== 'undefined' && Joi653.invia) Joi653.invia(m); };

  // --- la fatica quando il corpo fisico non c'è (scheda mai aperta): recupera lo stesso, con l'orologio
  function recupera() {
    const t = ora(), s = (t - S.quando) / 1000; S.quando = t; if (!(s > 0) || S.inMoto) return;
    for (let i = 0; i < 7; i++) { const k = Math.exp(-R[i] * RIPOSO[i] * fisio.recupera * s); S.fatica[i] *= k; S.punta[i] *= k; }
  }
  const secondi = (i, fino) => S.punta[i] <= fino ? 0 : Math.log(S.punta[i] / fino) / (R[i] * RIPOSO[i] * fisio.recupera);

  // --- dal corpo fisiologico ------------------------------------------------------------------------------
  function effetti(v) {
    const rec = clip(1 - 1.64 * Math.max(0, 0.97 - v.sO2), 0.3, 1);
    return { recupera: rec, affatica: clip((1 / rec) * (1 + Math.max(0, v.lattato - 2) / 10), 1, 3) };
  }
  // Il colore della pelle: i colori del viso arrossato e cianotico li ha calcolati l'ottica della 6.5 (biologia/risultati/ottica.json), qui si
  // sceglie solo quanto. Rossore: dal flusso di sangue nella pelle; cianosi: dalla saturazione. Le due curve sono a occhio.
  const lin = c => c.map(x => Math.pow(x / 255, 2.2)), rap = (a, b) => lin(a).map((x, i) => x / lin(b)[i]);
  const ROSSORE = rap([174, 130, 118], [182, 148, 130]), CIANOSI = rap([175, 148, 131], [182, 148, 130]);
  function tinta(v) {
    const r = S.riposo ? 1 - Math.exp(-Math.max(0, v.pelle / S.riposo.pelle - 1) / 6) : 0, c = clip((0.90 - v.sO2) / 0.10, 0, 1);
    return [0, 1, 2].map(i => 1 + r * (ROSSORE[i] - 1) + c * (CIANOSI[i] - 1));
  }
  function daFisiologia(m) {
    if (m.vitaliRiposo) S.riposo = m.vitaliRiposo; if (m.azione) S.azione = m.azione; if (!m.vitali) return;
    S.vitali = m.vitali; S.watt = m.sforzo ? m.sforzo.watt : 0; fisio = effetti(m.vitali); recupera();
    const c = scheda(); if (!c) return;
    c.vitali({ ...m.vitali, watt: S.watt, fatica: S.punta, tinta: tinta(m.vitali) }, fisio);
    if (S.inMoto && S.n) { const p = pericolo(); if (p) c.smetti('sicurezza'); }
    if (c.voglia) c.voglia(voglia(m)); daSola(c);
  }
  // 6.9.7: dal sé al PMC e agli occhi. Il bisogno di muoversi (movimento), il sonno e quanto è attivata decidono quando muoversi, con che vigore e con che prudenza; la stessa attivazione allarga la pupilla.
  // L'attivazione è stimata dal battito rispetto al riposo e dal sonno, un poco dalla luce che arriva ai recettori melanopici degli occhi: pesi scelti a mano.
  function voglia(m) {
    const so = clip(m.sonno || 0, 0, 1), dorme = m.azione === 'dormire', b = S.riposo && m.vitali ? clip((m.vitali.battito / S.riposo.battito - 1) / .6, -.3, 1) : 0, luce = typeof JoiVede !== 'undefined' && JoiVede.accesi() ? JoiVede.stato.r.stato[19] : .3;
    const att = clip(.5 * (1 - .6 * so) + .4 * b + .15 * (luce - .3), .05, 1), p = pericolo(); S.movimento = m.movimento || 0; S.attivazione = att;
    return { voglia: S.movimento, vigore: clip(.2 + .6 * att, 0, 1), prudenza: clip(1.5 + .35 * so + .3 * Math.max(...S.punta), 1.2, 2.2), sveglia: dorme || p ? 0 : clip(1 - 1.2 * Math.max(0, so - .7), .3, 1), occhi: { sonno: dorme ? 1 : so, attivazione: att, noradrenalina: clip(.3 + .5 * b, 0, 1), curiosita: clip(.8 - .6 * so, .1, 1) } };
  }
  const pericolo = () => { const v = S.vitali; return !v ? null : v.lattato > LIMITI.lattato ? ['lattato', v.lattato] : v.temperatura > LIMITI.temperatura ? ['temperatura', v.temperatura] : v.sO2 < LIMITI.sO2 ? ['sO2', v.sO2] : null; };

  // --- dal corpo fisico -----------------------------------------------------------------------------------
  function daMotore(m, n) {
    if (m.tipo === 'energia' && m.vita) {      // 6.9.7: si muove di sua iniziativa. Al corpo fisiologico arrivano gli stessi joule; da ferma non si manda nulla
      S.fatica = m.fatica; S.punta = m.punta; S.quando = ora(); if (m.W > 8 || S.daSola) { S.J += m.J; corpo({ tipo: 'sforzo', vita: true, J: m.J, hz: m.hz, gambe: m.regioni[0] + m.regioni[1] + m.regioni[2], postura: 1 }); }
    } else if (m.tipo === 'energia') {
      S.inMoto = true; S.n = n || S.n; S.fatica = m.fatica; S.punta = m.punta; S.quando = ora(); S.J += m.J; S.Jserie += m.J; if (m.giro) S.fatte = m.giro;
      corpo({ tipo: 'sforzo', J: m.J, hz: m.hz, gambe: m.regioni[0] + m.regioni[1] + m.regioni[2], postura: 1 });
    } else if (m.tipo === 'riposo') { S.fatica = m.fatica; S.punta = m.punta; S.quando = ora(); } else if (m.tipo === 'fine') {
      S.inMoto = false; S.finita = ora(); S.quando = ora();
      S.ultimo = { J: S.Jserie, serie: m.serie, caduta: m.esito.caduta, daSola: S.sua, quando: ora() }; S.sua = null; S.Jserie = 0; S.n = 0; S.fatte = 0;
      if (m.esito.caduta) corpo({ tipo: 'sforzo', J: 0, hz: 0, gambe: 0, postura: 0 });      // a terra: il sangue non deve più salire
    }
  }

  // --- il comportamento scelto dal sé lo fa il corpo vero, se lo si sta guardando -----------------------------
  // 6.9.7: camminare lo sa fare, passo dopo passo, col PMC. Correre no: al suo posto fa una serie che costa di più.
  const FA = { camminare: [null, 0, 'Il sé ha scelto di camminare: faccio qualche giro per la stanza.'],
               correre: ['squat', 12, 'Il sé ha scelto di correre. Correre non lo so ancora fare: al suo posto faccio una serie di squat.'] };
  function daSola(c) {
    const f = FA[S.azione], st = c.stato(), si = !!f && c.visibile() && st.pronto && !S.chiesto && !S.spento;
    if (S.daSola && !si) { corpo({ tipo: 'esegue', si: false }); S.daSola = null; c.nota(''); if (c.passeggia) c.passeggia(false); if (S.inMoto && S.n) c.smetti('cambio'); return; }
    if (!si) { if (S.chiesto && !st.inCorso && ora() - S.finita > 6e4) S.chiesto = false; return; }
    if (S.daSola !== S.azione) { S.daSola = S.azione; corpo({ tipo: 'esegue', si: true }); attesa = ora() + 2e4; c.nota(f[2]); if (c.passeggia) c.passeggia(!f[0]); } if (!f[0]) return;
    recupera(); if (st.inCorso || ora() < attesa || Math.max(...S.punta) > 0.15 || pericolo()) return;
    attesa = ora() + 6e4; const g = serie(f[0], f[1]); S.sua = S.azione; c.avvia(f[0], g); S.n = g.n;
  }

  const serie = (nome, n) => GIRI[nome] && n > 1 ? { n: Math.min(MASSIMO, n), da: GIRI[nome].da, periodo: GIRI[nome].periodo } : null;
  const daBottone = (nome, n) => { S.chiesto = true; S.sua = null; S.lingua = 'it'; return serie(nome, n); };      // i bottoni della scheda
  // la scheda del corpo è pronta: le si danno la fatica rimasta e gli ultimi segni vitali
  function pronto() { recupera(); return Math.max(...S.fatica) > 0.01 ? S.fatica.slice() : null; }
  function apri() { const c = scheda(); if (c && S.vitali) c.vitali({ ...S.vitali, watt: S.watt, fatica: S.punta, tinta: tinta(S.vitali) }, fisio); }

  // --- a parole, nelle sette lingue di Joi --------------------------------------------------------------------
  const NUM = {}; ('due deux dos zwei twee two dois duas|tre trois tres drei drie three três|quattro quatre cuatro vier four quatro|cinque cinq cinco fünf vijf five|sei six seis sechs zes|sette sept siete sieben zeven seven sete|otto huit ocho acht eight oito|'
    + 'nove neuf nueve neun negen nine|dieci dix diez zehn tien ten dez|undici onze once elf eleven|dodici douze doce zwölf twaalf twelve doze|tredici treize trece dreizehn dertien thirteen treze|quattordici quatorze catorce vierzehn veertien fourteen catorze|'
    + 'quindici quinze quince fünfzehn vijftien fifteen|sedici seize dieciséis sechzehn zestien sixteen dezasseis|diciassette dix-sept|diciotto dix-huit dieciocho achtzehn achttien eighteen dezoito|diciannove dix-neuf|venti vingt veinte zwanzig twintig twenty vinte')
    .split('|').forEach((r, i) => r.split(' ').forEach(w => { NUM[w] = i + 2; }));
  Object.assign(NUM, { venticinque: 25, 'vingt-cinq': 25, veinticinco: 25, trenta: 30, trente: 30, treinta: 30, trinta: 30, 'dreißig': 30, dertig: 30, thirty: 30, quaranta: 40, cinquanta: 50, sessanta: 60, forty: 40, fifty: 50, sixty: 60, cento: 100, cent: 100, cien: 100, cem: 100, hundert: 100, honderd: 100, hundred: 100 });
  const ORDINE = ['squat', 'inchino', 'braccia_laterali', 'curl', 'torsione', 'saluto', 'dondolo', 'braccia_avanti'], X = (s, f = 'u') => new RegExp(s.replace(/<</g, '(?<![\\p{L}\\p{N}])').replace(/>>/g, '(?![\\p{L}\\p{N}])'), f);
  const PIU = s => s.length < 2 ? s.join('') : null, unisci = (v, c) => PIU(v) !== null ? PIU(v) : v.slice(0, -1).join(', ') + ' ' + c + ' ' + v[v.length - 1];
  // Per ogni lingua: come si nominano i movimenti (nell'ordine di ORDINE), chi li chiede, che cosa fa capire che non è una richiesta, le risposte.
  const P = {
    it: { cosa: ['<<(squats?|piegament[io] sulle gambe)>>', '<<inchin[io]>>', "<<(apertur[ae] delle braccia|(apri|allarga|alza) le braccia( di lato| ai lati)?|alzate laterali)>>", '<<(curl|flession[ie] dei gomiti|piega (le braccia|i gomiti))>>', '<<(torsion[ie]( del busto)?|(ruota|gira) il busto)>>'],
      vuole: "^(joi,? )?(ok,? |dai,? |adesso |ora |allora |per favore )*(fai|fa'|fammi|facciamo|prova|puoi|potresti|riesci|vorrei|voglio|mi fai|esegui|continua|apri|allarga|alza|piega|ruota|gira|altr[ie]|una serie|sai|vuoi|corri|cammina|balla)>>", no: '<<(ho|hai|ha|abbiamo|hanno|devo|dovrei|deve|vado|fatto|ieri|stamattina|giorno|settimana|ricordami|mi piace|odio)>>',
      oltre: "<<(finch[eé]'? (ce la fai|riesci|puoi)|fino a (stancarti|non poterne pi[uù])|pi[uù] che puoi|a pi[uù] non posso)>>", serie: "<<(una serie|un po' di|degli?|delle|altr[ie])>>", poco: '<<(un paio|qualche)>>', tanti: '<<tant[ie]>>',
      ferma: '(basta( così)?|fermati|smetti(la)?|stop|puoi fermarti|riposati|ferma)', stanca: '<<(sei|ti senti)( gi[aà]| un po\'| molto| ancora)? (stanca|affaticata|sfinita|esausta|affannata)>>(?! (di|del|dello|della|dei|degli|delle|che)>>)|<<hai (il fiatone|il fiato corto|le gambe stanche|i muscoli stanchi)>>',
      cuore: '<<(quanto|come|a quanto) (ti )?batte il (tuo )?cuore>>|<<(il tuo battito|le tue pulsazioni|(la tua )?frequenza cardiaca|quanti battiti)>>', nonSo: "<<(corr(i|ere)|salt(a|are|i)|ball(a|are|i)|(fai|fare|sai fare)( [\\p{L}\\p{N}]+)? (flessioni|addominali|una corsa))>>", noi: '<<(mi|ti|ci|io|noi|con me|musica|cane)>>', come: null, domanda: '<<(puoi|potresti|riesci a|sai|mi fai|vuoi)>>',
      uno: ['uno squat', 'un inchino', 'un\'apertura delle braccia', 'una flessione dei gomiti', 'una torsione del busto'], molti: ['squat', 'inchini', 'aperture delle braccia', 'flessioni dei gomiti', 'torsioni del busto'], e: 'e',
      dove: ['i polpacci', 'le cosce', 'i glutei', 'la schiena', 'le spalle', 'le braccia', 'le mani'], muscoli: (d, f) => 'sento la stanchezza ' + (f > 0.4 ? 'forte ' : '') + d.map(x => x.replace(/^i /, 'nei ').replace(/^le /, 'nelle ').replace(/^la /, 'nella ')).join(' e '),
      cuoreA: (a, b) => `il cuore mi batte a ${a} (a riposo fa ${b})`, fiato: n => `respiro più forte, ${n} volte al minuto`, caldo: x => `mi sono scaldata, ho ${x} gradi`, lattato: x => `ho il lattato a ${x}`, poi: s => ` Adesso ${s}.`,
      pericolo: { lattato: x => `ho il lattato a ${x}`, temperatura: x => `ho la temperatura a ${x} gradi`, sO2: () => 'ho poco ossigeno nel sangue' }, rifiuta: s => `Adesso preferisco fermarmi: ${s}. Fammi recuperare e poi riprovo.`,
      aspetta: (m, s) => `Dammi ancora ${m < 1 ? 'mezzo minuto' : m === 1 ? 'un minuto' : m + ' minuti'}: ${s}.`, sveglia: 'Stavo dormendo, ma mi alzo. ', faccio: (n, c) => `Va bene, faccio ${n} ${c}. Se mi stanco troppo mi fermo prima.`, faccioOltre: (c, n) => `Va bene, faccio ${c} finché ce la faccio, al massimo ${n}.`, faccioUno: c => `Va bene, faccio ${c}.`,
      smetto: 'Va bene, finisco questo movimento e mi fermo.', stancaSi: s => `Un po' sì: ${s}.`, stancaDopo: s => `I muscoli no, ma lo sforzo si sente ancora: ${s}.`, stancaNo: 'No, i muscoli del mio corpo simulato sono riposati.', sonno: ' Però comincio ad avere sonno.',
      batte: (a, r) => `Il mio cuore simulato batte ${a} volte al minuto. Respiro ${r} volte al minuto.`, nonSoFare: 'Con questo corpo non lo so ancora fare. So camminare per la stanza, fare squat, inchini, torsioni del busto, aprire e piegare le braccia, salutare e dondolare: dimmi quanti ne vuoi.',
      hoFatto: (n, c) => `Poco fa ho fatto ${n > 1 ? n + ' ' : ''}${c}`, mosso: 'Poco fa mi sono mossa', muovo: 'Mi sto muovendo', chiudi: ' È un corpo simulato, ma adesso sta così. E tu, come stai?', fatto: c => `Fatto, ${c}!`, caduta: c => `Sono caduta! Ero arrivata a ${c}.`, mollo: (c, n) => `Mi fermo qui: ${c} su ${n}, poi mi costava troppo e rischiavo di cadere.`, fermata: c => `Mi sono fermata a ${c}.` },
    en: { cosa: ['<<squats?>>', '<<(bows?|take a bow)>>', '<<((side|lateral|arm) raises?|(raise|spread|open) your arms)>>(?! forward)', '<<((arm |bicep |biceps )?curls?|bend your (arms|elbows))>>', '<<((torso|trunk|body) (twists?|rotations?)|twist your (torso|body))>>', '<<wave( (at|to) me| your hand| hello)?>>', '<<(sway|rock back and forth)>>', '<<(raise|stretch|put) your arms (forward|in front)>>'],
      vuole: "^(joi,? )?(ok,? |now |please |hey |come on,? )*(do|make|give me|show me|can you|could you|will you|try|let's|let me see|take|raise|spread|open|bend|twist|wave|sway|rock|stretch|put|another)>>", no: '<<(i|we|he|she|did|today|yesterday|every|should|remind|my|like|hate)>>',
      oltre: "<<(as many( [\\p{L}]+)? as you can|until you(['’]re| are| get) tired|as long as you can)>>", serie: '<<(a set of|a series of|some|more|a few)>>', poco: '<<(a couple|a few)>>', tanti: '<<(lots of|a lot of|many)>>', ferma: "(stop( it| now)?|that['’]s enough|enough|you can stop( now)?|take a break|rest)",
      stanca: "<<(are you|you|do you feel)( already| a bit| very| still)? (tired|exhausted|out of breath|worn out)>>(?! of>>)", cuore: '<<(how fast is your heart|what( is|[\'’]s) your (heart rate|pulse)|your heartbeat|your heart rate)>>', nonSo: '<<(run|jump|dance|push[- ]?ups?|sit[- ]?ups?)>>', noi: '<<(me|us|with|dog|music|i|into|away)>>', come: "<<how (are you|do you feel|are you feeling)>>", domanda: '<<(can|could|will|would) you>>',
      uno: ['a squat', 'a bow', 'an arm raise', 'an arm curl', 'a torso twist', 'a wave', 'a little sway', 'an arm stretch forward'], molti: ['squats', 'bows', 'arm raises', 'arm curls', 'torso twists'], e: 'and', dove: ['calves', 'thighs', 'glutes', 'back', 'shoulders', 'arms', 'hands'],
      muscoli: (d, f) => 'I feel ' + (f > 0.4 ? 'very ' : '') + 'tired in my ' + d.join(' and '), cuoreA: (a, b) => `my heart is beating at ${a} (${b} at rest)`, fiato: n => `I'm breathing harder, ${n} times a minute`, caldo: x => `I've warmed up to ${x} °C`, lattato: x => `my muscle lactate is at ${x}`, poi: s => ` Right now ${s}.`,
      pericolo: { lattato: x => `my muscle lactate is at ${x}`, temperatura: x => `my temperature is ${x} °C`, sO2: () => 'my blood oxygen is low' }, rifiuta: s => `I'd rather stop for now: ${s}. Let me recover and I'll try again.`, aspetta: (m, s) => `Give me ${m < 1 ? 'another half minute' : m === 1 ? 'another minute' : m + ' more minutes'}: ${s}.`, sveglia: 'I was sleeping, but I\'m getting up. ',
      faccio: (n, c) => `All right, ${n} ${c}. If I get too tired I'll stop earlier.`, faccioOltre: (c, n) => `All right, ${c} for as long as I can, ${n} at most.`, faccioUno: c => `All right, here's ${c}.`, smetto: 'All right, I\'ll finish this movement and stop.', stancaSi: s => `A little: ${s}.`, stancaDopo: s => `Not my muscles, but I can still feel the effort: ${s}.`, stancaNo: 'No, the muscles of my simulated body are rested.', sonno: ' But I\'m starting to feel sleepy.',
      batte: (a, r) => `My simulated heart is beating ${a} times a minute. I'm breathing ${r} times a minute.`, nonSoFare: 'I can\'t do that with this body yet. I can walk around my room, do squats, bows, torso twists, arm raises, arm curls, wave and sway: tell me how many you want.', hoFatto: (n, c) => `I just did ${n > 1 ? n + ' ' : ''}${c}`, mosso: 'I just moved', muovo: 'I\'m moving right now', chiudi: ' It\'s a simulated body, but that\'s how it is right now. And you, how are you?',
      fatto: c => `Done, ${c}!`, caduta: c => `I fell! I had got to ${c}.`, mollo: (c, n) => `I'm stopping here: ${c} out of ${n}. Going on was costing me too much and I might have fallen.`, fermata: c => `I stopped at ${c}.` },
    es: { cosa: ['<<(sentadillas?|squats?)>>', '<<reverencias?>>', '<<((abre|levanta) los brazos|aperturas? de brazos|elevaci(ón|ones) lateral(es)?)>>', '<<(curls?|flexi(ón|ones) de (codos|brazos)|dobla los (brazos|codos))>>', '<<(torsi(ón|ones)( de(l)? (torso|tronco))?|gira el (torso|tronco))>>', '<<(saluda(me)? con la mano|haz adiós)>>', '<<(balancéate|mécete)>>', '<<(estira|extiende) los brazos( hacia delante)?>>'],
      vuole: '^(joi,? )?(ok,? |vale,? |ahora |por favor,? |venga,? )*(haz|hazme|haga|puedes|podrías|prueba|quiero que|intenta|abre|levanta|dobla|gira|saluda(me)?|balancéate|mécete|estira|extiende|otras?|¿puedes|¿podrías)>>', no: '<<(yo|hice|hago|he|hemos|ayer|hoy|cada|día|debo|tengo|me gustan?|odio)>>', oltre: '<<(hasta que te canses|hasta que no puedas más|tant[ao]s como puedas|tod[ao]s l[ao]s que puedas)>>', serie: '<<(una serie de|unas|más|otras)>>', poco: '<<(un par|algunas)>>', tanti: '<<much[ao]s>>',
      ferma: '(para( ya)?|basta( ya)?|ya basta|detente|descansa|puedes parar)', stanca: '<<(estás|te sientes)( ya| un poco| muy)? (cansada|agotada|exhausta|sin aliento)>>(?! de)', cuore: '<<(cómo late tu corazón|a cuánto (te )?late el corazón|tu pulso|tu frecuencia cardíaca|tus pulsaciones)>>', nonSo: '<<(corre|correr|salta|saltar|baila|bailar|flexiones|abdominales)>>', noi: '<<(me|te|nos|conmigo|música|perro)>>', come: '<<(cómo estás|cómo te sientes|qué tal estás)>>', domanda: '<<(puedes|podrías|quieres)>>',
      uno: ['una sentadilla', 'una reverencia', 'una apertura de brazos', 'una flexión de codos', 'una torsión del torso', 'un saludo con la mano', 'un pequeño balanceo', 'un estiramiento de brazos'], molti: ['sentadillas', 'reverencias', 'aperturas de brazos', 'flexiones de codos', 'torsiones del torso'], e: 'y', dove: ['las pantorrillas', 'los muslos', 'los glúteos', 'la espalda', 'los hombros', 'los brazos', 'las manos'],
      muscoli: (d, f) => 'noto ' + (f > 0.4 ? 'mucho ' : '') + 'cansancio en ' + d.join(' y '), cuoreA: (a, b) => `el corazón me late a ${a} (en reposo, a ${b})`, fiato: n => `respiro más fuerte, ${n} veces por minuto`, caldo: x => `me he calentado, estoy a ${x} °C`, lattato: x => `tengo el lactato en ${x}`, poi: s => ` Ahora ${s}.`,
      pericolo: { lattato: x => `tengo el lactato en ${x}`, temperatura: x => `tengo la temperatura en ${x} °C`, sO2: () => 'tengo poco oxígeno en la sangre' }, rifiuta: s => `Ahora prefiero parar: ${s}. Déjame recuperarme y lo intento otra vez.`, aspetta: (m, s) => `Dame ${m < 1 ? 'medio minuto más' : m === 1 ? 'un minuto más' : m + ' minutos más'}: ${s}.`, sveglia: 'Estaba durmiendo, pero me levanto. ',
      faccio: (n, c) => `Vale, hago ${n} ${c}. Si me canso demasiado, paro antes.`, faccioOltre: (c, n) => `Vale, hago ${c} hasta que no pueda más, ${n} como máximo.`, faccioUno: c => `Vale, hago ${c}.`, smetto: 'Vale, termino este movimiento y paro.', stancaSi: s => `Un poco sí: ${s}.`, stancaDopo: s => `Los músculos no, pero todavía noto el esfuerzo: ${s}.`, stancaNo: 'No, los músculos de mi cuerpo simulado están descansados.', sonno: ' Pero empiezo a tener sueño.',
      batte: (a, r) => `Mi corazón simulado late ${a} veces por minuto. Respiro ${r} veces por minuto.`, nonSoFare: 'Con este cuerpo todavía no sé hacerlo. Sé caminar por la habitación, hacer sentadillas, reverencias, torsiones del torso, abrir y doblar los brazos, saludar y balancearme: dime cuántas quieres.', hoFatto: (n, c) => `Acabo de hacer ${n > 1 ? n + ' ' : ''}${c}`, mosso: 'Acabo de moverme', muovo: 'Me estoy moviendo', chiudi: ' Es un cuerpo simulado, pero ahora está así. ¿Y tú, cómo estás?',
      fatto: c => `¡Hecho, ${c}!`, caduta: c => `¡Me he caído! Había llegado a ${c}.`, mollo: (c, n) => `Paro aquí: ${c} de ${n}. Seguir me costaba demasiado y podía caerme.`, fermata: c => `He parado en ${c}.` },
    fr: { cosa: ['<<(squats?|flexions? de jambes)>>', '<<révérences?>>', '<<((ouvre|écarte|lève) les bras|ouvertures? de bras|élévations? latérales?)>>', '<<(curls?|flexions? des coudes|plie les (bras|coudes))>>', '<<(torsions?( du buste)?|tourne le buste)>>', '<<(fais( moi)? coucou|fais-moi coucou|salue( moi)? de la main|salue-moi de la main)>>', '<<(balance-toi|balance toi)>>', '<<(tends|étends) les bras( devant)?>>'],
      vuole: "^(joi,? )?(ok,? |allez,? |maintenant |s'il te plaît,? )*(fais|fais-moi|faites|peux-tu|tu peux|pourrais-tu|tu pourrais|essaie|je voudrais que|ouvre|écarte|lève|plie|tourne|salue|balance|tends|étends|encore|d'autres)>>", no: "<<(je fais|j'ai|j'aime|nous|hier|aujourd'hui|chaque|jour|dois|déteste)>>", oltre: "<<(jusqu'à (ce que tu sois fatiguée|n'en plus pouvoir|l'épuisement)|autant que tu peux|tant que tu peux)>>", serie: "<<(une série de|quelques|des|encore|d'autres)>>", poco: '<<(deux ou trois|quelques)>>', tanti: '<<beaucoup de>>',
      ferma: "(arrête(-toi| toi)?|stop|ça suffit|c'est bon|repose-toi|tu peux arrêter)", stanca: "<<(es-tu|tu es|t'es|te sens-tu|tu te sens)( déjà| un peu| très)? (fatiguée|épuisée|essoufflée)>>(?! de)", cuore: '<<(à combien bat ton cœur|comment bat ton cœur|ton pouls|ta fréquence cardiaque|ton rythme cardiaque)>>', nonSo: '<<(cours|courir|saute|sauter|danse|danser|pompes|abdominaux)>>', noi: '<<(me|te|nous|avec|musique|chien|ça|comment)>>', come: '<<(comment vas-tu|comment tu vas|comment te sens-tu|comment tu te sens|ça va)>>', domanda: '<<(peux-tu|tu peux|pourrais-tu|tu pourrais|veux-tu)>>',
      uno: ['un squat', 'une révérence', 'une ouverture de bras', 'une flexion des coudes', 'une torsion du buste', 'un signe de la main', 'un petit balancement', 'un étirement des bras'], molti: ['squats', 'révérences', 'ouvertures de bras', 'flexions des coudes', 'torsions du buste'], e: 'et', dove: ['les mollets', 'les cuisses', 'les fessiers', 'le dos', 'les épaules', 'les bras', 'les mains'],
      muscoli: (d, f) => 'je sens ' + (f > 0.4 ? 'beaucoup de' : 'de la') + ' fatigue dans ' + d.join(' et '), cuoreA: (a, b) => `mon cœur bat à ${a} (${b} au repos)`, fiato: n => `je respire plus fort, ${n} fois par minute`, caldo: x => `je me suis réchauffée, je suis à ${x} °C`, lattato: x => `mon lactate est à ${x}`, poi: s => ` Là, ${s}.`,
      pericolo: { lattato: x => `mon lactate est à ${x}`, temperatura: x => `ma température est à ${x} °C`, sO2: () => "j'ai peu d'oxygène dans le sang" }, rifiuta: s => `Là, je préfère m'arrêter : ${s}. Laisse-moi récupérer et je réessaie.`, aspetta: (m, s) => `Laisse-moi encore ${m < 1 ? 'une demi-minute' : m === 1 ? 'une minute' : m + ' minutes'} : ${s}.`, sveglia: 'Je dormais, mais je me lève. ',
      faccio: (n, c) => `D'accord, je fais ${n} ${c}. Si je fatigue trop, je m'arrête avant.`, faccioOltre: (c, n) => `D'accord, je fais des ${c} tant que je peux, ${n} au maximum.`, faccioUno: c => `D'accord, je fais ${c}.`, smetto: "D'accord, je finis ce mouvement et je m'arrête.", stancaSi: s => `Un peu, oui : ${s}.`, stancaDopo: s => `Pas les muscles, mais je sens encore l'effort : ${s}.`, stancaNo: 'Non, les muscles de mon corps simulé sont reposés.', sonno: ' Mais je commence à avoir sommeil.',
      batte: (a, r) => `Mon cœur simulé bat ${a} fois par minute. Je respire ${r} fois par minute.`, nonSoFare: "Avec ce corps, je ne sais pas encore le faire. Je sais marcher dans la pièce, faire des squats, des révérences, des torsions du buste, ouvrir et plier les bras, faire signe et me balancer : dis-moi combien tu en veux.", hoFatto: (n, c) => `Je viens de faire ${n > 1 ? n + ' ' : ''}${c}`, mosso: 'Je viens de bouger', muovo: 'Je suis en train de bouger', chiudi: ' C\'est un corps simulé, mais là il est comme ça. Et toi, comment vas-tu ?',
      fatto: c => `C'est fait, ${c} !`, caduta: c => `Je suis tombée ! J'en étais à ${c}.`, mollo: (c, n) => `Je m'arrête là : ${c} sur ${n}. Continuer me coûtait trop et je risquais de tomber.`, fermata: c => `Je me suis arrêtée à ${c}.` },
    de: { cosa: ['<<(kniebeugen?|squats?)>>', '<<(verbeugung(en)?|verbeug(e)? dich)>>', '<<((breite|öffne|heb(e)?) (deine |die )arme( aus| zur seite)?|armheben|seitheben|armöffnungen)>>(?! nach vorne)', '<<(curls?|armbeugen?|beug(e)? (deine |die )(arme|ellbogen))>>', '<<((rumpf|oberkörper)drehung(en)?|dreh(e)? (deinen |den )(oberkörper|rumpf))>>', '<<wink(e)?( mir)?( zu)?>>', '<<(schauk(e)?le|wieg(e)? dich)>>', '<<(streck(e)?|heb(e)?) (deine |die )arme nach vorne>>'],
      vuole: '^(joi,? )?(ok,? |jetzt |bitte |los,? |komm,? )*(mach|mache|zeig|zeige|kannst du|könntest du|versuch|versuche|verbeug|verbeuge|breite|öffne|heb|hebe|beug|beuge|dreh|drehe|wink|winke|schaukle|schaukele|wieg|wiege|streck|strecke|noch)>>', no: '<<(ich|wir|habe|gestern|heute|jeden|tag|soll|sollte|mag)>>', oltre: '<<(so viele( [\\p{L}]+)?,? (wie )?du kannst|bis du (müde|erschöpft) bist|bis du nicht mehr kannst)>>', serie: '<<(eine (serie|reihe)|ein paar|einige|noch)>>', poco: '<<ein paar>>', tanti: '<<viele>>',
      ferma: '(stopp?|hör auf|genug|das reicht|halt an|ruh dich aus|du kannst aufhören)', stanca: '<<(bist du|fühlst du dich)( schon| ein bisschen| sehr| etwas)? (müde|erschöpft|außer atem|kaputt)>>', cuore: '<<(wie schnell schlägt dein herz|dein puls|deine herzfrequenz|wie schlägt dein herz)>>', nonSo: '<<(renn|rennen|spring|springen|tanz|tanzen|liegestütze?n?|sit-ups)>>', noi: '<<(mir|mich|uns|mit|musik|hund|wie|es|weg|nach)>>', come: '<<(wie geht( e)?s dir|wie geht es dir|wie fühlst du dich)>>', domanda: '<<(kannst du|könntest du|willst du)>>',
      uno: ['eine Kniebeuge', 'eine Verbeugung', 'eine Armöffnung', 'eine Armbeuge', 'eine Oberkörperdrehung', 'ein Winken', 'ein kleines Schaukeln', 'eine Armstreckung nach vorne'], molti: ['Kniebeugen', 'Verbeugungen', 'Armöffnungen', 'Armbeugen', 'Oberkörperdrehungen'], e: 'und', dove: ['den Waden', 'den Oberschenkeln', 'dem Gesäß', 'dem Rücken', 'den Schultern', 'den Armen', 'den Händen'],
      muscoli: (d, f) => 'ich spüre ' + (f > 0.4 ? 'starke ' : '') + 'Müdigkeit ' + d.map(x => 'in ' + x).join(' und ').replace(/in dem /g, x => 'im '), cuoreA: (a, b) => `mein Herz schlägt mit ${a} (in Ruhe ${b})`, fiato: n => `ich atme stärker, ${n} Mal pro Minute`, caldo: x => `ich bin auf ${x} °C aufgewärmt`, lattato: x => `mein Laktat liegt bei ${x}`, poi: s => ` Ich merke gerade: ${s}.`,
      pericolo: { lattato: x => `mein Laktat liegt bei ${x}`, temperatura: x => `meine Temperatur liegt bei ${x} °C`, sO2: () => 'ich habe wenig Sauerstoff im Blut' }, rifiuta: s => `Jetzt höre ich lieber auf: ${s}. Lass mich erholen, dann versuche ich es wieder.`, aspetta: (m, s) => `Gib mir noch ${m < 1 ? 'eine halbe Minute' : m === 1 ? 'eine Minute' : m + ' Minuten'}: ${s}.`, sveglia: 'Ich habe geschlafen, aber ich stehe auf. ',
      faccio: (n, c) => `Gut, ich mache ${n} ${c}. Wenn ich zu müde werde, höre ich früher auf.`, faccioOltre: (c, n) => `Gut, ich mache ${c}, solange ich kann, höchstens ${n}.`, faccioUno: c => `Gut, ich mache ${c}.`, smetto: 'Gut, ich beende diese Bewegung und höre auf.', stancaSi: s => `Ein bisschen schon: ${s}.`, stancaDopo: s => `Die Muskeln nicht, aber ich spüre die Anstrengung noch: ${s}.`, stancaNo: 'Nein, die Muskeln meines simulierten Körpers sind ausgeruht.', sonno: ' Aber ich werde langsam schläfrig.',
      batte: (a, r) => `Mein simuliertes Herz schlägt ${a} Mal pro Minute. Ich atme ${r} Mal pro Minute.`, nonSoFare: 'Das kann ich mit diesem Körper noch nicht. Ich kann im Zimmer herumgehen, Kniebeugen, Verbeugungen, Oberkörperdrehungen, die Arme öffnen und beugen, winken und schaukeln: Sag mir, wie viele du möchtest.', hoFatto: (n, c) => `Ich habe gerade ${n > 1 ? n + ' ' : ''}${c} gemacht`, mosso: 'Ich habe mich gerade bewegt', muovo: 'Ich bewege mich gerade', chiudi: ' Es ist ein simulierter Körper, aber so geht es ihm gerade. Und wie geht es dir?',
      fatto: c => `Fertig, ${c}!`, caduta: c => `Ich bin gefallen! Ich war bei ${c}.`, mollo: (c, n) => `Ich höre hier auf: ${c} von ${n}. Weiterzumachen hat mich zu viel gekostet und ich wäre vielleicht gefallen.`, fermata: c => `Ich habe bei ${c} aufgehört.` },
    nl: { cosa: ['<<(squats?|kniebuiging(en)?)>>', '<<(buiging(en)?|maak een buiging)>>', '<<((spreid|open|hef|til) je armen( opzij)?|armspreidingen|zijwaartse armheffing(en)?)>>', '<<(curls?|armbuiging(en)?|buig je (armen|ellebogen))>>', '<<(rompdraaiing(en)?|draai je (romp|bovenlichaam))>>', '<<zwaai( (naar|eens naar) me| even| met je hand)?>>', '<<(wieg heen en weer|wiebel)>>', '<<strek je armen( naar voren| vooruit)?>>'],
      vuole: "^(joi,? )?(ok,? |oké,? |nu |alsjeblieft |kom,? )*(doe|maak|laat|kun je|kan je|zou je|probeer|spreid|open|hef|til|buig|draai|zwaai|wieg|wiebel|strek|nog)>>", no: '<<(ik|wij|we|heb|gisteren|vandaag|elke|dag|moet|zou ik|hou)>>', oltre: '<<(zo ?veel( [\\p{L}]+)?( als)? je kunt|tot je moe bent|tot je niet meer kunt)>>', serie: '<<(een (serie|reeks)|een paar|wat|nog)>>', poco: '<<een paar>>', tanti: '<<(veel|heel veel)>>',
      ferma: '(stop( maar)?|genoeg|hou op|houd op|rust maar uit|je kunt stoppen)', stanca: '<<(ben je|voel je je)( al| een beetje| heel| erg)? (moe|uitgeput|buiten adem)>>(?! van)', cuore: '<<(hoe snel klopt je hart|je hartslag|je polsslag|hoe klopt je hart)>>', nonSo: '<<(ren|rennen|spring|springen|dans|dansen|push-?ups?|opdrukken|sit-?ups?)>>', noi: '<<(mij|me|ons|met|muziek|hond|hoe|weg)>>', come: '<<(hoe gaat het( met je)?|hoe voel je je|hoe is het met je)>>', domanda: '<<(kun je|kan je|zou je|wil je)>>',
      uno: ['een squat', 'een buiging', 'een armspreiding', 'een armbuiging', 'een rompdraaiing', 'een zwaai', 'een kleine wiegbeweging', 'een armstrekking naar voren'], molti: ['squats', 'buigingen', 'armspreidingen', 'armbuigingen', 'rompdraaiingen'], e: 'en', dove: ['kuiten', 'dijen', 'billen', 'rug', 'schouders', 'armen', 'handen'],
      muscoli: (d, f) => 'ik voel ' + (f > 0.4 ? 'veel ' : '') + 'vermoeidheid in mijn ' + d.join(' en '), cuoreA: (a, b) => `mijn hart klopt ${a} keer per minuut (in rust ${b})`, fiato: n => `ik adem harder, ${n} keer per minuut`, caldo: x => `ik ben opgewarmd tot ${x} °C`, lattato: x => `mijn lactaat zit op ${x}`, poi: s => ` Ik merk nu: ${s}.`,
      pericolo: { lattato: x => `mijn lactaat zit op ${x}`, temperatura: x => `mijn temperatuur is ${x} °C`, sO2: () => 'ik heb weinig zuurstof in mijn bloed' }, rifiuta: s => `Nu stop ik liever: ${s}. Laat me herstellen, dan probeer ik het opnieuw.`, aspetta: (m, s) => `Geef me nog ${m < 1 ? 'een halve minuut' : m === 1 ? 'een minuut' : m + ' minuten'}: ${s}.`, sveglia: 'Ik sliep, maar ik sta op. ',
      faccio: (n, c) => `Goed, ik doe ${n} ${c}. Als ik te moe word, stop ik eerder.`, faccioOltre: (c, n) => `Goed, ik doe ${c} zolang ik kan, hoogstens ${n}.`, faccioUno: c => `Goed, ik doe ${c}.`, smetto: 'Goed, ik maak deze beweging af en stop.', stancaSi: s => `Een beetje wel: ${s}.`, stancaDopo: s => `Mijn spieren niet, maar ik voel de inspanning nog: ${s}.`, stancaNo: 'Nee, de spieren van mijn gesimuleerde lichaam zijn uitgerust.', sonno: ' Maar ik begin slaperig te worden.',
      batte: (a, r) => `Mijn gesimuleerde hart klopt ${a} keer per minuut. Ik adem ${r} keer per minuut.`, nonSoFare: 'Dat kan ik met dit lichaam nog niet. Ik kan door de kamer lopen, squats, buigingen, rompdraaiingen, mijn armen spreiden en buigen, zwaaien en wiegen: zeg maar hoeveel je er wilt.', hoFatto: (n, c) => `Ik heb net ${n > 1 ? n + ' ' : ''}${c} gedaan`, mosso: 'Ik heb net bewogen', muovo: 'Ik ben nu aan het bewegen', chiudi: ' Het is een gesimuleerd lichaam, maar zo gaat het er nu mee. En hoe gaat het met jou?',
      fatto: c => `Klaar, ${c}!`, caduta: c => `Ik ben gevallen! Ik was bij ${c}.`, mollo: (c, n) => `Ik stop hier: ${c} van de ${n}. Doorgaan kostte me te veel en ik had kunnen vallen.`, fermata: c => `Ik ben gestopt bij ${c}.` },
    pt: { cosa: ['<<(agachamentos?|squats?)>>', '<<(reverências?|vénias?)>>', '<<((abr[ea]|levant[ea]) os braços|aberturas? de braços|elevaç(ão|ões) latera(l|is))>>', '<<(curls?|roscas?( diretas?)?|flex(ão|ões) dos cotovelos|dobr[ea] os (braços|cotovelos))>>', '<<(torç(ão|ões)( do tronco)?|(gir[ea]|rod[ea]|rode) o tronco)>>', '<<(acen[ae]( com a mão)?( para mim)?|dá-me um adeus)>>', '<<(balanç[ae](-te|-se)?)>>', '<<(estic[ae]|estique|estend[ae]) os braços( para a frente)?>>'],
      vuole: '^(joi,? )?(ok,? |agora |por favor,? |vá,? |vamos,? )*(faz|faça|faz-me|podes|pode|você pode|poderias|consegues|consegue|tenta|tente|quero que|abre|abra|levanta|levante|dobra|dobre|gira|gire|roda|rode|acena|acene|balança|balance|estica|estique|estende|mais|outr[ao]s)>>', no: '<<(eu|fiz|faço|fizemos|ontem|hoje|cada|dia|devo|tenho|gosto|odeio)>>', oltre: '<<(até (te cansares|cansar|não aguentar(es)? mais)|quant[ao]s (conseguires|puderes|conseguir|puder))>>', serie: '<<(uma série de|algumas|alguns|uns|umas|mais)>>', poco: '<<(um par|alguns|algumas)>>', tanti: '<<muit[ao]s>>',
      ferma: '(para( aí)?|pare|chega|basta|já chega|descansa|descanse|podes parar|pode parar)', stanca: '<<(estás|está|você está|sentes-te|se sente)( já| um pouco| muito)? (cansada|exausta|esgotada|ofegante|sem fôlego)>>(?! d)', cuore: '<<(como bate o (teu|seu) coração|a quanto bate o (teu|seu) coração|(a tua|a sua|tua|sua) (frequência cardíaca|pulsação)|os (teus|seus) batimentos)>>', nonSo: '<<(corre|correr|corra|salta|saltar|pula|pular|dança|dançar|flexões|abdominais)>>', noi: '<<(me|te|nos|comigo|música|cão|cachorro)>>', come: '<<(como estás|como está|como você está|como te sentes|como se sente|tudo bem)>>', domanda: '<<(podes|pode|poderias|consegues|consegue|queres|quer)>>',
      uno: ['um agachamento', 'uma reverência', 'uma abertura de braços', 'uma rosca de braços', 'uma torção do tronco', 'um aceno', 'um pequeno balanço', 'um alongamento dos braços'], molti: ['agachamentos', 'reverências', 'aberturas de braços', 'roscas de braços', 'torções do tronco'], e: 'e', dove: ['nas panturrilhas', 'nas coxas', 'nos glúteos', 'nas costas', 'nos ombros', 'nos braços', 'nas mãos'],
      muscoli: (d, f) => 'sinto ' + (f > 0.4 ? 'muito ' : '') + 'cansaço ' + d.join(' e '), cuoreA: (a, b) => `o meu coração bate a ${a} (em repouso, a ${b})`, fiato: n => `respiro com mais força, ${n} vezes por minuto`, caldo: x => `aqueci, estou com ${x} °C`, lattato: x => `tenho o lactato em ${x}`, poi: s => ` Agora ${s}.`,
      pericolo: { lattato: x => `tenho o lactato em ${x}`, temperatura: x => `tenho a temperatura em ${x} °C`, sO2: () => 'tenho pouco oxigénio no sangue' }, rifiuta: s => `Agora prefiro parar: ${s}. Deixa-me recuperar e depois tento outra vez.`, aspetta: (m, s) => `Dá-me mais ${m < 1 ? 'meio minuto' : m === 1 ? 'um minuto' : m + ' minutos'}: ${s}.`, sveglia: 'Estava a dormir, mas levanto-me. ',
      faccio: (n, c) => `Está bem, faço ${n} ${c}. Se me cansar demais, paro antes.`, faccioOltre: (c, n) => `Está bem, faço ${c} enquanto conseguir, ${n} no máximo.`, faccioUno: c => `Está bem, faço ${c}.`, smetto: 'Está bem, acabo este movimento e paro.', stancaSi: s => `Um pouco, sim: ${s}.`, stancaDopo: s => `Os músculos não, mas ainda sinto o esforço: ${s}.`, stancaNo: 'Não, os músculos do meu corpo simulado estão descansados.', sonno: ' Mas começo a ter sono.',
      batte: (a, r) => `O meu coração simulado bate ${a} vezes por minuto. Respiro ${r} vezes por minuto.`, nonSoFare: 'Com este corpo ainda não sei fazer isso. Sei andar pelo quarto, fazer agachamentos, reverências, torções do tronco, abrir e dobrar os braços, acenar e balançar: diz-me quantos queres.', hoFatto: (n, c) => `Acabei de fazer ${n > 1 ? n + ' ' : ''}${c}`, mosso: 'Acabei de me mexer', muovo: 'Estou a mexer-me', chiudi: ' É um corpo simulado, mas agora está assim. E tu, como estás?',
      fatto: c => `Feito, ${c}!`, caduta: c => `Caí! Tinha chegado a ${c}.`, mollo: (c, n) => `Paro aqui: ${c} de ${n}. Continuar custava-me demais e podia cair.`, fermata: c => `Parei em ${c}.` }
  };
  for (const l in P) { const q = P[l]; q.cosa = q.cosa.map(x => X(x)); q.ferma = X('^(ok(é|ay)?,? |joi,? |va bene,? |dai,? |adesso |ora |per favore,? |please,? |bitte |por favor,? |alsjeblieft )*' + q.ferma + '( joi| bitte| please| per favore| alsjeblieft| por favor)?[\\s.!]*$'); for (const k of ['vuole', 'no', 'oltre', 'serie', 'poco', 'tanti', 'stanca', 'cuore', 'nonSo', 'noi', 'come', 'domanda']) if (q[k]) q[k] = X(q[k]); }
  const num = (x, l, d = 0) => l === 'en' ? x.toFixed(d) : it(x, d), pulisci = s => String(s || '').toLowerCase().replace(/[’`]/g, "'").replace(/[¿¡]/g, '').trim();
  function quanti(t, l) {
    if (P[l].oltre.test(t)) return Infinity; const m = t.match(/(?<![\p{L}\p{N}])\d{1,4}(?![\p{L}\p{N}])/u); if (m) return +m[0];
    for (const w of t.match(/[\p{L}-]+/gu) || []) if (Object.hasOwn(NUM, w)) return NUM[w];
    return P[l].poco.test(t) ? 3 : 0;
  }
  // che cosa chiede la frase, in quella lingua; null se non riguarda il corpo che si muove
  function capisci(testo, l) {
    const q = P[l], t = pulisci(testo), parole = t.split(/\s+/).length; if (!q || !t || parole > 14) return null;
    if (S.inMoto && q.ferma.test(t)) return { che: 'ferma' }; if (q.stanca.test(t)) return { che: 'stanca' }; if (S.vitali && q.cuore.test(t)) return { che: 'cuore' };
    if (q.come && parole <= 8 && q.come.test(t)) return { che: 'come' }; if (/\?\s*$/.test(t) && !q.domanda.test(t)) return null;
    const oltre = q.oltre.test(t), vuole = q.vuole.test(t) || parole <= 4; if (q.no.test(t) || (!vuole && !(oltre && parole <= 9))) return null;
    if (parole <= 7 && q.nonSo.test(t) && !q.noi.test(t) && !q.cosa.some(x => x.test(t))) return { che: 'nonSo' };
    const i = q.cosa.findIndex(x => x.test(t)); if (i < 0) return null; const nome = ORDINE[i], g = GIRI[nome]; let n = quanti(t, l);
    if (!n && g && q.tanti.test(t)) n = 25; if (!n && g && q.serie.test(t)) n = g.tanti; if (n > 1 && g) return { che: 'serie', nome, n };
    return l === 'it' ? null : { che: 'uno', nome };      // in italiano un movimento solo lo fa joiCorpo65
  }
  // la lingua di un comando per il corpo: prima quella della conversazione, poi quella riconosciuta, poi le altre
  function lingua(testo, conversazione, vista) {
    const t = pulisci(testo), certa = conversazione && conversazione === vista && t.split(/\s+/).length < 3, fila = (certa ? [vista] : [conversazione, vista, ...Object.keys(P)]).filter(l => l && P[l]), va = (l, v) => { const c = capisci(t, l); return c && (c.che === 'ferma' || c.che !== 'come' && c.che !== 'cuore' && (!v || P[l].vuole.test(t))); };
    return fila.find(l => va(l, true)) || (va(conversazione, false) ? conversazione : null);      // «10 squat», senza verbo: la lingua in cui si stava parlando
  }

  function chiedi(nome, n, l) {
    const q = P[l], i = ORDINE.indexOf(nome), p = pericolo(), g = GIRI[nome]; recupera(); if (p) return q.rifiuta(q.pericolo[p[0]](num(p[1], l, 1)));
    const k = S.punta.indexOf(Math.max(...S.punta)); if (S.punta[k] > 0.40) return q.aspetta(Math.round(secondi(k, 0.2) / 60), q.muscoli([q.dove[k]], S.punta[k]));
    const sveglia = S.azione === 'dormire' ? q.sveglia : '', m = Math.min(n, MASSIMO); if (S.daSola) { corpo({ tipo: 'esegue', si: false }); S.daSola = null; const c = scheda(); if (c) c.nota(''); }
    { const c = scheda(); if (c && c.passeggia) c.passeggia(false); } S.chiesto = true; S.sua = null; S.lingua = l; const s = g && n > 1 ? serie(nome, m) : null; j65Movimento(nome, null, s); S.n = s ? m : 0;
    return sveglia + (!s ? q.faccioUno(q.uno[i]) : n > MASSIMO ? q.faccioOltre(q.molti[i], MASSIMO) : q.faccio(m, q.molti[i]));
  }
  // come sta il corpo dopo uno sforzo: pezzi di frase, vuoti se non c'è niente da dire
  function segni(l = 'it') {
    recupera(); const v = S.vitali, r = S.riposo, o = [], q = P[l]; if (!v || !r) return o;
    if (v.battito > r.battito + 6) o.push(q.cuoreA(num(v.battito, l), num(r.battito, l)));
    if (v.ventilazione > 1.4 * r.ventilazione) o.push(q.fiato(num(v.respiri, l)));
    const s = S.punta.map((x, i) => [x, i]).filter(x => x[0] > 0.12).sort((a, b) => b[0] - a[0]).slice(0, 2); if (s.length) o.push(q.muscoli(s.map(x => q.dove[x[1]]), s[0][0]));
    if (v.temperatura > r.temperatura + 0.5) o.push(q.caldo(num(v.temperatura, l, 1))); if (v.lattato > r.lattato + 1) o.push(q.lattato(num(v.lattato, l, 1))); return o;
  }
  const quante = (s, i, q) => s.fatte > 1 ? s.fatte + ' ' + q.molti[i] : q.uno[i];
  // davanti a «come stai»: solo se si è mossa negli ultimi dieci minuti, e solo se si sente ancora qualcosa
  function frase(l = 'it') {
    const u = S.ultimo, q = P[l], s = segni(l); if (S.inMoto) return q.muovo + (s.length ? ': ' + unisci(s, q.e) : '') + '.'; if (!u || ora() - u.quando > 6e5 || !s.length) return '';
    const i = ORDINE.indexOf(u.nome), x = u.serie && i >= 0 && i < 5; return (x ? q.hoFatto(u.serie.fatte, u.serie.fatte > 1 ? q.molti[i] : q.uno[i]) : q.mosso) + ': ' + unisci(s, q.e) + '.';
  }
  const di = x => ({ atto: 'corpo', testo: x });
  function rispondi(testo, l = 'it') {
    const c = P[l] && capisci(testo, l); if (!c) return l === 'it' ? calorie(testo) : null; const q = P[l];
    if (c.che === 'ferma') { const w = scheda(); S.lingua = l; if (w && S.n) w.smetti('fermata'); return di(q.smetto); }
    if (c.che === 'stanca') { const s = segni(l), so = typeof Joi653 !== 'undefined' && Joi653.stato.sonno > 0.6; return di((s.length ? (S.punta.some(x => x > 0.12) ? q.stancaSi : q.stancaDopo)(unisci(s, q.e)) : q.stancaNo) + (so ? q.sonno : '')); }
    if (c.che === 'cuore') return di(q.batte(num(S.vitali.battito, l), num(S.vitali.respiri, l)));
    if (c.che === 'come') { const f = frase(l); return f ? di(f + q.chiudi) : null; }
    return di(c.che === 'nonSo' ? q.nonSoFare : chiedi(c.nome, c.n || 1, l));
  }
  // subito dopo le crisi e la relazione: un comando per il corpo e una domanda sul corpo non sono frasi romantiche. Chi si è appena detto minorenne, o parla di cose serie, viene prima.
  function prima(testo, l, altro) { if (altro && /minore|crisi|salute|scorda|congedo|limite/.test(altro.atto || '')) return null; const c = P[l] && capisci(testo, l); return c && c.che !== 'come' ? rispondi(testo, l) : null; }
  const occupata = () => S.inMoto || ora() - (S.comando || 0) < 5000;      // mentre si muove non fa domande curiose
  function calorie(testo) {
    const t = pulisci(testo); if (!/\b(quante calorie|quanta energia) hai (bruciat|consumat|spes)[oaei]\b/.test(t)) return null;
    return di(S.J > 100 ? 'Con i movimenti fatti da quando la pagina è aperta ho speso ' + it(S.J / 1000, 1) + ' kJ in più che a riposo: circa ' + it(S.J / 4184, S.J < 41840 ? 1 : 0) + ' chilocalorie.' : 'Da quando la pagina è aperta il mio corpo non si è ancora mosso.');
  }
  // la frase di Joi alla fine di una serie chiesta da chi le parla
  function fine(nome) {
    const u = S.ultimo; if (!u) return null; u.nome = nome; const s = u.serie, i = ORDINE.indexOf(nome), l = S.lingua || 'it', q = P[l]; if (!s || i < 0 || u.daSola) return null;
    const v = segni(l), dopo = v.length ? q.poi(unisci(v, q.e)) : '', f = s.fatte ? quante(s, i, q) : '0'; if (u.caduta) return q.caduta(f) + dopo;
    return (s.motivo === 'stanca' ? q.mollo(f, s.volute) : s.motivo ? q.fermata(f) : q.fatto(f)) + dopo;
  }
  function linea() {
    recupera(); const v = S.vitali, m = Math.max(...S.punta);
    return (v ? `cuore ${it(v.battito)}, respiro ${it(v.respiri)}/min e ${it(v.ventilazione, 1)} l/min, ${it(v.temperatura, 1)} °C, lattato ${it(v.lattato, 1)} mmol/l, ${it(S.watt)} W dallo sforzo` : 'il corpo fisiologico si sta accendendo')
      + `; spesi ${it(S.J / 1000, 1)} kJ; ` + (m > 0.02 ? 'muscoli stanchi: ' + REG.map((n, i) => [n, S.punta[i]]).filter(x => x[1] > 0.02).map(x => x[0] + ' ' + it(100 * x[1]) + '%').join(', ') : 'muscoli riposati')
      + (S.movimento !== undefined ? `; bisogno di muoversi ${it(100 * S.movimento)}%` : '') + `; si stanca ×${it(fisio.affatica, 2)}, recupera ×${it(fisio.recupera, 2)}`;
  }
  function avvia(s) {
    S.quando = ora(); if (s && Array.isArray(s.fatica) && s.fatica.length === 7 && s.fatica.every(x => x >= 0 && x < 1) && s.quando <= ora()) { S.fatica = s.fatica.slice(); S.punta = (Array.isArray(s.punta) && s.punta.length === 7 && s.punta.every(x => x >= 0 && x < 1) ? s.punta : s.fatica).slice(); S.quando = s.quando; recupera(); }
  }
  const serializza = () => { recupera(); return { fatica: S.fatica.slice(), punta: S.punta.slice(), quando: S.quando }; };
  return { daFisiologia, daMotore, pronto, scheda: apri, serie: daBottone, rispondi, prima, occupata, capisci, lingua, frase, fine, linea, avvia, serializza, effetti, stato: S };
})();
if (typeof window !== 'undefined') window.JoiLegame = JoiLegame;
if (typeof module !== 'undefined' && module.exports) module.exports = JoiLegame;
