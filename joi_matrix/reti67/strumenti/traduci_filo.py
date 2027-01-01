# Joi 6.7: traduce ConvMix (domande, versioni complete, risposte) nelle altre sei lingue con i modelli OPUS-MT locali. I nomi propri restano: si traducono con un segnaposto? No: con il nome dentro, come farebbe chi scrive. GPL-3.0.
# Uso: python3 traduci_filo.py convmix.json lingua uscita.json
import sys, json, re, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'sft', 'strumenti')); from traduci import Traduttore
IN, L, OUT = sys.argv[1:]; d = json.load(open(IN)); T = Traduttore(L, threads=int(os.environ.get('FILI', 1)))
def pronta(q):   # «author?» → «Author?»; il traduttore vuole una frase con maiuscola e punto interrogativo
    q = q.strip().encode().decode('unicode_escape', 'ignore') if re.search(r'\\u[0-9A-Fa-f]{4}', q) else q.strip(); q = q[:1].upper() + q[1:]; return q if re.search(r'[?？.!]$', q) else q + '?'
F = []; 
for c in d:
    for q in c['questions']: F += [pronta(q['question']), pronta(q.get('completed') or q['question'])]
U = sorted(set(F), key=len); R = dict(zip(U, T.traduci(U, batch=64)))
for c in d:
    for q in c['questions']: q['question_en'] = q['question']; a, b = pronta(q['question']), pronta(q.get('completed') or q['question']); q['question'] = R[a]; q['completed'] = R[b]
json.dump(d, open(OUT, 'w'), ensure_ascii=False); print(L, len(U), 'frasi')
