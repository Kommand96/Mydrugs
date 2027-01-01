# Joi 6.8 — CANARD, parte di prova (domande vere di persone su voci di Wikipedia, in inglese) nel formato di prove/cieca.js: si misura solo se la domanda completata nomina la cosa giusta. GPL-3.0.
# La cosa giusta è quella che la riscrittura umana nomina e la domanda no, riconosciuta dal collegatore di Joi (canard.js). Uso: python3 canard_cieca.py test.jsonl cartella
import sys, json, subprocess, os
QUI = os.path.dirname(os.path.abspath(__file__)); IN, U = sys.argv[1:3]; r = subprocess.run(['node', os.path.join(QUI, 'canard.js'), IN, f'{U}/canard_conv.json', '100000', '-1'], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-500:]; print(r.stdout.split('\n')[0]); O = []
for c in json.load(open(f'{U}/canard_conv.json')):
    T = []
    for i, q in enumerate(c['questions']):
        if i and q['entities']: O.append(dict(id=f"{c['conv_id']}-{i}@canard", L='en', q=q['question'], testi=[], numeri=[], gruppo='intera' if q['question'].strip().lower() == q['completed'].strip().lower() else 'canard', T=list(T), c=q['completed'], ent=[e['id'] for e in q['entities']]))
        T.append(dict(q=q['question'], a=q['answer_text']))
json.dump(O, open(f'{U}/canard.json', 'w'), ensure_ascii=False); print(len(O), 'domande,', sum(x['gruppo'] == 'canard' for x in O), 'di seguito')
