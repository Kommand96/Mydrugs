#!/usr/bin/env python3
# Joi 6.5.4: il modello Rational Speech Acts intero (handout di Chris Potts, Frank & Goodman 2012). GPL-3.0.
# Innesta nella pagina della 6.5.3:
#   * rsa/js/rsa.js e rsa/js/rsa_mondo.js prima di mondo64.js: il modello generale e il parlante sì/no come gioco
#     RSA vero; la funzione parlante di mondo64.js ora chiama quello (stesse scelte su 500 005 credenze);
#   * rsa/js/rsa65.js (Joi654) accanto agli altri moduli della 6.5: il gioco delle facce, le implicature scalari, i
#     gusti con il loro grado, le spiegazioni delle proprie scelte; in testa alla catena delle risposte, nel pannello
#     di diagnostica, nel salvataggio.
# Il codice RSA è piccolo (circa 40 kB) e non ha bisogno di WebAssembly: sono matrici di qualche riga.
#
# Uso: python3 rsa654.py <pagina 6.5.3> <uscita.html>
# Ogni sostituzione è verificata: se un ancoraggio manca o compare più di una volta, non scrive niente.
import sys, os

QUI = os.path.dirname(os.path.abspath(__file__))
RSA = os.path.join(os.path.dirname(QUI), 'rsa', 'js')

def rd(p):
    return open(p, encoding='utf-8').read()

def main():
    if len(sys.argv) < 3:
        print('uso: rsa654.py <pagina 6.5.3> <uscita.html>')
        return 1
    h = rd(sys.argv[1])
    mancanti = []

    def rep(vecchio, nuovo):
        nonlocal h
        n = h.count(vecchio)
        if n != 1:
            mancanti.append(f'trovato {n} volte invece di 1: {vecchio[:90]!r}')
            return
        h = h.replace(vecchio, nuovo)

    # 1. il modello generale e il parlante sì/no, prima di mondo64.js che li usa
    rep('/* Joi 6.4 — mondo64.js: capire le domande sul mondo',
        rd(os.path.join(RSA, 'rsa.js')) + '\n' + rd(os.path.join(RSA, 'rsa_mondo.js')) +
        '\n/* Joi 6.4 — mondo64.js: capire le domande sul mondo')

    # 2. il parlante di mondo64.js diventa quello del modello generale
    rep("""  function parlante(p, alfa) {
    // S1(u | credenza p) ∝ exp(alfa * (p log L0(sì|u) + (1-p) log L0(no|u)) - costo)
    const sc = ENUNCIATI.map(u => alfa * (p * Math.log(u.L0) + (1 - p) * Math.log(1 - u.L0)) - u.costo);
    const m = Math.max(...sc), z = sc.reduce((a, x) => a + Math.exp(x - m), 0);
    const pr = sc.map(x => Math.exp(x - m) / z);
    let best = 0; pr.forEach((x, i) => { if (x > pr[best]) best = i; });
    return { u: ENUNCIATI[best].k, distrib: pr };
  }""",
        """  // 6.5.4: lo stesso parlante, ora un gioco RSA vero (rsa_mondo.js): stesse scelte su 500 005 credenze, e ricorda
  // l'ultima scelta per poterla spiegare. ENUNCIATI resta qui sopra come documentazione dei valori.
  function parlante(p, alfa) { return root.JoiRSAMondo.parlante(p, alfa); }""")

    # 3. Joi654, accanto agli altri moduli della 6.5
    rep('function renderDiag(d) {', rd(os.path.join(RSA, 'rsa65.js')) + '\nfunction renderDiag(d) {')

    # 4. la diagnostica
    rep("    ['il corpo fisiologico (6.5.3: Physiomodel, il sé omeostatico, CTCS-HRRL)', Joi653.linea()],",
        "    ['il corpo fisiologico (6.5.3: Physiomodel, il sé omeostatico, CTCS-HRRL)', Joi653.linea()],\n"
        "    ['la pragmatica (6.5.4: il modello Rational Speech Acts)', Joi654.linea()],")

    # 5. in testa alla catena delle risposte (il gioco deve poter prendere anche «sì» e «la seconda»)
    rep('try { dlg = Joi653.rispondi(text) || joiCorpo65(text)',
        'try { dlg = Joi654.rispondi(text) || Joi653.rispondi(text) || joiCorpo65(text)')

    # 5b. il ramo delle altre lingue: durante il gioco risponde Joi654; altrimenti osserva i gusti detti in italiano
    rep("  if (typeof Lingue64 !== 'undefined' && Lingue64.lingue.includes(li.lang)) {\n    const M = () => joiMondoML(li.lang);",
        "  // 6.5.4: «adoro la pizza» è uguale in italiano, spagnolo e portoghese, e nel gioco delle facce «no» o «esatto»\n"
        "  // possono sembrare di un'altra lingua: Joi654 li vede comunque\n"
        "  { const r654 = Joi654.inGioco() ? Joi654.rispondi(text) : (Joi654.osserva(text), null); if (r654) { lastDialogo = r654; respText = r654.testo; } }\n"
        "  if (!respText && typeof Lingue64 !== 'undefined' && Lingue64.lingue.includes(li.lang)) {\n    const M = () => joiMondoML(li.lang);")

    # 6. l'avvio e 7. il salvataggio
    rep("  Joi653.avvia(saved && saved.genome && !genomeMigrated ? saved.omeostasi653 : null);   // 6.5.3: il corpo fisiologico\n",
        "  Joi653.avvia(saved && saved.genome && !genomeMigrated ? saved.omeostasi653 : null);   // 6.5.3: il corpo fisiologico\n"
        "  Joi654.avvia(saved ? saved.rsa654 : null);   // 6.5.4: i punti del gioco e i gusti con il loro grado\n")
    rep("    omeostasi653: Joi653.serializza(),",
        "    rsa654: Joi654.serializza(),   // 6.5.4: i punti del gioco delle facce e i gusti con il loro grado\n"
        "    omeostasi653: Joi653.serializza(),")

    # 8. versione, intestazione, nota, che cosa Joi sa dire di sé
    rep("<title>Joi 6.5.3 — l'omeostasi", "<title>Joi 6.5.4 — la pragmatica (Rational Speech Acts); l'omeostasi")
    rep("<h1>🧬 Joi 6.5.3</h1>", "<h1>🧬 Joi 6.5.4</h1>")
    rep(" * - Joi 6.5.3: l'omeostasi. Joi ha un corpo fisiologico vero",
        " * - Joi 6.5.4: la pragmatica. Il modello Rational Speech Acts intero (Frank & Goodman 2012, come nel handout di\n"
        " *   Chris Potts per Ling 130a, Stanford 2022): ascoltatore letterale, parlante con α e costi, ascoltatore pragmatico,\n"
        " *   prior sui referenti. Verificato su tutti i 98 numeri del handout. Joi lo usa per rispondere sì/no (le stesse\n"
        " *   scelte della 6.4, ora spiegabili), per capire le implicature scalari («alcuni», «spesso», «mi piace»), per\n"
        " *   ricordare quanto ti piace una cosa, e nel gioco delle facce.\n"
        " * - Joi 6.5.3: l'omeostasi. Joi ha un corpo fisiologico vero")
    rep("const PERSONA_NOTE = `Joi 6.5.3: ",
        "const PERSONA_NOTE = `Joi 6.5.4: Joi ragiona su chi parla. Con il modello Rational Speech Acts capisce che «alcuni» di "
        "solito vuol dire «non tutti» e che «mi piace» è meno di «adoro», sceglie fra «sì» e «probabilmente sì» in base a quanto "
        "è sicura, e sa spiegare perché. Dille «giochiamo alle facce», «cosa vuol dire spesso?», «perché hai detto "
        "probabilmente?», «quanto mi piace il caffè?».\\n\\nJoi 6.5.3: ")

    if mancanti:
        print('NIENTE SCRITTO: questi ancoraggi non tornano con la pagina data.')
        for m in mancanti:
            print('  - ' + m)
        print('La pagina giusta è la 6.5.3, quella che esce da strumenti/omeostasi653.py.')
        return 2
    open(sys.argv[2], 'w', encoding='utf-8').write(h)
    print(f'scritto {sys.argv[2]}: {os.path.getsize(sys.argv[2])/1e6:.1f} MB')
    return 0

sys.exit(main())
