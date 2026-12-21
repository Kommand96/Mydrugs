# Secondo blocco da tradurre nelle 6 lingue: un sottoinsieme fisso (seme 6553) delle conversazioni inglesi aggiuntive,
# tutte della parte 'train' (nessuna fuga verso validazione/test). Uscita: conversazioni_extra_tradotte.jsonl
import json, os, random, collections
H = os.environ.get('JOI_HANNAH', '/home/user/hannah'); SFT = os.path.join(H, 'sft')
QUOTA = {'persona_chat': 2000, 'soda': 4000, 'chronicles': 2500, 'prosocial': 3000}
conv = [json.loads(l) for l in open(os.path.join(SFT, 'conversazioni_extra_en.jsonl'))]
random.Random(6553).shuffle(conv)
n = collections.Counter(); out = open(os.path.join(SFT, 'conversazioni_extra_tradotte.jsonl'), 'w'); frasi = set()
for c in conv:
    if n[c['fonte']] < QUOTA[c['fonte']]:
        n[c['fonte']] += 1; out.write(json.dumps(c, ensure_ascii=False) + '\n'); frasi.update(t for _, t in c['turni'])
out.close(); print(dict(n), 'frasi uniche', len(frasi))
