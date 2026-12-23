# Secondo vaglio della banca di risposte, dopo la lettura di un campione casuale di 100 (circa una su dieci aveva un difetto). Lavora sugli originali, prima della traduzione. GPL-3.0.
# Uso: python3 scarti.py   -> vere/scarti.json {L: [posizioni in persone_<L>.jsonl]}
import os, re, json, gzip, collections, random
import persone as P
V = P.V; I = re.I
CHIARIRE = re.compile(r"rephrase|clarif|more (?:information|details|context|specific)|please (?:provide|specify)|can you (?:specify|tell me|be more)|do you mean|i(?:'m| am) (?:sorry|not sure|unable|an? )|i (?:don't|do not|can't|cannot) (?:know|understand|have|answer|provide)|last update|as of my|my knowledge|training data|más (?:información|detalles|contexto)|podrías|lo siento|no (?:puedo|entiendo|tengo)|última actualización|más específic|désolé|je ne (?:peux|sais|comprends)|plus de (?:détails|précisions|contexte)|leider|entschuldig|ich (?:kann|weiß|habe) (?:nicht|keine)|genauer|mehr (?:informationen|details)|het spijt|helaas|ik (?:kan|weet) niet|meer (?:informatie|details)|desculp|sinto muito|não (?:posso|sei|entend|tenho)|mais (?:informações|detalhes|contexto)|mi dispiace|non (?:posso|so|capisco|ho)\b|più (?:informazioni|dettagli|contesto)", I)
PERSONALE = re.compile(r"\b(?:my (?:life|favou?rite|name|family|wife|husband|go-to|own)|i (?:would|love|like|think|prefer|was|have|recommend|am)\b|mi (?:vida|favorit|nombre|familia)|mia vita|mio preferit|ma vie|mon préféré|mein(?:e|em|er)? (?:leben|lieblings)|mijn (?:leven|favoriete)|minha vida|meu (?:favorito|nome))", I)
SALUTE = re.compile(r"depress|anxi|ansi[ae]|angst|therap|terap|thérap|symptom|sintom|symptôm|disease|enfermedad|malatt|maladie|krankheit|ziekte|doença|cancer|cáncer|cancro|krebs|kanker|câncer|diabet|pregnan|embaraz|gravid|enceinte|schwanger|zwanger|\bpain|dolor|\bdor\b|douleur|schmerz|pijn|vaccin|vacun|impf|vitamin|diet|dieta|régime|abnehm|afvallen|lose weight|weight loss|supplement|headache|fever|fiebre|febbre|fièvre|fieber|koorts|febre|insomn|surg|cirug|chirurg|stoma|infect|allerg|alerg|poison|toxic|tóxic|velen|gift|alcohol|vape|smok|fumar|\bblood|sangre|sangue|blut|bloed|health|salud|santé|gesund|gezond|saúde|\bsalute\b|medic|médic|doctor|\barzt|treat(?:ment|ing)|baby|bebé|bébé|toddler|narcis|invest|\btax|impuesto|steuer|belasting|imposto|lawyer|legal|abogad|avocat|anwalt|advocaat|advogad", I)
def pulita(r): return re.sub(r'\s+', ' ', re.sub(r'\*\*|__|^#+\s*', '', r, flags=re.M)).strip()
def originali():
    import pyarrow.parquet as pq; O = collections.defaultdict(dict)
    def metti(L, q, r):
        q = P.INVOLUCRO.sub('', re.sub(r'\s+', ' ', q).strip()).strip(' "“”'); O[L].setdefault(q[:1].upper() + q[1:], []).append(pulita(r))
    for x in pq.read_table(os.path.join(V, 'aya', 'train.parquet')).to_pylist():
        if x['language'] in P.AYA: metti(P.AYA[x['language']], x['inputs'], x['targets'])
    for l in gzip.open(os.path.join(V, 'oasst2', 'ready.jsonl.gz')):
        p = json.loads(l)['prompt']; L = p['lang'][:2]
        for r in p.get('replies') or []:
            if L in P.LG and r['role'] == 'assistant': metti(L, p['text'], r['text'])
    return O
def motivo(d, orig):
    q, r = d['q'], d['r']; vicino = [len(o) for o in orig if r[5:35] in o]; n = min(vicino) if vicino else 0
    if len(r) < 200 and n > 2.2 * len(r): return 'tronca'          # il taglio ha lasciato solo la premessa
    if CHIARIRE.search(r[:260]): return 'non risponde'
    if PERSONALE.search(r[:200]) or PERSONALE.search(q): return 'personale'
    if SALUTE.search(q): return 'salute, legge, denaro'
if __name__ == '__main__':
    O = originali(); D = {L: [json.loads(l) for l in open(os.path.join(V, f'persone0_{L}.jsonl'))] for L in P.LG}; M = {L: [motivo(d, O[L].get(d['q'], [])) for d in D[L]] for L in P.LG}; g = random.Random(5); S = {}
    for L in P.LG:
        print(L, len(D[L]), dict(collections.Counter(M[L])))
        n = len(D[L]); S[L] = [i for i, m in enumerate(M[L]) if m] + ([n + i for i, m in enumerate(M['en']) if m] if L != 'en' else [])
        assert sum(1 for _ in open(os.path.join(V, f'persone_{L}.jsonl' if L != 'en' else 'persone0_en.jsonl'))) == n + (len(D['en']) if L != 'en' else 0), L
    for k in ('tronca', 'non risponde', 'personale', 'salute, legge, denaro'):
        c = [d for d, m in zip(D['en'], M['en']) if m == k]; print('==', k)
        for d in g.sample(c, min(6, len(c))): print('  ', d['q'][:90], '=>', d['r'][:130])
    json.dump(S, open(os.path.join(V, 'scarti.json'), 'w'))
