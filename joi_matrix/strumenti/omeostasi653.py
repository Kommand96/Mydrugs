#!/usr/bin/env python3
# Joi 6.5.3: l'omeostasi. Innesta nella pagina della 6.5.2 il corpo fisiologico di Joi —
# Physiomodel intero in WebAssembly — con il sé che lo legge e lo regola e CTCS-HRRL che sceglie i
# comportamenti. GPL-3.0.
#
#   omeostasi/LEGGIMI.md racconta come è fatto il corpo, che cosa è stato misurato e che cosa no.
#
# Uso: python3 omeostasi653.py <pagina 6.5.2> <cartella del corpo> <uscita.html>
# dove <cartella del corpo> è quella prodotta da omeostasi/strumenti/costruisci_corpo.sh e contiene
# costruzione/joicorpo_pagina.js, 556.fmutmp/resources, io/ e corpo_variabili.json.
#
# Provato sulla pagina vera, il 19 dicembre 2026: nove ancoraggi su nove applicati, pagina di
# 382,1 MB (+6,3 rispetto alla 6.5.2), aperta in Chromium headless (omeostasi/prove/pagina_joi.js):
# corpo acceso 29 s dopo il caricamento, rapporto fra tempo fisiologico e tempo reale 0,999, la riga
# del corpo nel pannello di diagnostica, la vista compressa del Brain che arriva al worker a ogni
# turno, e «come stai?» a cui Joi risponde con la propria fisiologia vera («Ho la pressione alta.
# Per questo cammino.»). Nessun errore di pagina.
#
# Ogni sostituzione è verificata: se un ancoraggio manca, o compare più di una volta, lo script si
# ferma e dice quale, senza scrivere niente. Due cose imparate facendolo, e sistemate in
# omeostasi/js/omeostasi65.js, che valgono per chiunque innesti qualcosa in questa pagina:
#   * i blocchi di dati stanno al 73 per cento di un file da 382 MB, mentre l'avvio è prima: una
#     getElementById durante il parsing torna null. Joi653.avvia aspetta DOMContentLoaded.
#   * la catena delle risposte vuole {atto, testo}, non una stringa: una stringa nuda fa dare alla
#     pagina «Cannot read properties of undefined (reading 'charAt')».
import sys, os, gzip, base64, json

QUI = os.path.dirname(os.path.abspath(__file__))
RAD = os.path.dirname(QUI)
OME = os.path.join(RAD, 'omeostasi')

def rd(p):
    return open(p, encoding='utf-8').read()

def rb(p):
    return open(p, 'rb').read()

def main():
    if len(sys.argv) < 4:
        print(__doc__ or '', end='')
        print('uso: omeostasi653.py <pagina 6.5.2> <cartella del corpo> <uscita.html>')
        return 1
    sorgente, corpo, uscita = sys.argv[1], sys.argv[2], sys.argv[3]
    modulo = os.path.join(corpo, 'costruzione', 'joicorpo_pagina.js')
    if not os.path.exists(modulo):
        print('manca ' + modulo + ': ricostruisci con omeostasi/strumenti/costruisci_corpo.sh')
        return 1

    h = rd(sorgente)
    mancanti = []

    def rep(vecchio, nuovo):
        nonlocal h
        n = h.count(vecchio)
        if n != 1:
            mancanti.append(f'trovato {n} volte invece di 1: {vecchio[:90]!r}')
            return
        h = h.replace(vecchio, nuovo)

    # ---------------------------------------------------------------- i blocchi di dati
    blocchi = []

    def blocco(id_, dati, gz=True):
        if isinstance(dati, str):
            dati = dati.encode('utf-8')
        if gz:
            dati = gzip.compress(dati, 9, mtime=0)
        b = base64.b64encode(dati).decode('ascii')
        blocchi.append('<script type="application/octet-stream" id="' + id_ + '"' +
                       (' data-gz="1"' if gz else '') + '>' + b + '</script>\n')
        print(f'  {id_}: {len(b)/1e6:.2f} MB di base64')

    def raccogli(radice, prefisso, salta=()):
        return [(prefisso + '/' + n, rb(os.path.join(radice, n)))
                for n in sorted(os.listdir(radice))
                if not os.path.isdir(os.path.join(radice, n)) and n not in salta]

    print('blocchi del corpo fisiologico…')
    file = (raccogli(os.path.join(corpo, '556.fmutmp/resources'), '/risorse')
            + raccogli(os.path.join(corpo, 'io'), '/io', salta=('default_conversion.xlsx',)))
    testa = json.dumps([{'n': n, 'l': len(b)} for n, b in file], separators=(',', ':')).encode()
    archivio = len(testa).to_bytes(4, 'little') + testa + b''.join(b for _, b in file)

    blocco('j653_corpo_js', rb(modulo))
    blocco('j653_js', '\n'.join(rd(os.path.join(OME, 'js', f))
                                for f in ('corpo.js', 'azioni.js', 'ctcs_hrrl.js', 'se_omeostatico.js')))
    blocco('j653_worker_js', rd(os.path.join(OME, 'js', 'worker_omeostasi.js')))
    blocco('j653_risorse', archivio)
    blocco('j653_mappa', rd(os.path.join(corpo, 'corpo_variabili.json')))

    # ---------------------------------------------------------------- l'innesto nella pagina
    print('modifiche alla pagina…')

    # 1. i blocchi, dove li mette anche assemble65.py
    rep('<script type="application/json" id="kg64ml_en">',
        ''.join(blocchi) + '<script type="application/json" id="kg64ml_en">')

    # 2. il codice di pagina (Joi653), accanto agli altri moduli della 6.5
    rep('function renderDiag(d) {', rd(os.path.join(OME, 'js', 'omeostasi65.js')) + '\nfunction renderDiag(d) {')

    # 3. la riga nella diagnostica, sotto quella del sé predittore
    rep("    ['il sé predittore (6.5: previsione → gnomon → memoria HRR e stile)', J65P.linea()],",
        "    ['il sé predittore (6.5: previsione → gnomon → memoria HRR e stile)', J65P.linea()],\n"
        "    ['il corpo fisiologico (6.5.3: Physiomodel, il sé omeostatico, CTCS-HRRL)', Joi653.linea()],")

    # 4. le domande sul corpo, prima del resto del dialogo
    rep("try { dlg = joiCorpo65(text) || joiMemoria65Risposta(text) || J65P.rispondi(text) || joiDialogo().risposta(text, { rispondiDiretto",
        "try { dlg = Joi653.rispondi(text) || joiCorpo65(text) || joiMemoria65Risposta(text) || J65P.rispondi(text) || joiDialogo().risposta(text, { rispondiDiretto")

    # 5. l'accensione: dopo il sé predittore, senza bloccare l'avvio
    rep("  J65P.avvia(saved && saved.genome && !genomeMigrated ? saved.previsione65 : null);   // 6.5: il sé predittore e gnomon\n",
        "  J65P.avvia(saved && saved.genome && !genomeMigrated ? saved.previsione65 : null);   // 6.5: il sé predittore e gnomon\n"
        "  Joi653.avvia(saved && saved.genome && !genomeMigrated ? saved.omeostasi653 : null);   // 6.5.3: il corpo fisiologico\n")

    # 6. il salvataggio
    rep("    previsione65: J65P.serializza(),   // 6.5: il sé predittore (lettura V) e il registro di gnomon\n",
        "    previsione65: J65P.serializza(),   // 6.5: il sé predittore (lettura V) e il registro di gnomon\n"
        "    omeostasi653: Joi653.serializza(),   // 6.5.3: le reti di CTCS-HRRL (il corpo riparte dal suo stato di riposo)\n")

    # 7. lo stato del Brain al sé omeostatico, dove la 6.5 lo prende già per la memoria HRR
    rep("  const diag = brain.step(vec, reward);\n  brain.memory.lungo = null;\n  const j65Stato = brain.s.slice();\n",
        "  const diag = brain.step(vec, reward);\n  brain.memory.lungo = null;\n  const j65Stato = brain.s.slice();\n"
        "  Joi653.brain(j65Stato);   // 6.5.3: la vista compressa dello stato del Brain al sé omeostatico\n")

    # 8. versione, intestazione, nota di licenza
    rep("<title>Joi 6.5.2 — il Brain a 512 neuroni, il sé con la vista compressa; il corpo:",
        "<title>Joi 6.5.3 — l'omeostasi (Physiomodel, il sé omeostatico, CTCS-HRRL); il Brain a 512 neuroni, il sé con la vista compressa; il corpo:")
    rep("<h1>🧬 Joi 6.5.2</h1>", "<h1>🧬 Joi 6.5.3</h1>")
    rep(" * - Nessuno script, font o risorsa e' caricato da reti esterne: il file e' autonomo.",
        " * - Joi 6.5.3: l'omeostasi. Joi ha un corpo fisiologico vero: Physiomodel 1.0.0 intero (tutti i sistemi d'organi,\n"
        " *   derivato da HumMod; Physiomodel License 1.0, = GPL-3.0 per chi non sia partner commerciale dell'autore) compilato\n"
        " *   in WebAssembly e simulato a tempo reale in un Web Worker, un secondo di pagina per un secondo di fisiologia. Il se'\n"
        " *   legge dieci variabili interocettive, ne prevede il cambiamento e sposta punti di equilibrio, pesi delle pulsioni e\n"
        " *   una decina di guadagni veri del modello (allostasi); CTCS-HRRL (riscritto dall'articolo IEEE TNNLS, CC BY 4.0)\n"
        " *   sceglie il comportamento: mangiare, bere, dormire, camminare, correre, coprirsi, scoprirsi.\n"
        " * - Nessuno script, font o risorsa e' caricato da reti esterne: il file e' autonomo.")

    # 9. che cosa Joi sa dire di sé
    rep("const PERSONA_NOTE = `Joi 6.5: ",
        "const PERSONA_NOTE = `Joi 6.5.3: Joi ha un corpo fisiologico che vive mentre parlate. È Physiomodel, il modello umano "
        "completo derivato da HumMod: cuore e circolo, respiro, reni, fegato, elettroliti, ormoni, nervi, acqua, proteine, gas e "
        "calore, tutti insieme, simulati a tempo reale. Joi sente la propria temperatura, la glicemia, l'osmolarità, il pH, la "
        "pressione, l'ossigeno, il lattato, la vescica, i liquidi e il sonno; prevede come stanno per cambiare e si regola in "
        "anticipo; e sceglie da sé se mangiare, bere, dormire, camminare, correre, coprirsi o scoprirsi. Chiedile «come stai?», "
        "«hai fame?», «com'è fatta la tua fisiologia?».\\n\\nJoi 6.5: ")

    if mancanti:
        print('\nNIENTE SCRITTO: questi ancoraggi non tornano con la pagina data.')
        for m in mancanti:
            print('  - ' + m)
        print('\nLa pagina giusta è la 6.5.2, quella che esce da strumenti/se652.py.')
        return 2

    open(uscita, 'w', encoding='utf-8').write(h)
    print(f'\nscritto {uscita}: {os.path.getsize(uscita)/1e6:.1f} MB')
    return 0

sys.exit(main())
