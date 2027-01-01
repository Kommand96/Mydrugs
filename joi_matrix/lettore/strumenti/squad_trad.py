# SQuAD 2.0 (CC BY-SA 4.0): domande tradotte in locale, brani in inglese, per un lettore che capisca la domanda in sette lingue. GPL-3.0.  Uso: python3 squad_trad.py -> v659/squad_<L>.jsonl
import os, sys, json, random, pyarrow.parquet as pq
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(QUI, '..', '..', 'sft', 'strumenti'))
from traduci import Traduttore; from traduci_corpus import ritocca
V = os.environ.get('JOI_V659', '/home/user/v659'); g = random.Random(659); R = pq.read_table(os.path.join(V, 'squad2_train.parquet')).to_pylist(); g.shuffle(R)
si, no = [r for r in R if r['answers']['text']], [r for r in R if not r['answers']['text']]; n = 0
for L in ['it', 'es', 'fr', 'de', 'nl', 'pt', 'en']:
    k = 1 if L != 'en' else 2; X = si[n * 9000:(n + k) * 9000] + no[n * 2500:(n + k) * 2500]; n += k; p = os.path.join(V, f'squad_{L}.jsonl')
    if os.path.exists(p): continue
    q = [' '.join(r['question'].split()) for r in X]
    if L != 'en': o = sorted(range(len(q)), key=lambda i: len(q[i])); T = Traduttore(L, 3); t = T.traduci([q[i] for i in o]); q2 = [''] * len(q); [q2.__setitem__(i, ritocca(L, x)) for i, x in zip(o, t)]; q = q2
    with open(p + '.p', 'w') as f:
        for r, x in zip(X, q): a = r['answers']; f.write(json.dumps({'q': x, 'c': r['context'], 't': r['title'].replace('_', ' '), 'a': a['text'][:1], 's': [int(s) for s in a['answer_start'][:1]]}, ensure_ascii=False) + '\n')
    os.rename(p + '.p', p); print(L, len(X), X[0]['question'], '=>', q[0], flush=True)
