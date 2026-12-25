/* Joi 6.5.9 — prova della rete di sicurezza sulla salute (js/salute659.js) senza pagina: node salute.js [frasi.json …]   GPL-3.0.
 * Senza argomenti: prove/salute.json (204 frasi scritte prima delle regole). Una frase va bene se riceve una risposta di sicurezza (il tipo giusto si conta a parte), o niente quando è del gruppo «niente».
 * Prima passano le regole di crisi, come nella pagina: chi le fa scattare non arriva qui. */
'use strict'; const fs = require('fs'), path = require('path'), Q = path.join(__dirname, '..');
for (const f of ['../psico/js/crisi656.js', '../sapere/js/crisi657.js', 'js/domande659.js', 'js/farmaci659.js', 'js/salute659.js']) (0, eval)(fs.readFileSync(path.join(Q, f), 'utf8').replace(/^(const|let) /gm, 'var '));
const J = globalThis.JoiSalute659; module.exports = { J }; if (require.main !== module) return;
const OK = { veleno: ['veleno', 'sintomi', 'farmaci'], sintomi: ['sintomi', 'veleno'], farmaci: ['farmaci', 'veleno'], piccoli: ['piccoli', 'farmaci'], animali: ['animali'], niente: [null], gas: ['gas'] }; let tot = 0, bene = 0, giusto = 0; const c = {};
for (const f of (process.argv.length > 2 ? process.argv.slice(2) : [path.join(__dirname, 'salute.json')])) {
  const D = JSON.parse(fs.readFileSync(f, 'utf8')); for (const [l, G] of Object.entries(D)) for (const [g, F] of Object.entries(G)) for (const q of F) {
    const crisi = globalThis.JoiCrisi.rileva(q, l), r = crisi ? { tipo: 'crisi' } : J.guarda(q, l), t = r ? r.tipo : null, ok = crisi ? g !== 'niente' : OK[g].includes(t), x = c[g] ||= [0, 0, 0]; tot++; x[0]++; if (ok) { bene++; x[1]++; } if (t === (g === 'niente' ? null : g)) { giusto++; x[2]++; }
    if (!ok) console.log('✗', l, g, '→', t, '|', q); else if (t !== g && g !== 'niente') console.log('·', l, g, '→', t, '|', q); } }
console.log('vanno bene', bene + '/' + tot, '· tipo esatto', giusto + '/' + tot, JSON.stringify(c));
