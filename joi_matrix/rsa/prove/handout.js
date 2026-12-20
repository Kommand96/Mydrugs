// Joi 6.5.4: il modello RSA contro OGNI numero stampato nel handout di Potts (13 pagine).
// Le attese sono copiate dal handout prima di far girare il codice; la tolleranza è mezza unità dell'ultima cifra
// stampata. Due vie di calcolo indipendenti (equazioni in spazio log, tabelle passo per passo) devono anche
// coincidere fra loro. Uso: node handout.js
'use strict';
const R = require('../js/rsa.js');
let ok = 0, ko = 0;
const righe = [];
function uguale(nome, x, atteso, cifre) {
  const tol = 0.5 * Math.pow(10, -cifre) + 1e-12;
  const d = Math.abs(x - atteso), buono = d <= tol;
  buono ? ok++ : ko++;
  righe.push(`${buono ? 'ok ' : 'NO '} ${nome}: ${x.toFixed(cifre + 2)} (handout ${atteso}, ±${tol.toExponential(1)})`);
}
function matrice(nome, A, B, cifre) {
  for (let i = 0; i < B.length; i++) for (let j = 0; j < B[i].length; j++) uguale(`${nome}[${i}][${j}]`, A[i][j], B[i][j], cifre);
}
function vero(nome, c, dettaglio) { c ? ok++ : ko++; righe.push(`${c ? 'ok ' : 'NO '} ${nome}${dettaglio ? ': ' + dettaglio : ''}`); }
let maxVie = 0;
function vie(g) {
  const a = R.rsa(g), b = R.passi(g);
  for (const k of ['L0', 'S1', 'L1']) a[k].forEach((r, i) => r.forEach((x, j) => { maxVie = Math.max(maxVie, Math.abs(x - b[k][i][j])); }));
  return a;
}

const base = { stati: ['r1', 'r2'], messaggi: ['hat', 'glasses'], lessico: [[0, 1], [1, 1]] };

// §4 implicatura scalare semplice, (8) e (9)–(14)
let x = vie(R.gioco(base));
righe.push('§4 implicatura scalare (figura 1, α = 1)');
matrice('P_Lit', x.L0, [[0, 1], [0.5, 0.5]], 2);
matrice('P_S', x.S1, [[0, 1], [0.67, 0.33]], 2);
matrice('P_L', x.L1, [[0, 1], [0.75, 0.25]], 2);

// §5 costi: C('hat') = −6, (15) e (16)–(22)
righe.push('§5 il ruolo dei costi (figura 2)');
const g5 = R.gioco({ ...base, costi: [-6, 0] });
x = vie(g5);
const t19 = R.passi(g5).tabelle.find((t) => /esponenziale/.test(t.nome)).A;
matrice('(19) dopo log − costo ed esponenziale', t19, [[0, 0.5], [0.0025, 0.5]], 4);
matrice('P_S', x.S1, [[0, 1], [0.0049, 0.9951]], 4);
matrice('P_L', x.L1, [[0, 1], [0.5012, 0.4988]], 4);
// figura 3: P_L(r1|'glasses') al crescere di |C('hat')| da 1 a 10
const f3 = [];
for (let c = 1; c <= 10; c++) f3.push(R.rsa(R.gioco({ ...base, costi: [-c, 0] })).L1[1][0]);
uguale('figura 3, |C| = 1 (letto dal grafico ≈ 0,635)', f3[0], 0.635, 2);
vero('figura 3 decresce in modo monotono', f3.every((v, i) => i === 0 || v < f3[i - 1]), f3.map((v) => v.toFixed(4)).join(' '));
vero('figura 3: a C = −7 «non tratta davvero glasses come r1»', f3[6] < 0.501, f3[6].toFixed(5));

// §6 α: (24) α = 1 e (25) α = 4
righe.push('§6 il ruolo di α');
matrice('P_S α=1', vie(R.gioco({ ...base, alfa: 1 })).S1, [[0, 1], [0.67, 0.33]], 2);
matrice('P_S α=4', vie(R.gioco({ ...base, alfa: 4 })).S1, [[0, 1], [0.94, 0.06]], 2);
const f4 = [];
for (let a = 0; a <= 10; a += 0.5) f4.push(R.rsa(R.gioco({ ...base, alfa: a })).L1[1][0]);
uguale('figura 4, α = 0 (letto ≈ 0,67)', f4[0], 0.667, 2);
uguale('figura 4, α = 1', f4[2], 0.75, 2);
vero('figura 4 cresce in modo monotono verso 1', f4.every((v, i) => i === 0 || v > f4[i - 1]) && f4[20] > 0.99, `α=10: ${f4[20].toFixed(5)}`);
// «1·log(0,75) − 1·log(0,25) è cinque volte più piccolo di 5·log(0,75) − 5·log(0,25)»
uguale('rapporto del testo sotto la figura 4', (5 * Math.log(0.75) - 5 * Math.log(0.25)) / (Math.log(0.75) - Math.log(0.25)), 5, 6);

// §7 prior: P = (0,3; 0,7), (26) e (27)–(34)
righe.push('§7 il ruolo del prior (figura 5)');
const g7 = R.gioco({ ...base, prior: [0.3, 0.7] });
x = vie(g7);
matrice('P_Lit', x.L0, [[0, 1], [0.3, 0.7]], 2);
matrice('P_S', x.S1, [[0, 1], [0.59, 0.41]], 2);
const t33 = R.passi(g7).tabelle.filter((t) => /prior/.test(t.nome))[1].A;
// (33): il handout moltiplica i valori di (31) già arrotondati a due cifre (0,59·0,7 = 0,413; 0,41·0,7 = 0,287).
// Il valore esatto è 0,5882·0,7 = 0,4118: si controlla che la differenza sia tutta e solo quell'arrotondamento.
matrice('(33) dopo il prior, a due cifre', t33, [[0, 0.41], [0.3, 0.29]], 2);
vero('(33) a tre cifre: il handout ha arrotondato (31) prima di moltiplicare',
  Math.abs(0.59 * 0.7 - 0.413) < 1e-12 && Math.abs(0.41 * 0.7 - 0.287) < 1e-12 && Math.abs(t33[0][1] - 0.413) < 0.0015,
  `esatto ${t33[0][1].toFixed(4)} e ${t33[1][1].toFixed(4)}, handout 0,413 e 0,287`);
matrice('P_L', x.L1, [[0, 1], [0.51, 0.49]], 2);
const f6 = [];
for (let p = 0.1; p <= 0.9001; p += 0.1) f6.push(R.rsa(R.gioco({ ...base, prior: [p, 1 - p] })).L1[1][0]);
uguale('figura 6, P(r1) = 0,1 (letto ≈ 0,19)', f6[0], 0.19, 1);
vero('figura 6 cresce e passa 0,5 vicino a P(r1) = 0,3', f6.every((v, i) => i === 0 || v > f6[i - 1]) && f6[1] < 0.5 && f6[2] > 0.5,
  f6.map((v) => v.toFixed(3)).join(' '));

// diapositive a tre referenti (pagine 10–13)
righe.push('pagine 10–13: tre referenti (hat, glasses, mustache)');
const b3 = { stati: ['r1', 'r2', 'r3'], messaggi: ['hat', 'glasses', 'mustache'], lessico: [[0, 1, 1], [1, 0, 1], [1, 1, 0]] };
matrice('p. 10 P_Lit, prior piatto', vie(R.gioco(b3)).L0, [[0, 0.5, 0.5], [0.5, 0, 0.5], [0.5, 0.5, 0]], 6);
matrice('p. 11 P_Lit, prior (0,1; 0,3; 0,6)', vie(R.gioco({ ...b3, prior: [0.1, 0.3, 0.6] })).L0,
  [[0, 1 / 3, 2 / 3], [1 / 7, 0, 6 / 7], [0.25, 0.75, 0]], 6);
// p. 12: la tabella P_Lit è stampata con P = (0,1; 0,4; 0,5)…
const g12 = R.gioco({ ...b3, prior: [0.1, 0.4, 0.5], costi: [-3, -2, -1] });
matrice('p. 12 P_Lit con P (0,1; 0,4; 0,5)', vie(g12).L0, [[0, 0.44, 0.56], [0.17, 0, 0.83], [0.20, 0.80, 0]], 2);
// …ma la P_S delle pagine 12–13 torna solo con P = (0,1; 0,3; 0,6), il prior della pagina 13
const g13 = R.gioco({ ...b3, prior: [0.1, 0.3, 0.6], costi: [-3, -2, -1] });
const x13 = vie(g13);
matrice('p. 13 P_S con P (0,1; 0,3; 0,6)', x13.S1, [[0, 0.17, 0.83], [0.06, 0, 0.94], [0.22, 0.78, 0]], 2);
const s12 = vie(g12).S1;
vero('incoerenza del handout: con P (0,1; 0,4; 0,5) la P_S NON è quella stampata',
  Math.abs(s12[0][1] - 0.17) > 0.05, `P_S(glasses|r1) = ${s12[0][1].toFixed(3)} invece di 0,17`);
righe.push('     p. 13 P_L (il handout dà solo le formule):\n' + R.tabella(x13.L1, b3.messaggi, b3.stati, 3).replace(/^/gm, '       '));

// le due vie devono coincidere
vero('le due vie (equazioni in log / tabelle passo per passo) coincidono', maxVie < 1e-12, `differenza massima ${maxVie.toExponential(2)}`);
// la ricorsione a profondità 1 è il handout
const p1 = R.profondita(R.gioco(base), 1), r1 = R.rsa(R.gioco(base));
vero('profondità 1 = RSA del handout', JSON.stringify(p1.L[1]) === JSON.stringify(r1.L1));
// il parlante con credenza concentrata su uno stato è la (3)
const gc = R.gioco({ ...base, costi: [-1, 0], alfa: 2 });
vero('parlante con credenza (1,0) e (0,1) = equazione (3)',
  [0, 1].every((r) => R.parlanteCredenza(gc, r ? [0, 1] : [1, 0]).every((v, m) => Math.abs(v - R.parlante(gc)[r][m]) < 1e-14)));

console.log(righe.join('\n'));
console.log(`\n${ok} verifiche riuscite, ${ko} fallite`);
process.exit(ko ? 1 : 0);
