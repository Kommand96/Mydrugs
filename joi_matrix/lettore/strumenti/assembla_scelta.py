# Mette insieme i pesi della scelta che la pagina carica (scelta.json): la rete della scelta con le sue soglie, il segno della domanda in due passi, la fiducia dei fatti. GPL-3.0.
# Uso: python3 assembla_scelta.py <scelta di partenza.json.gz> <composta.json> <fiducia dei fatti.json> <soglia dei fatti sicuri> <uscita: scelta.json.gz>
import sys, json, gzip, hashlib
da, composta, fatti, soglia, dove = sys.argv[1:6]; S = json.load(gzip.open(da)); S['composta'] = json.load(open(composta)); S['fatti'] = json.load(open(fatti)); S['sicuraFatti'] = float(soglia)
assert len(S['fatti']['w']) == len(S['fatti']['nomi']) and set(S['composta']) == {'w', 'b'}
b = json.dumps(S, ensure_ascii=False, separators=(',', ':')).encode()
with open(dove, 'wb') as f, gzip.GzipFile(fileobj=f, mode='wb', mtime=0, filename='') as z: z.write(b)
print(dove, len(b), 'byte, sha256 del contenuto', hashlib.sha256(b).hexdigest(), '| sicura', S['sicura'], 'sicuraFatti', S['sicuraFatti'], 'tace', S['tace'], '| tipi', len(S['fatti'].get('tipi', {})))
