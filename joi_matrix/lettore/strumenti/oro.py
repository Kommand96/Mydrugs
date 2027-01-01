# Risposte giuste delle domande di addestramento e validazione (mai della prova), con le forme inglesi per riconoscerle nei brani. GPL-3.0.  Uso: python3 oro.py -> v659/oro.pkl
import os, sys, json, gzip, pickle
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
from dati_lettore import alias; from legami import V, W
if __name__ == '__main__':
    MK, MI = {}, {}
    for l in gzip.open('/home/user/vere/mkqa/mkqa.jsonl.gz'): x = json.loads(l); MK[f"mk{x['example_id']}"] = x['answers']['en']
    for s in ('train', 'dev'):
        for x in json.load(open(f'/home/user/vere/mintaka/{s}.json')): MI['mi' + x['id']] = x['answer']['mention']
    n = pickle.load(open(os.path.join(W, 'nomi_en.pkl'), 'rb')); O = {}
    for l in open('/home/user/vere/legate.jsonl'):
        d = json.loads(l)
        if d['p'] == 'test': continue
        a, w = alias(d, MK, MI, n['lab'], n['k'])
        if a or w: O[d['id']] = {'p': d['p'], 'f': d['f'], 'q': d['q'], 'a': a, 'w': w, 'e': {int(y[1:]) for t, y in d['ris'] if t == 'entity' and y}, 'ris': d['ris']}
    pickle.dump(O, open(os.path.join(V, 'oro.pkl'), 'wb'), 4); print(len(O))
