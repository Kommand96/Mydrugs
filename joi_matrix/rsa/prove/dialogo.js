// Joi 6.5.4: Joi654 in una conversazione finta, senza pagina. Uso: node dialogo.js [seme]
'use strict';
require('../js/rsa.js'); require('../js/rsa_mondo.js'); require('../js/rsa65.js');
const J = globalThis.Joi654; J._seme(+(process.argv[2] || 7));
const frasi = process.argv.slice(3).length ? process.argv.slice(3) : [
  'giochiamo alle facce', 'occhiali', 'sì!', 'la prima', 'mostrami i calcoli', 'tocca a me', 'baffi', 'no, era la terza',
  'alfa 4', 'il cappello costa 6', 'punteggio', 'basta giocare',
  'cosa vuol dire alcuni?', 'se dico spesso intendo sempre?', 'cosa capisci se dico che è bello?', 'cosa vuol dire bellissimo?',
  "cosa vuol dire mi piace un po'?", "cos'è un'implicatura?",
  'mi piace il caffè', 'adoro la pizza', 'mi piace molto il mare', 'quanto mi piace il caffè?', 'quanto mi piace la pizza?', 'quanto mi piace il calcio?',
  'perché hai detto probabilmente?', "cos'è l'rsa?", 'come stai?', 'quanto sei alta?'];
for (const f of frasi) {
  const r = J.rispondi(f);
  console.log('» ' + f + '\n' + (r ? '[' + r.atto + '] ' + r.testo : '(niente: passa al resto di Joi)') + '\n');
}
globalThis.JoiRSAMondo.parlante(0.71, 3);
console.log('» perché hai detto probabilmente? (dopo una risposta con credenza 0,71)\n' + J.rispondi('perché hai detto probabilmente?').testo + '\n');
console.log('diagnostica: ' + J.linea());
console.log('salvataggio: ' + JSON.stringify(J.serializza()).slice(0, 300));
