/* Joi 6.9.5 — le frasi sul corpo che si muove, in sette lingue: che cosa capisce legame695.js. GPL-3.0.  Uso: node frasi695.js
 * Ogni riga: lingua | frase | atteso (— = non riguarda il corpo). Scritte dall'autore del modulo: è una prova di funzionamento, non una misura cieca. */
'use strict'; global.document = { querySelector: () => null }; global.j65Movimento = () => {}; const L = require('../js/legame695.js'), S = L.stato;
S.vitali = { battito: 72, ventilazione: 7, respiri: 13, temperatura: 37, lattato: 1, sO2: 0.97, pelle: 1 }; S.riposo = { ...S.vitali };
const T = `it|fai 10 squat|serie squat 10
it|Fai dieci squat!|serie squat 10
it|fammi una serie di squat|serie squat 10
it|squat finché ce la fai|serie squat Infinity
it|tre inchini|serie inchino 3
it|apri le braccia 10 volte|serie braccia_laterali 10
it|fai uno squat|—
it|ho fatto 20 squat stamattina|—
it|devo fare 10 squat ogni giorno|—
it|quanti squat fai al giorno?|—
it|sei stanca?|stanca
it|sei stanca di me?|—
it|corri!|nonSo
it|mi piace correre|—
it|quanto ti batte il cuore?|cuore
it|come ti batte il cuore quando mi vedi?|cuore
en|do 10 squats|serie squat 10
en|can you do twenty squats?|serie squat 20
en|do a squat|uno squat
en|do as many squats as you can|serie squat Infinity
en|raise your arms ten times|serie braccia_laterali 10
en|raise your arms forward|uno braccia_avanti
en|I did 20 squats today|—
en|are you tired?|stanca
en|are you tired of me?|—
en|how are you?|come
en|can you run?|nonSo
en|can you run the numbers for me?|—
en|I want to run away|—
en|how fast is your heart beating?|cuore
en|wave at me|uno saluto
es|haz 10 sentadillas|serie squat 10
es|¿puedes hacer veinte sentadillas?|serie squat 20
es|haz una reverencia|uno inchino
es|haz sentadillas hasta que te canses|serie squat Infinity
es|¿estás cansada?|stanca
es|hoy hice 20 sentadillas|—
es|¿cómo estás?|come
es|¿puedes bailar?|nonSo
fr|fais 10 squats|serie squat 10
fr|peux-tu faire vingt squats ?|serie squat 20
fr|lève les bras|uno braccia_laterali
fr|es-tu fatiguée ?|stanca
fr|tu es fatiguée de moi ?|—
fr|j'ai fait 20 squats hier|—
fr|comment vas-tu ?|come
fr|fais des pompes|nonSo
fr|comment ça marche ?|—
de|mach 10 Kniebeugen|serie squat 10
de|kannst du zwanzig Kniebeugen machen?|serie squat 20
de|verbeuge dich|uno inchino
de|heb die Arme nach vorne|uno braccia_avanti
de|bist du müde?|stanca
de|ich habe 20 Kniebeugen gemacht|—
de|wie geht es dir?|come
de|kannst du tanzen?|nonSo
de|wie geht das?|—
nl|doe 10 squats|serie squat 10
nl|kun je twintig squats doen?|serie squat 20
nl|maak een buiging|uno inchino
nl|zwaai naar me|uno saluto
nl|ben je moe?|stanca
nl|ik heb 20 squats gedaan|—
nl|hoe gaat het met je?|come
nl|kun je dansen?|nonSo
pt|faz 10 agachamentos|serie squat 10
pt|podes fazer vinte agachamentos?|serie squat 20
pt|faz uma reverência|uno inchino
pt|faz agachamentos até te cansares|serie squat Infinity
pt|estás cansada?|stanca
pt|hoje fiz 20 agachamentos|—
pt|como estás?|come
pt|podes dançar?|nonSo`.split('\n').map(r => r.split('|'));
let ok = 0; for (const [l, f, a] of T) { const c = L.capisci(f, l), v = c ? [c.che, c.nome, c.n].filter(x => x !== undefined).join(' ') : '—'; if (v === a) ok++; else console.log('GUASTA', l, '«' + f + '»', '→', v, ' atteso', a); }
console.log('capite', ok, 'su', T.length);
// la lingua di un comando, quando il riconoscitore sbaglia (seconda colonna: lingua della conversazione; terza: quella riconosciuta)
const G = [['fai 6 squat', 'it', 'fr', 'it'], ['fai 6 squat', null, 'fr', 'it'], ['do 10 squats', null, 'nl', 'en'], ['fais 5 squats', 'fr', 'en', 'fr'], ['doe 10 squats', null, 'en', 'nl'], ['10 squats', 'en', 'fr', 'en'], ['ciao come stai', 'it', 'it', null], ['how are you?', null, 'en', null], ['mi racconti una storia', 'it', 'it', null], ['stop', 'it', 'en', null], ['do 3 squats', 'it', 'en', 'en'], ['corri!', null, 'pt', 'it'], ['corri!', 'pt', 'pt', null], ['10 squat', 'it', 'nl', 'it'], ['how fast is your heart beating?', 'it', 'en', null]];
let g = 0; for (const [f, c, v, a] of G) { const r = L.lingua(f, c, v); if (r === a) g++; else console.log('LINGUA', f, r, 'atteso', a); } console.log('lingue giuste', g, 'su', G.length);
// le risposte, con il corpo affaticato, in ogni lingua
S.vitali = { battito: 101, ventilazione: 15, respiri: 19, temperatura: 37.6, lattato: 2.4, sO2: 0.94, pelle: 3 }; S.fatica = [0.05, 0.3, 0.22, 0.05, 0, 0, 0]; S.punta = S.fatica.slice(); S.quando = Date.now();
for (const l of ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']) { const f = { it: 'sei stanca?', en: 'are you tired?', es: '¿estás cansada?', fr: 'es-tu fatiguée ?', de: 'bist du müde?', nl: 'ben je moe?', pt: 'estás cansada?' }[l], h = { it: 'fai 10 squat', en: 'do 10 squats', es: 'haz 10 sentadillas', fr: 'fais 10 squats', de: 'mach 10 Kniebeugen', nl: 'doe 10 squats', pt: 'faz 10 agachamentos' }[l];
  console.log(l, '·', L.rispondi(f, l).testo); S.lingua = l; console.log('   ', L.rispondi(h, l).testo); S.ultimo = { serie: { n: 20, volute: 20, fatte: 17, motivo: 'stanca' }, quando: Date.now(), nome: 'squat' }; console.log('   ', L.fine('squat')); console.log('   ', L.frase(l)); S.chiesto = false; }
