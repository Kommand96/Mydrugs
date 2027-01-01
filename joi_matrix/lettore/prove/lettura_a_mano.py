#!/usr/bin/env python3
"""Lettura a mano delle risposte alle domande cieche, senza sapere la versione. GPL-3.0.
python3 lettura_a_mano.py prepara <uscita 6.5.8> <uscita 6.5.9> <foglio.json>     mescola; le risposte uguali nelle due versioni compaiono una volta sola
python3 lettura_a_mano.py mostra <foglio.json> <da> <a>                            domanda e risposta, senza versione né esito automatico
python3 lettura_a_mano.py conta <foglio.json> <voti.txt>                           voti: una riga per risposta, «numero g|p|s»: giusta, parziale (sull'argomento ma non risponde del tutto), sbagliata o nessuna risposta"""
import sys, json, random, collections, os, re
CIE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cieche.json')))
def prepara(a, b, f):
    A, B = [{r['k']: r for r in json.load(open(x))['R']} for x in (a, b)]; o = {}
    for v, D in (('6.5.8', A), ('6.5.9', B)):
        for k, r in D.items(): o.setdefault((k, r['testo']), dict(k=k, L=r['L'], q=r['q'], tipo=CIE[int(re.match(r'\d+', k.split('#')[1]).group())]['tipo'], testo=r['testo'], v={}))['v'][v] = [r['ok'], r['livello']]
    o = list(o.values()); random.Random(1).shuffle(o); json.dump(o, open(f, 'w'), ensure_ascii=False); print(len(o), 'risposte diverse da leggere')
def mostra(f, da, a):
    for i, r in list(enumerate(json.load(open(f))))[int(da):int(a)]: print(f"{i} [{r['L']}] {r['q']}\n    {r['testo'][:420]}")
def conta(f, voti):
    F = json.load(open(f)); V = dict(l.split()[:2] for l in open(voti) if l.strip()); V = {int(k): v for k, v in V.items()}; assert len(V) == len(F), (len(V), len(F)); T = collections.defaultdict(collections.Counter)
    for i, r in enumerate(F):
        for v, (ok, liv) in r['v'].items():
            for g in ('tutte', 'tipo ' + str(r['tipo']), r['L']): T[v, g][V[i]] += 1; T[v, g]['auto'] += ok; T[v, g]['auto sì, io no'] += ok and V[i] == 's'; T[v, g]['auto no, io sì'] += (not ok) and V[i] == 'g'
    for k in sorted(T, key=lambda x: (x[1] != 'tutte', x[1], x[0])): print(k, dict(T[k]))
{'prepara': prepara, 'mostra': mostra, 'conta': conta}[sys.argv[1]](*sys.argv[2:])
