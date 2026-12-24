/* Joi 6.5.9 — lingua659.js: «wie zong make your own kind of music» è olandese, non inglese. Il classificatore della lingua conta tutte le parole, e un titolo straniero più lungo della domanda lo inganna. GPL-3.0.
 * La parola interrogativa con cui comincia la domanda decide, se esiste solo in una lingua (o in due: allora sceglie il classificatore fra quelle) e se anche la parola dopo è di quella lingua. */
const APRE659 = (() => {
  const o = new Map(), metti = (l, t) => t.split(' ').forEach(w => o.set(w, (o.get(w) || []).concat(l)));
  metti('it', 'chi cosa dove quale quali quanti quante perché quando qual quanto quanta come'); metti('en', 'who what when where which why whose whom how'); metti('es', 'quién quien quiénes quienes cuál cual cuáles cuándo cuando cuánto cuánta cuántos cuántas cuanto cuanta cuantos cuantas cómo dónde donde qué que como');
  metti('fr', 'qui quel quelle quels quelles quand où combien pourquoi que'); metti('de', 'wer wann wo welche welcher welches welchen welchem warum wieviel wessen woher wohin was wie'); metti('nl', 'wat wanneer waar welk welke hoe hoeveel waarom wiens wie'); metti('pt', 'quem onde quais quantos quantas quando qual quanto quanta que como');
  return o;
})(), ELISE659 = { cos: ['it'], com: ['it'], dov: ['it'], quant: ['it'], quand: ['it', 'fr'], qu: ['fr'] };      // «cos'è un tornado?», «qu'est-ce qu'un referendum ?»: qui decide l'apostrofo
/** li: ciò che dice il classificatore; p(l): quanto crede alla lingua l; nota(l, w): la parola è di quella lingua? */
function lingua659(li, testo, p, nota) {
  const w = (String(testo).toLowerCase().replace(/’/g, "'").match(/\p{L}+(?:'\p{L}+)*/gu) || []).slice(0, 8), el = (w[0] || '').split("'"), eliso = el.length === 2 && ELISE659[el[0]]; if (w.length < (eliso ? 2 : 3)) return li; let i = 0;
  if (/^(?:in|en|em|im|op|on|a|à|da|di|de|du|dans|von|van|zu|seit|para|per|por|pour|avec|con|com|met|mit|al|au|d)$/.test(w[0]) && APRE659.has(w[1])) i = 1;                            // «in quale film…», «en qué año…»
  const [a, b] = eliso ? el : w[i].includes("'") && APRE659.has(w[i].split("'")[0]) ? w[i].split("'") : [w[i], w[i + 1]], L = eliso || APRE659.get(a); if (!L || !b || L.includes(li.lang) && (!eliso || L.length < 2 || nota(li.lang, b))) return li;
  if ((a === 'qui' || a === 'quel' || a === 'quelle' || a === 'onde') && li.lang === 'it' || a === 'come' && li.lang === 'en' || a === 'was' && li.lang === 'en' && (!nota('de', b.split("'")[0]) || nota('en', b.split("'")[0])) || a === 'cosa' && (li.lang === 'es' || li.lang === 'pt') || a === 'hoe' && li.lang === 'en' && !nota('nl', b)) return li;      // parole che esistono anche lì
  const C = L.filter(l => nota(l, b) || nota(l, b.split("'")[0])).sort((x, y) => p(y) - p(x)); if (!C.length) return li;
  return { ...li, lang: C[0], name: typeof ML_LANG_NAMES !== 'undefined' ? ML_LANG_NAMES[C[0]] : C[0], confidence: Math.max(.5, p(C[0])), reason: 'la domanda comincia in questa lingua, il resto è un nome o un titolo', variant: typeof joiDetectVariant === 'function' ? joiDetectVariant(testo, C[0]) : null, ambiguous: false, candidates: [] };
}
