# Joi 6.5.1: il Brain ingrandito (GPL-3.0). Applica alla pagina della 6.5 le modifiche decise con la prova di scala
# (joi65/prove/scala_brain/LEGGIMI.md):
#   1. 512 neuroni (prima 16..40 dal genoma, gene RUNX2 di C1) e ingresso da 1024 (prima 16);
#   2. pesi d'ingresso a varianza 1 (prima 1/m: la frase spingeva ogni neurone 1/sqrt(m) contro circa 1 della ricorrenza);
#   3. predittore dell'ingresso con la regola delta normalizzata (NLMS): 0,1 / (1 + |s|^2), che vale 0,02 per |s|^2 = 4 come
#      prima, ma resta stabile con 512 neuroni (il passo fisso divergeva e dava NaN);
#   4. punto fisso dell'omeostasi e tolleranza del modello di sé moltiplicati per sqrt(d / 28): sono norme dello stato, che
#      crescono come la radice del numero di neuroni (28 = meta' dell'intervallo 16..40 per cui erano tarati);
#   5. opzione B: lo stato che il Brain tiene e' sNew + 0,25 * (uscita del modello di se' - sNew); prima era l'uscita del modello
#      di se', che con le sue 25 iterazioni di attenzione sugli stati passati cancellava la frase;
#   6. salvataggi della 6.5 (Brain da 16..40 neuroni): il Brain riparte a 512 neuroni, il resto (genoma, memorie, dialogo,
#      personalita') resta.
# Uso: python3 brain651.py Joi_6_5_....html Joi_6_5_1_....html
import sys

src, dst = sys.argv[1], sys.argv[2]
t = open(src, encoding='utf-8').read()

def sost(testo, vecchio, nuovo, n=1):
    c = testo.count(vecchio)
    if c != n: raise SystemExit(f'atteso {n}, trovato {c}: {vecchio[:80]!r}')
    return testo.replace(vecchio, nuovo)

# il Brain: solo dentro la sua classe
a = t.index('\nclass Brain {'); b = t.index('\n// ---- generatore linguistico locale', a)
B = t[a:b]
B = sost(B, "\nclass Brain {", """
// ---- Joi 6.5.1: dimensioni del Brain, dalla prova di scala (joi65/prove/scala_brain, frasi di Common Voice, insieme cieco) ----
// d = 512: la memoria del contenuto della frase satura qui (AUC 0,941; 1024 e 2048 neuroni danno 0,941 e 0,938 con 2 e 5 volte
// il tempo); m = 1024: con 4096 si guadagna 0,01 a 2,4 volte il costo. gSe = 0,25: peso del modello di se' nello stato tenuto.
const BRAIN651 = { d: 512, m: 1024, gSe: 0.25, dRif: 28 };
BRAIN651.scalaNorma = Math.sqrt(BRAIN651.d / BRAIN651.dRif);
class Brain {""")
B = sost(B, "this.d = Math.round(16 + g['C1_scheletro'][0] * 24); // 16..40, contenuto per il browser",
         "this.d = BRAIN651.d; // 6.5.1: 512 neuroni per tutti (prima 16..40 dal gene RUNX2 di C1)")
B = sost(B, "const s = 1 / Math.sqrt(inputDim);",
         "const s = 1;   // 6.5.1: varianza 1 (prima 1/inputDim): la frase, di norma 1, spinge ogni neurone quanto la ricorrenza")
B = sost(B, "this.homSetpoint = 1 + g['C12_endocrino'][0] * 2;",
         "this.homSetpoint = (1 + g['C12_endocrino'][0] * 2) * BRAIN651.scalaNorma;   // 6.5.1: la norma cresce come sqrt(d)")
B = sost(B, "this.selfModel = new SelfModel(this.d, 0.015 + g['C14_autocoscienza'][0] * 0.035, 25,",
         "this.selfModel = new SelfModel(this.d, (0.015 + g['C14_autocoscienza'][0] * 0.035) * BRAIN651.scalaNorma, 25,")
B = sost(B, "for (let j = 0; j < this.d; j++) this.WpredIn[i][j] += predLr * e * sPrev[j];",
         "for (let j = 0; j < this.d; j++) this.WpredIn[i][j] += predLrN * e * sPrev[j];")
B = sost(B, "const predLr = 0.02;",
         "// 6.5.1: regola delta normalizzata (NLMS); il passo fisso 0,02 divergeva con 512 neuroni (0,02 |s|^2 > 2)\n"
         "    const predLrN = 0.1 / (1 + sPrev.reduce((p, q) => p + q * q, 0));")
B = sost(B, "let sFinal = selfRes.s;",
         "// 6.5.1 (opzione B): il modello di se' corregge lo stato invece di sostituirlo; da solo cancellava la frase\n"
         "    let sFinal = sNew.map((v, i) => v + BRAIN651.gSe * (selfRes.s[i] - v));")
t = t[:a] + B + t[b:]

# ingresso da 1024 e salvataggi della 6.5
t = sost(t, "brain = new Brain(genome, 16);", "brain = new Brain(genome, BRAIN651.m);", 2)
t = sost(t, "  if (!genomeMigrated) restoreBrainState(saved.brain);",
         "  // 6.5.1: un Brain salvato con altre dimensioni (6.5 e precedenti: 16..40 neuroni, ingresso 16) riparte a 512 neuroni\n"
         "  brainRicreato651 = !genomeMigrated && !(saved.brain && saved.brain.Win && saved.brain.Win.length === brain.d && saved.brain.Win[0] && saved.brain.Win[0].length === brain.inputDim);\n"
         "  if (!genomeMigrated && !brainRicreato651) restoreBrainState(saved.brain);")
t = sost(t, "let genomeMigrated = false;", "let genomeMigrated = false, brainRicreato651 = false;")
t = sost(t, "['hidden_dim (C-1, gene RUNX2)', brain ? brain.d : '—'],",
         "['neuroni del Brain (6.5.1)', brain ? brain.d + ' (ingresso ' + brain.inputDim + ')' + (brainRicreato651 ? ' · ricreato: il salvataggio aveva un Brain più piccolo' : '') : '—'],")
# versione
t = sost(t, "<title>Joi 6.5 — il corpo:", "<title>Joi 6.5.1 — il Brain a 512 neuroni; il corpo:")
t = sost(t, "<h1>🧬 Joi 6.5</h1>", "<h1>🧬 Joi 6.5.1</h1>")
t = sost(t, " * - Nessuno script, font o risorsa e' caricato da reti esterne: il file e' autonomo.",
         " * - Joi 6.5.1: il Brain da 16..40 a 512 neuroni, ingresso da 16 a 1024; pesi d'ingresso a varianza 1, predittore NLMS,\n"
         " *   omeostasi in scala con sqrt(d), modello di se' che corregge lo stato (peso 0,25) invece di sostituirlo.\n"
         " * - Nessuno script, font o risorsa e' caricato da reti esterne: il file e' autonomo.")
open(dst, 'w', encoding='utf-8').write(t)
print('scritto', dst, len(t.encode('utf-8')), 'byte')
