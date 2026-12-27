#!/usr/bin/env python3
# Joi 6.9.2 — rifà la sola lettura «questa frase racconta un fatto di chi scrive?» (la testa «de» dei ricordi). La prima imparava da negativi sbagliati («I have 3 dogs» segnato come non-fatto in Multi-Session Chat)
# e da frasi lunghe: nella pagina non salvava quasi nulla. Qui: fatti brevi (persona di Multi-Session Chat) contro comandi, domande, frasi rivolte a Joi, sfoghi, stati di passaggio e battute senza «io». GPL-3.0.
# Uso: python3 racconta_addestra.py <dati> ricordi.npz uscita.npz      l'addestramento usa train, la soglia valid, la prova test (si apre una volta: riga «TEST» con l'opzione test)
import warnings; warnings.filterwarnings('ignore')
import numpy as np, json, sys, os, re, gzip, random, torch, time
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [QUI, os.path.join(QUI, '..', 'dati')]
from ricordi_addestra import vett; from frasi692 import F
D, IN, OUT = sys.argv[1].rstrip('/') + '/', sys.argv[2], sys.argv[3]; LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; IO = re.compile(r"\b(i|i'm|i've|i'd|im|ive|my|mine|we|our|me)\b", re.I); t0 = time.time(); torch.manual_seed(1); torch.set_num_threads(4)
# stati di passaggio: veri oggi, non da ricordare come fatti
OGGI = dict(it='sono stanco|ho fame|ho sonno|ho mal di testa|oggi sono triste|mi annoio|sto bene|sono a casa|sto mangiando|oggi ho litigato con mia sorella|ho freddo|sono in ritardo|mi sento uno schifo|non ho voglia di fare niente|oggi ho lavorato tanto|sono arrabbiato con il mio capo|vado a dormire|ho dormito male',
 en="i'm tired|i'm hungry|i'm sleepy|i have a headache|i'm sad today|i'm bored|i'm fine|i'm at home|i'm eating|i had a fight with my sister today|i'm cold|i'm late|i feel awful|i don't feel like doing anything|i worked a lot today|i'm angry with my boss|i'm going to bed|i slept badly",
 es='estoy cansado|tengo hambre|tengo sueño|me duele la cabeza|hoy estoy triste|me aburro|estoy bien|estoy en casa|estoy comiendo|hoy he discutido con mi hermana|tengo frío|llego tarde|me siento fatal|no tengo ganas de nada|hoy he trabajado mucho|estoy enfadado con mi jefe|me voy a dormir|he dormido mal',
 fr="je suis fatigué|j'ai faim|j'ai sommeil|j'ai mal à la tête|je suis triste aujourd'hui|je m'ennuie|je vais bien|je suis à la maison|je suis en train de manger|je me suis disputé avec ma sœur aujourd'hui|j'ai froid|je suis en retard|je me sens mal|je n'ai envie de rien|j'ai beaucoup travaillé aujourd'hui|je suis en colère contre mon chef|je vais dormir|j'ai mal dormi",
 de='ich bin müde|ich habe Hunger|ich bin schläfrig|ich habe Kopfschmerzen|heute bin ich traurig|mir ist langweilig|mir geht es gut|ich bin zu Hause|ich esse gerade|ich habe mich heute mit meiner Schwester gestritten|mir ist kalt|ich bin spät dran|ich fühle mich schrecklich|ich habe zu nichts Lust|ich habe heute viel gearbeitet|ich bin wütend auf meinen Chef|ich gehe schlafen|ich habe schlecht geschlafen',
 nl='ik ben moe|ik heb honger|ik heb slaap|ik heb hoofdpijn|ik ben vandaag verdrietig|ik verveel me|het gaat goed met me|ik ben thuis|ik ben aan het eten|ik heb vandaag ruzie gehad met mijn zus|ik heb het koud|ik ben te laat|ik voel me vreselijk|ik heb nergens zin in|ik heb vandaag veel gewerkt|ik ben boos op mijn baas|ik ga slapen|ik heb slecht geslapen',
 pt='estou cansado|estou com fome|estou com sono|estou com dor de cabeça|hoje estou triste|estou entediado|estou bem|estou em casa|estou comendo|hoje briguei com minha irmã|estou com frio|estou atrasado|me sinto péssimo|não tenho vontade de nada|hoje trabalhei muito|estou com raiva do meu chefe|vou dormir|dormi mal')
M = json.load(open(D + 'dati/en_msc.json')); spez = lambda t: [s.strip() for s in re.split(r'(?<=[.!?])\s+', t) if len(s.split()) > 2 or len(s) > 11]
def insieme(s, l, n):
    r = random.Random(f'{s}{l}'); tr = (lambda t: t) if l == 'en' else {**json.load(open(D + f'dati/tr_{l}.json')), **json.load(open(D + f'dati/fatti_{l}.json'))}.get
    f = [x for t in M[s]['fatti'] for x in spez(tr(t) or '')]; f = [x for x in f if not x.endswith('?')]; r.shuffle(f); c = [tr(a) for a, _ in M[s]['con']]; r.shuffle(c); sf = [tr(t) for t in M[s]['senza'] if not IO.search(t)]; r.shuffle(sf)
    ms = [json.loads(x)['text'] for x in gzip.open(f"/home/user/v691/massive/{dict(train='train', valid='validation', test='test')[s]}_{l}.json.gz", 'rt')]; r.shuffle(ms); S = json.load(open(D + f'sit_{l}.json')); al = [x['t'] for x in S if x['f'] in ('sfogo', 'conv', 'domande', 'hannah')]; r.shuffle(al); k = len(al) // 10; al = dict(train=al[2 * k:], valid=al[:k], test=al[k:2 * k])[s]
    fr = [x for c_, v in F.items() for x in v[l].split('|')]; r2 = random.Random(5); r2.shuffle(fr); k = len(fr) // 10; fr = dict(train=fr[2 * k:], valid=fr[:k], test=fr[k:2 * k])[s]; og = OGGI[l].split('|'); og = dict(train=og[:12], valid=og[12:15], test=og[15:])[s]
    return dict(fatti=f[:n], lunghe=c[:n // 4]), dict(comandi=ms[:n // 3], altro=al[:n // 3], a_joi=fr[:n // 3], battute=sf[:n // 3], oggi=og)
def vettori(s, n):
    X, y, g = [], [], []
    for l in LG:
        P, N = insieme(s, l, n)
        for e, G in ((1, P), (0, N)):
            for k, T in G.items(): T = [t for t in T if t]; X.append(vett(T)); y += [e] * len(T); g += [(l, k, t) for t in T]
    return np.concatenate(X), np.array(y), g
if __name__ == '__main__':
    R = dict(np.load(IN)); n = lambda X: torch.tensor((X - R['mu']) / R['sd'], dtype=torch.float32); X, y, g = vettori('train', 700); print(X.shape, y.mean().round(2), round(time.time() - t0), 's', flush=True); V, yv, gv = vettori('valid', 240)
    De = torch.nn.Linear(X.shape[1], 1); op = torch.optim.AdamW(De.parameters(), lr=2e-3, weight_decay=.3); X, Y = n(X), torch.tensor(y, dtype=torch.float32); peso = torch.tensor([6. if k == 'oggi' else 1. for _, k, _ in g])
    for e in range(14):
        for I in torch.randperm(len(X)).split(256): z = De(torch.nn.functional.dropout(X[I], .2))[:, 0]; L = (torch.nn.functional.binary_cross_entropy_with_logits(z, Y[I], reduction='none') * peso[I]).mean(); op.zero_grad(); L.backward(); op.step()
    def esito(nome, V, yv, gv):
        with torch.no_grad(): p = torch.sigmoid(De(n(V)))[:, 0].numpy()
        for s in (.5, .6, .7, .8): print(nome, s, {k: round(100 * np.mean([p[i] >= s for i in range(len(gv)) if gv[i][1] == k]), 1) for k in ('fatti', 'lunghe', 'comandi', 'altro', 'a_joi', 'battute', 'oggi')}, 'per lingua (fatti)', {l: round(100 * np.mean([p[i] >= s for i in range(len(gv)) if gv[i][0] == l and gv[i][1] == 'fatti'])) for l in LG})
        return p
    p = esito('valid', V, yv, gv); r = random.Random(2); print('a torto in valid (.6):', r.sample([gv[i] for i in range(len(gv)) if not yv[i] and p[i] >= .6], 25)); print('persi:', r.sample([gv[i] for i in range(len(gv)) if gv[i][1] == 'fatti' and p[i] < .6], 20))
    if 'test' in sys.argv[4:]: esito('TEST', *vettori('test', 400))
    R['de'], R['deb'] = De.weight.detach().numpy(), De.bias.detach().numpy(); np.savez_compressed(OUT, **R); print(round(time.time() - t0), 's')
