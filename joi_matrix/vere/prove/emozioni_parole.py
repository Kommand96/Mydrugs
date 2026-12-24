# V4, termine di confronto: un elenco di parole scritto a mano per emozione (inglese), portato nelle altre lingue con OPUS-MT parola per parola. F1 media sulle 28 classi della prova. Uso: python3 emozioni_parole.py
import os, sys, json
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(QUI, '..', 'strumenti'), os.path.join(QUI, '..', '..', 'sft', 'strumenti')]
from emozioni_dati import CLASSI, G; from caratteristiche import gettoni; from traduci import Traduttore
P = {'admiration': 'amazing great awesome beautiful excellent brilliant impressive talented', 'amusement': 'lol haha funny hilarious laughing joke', 'anger': 'angry furious hate rage fuck bastard', 'annoyance': 'annoying annoyed irritating stupid ridiculous', 'approval': 'agree right yes correct exactly true', 'caring': 'careful hope safe care support help', 'confusion': 'confused confusing unclear puzzled', 'curiosity': 'curious wonder interested', 'desire': 'want wish desire crave', 'disappointment': 'disappointed disappointing unfortunately letdown', 'disapproval': 'disagree wrong no not', 'disgust': 'disgusting gross disgusted nasty', 'embarrassment': 'embarrassing embarrassed awkward ashamed', 'excitement': 'excited exciting thrilled wow', 'fear': 'afraid scared fear terrifying scary', 'gratitude': 'thanks thank grateful appreciate', 'grief': 'died death mourning grief', 'joy': 'happy joy glad delighted enjoy', 'love': 'love loved adore', 'nervousness': 'nervous anxious worried anxiety', 'optimism': 'hopefully optimistic hope', 'pride': 'proud pride', 'realization': 'realized realize realised', 'relief': 'relieved relief finally', 'remorse': 'sorry regret apologize guilty', 'sadness': 'sad crying sadness depressing unhappy', 'surprise': 'surprised surprising unexpected shocked'}
r = {}
for L in ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']:
    f = os.path.join(G, L + '.jsonl'); T = None if L == 'en' else Traduttore(L, 2); W = {}
    for c, p in P.items():
        x = p.split(); y = x if T is None else T.traduci(x); W[c] = {w for t in y for w in gettoni(t) if len(w) > 1}
    tp, fp, fn = np.zeros((3, len(CLASSI)))
    for l in open(f):
        d = json.loads(l)
        if d['p'] != 'test': continue
        g = set(gettoni(d['t'])); s = {c for c in W if g & W[c]} or {'neutral'}; v = {CLASSI[e] for e in d['e']}
        for i, c in enumerate(CLASSI): tp[i] += c in s and c in v; fp[i] += c in s and c not in v; fn[i] += c in v and c not in s
    r[L] = float((2 * tp / np.maximum(2 * tp + fp + fn, 1)).mean()); print(L, round(r[L], 3), flush=True)
json.dump(r, open(os.path.join(QUI, '..', 'risultati', 'emozioni_parole.json'), 'w'))
