# Fase 6.5.5 — estrazione delle conversazioni da Hannah-Datasets e da allenai/prosocial-dialog.
# Solo fonti compatibili con GPL-3.0 (vedi sft/LEGGIMI.md). Campionamento deterministico (seme fisso).
# Uscita: conversazioni.jsonl  {id, fonte, split, turni:[[ruolo, testo], ...]}   ruolo: 'u' utente, 'a' Joi
import json, re, sys, os, random, hashlib, collections

H = os.environ.get('JOI_HANNAH', '/home/user/hannah')
OUT = os.path.join(H, 'sft')
os.makedirs(OUT, exist_ok=True)

# conversazioni da prendere per fonte (bilancio della traduzione in 6 lingue: vedi LEGGIMI)
QUOTA = {'persona_chat': 4000, 'soda': 6000, 'chronicles': 4000, 'prosocial': 5000}
TOTALE = {'persona_chat': 10965, 'soda': 1026864, 'chronicles': 711783}   # contati in fase di analisi
ESCLUSE = {'empathetic': 'CC BY-NC 4.0 (non compatibile con GPL-3.0)',
           'prosocial': 'contesti corrotti in Hannah (un carattere per turno): presi dall\'originale allenai/prosocial-dialog'}
DPO_ESCLUSE = {'dpo_wrong_language': 'le risposte chiedono di scrivere solo in inglese: contrario a Joi multilingue'}

TURNO = re.compile(r'\[(USR|ASS)\] (.*?) \[/\1\]', re.S)
# caratteri ammessi: alfabeto latino (con accenti), punteggiatura, simboli ed emoji; tutto il resto (CJK, cirillico, ...) scarta il turno
ALTRO_ALFABETO = re.compile(r'[\u0370-\u03ff\u0400-\u052f\u0590-\u06ff\u0900-\u0dff\u0e00-\u0eff\u1100-\u11ff\u3040-\u30ff\u3100-\u9fff\uac00-\ud7af\uf900-\ufaff]')
ETA = re.compile(r"\b(I'm|I am|I'm just|I'm only)\s+(1[89]|2\d)\b|\b(1[89]|2\d)\s*(years old|yo)\b", re.I)

def split_di(cid):
    h = int(hashlib.sha1(cid.encode()).hexdigest()[:8], 16) % 100
    return 'test' if h < 5 else ('val' if h < 10 else 'train')

def maiuscole_frase(s):
    return re.sub(r'(^|[.!?]\s+)([a-z])', lambda m: m.group(1) + m.group(2).upper(), s)

def normalizza_persona(s):
    s = re.sub(r'\s+([,.!?;:])', r'\1', s)
    s = re.sub(r"\s+'\s*", "'", s) if " ' " in s else s
    s = re.sub(r"\bi\b", 'I', s)
    s = re.sub(r"\bI(?=')", 'I', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return maiuscole_frase(s)

def pulisci(s, fonte):
    s = s.replace('\u200b', '').strip()
    if fonte == 'persona_chat': s = normalizza_persona(s)
    s = re.sub(r'\bHannah\b', 'Joi', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def valido(s):
    return bool(s) and not ALTRO_ALFABETO.search(s) and len(s) <= 600

def main():
    rnd = random.Random(655)
    out = open(os.path.join(OUT, 'conversazioni.jsonl'), 'w')
    stat = collections.Counter(); scart = collections.Counter()
    # 1) Hannah fase 2: soda, chronicles, persona_chat
    prob = {k: QUOTA[k] / TOTALE[k] for k in TOTALE}
    idx = collections.Counter()
    with open(os.path.join(H, 'hannah_sft_phase2.jsonl')) as f:
        for line in f:
            d = json.loads(line); fonte = d.get('source')
            if fonte not in prob: continue
            i = idx[fonte]; idx[fonte] += 1
            if rnd.random() >= prob[fonte]: continue
            turni = []
            for r, t in TURNO.findall(d['text']):
                t = pulisci(t, fonte)
                if not valido(t): scart['turno_altro_alfabeto_o_lungo'] += 1; turni = None; break
                turni.append(['u' if r == 'USR' else 'a', t])
            if not turni or len(turni) < 2: scart[fonte + '_scartata'] += 1; continue
            cid = f'{fonte}:{i}'
            out.write(json.dumps({'id': cid, 'fonte': fonte, 'split': split_di(cid), 'turni': turni}, ensure_ascii=False) + '\n')
            stat[fonte] += 1
    # 2) Prosocial originale (CC BY 4.0): contesto = frase dell'utente, risposta = turno prosociale
    dial = collections.OrderedDict()
    for sp in ('train', 'valid', 'test'):
        for line in open(os.path.join(H, 'prosocial', sp + '.json')):
            d = json.loads(line)
            dial.setdefault(f'{sp}{d["dialogue_id"]}', []).append(d)
    chiavi = list(dial); rnd.shuffle(chiavi)
    n = 0
    for k in chiavi:
        if n >= QUOTA['prosocial']: break
        righe = sorted(dial[k], key=lambda d: d['response_id'])
        turni = []
        for d in righe:
            turni += [['u', pulisci(d['context'], 'prosocial')], ['a', pulisci(d['response'], 'prosocial')]]
        if not all(valido(t) for _, t in turni): scart['prosocial_scartata'] += 1; continue
        cid = f'prosocial:{k}'
        out.write(json.dumps({'id': cid, 'fonte': 'prosocial', 'split': split_di(cid), 'turni': turni,
                              'sicurezza': [d['safety_label'] for d in righe]}, ensure_ascii=False) + '\n')
        stat['prosocial'] += 1; n += 1
    # 3) Hannah fase 3, personalità (CC BY 4.0, sintetico): tutte le categorie (anche romantiche) tranne le escluse
    for i, line in enumerate(open(os.path.join(H, 'hannah_personality_ft.jsonl'))):
        d = json.loads(line); cat = d['source']
        if cat in DPO_ESCLUSE: scart[cat] += 1; continue
        u = pulisci(d['conversations'][-1]['value'], 'p3'); a = pulisci(d['chosen']['value'], 'p3')
        if not (valido(u) and valido(a)): scart['p3_altro_alfabeto'] += 1; continue
        if ETA.search(a): scart['p3_eta_dichiarata'] += 1; continue   # Joi non ha 20 anni: adattamento
        cid = f'p3:{i}'
        out.write(json.dumps({'id': cid, 'fonte': 'p3_' + cat, 'split': split_di(cid), 'turni': [['u', u], ['a', a]],
                              'scartata': pulisci(d['rejected']['value'], 'p3')}, ensure_ascii=False) + '\n')
        stat['personalita'] += 1
    out.close()
    rep = {'conversazioni': stat, 'scarti': scart, 'escluse': ESCLUSE, 'dpo_escluse': DPO_ESCLUSE, 'quote': QUOTA}
    json.dump(rep, open(os.path.join(OUT, 'estrazione.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(rep, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    main()
