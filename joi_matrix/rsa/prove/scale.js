// Joi 6.5.4: le scale delle implicature e la lettura delle frasi italiane. Attese scritte prima di far girare la prova.
// Non è una validazione contro persone: controlla che il lessico sia costruito come dice la teoria (Horn 1972: la
// parola debole si capisce come «non la più forte») e che le frasi arrivino alla parola giusta.
'use strict';
require('../js/rsa.js'); require('../js/rsa_mondo.js'); require('../js/rsa65.js');
const J = globalThis.Joi654, RSA = globalThis.JoiRSA;
let ok = 0, ko = 0;
const v = (n, c, d) => { c ? ok++ : ko++; console.log((c ? 'ok  ' : 'NO  ') + n + (d ? ' — ' + d : '')); };
// 1. la previsione di Horn: per ogni parola che non è la più forte e non è un grado 0, L1 mette più massa sul suo
//    grado esatto che su ciascun grado più alto; la più forte e i gradi 0 si capiscono alla lettera
for (const s of J.SCALE) for (const [m, p] of s.parole.entries()) {
  const L0 = s.x.L0[m], L1 = s.x.L1[m], veri = L0.map((x, i) => (x > 0 ? i : -1)).filter((i) => i >= 0);
  if (veri.length === 1) { v(`${s.nome}: «${p.k}» alla lettera`, L1[veri[0]] > 1 - 1e-12); continue; }
  const basso = veri[0];
  v(`${s.nome}: «${p.k}» → «${s.stati[RSA.argmax(L1)]}»`, RSA.argmax(L1) === basso && veri.slice(1).every((i) => L1[i] < L1[basso]),
    s.stati.map((st, i) => st + ' ' + L1[i].toFixed(2)).join(', '));
}
// 2. le frasi: domanda → parola su cui risponde (attese scritte a mano)
const FRASI = [
  ['cosa vuol dire alcuni?', '«alcuni»'], ['che cosa significa qualche?', '«alcuni»'], ['se dico spesso intendo sempre?', '«spesso»'],
  ['cosa capisci se dico che è possibile?', '«possibile»'], ['cosa vuol dire probabile?', '«probabile»'],
  ['cosa intendi se dico a volte?', '«a volte»'], ['cosa vuol dire bellissimo?', '«bellissimo»'], ['se dico bello intendo bellissimo?', '«bello»'],
  ["cosa vuol dire mi piace un po'?", "«mi piace un po'»"], ['cosa vuol dire mi piace molto?', '«mi piace molto»'],
  ['cosa capisci se dico mi piace?', '«mi piace»'], ['cosa vuol dire tutti?', '«tutti»'], ['cosa significa nessuno?', '«nessuno»'],
];
for (const [f, atteso] of FRASI) { const r = J.rispondi(f); v(`«${f}»`, !!r && r.testo.startsWith(atteso), r ? r.testo.slice(0, 60) : 'niente'); }
// 3. frasi che NON devono essere prese da Joi654 (restano al resto di Joi)
for (const f of ['come stai?', 'i cani possono volare?', 'tutti i gatti hanno la coda?', 'ciao', 'mi piace il mare', 'sì', 'no', 'la seconda', 'occhiali', 'quanto sei alta?', 'ho mangiato alcuni biscotti'])
  v(`«${f}» passa al resto di Joi`, J.rispondi(f) === null);
// 4. i gusti
const GR = [['mi piace il tè', 'mi piace', 'abbastanza'], ["mi piace un po' il jazz", "mi piace un po'", 'poco'], ['mi piace molto il mare', 'mi piace molto', 'molto'],
  ['adoro la pizza', 'adoro', 'moltissimo'], ['amo i gatti', 'adoro', 'moltissimo'], ['mi piacciono tantissimo i libri', 'adoro', 'moltissimo'], ['mi piace il cinema un sacco', 'adoro', 'moltissimo']];
for (const [f, parola, grado] of GR) {
  J.rispondi(f);
  const g = J.GUSTI[J.GUSTI.length - 1], s = J.SCALE.find((x) => x.nome === 'gradimento');
  v(`«${f}» → «${parola}», capito «${grado}»`, g && g.parola === parola && s.stati[RSA.argmax(g.L1)] === grado, g ? g.cosa + ' / ' + g.parola : 'niente');
}
v('«non mi piace il calcio» non viene ricordato come gusto', (J.rispondi('non mi piace il calcio'), !J.GUSTI.some((g) => g.cosa === 'calcio')));
console.log(`\n${ok} riuscite, ${ko} fallite`);
process.exit(ko ? 1 : 0);
