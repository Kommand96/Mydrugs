# Joi MATRIX — forma del corpo da MakeHuman/MPFB2 (asset CC0): base mesh, modificatori macro,
# tratti scelti per Joi, simmetria esatta. Unità della base mesh: decimetri, y in alto.
import os, gzip, json
import numpy as np

_CACHE = {}

# Estetica attuale, ma sana: fisico atletico e tonico (muscolatura 0,7 sulla scala MakeHuman),
# peso un po' sotto la media senza magrezza (0,35), statura sopra la media (circa 1,68 m),
# proporzioni "ideali" di MakeHuman, etnia mista (1/3 ciascuna, i valori predefiniti).
# Le combinazioni seguono l'interpolazione dei modificatori macro di MakeHuman.
MUSCOLI = {'averagemuscle': 0.6, 'maxmuscle': 0.4}
PESO = {'minweight': 0.3, 'averageweight': 0.7}

# Tratti richiesti: viso simmetrico e proporzionato; occhi grandi ed espressivi; sopracciglia
# arcuate; zigomi alti e guance piene ma definite; naso piccolo e un po' all'insù; labbra piene
# e definite; mandibola definita e mento armonioso; seno e glutei medio-grandi.
# Pesi di partenza: scelte estetiche (tipo «ipotesi»). Quelli in viso_joi.json, se c'è, sono
# stati cercati da ottimizza_viso.py verso i canoni dichiarati e li sostituiscono.
VISO = {
    # occhi più grandi e rima palpebrale più aperta, canto esterno appena alto
    'eyes/eye-scale-incr': 0.30, 'eyes/eye-height2-incr': 0.25, 'eyes/eye-corner2-up': 0.15,
    # sopracciglia arcuate
    'eyebrows/eyebrows-angle-up': 0.35,
    # zigomi alti, guance piene ma definite
    'cheek/cheek-bones-incr': 0.55, 'cheek/cheek-volume-incr': 0.20, 'cheek/cheek-inner-decr': 0.20,
    'head/head-fat-decr': 0.20, 'head/head-oval': 0.30,
    # naso proporzionato, un po' piccolo e all'insù
    'nose/nose-scale-horiz-decr': 0.25, 'nose/nose-scale-vert-decr': 0.15, 'nose/nose-point-width-decr': 0.30,
    'nose/nose-point-up': 0.35, 'nose/nose-nostrils-width-decr': 0.15,
    # labbra piene e definite
    'mouth/mouth-upperlip-volume-incr': 0.40, 'mouth/mouth-lowerlip-volume-incr': 0.35,
    'mouth/mouth-cupidsbow-incr': 0.35,
    # mandibola definita e mento armonioso
    'chin/chin-bones-incr': 0.25, 'chin/chin-width-decr': 0.20, 'chin/chin-prominent-incr': 0.15,
    'chin/chin-height-decr': 0.10,
    # collo sottile; glutei medio-grandi
    'neck/neck-scale-horiz-decr': 0.15, 'buttocks/buttocks-volume-incr': 0.35,
}
# seno medio-grande: coppa 0,8 sulla scala MakeHuman (0,5 = media), tonicità 0,6
COPPA, TONO = 0.80, 0.60


def carica(data):
    V, VT, F = [], [], []
    gruppo = None
    for riga in open(os.path.join(data, '3dobjs/base.obj')):
        if riga.startswith('v '):
            V.append([float(x) for x in riga.split()[1:4]])
        elif riga.startswith('vt '):
            VT.append([float(x) for x in riga.split()[1:3]])
        elif riga.startswith('g '):
            gruppo = riga.split(None, 1)[1].strip()
        elif riga.startswith('f '):
            F.append((gruppo, [tuple(int(p) - 1 for p in t.split('/')[:2]) for t in riga.split()[1:]]))
    return np.array(V), np.array(VT), F


def esiste(data, nome):
    return os.path.exists(os.path.join(data, 'targets', nome + '.target.gz'))


def delta(data, nome):
    """bersaglio MakeHuman come (indici, spostamenti), in memoria dopo la prima lettura."""
    if nome not in _CACHE:
        idx, d = [], []
        with gzip.open(os.path.join(data, 'targets', nome + '.target.gz'), 'rt') as f:
            for riga in f:
                if riga.startswith('#') or not riga.strip():
                    continue
                i, dx, dy, dz = riga.split()
                idx.append(int(i)); d.append((float(dx), float(dy), float(dz)))
        _CACHE[nome] = (np.array(idx, int), np.array(d, float).reshape(-1, 3))
    return _CACHE[nome]


def bersaglio(V, data, nome, peso):
    if peso == 0:
        return
    i, d = delta(data, nome)
    np.add.at(V, i, peso * d)


def bersagli_viso(data, nome, peso):
    """un tratto del viso: se esiste la coppia l-/r-, si applica a entrambi i lati;
    un peso negativo usa il bersaglio opposto (incr <-> decr, up <-> down)."""
    if peso < 0:
        for a, b in (('-incr', '-decr'), ('-decr', '-incr'), ('-up', '-down'), ('-down', '-up'),
                     ('-in', '-out'), ('-out', '-in')):
            if nome.endswith(a):
                nome = nome[:-len(a)] + b
                break
        peso = -peso
    cartella, base = nome.split('/')
    lati = [f'{cartella}/{l}-{base}' for l in 'lr']
    if all(esiste(data, n) for n in lati):
        return [(n, peso) for n in lati]
    if esiste(data, nome):
        return [(nome, peso)]
    raise FileNotFoundError(nome)


def macro(V, data):
    for mu, a in MUSCOLI.items():
        for pe, b in PESO.items():
            bersaglio(V, data, f'macrodetails/universal-female-young-{mu}-{pe}', a * b)
            if esiste(data, f'macrodetails/height/female-young-{mu}-{pe}-maxheight'):
                bersaglio(V, data, f'macrodetails/height/female-young-{mu}-{pe}-maxheight', 0.125 * a * b)
            if esiste(data, f'macrodetails/proportions/female-young-{mu}-{pe}-idealproportions'):
                bersaglio(V, data, f'macrodetails/proportions/female-young-{mu}-{pe}-idealproportions', a * b)
    for etnia in ('african', 'asian', 'caucasian'):
        bersaglio(V, data, f'macrodetails/{etnia}-female-young', 1 / 3)


def seno(V, data, coppa=COPPA, tono=TONO):
    """stessa interpolazione dei modificatori macro (averagecup-averagefirmness è la forma base)."""
    c_max = (coppa - 0.5) * 2; t_max = (tono - 0.5) * 2
    for mu, a in MUSCOLI.items():
        for pe, b in PESO.items():
            for cup, wc in (('averagecup', 1 - c_max), ('maxcup', c_max)):
                for fi, wf in (('averagefirmness', 1 - t_max), ('maxfirmness', t_max)):
                    nome = f'breast/female-young-{mu}-{pe}-{cup}-{fi}'
                    if esiste(data, nome) and wc * wf > 0:
                        bersaglio(V, data, nome, a * b * wc * wf)
    bersaglio(V, data, 'breast/breast-point-decr', 0.5)          # punta attenuata sotto il top


def specchio(data):
    S = np.arange(19158)
    for riga in open(os.path.join(data, 'mesh_metadata/hm08.mirror')):
        i, j, _ = riga.split()
        S[int(i)] = int(j)
    return S


def simmetrizza(V, data):
    """ogni vertice diventa la media con il simmetrico del suo speculare (hm08.mirror).
    Restituisce l'asimmetria media prima e dopo, in mm."""
    S = specchio(data); X = np.array([-1.0, 1.0, 1.0])
    prima = float(np.linalg.norm(V - V[S] * X, axis=1).mean() * 100)
    V[:] = (V + V[S] * X) / 2
    dopo = float(np.linalg.norm(V - V[S] * X, axis=1).mean() * 100)
    return prima, dopo


def pesi_viso(cartella=None):
    w = dict(VISO)
    f = os.path.join(cartella or os.path.dirname(os.path.abspath(__file__)), 'viso_joi.json')
    if os.path.exists(f):
        w.update(json.load(open(f))['pesi'])
    return w


def forma(data, pesi=None, base=None):
    """base: (V, VT, F) già caricati e con i macro applicati (per ottimizza_viso.py)."""
    if base is None:
        V, VT, F = carica(data)
        macro(V, data)
    else:
        V, VT, F = base[0].copy(), base[1], base[2]
    for nome, peso in (pesi if pesi is not None else pesi_viso()).items():
        for n, p in bersagli_viso(data, nome, peso):
            bersaglio(V, data, n, p)
    seno(V, data)
    asim = simmetrizza(V, data)
    return V, VT, F, asim


def converti(P):
    """decimetri, y in alto -> metri, z in alto (davanti = -y)."""
    P = np.asarray(P) * 0.1
    return np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1)
