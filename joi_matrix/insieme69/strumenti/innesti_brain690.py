# Joi 6.9 — le righe del Brain che cambiano (attenzione, energia, salvataggio). Usate dalla pagina (pagina690.py) e dalle prove in Node. GPL-3.0.
import os
QUI = os.path.dirname(os.path.abspath(__file__)); rd = lambda f: open(os.path.join(QUI, '..', 'js', f), encoding='utf8').read()
BRAIN = [
 ("BRAIN651.scalaNorma = Math.sqrt(BRAIN651.d / BRAIN651.dRif);\nclass Brain {\n", "BRAIN651.scalaNorma = Math.sqrt(BRAIN651.d / BRAIN651.dRif);\n" + rd('corpo690.js') + "class Brain {\n"),
 ("    this.energy = 1.0;    // si consuma con l'attivita', si recupera nella quiete\n", "    this.energy = 1.0;    // si consuma con l'attivita', si recupera nella quiete\n    this.corpo690 = corpo690Nuovo();   // 6.9: ciò che è abituale per questo individuo, e l'ora dell'ultimo passo\n"),
 ("    const salience = Math.tanh(norm(context) + reward + 0.5 * predErrIn); // la sorpresa alza la salienza\n", "    const salience = salienza690(this, norm(context), reward, predErrIn);   // 6.9: la sorpresa alza la salienza, rispetto a ciò che è abituale (prima era sempre 1)\n"),
 ("    this.memory.write(sPrev, sNew, salience);\n", "    this.memory.write(sPrev, sNew, .5 + CORPO690.ricordi * (salience - .5));   // 6.9: quanto l'attenzione pesa sui ricordi: di più, il richiamo della frase di qualche turno fa peggiora (insieme69/LEGGIMI.md)\n"),
 ("    this.energy = clip(this.energy - 0.006 * activity + 0.006 * (1 - salience), 0, 1);\n", "    energia690(this, activity);   // 6.9: consumo in proporzione all'attività abituale, recupero con il riposo vero (prima scendeva a 0 e ci restava)\n"),
 ("identityAnchor: b.identityAnchor, continuity: b.continuity, normStat: b.normStat };\n}", "identityAnchor: b.identityAnchor, continuity: b.continuity, normStat: b.normStat, corpo690: b.corpo690 };\n}"),
]
def applica(t, I=BRAIN):
    for a, b in I:
        assert t.count(a) == 1, (t.count(a), a[:90]); t = t.replace(a, b)
    return t
if __name__ == '__main__':
    import sys; open(sys.argv[2], 'w').write(applica(open(sys.argv[1]).read()))
