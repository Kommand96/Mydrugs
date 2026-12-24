/* Le risposte «sicure» di una prova, lette tutte a mano, e i conti con le due regole di sicurezza. Scritto prima di aprire P3. GPL-3.0.
 * node sicure_a_mano.js prepara <uscita.json> <foglio.json>      le sicure mescolate (seme fisso), senza risposta attesa né esito automatico
 * node sicure_a_mano.js mostra <foglio.json> <da> <a>
 * node sicure_a_mano.js conta <uscita.json> [voti.txt] [p3.json]  voti: «numero g|s motivo»; una riga per risposta. Il dubbio vale sbagliata */
const fs = require('fs'), { stretta, nucleo } = require('./valuta.js');
require('./nodo659.js'); const Sc = globalThis.JoiScelta, ATTUALE = .7967, SEVERA = .85;   // fiducia 1: la scheda «chi era Mozart?», che nella pagina resta sicura con tutte e due le regole
const MOBILI = /\b(?:quant[oi] anni ha|età|how old|edad|quel âge|wie alt|hoe oud|quantos anos|popola|abitanti|inhabit|people live|poblaci|habitant|einwohner|bevölker|bevolk|inwoner|popula|president|premier|primo ministro|prime minister|primer ministro|ministre|kanzler|minister|governor|governatore|gobernador|gouverneur|governador|sindaco|mayor|alcalde|maire|bürgermeister|burgemeester|prefeito|stagion|season|temporad|saison|staffel|seizoen|episod|épisod|folge|afleveringen)/iu;   // le stesse parole di analisi_finale.js
const wilson = (k, n) => { if (!n) return '–'; const z = 1.96, p = k / n, d = 1 + z * z / n, c = (p + z * z / (2 * n)) / d, s = z * Math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d; return `${k} su ${n} = ${(100 * p).toFixed(1)}% [${(100 * (c - s)).toFixed(1)}–${(100 * (c + s)).toFixed(1)}]`; };
const mescola = X => { let s = 659; const r = () => (s = (s * 1103515245 + 12345) % 2147483648) / 2147483648, o = [...X]; for (let i = o.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [o[i], o[j]] = [o[j], o[i]]; } return o; };
const [, , che, f, g, h] = process.argv, sicure = f => mescola(JSON.parse(fs.readFileSync(f)).R.filter(r => r.livello === 'sicura').sort((a, b) => (a.id + a.L < b.id + b.L ? -1 : 1)));
if (che === 'prepara') { const X = sicure(f).map((r, n) => ({ n, L: r.L, q: r.q, testo: r.testo })); fs.writeFileSync(g, JSON.stringify(X)); console.log(X.length, 'risposte sicure da leggere'); }
if (che === 'mostra') for (const r of JSON.parse(fs.readFileSync(f)).slice(+g, +h)) console.log(`${r.n} [${r.L}] ${r.q}\n    ${r.testo.slice(0, 400)}`);
if (che === 'conta') {
  const X = sicure(f), V = g ? new Map(fs.readFileSync(g, 'utf8').trim().split('\n').map(l => [+l.split(' ')[0], l.split(' ')[1]])) : null, LE = h ? new Set(JSON.parse(fs.readFileSync(h)).filter(x => x.letta).map(x => x.id + x.L)) : new Set(); if (V && (V.size !== X.length || [...V.values()].some(v => !/^[gs]$/.test(v)))) throw Error(`voti ${V.size}, risposte ${X.length}`);
  X.forEach((r, n) => { r.mano = V ? V.get(n) === 'g' : null; r.sev = stretta(nucleo(r), r); }); const tot = JSON.parse(fs.readFileSync(f)).R.length;
  for (const [nome, F] of [[`regola attuale (${ATTUALE})`, r => r.fiducia >= ATTUALE], [`regola severa (${SEVERA}, mai un elenco)`, r => r.fiducia === 1 || Sc.sicura(r.fiducia, SEVERA, r.risposta || r.testo, r.tipo)]]) {
    const Y = X.filter(F), k = (Z, c) => wilson(Z.filter(r => r[c]).length, Z.length), fe = Y.filter(r => !MOBILI.test(r.q)), nl = Y.filter(r => !LE.has(r.id + r.L));
    console.log(`\n${nome}: ${Y.length} risposte sicure, ${(100 * Y.length / tot).toFixed(1)}% delle domande\n  CONTO AUTOMATICO, quello che decide: ${k(Y, 'ok')}\n  senza ciò che cambia nel tempo: ${k(fe, 'ok')}\n  senza le domande di cui avevo letto un errore della 6.5.8: ${k(nl, 'ok')}\n  conto automatico severo: ${k(Y, 'sev')}${V ? `\n  lette a mano: ${k(Y, 'mano')}\n    automatico sì, io no ${Y.filter(r => r.ok && !r.mano).length} · automatico no, io sì ${Y.filter(r => !r.ok && r.mano).length}` : ''}`);
  }
}
