# Joi MATRIX — superficie del corpo (pelle) da MakeHuman/MPFB2 (asset CC0).
# Uso: python costruisci_pelle.py MPFB_DATA_DIR OUT_DIR
# Produce:
#   pelle_joi.obj / .mtl  corpo femminile adulto, metri, z in alto, un vt per ogni v
#   pelle_joi.png         texture dipinta per regioni (pelle, abbigliamento sportivo,
#                         labbra, iridi, capelli raccolti)
#   giunti_pelle.json     centri articolari della mesh e indice originale di ogni vertice
import sys, os, gzip, json
import numpy as np
from PIL import Image

DATA, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)

# --- 1. base mesh ------------------------------------------------------------
V, VT, F = [], [], []
gruppo = None
for riga in open(os.path.join(DATA, '3dobjs/base.obj')):
    if riga.startswith('v '):
        V.append([float(x) for x in riga.split()[1:4]])
    elif riga.startswith('vt '):
        VT.append([float(x) for x in riga.split()[1:3]])
    elif riga.startswith('g '):
        gruppo = riga.split(None, 1)[1].strip()
    elif riga.startswith('f '):
        idx = []
        for t in riga.split()[1:]:
            p = t.split('/')
            idx.append((int(p[0]) - 1, int(p[1]) - 1))
        F.append((gruppo, idx))
V = np.array(V); VT = np.array(VT)

# --- 2. modificatori "macro" di MakeHuman ------------------------------------
# Donna adulta giovane (25 anni), muscolatura e peso medi, etnia mista (1/3 ciascuna,
# i valori predefiniti di MakeHuman). Nessun bersaglio dei genitali.
def bersaglio(nome, peso):
    with gzip.open(os.path.join(DATA, 'targets', nome + '.target.gz'), 'rt') as f:
        for riga in f:
            if riga.startswith('#') or not riga.strip():
                continue
            i, dx, dy, dz = riga.split()
            V[int(i)] += peso * np.array([float(dx), float(dy), float(dz)])

def esiste(nome):
    return os.path.exists(os.path.join(DATA, 'targets', nome + '.target.gz'))

# Estetica attuale, ma sana: fisico atletico e tonico (muscolatura 0,7 sulla scala
# MakeHuman), peso un po' sotto la media senza magrezza (0,35), statura sopra la media
# (circa 1,68 m), proporzioni "ideali" di MakeHuman. Le combinazioni seguono l'interpolazione
# dei modificatori macro di MakeHuman.
MUSCOLI = {'averagemuscle': 0.6, 'maxmuscle': 0.4}
PESO = {'minweight': 0.3, 'averageweight': 0.7}
for mu, a in MUSCOLI.items():
    for pe, b in PESO.items():
        bersaglio(f'macrodetails/universal-female-young-{mu}-{pe}', a * b)
        if esiste(f'macrodetails/height/female-young-{mu}-{pe}-maxheight'):
            bersaglio(f'macrodetails/height/female-young-{mu}-{pe}-maxheight', 0.125 * a * b)
        if esiste(f'macrodetails/proportions/female-young-{mu}-{pe}-idealproportions'):
            bersaglio(f'macrodetails/proportions/female-young-{mu}-{pe}-idealproportions', a * b)
for etnia in ('african', 'asian', 'caucasian'):
    bersaglio(f'macrodetails/{etnia}-female-young', 1 / 3)
# viso: ritocchi lievi (zigomi, mento più sottile, viso meno pieno, labbro superiore,
# occhi appena più grandi, naso più fine, bocca un po' più stretta; punta del seno
# attenuata sotto il top)
VISO = [('cheek/l-cheek-bones-incr', 0.35), ('cheek/r-cheek-bones-incr', 0.35),
        ('chin/chin-width-decr', 0.25), ('head/head-fat-decr', 0.3),
        ('mouth/mouth-scale-horiz-decr', 0.1), ('breast/breast-point-decr', 0.8),
        ('eyes/l-eye-scale-incr', 0.12), ('eyes/r-eye-scale-incr', 0.12),
        ('nose/nose-scale-horiz-decr', 0.2), ('nose/nose-point-width-decr', 0.25),
        ('neck/neck-scale-horiz-decr', 0.15)]
for nome, peso in VISO:
    if esiste(nome):
        bersaglio(nome, peso)
    else:
        print('bersaglio assente:', nome)

# --- 3. centri articolari dai joint cubes -------------------------------------
gruppi = json.load(open(os.path.join(DATA, 'mesh_metadata/basemesh_vertex_groups.json')))
def indici(g):
    r = []
    for a, b in gruppi[g]:
        r.extend(range(a, b + 1))
    return np.array(r)
giunti = {g: V[indici(g)].mean(0) for g in gruppi if g.startswith('joint-')}

# --- 4. unità e assi: decimetri, y in alto -> metri, z in alto -----------------
def converti(P):
    P = np.asarray(P) * 0.1
    return np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1)

tieni = {'body', 'helper-l-eye', 'helper-r-eye'}
facce = [(g, f) for g, f in F if g in tieni]
coppie = {}                        # (v, vt) -> indice nuovo: si duplicano i vertici sulle cuciture UV
for _, f in facce:
    for c in f:
        coppie.setdefault(c, len(coppie))
orig = [c[0] for c in coppie]
P3 = converti(V)
zmin = P3[orig, 2].min()
P3[:, 2] -= zmin
Vm = P3[orig]
UV = VT[[c[1] for c in coppie]]
Fm = [(g, [coppie[c] for c in f]) for g, f in facce]
# occhi: le UV originali di MakeHuman si sovrappongono al corpo; proiezione frontale in
# una zona libera dell'atlante (in alto a sinistra)
EYE_UV = (0.06, 0.975, 0.017)           # centro u, centro v, scala uv per 1 cm
CENTRO_OCCHIO = {}
for lato_ in ('l', 'r'):
    ii = sorted({i for g, f in Fm if g == f'helper-{lato_}-eye' for i in f})
    CENTRO_OCCHIO[lato_] = Vm[ii].mean(0)
for g, f in Fm:
    if 'eye' in g:
        c = CENTRO_OCCHIO['l' if 'l-eye' in g else 'r']
        for i in f:
            UV[i] = [EYE_UV[0] + (Vm[i][0] - c[0]) * 100 * EYE_UV[2],
                     EYE_UV[1] + (Vm[i][2] - c[2]) * 100 * EYE_UV[2]]
altezza = float(Vm[:, 2].max())

# --- 5. regioni per la texture -------------------------------------------------
# osso dominante di ogni vertice (pesi di skinning MakeHuman, CC0)
pesi = json.load(open(os.path.join(DATA, 'rigs/standard/weights.default.json')))['weights']
dom_w = np.zeros(len(V)); dom = np.array([''] * len(V), dtype=object)
for osso, lista in pesi.items():
    for vi, w in lista:
        if w > dom_w[vi]:
            dom_w[vi] = w; dom[vi] = osso.split('.')[0]
G = {k[6:]: (converti(v) - [0, 0, zmin]) for k, v in giunti.items()}
z_spalla = G['r-shoulder'][2]; z_anca = G['r-upper-leg'][2]; z_testa = altezza
y_testa = G['head-2'][1]

PELLE = np.array([224, 178, 152]); TOP = np.array([46, 58, 92]); SHORTS = np.array([38, 42, 52])
LABBRA = np.array([186, 104, 104]); CAPELLI = np.array([58, 38, 28])
SCLERA = np.array([240, 238, 236]); IRIDE = np.array([92, 62, 38]); PUPILLA = np.array([12, 10, 10])

SOPRACCIGLIA = np.array([62, 44, 34])
def colore(p, osso, g, peso_dom=1.0):
    x, y, z = p
    if 'eye' in g:
        # iride e pupilla: la parte più avanzata (y minima) di ciascun occhio
        c = CENTRO_OCCHIO['l' if x > 0 else 'r']
        r = np.hypot(x - c[0], z - c[2])
        avanti = y < c[1] - 0.004
        if avanti and r < 0.0028: return PUPILLA
        if avanti and r < 0.0062: return IRIDE
        return SCLERA
    if osso.startswith('oris') and peso_dom > 0.5 and z > G['head'][2] - 0.08:
        return LABBRA
    for ex in (G['l-eye'], G['r-eye']):
        dx = (x - ex[0]) / 0.024
        if abs(dx) < 1 and y < ex[1] + 0.012:
            arco = ex[2] + 0.0165 + 0.004 * (1 - dx * dx) - 0.003 * max(0.0, dx * np.sign(ex[0]))
            if abs(z - arco) < 0.0028 * (1 - 0.5 * abs(dx)):
                return SOPRACCIGLIA
    testa = osso in ('head', 'neck03') or osso.startswith(('temporalis', 'special', 'levator', 'oculi', 'orbicularis'))
    if testa:
        # capelli: calotta, più bassa dietro che davanti (attaccatura naturale), raccolti
        soglia = z_testa - 0.075 - 0.9 * max(0.0, y - (y_testa - 0.02))
        if z > soglia and not osso.startswith(('oculi', 'orbicularis', 'levator')):
            return CAPELLI
    tronco = osso in ('spine01', 'spine02', 'spine03', 'breast', 'clavicle', 'shoulder01')
    if tronco and z_spalla - 0.20 < z < z_spalla - 0.015 and abs(x) < 0.17:
        return TOP
    bacino = osso in ('root', 'pelvis', 'spine05', 'spine04', 'upperleg01', 'upperleg02')
    if bacino and z_anca - 0.17 < z < z_anca + 0.09:
        return SHORTS
    return PELLE

# texture: rasterizzazione di ogni triangolo nello spazio UV, colore per pixel dalla
# posizione 3D interpolata (bordi delle regioni lisci, non a scalini di triangolo)
T = 2048
img = np.zeros((T, T, 3), dtype=np.uint8); img[:] = PELLE
for g, f in Fm:
    for k in range(1, len(f) - 1):
        tri = [f[0], f[k], f[k + 1]]
        uv = UV[tri] * (T - 1); uv[:, 1] = (T - 1) - uv[:, 1]
        P = Vm[tri]; ossa = [dom[orig[t]] for t in tri]; pd = [dom_w[orig[t]] for t in tri]
        if 'eye' in g and P[:, 1].mean() > CENTRO_OCCHIO['l' if 'l-eye' in g else 'r'][1]:
            continue                       # emisfero posteriore: non visibile, non sovrascrive l'iride
        x0, y0 = np.floor(uv.min(0)).astype(int); x1, y1 = np.ceil(uv.max(0)).astype(int)
        xs, ys = np.meshgrid(np.arange(x0 - 1, x1 + 2), np.arange(y0 - 1, y1 + 2))
        a, b, c = uv
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-12:
            continue
        l1 = ((b[1] - c[1]) * (xs - c[0]) + (c[0] - b[0]) * (ys - c[1])) / den
        l2 = ((c[1] - a[1]) * (xs - c[0]) + (a[0] - c[0]) * (ys - c[1])) / den
        l3 = 1 - l1 - l2
        dentro = (l1 >= -0.08) & (l2 >= -0.08) & (l3 >= -0.08)   # leggero margine contro le cuciture
        for px, py, w1, w2, w3 in zip(xs[dentro], ys[dentro], l1[dentro], l2[dentro], l3[dentro]):
            if 0 <= px < T and 0 <= py < T:
                p = w1 * P[0] + w2 * P[1] + w3 * P[2]
                k_ = int(np.argmax([w1, w2, w3]))
                img[py, px] = colore(p, ossa[k_], g, pd[k_])
# --- 6. forma completa per Blender (anatomia esterna invariata) -----------------
# tutta la base mesh deformata (corpo + aiuti per occhi, ciglia, capelli, calzamaglia), con le
# UV originali di MakeHuman: Blender la usa per materiali, capelli e ciglia senza toccarne la forma
N_BASE = len(orig)
with open(os.path.join(OUT, 'forma_joi.obj'), 'w') as o:
    o.write('# Joi: forma completa da MakeHuman/MPFB2 (CC0), metri, z in alto\n')
    for x, y, z in P3:
        o.write(f'v {x:.6f} {y:.6f} {z:.6f}\n')
    for u, v in VT:
        o.write(f'vt {u:.6f} {v:.6f}\n')
    g_prec = None
    for g, f in F:
        if g.startswith('joint-') or g in ('helper-genital', 'helper-tongue', 'helper-upper-teeth', 'helper-lower-teeth', 'helper-skirt'):
            continue
        if g != g_prec:
            o.write(f'g {g}\n'); g_prec = g
        o.write('f ' + ' '.join(f'{a_ + 1}/{b_ + 1}' for a_, b_ in f) + '\n')
json.dump({'n_base': N_BASE, 'eye_uv': EYE_UV, 'centro_occhio': {k: v.tolist() for k, v in CENTRO_OCCHIO.items()},
           'giunti': {k: v.round(5).tolist() for k, v in G.items()}, 'altezza_m': altezza,
           'osso_dominante': [str(x) for x in dom], 'peso_dominante': dom_w.round(3).tolist()},
          open(os.path.join(OUT, 'forma_joi.json'), 'w'))

# --- 7. capelli 3D: guscio sulla calotta + chignon (solo senza Blender) ------------
SENZA_CAPELLI = os.environ.get('JOI_SENZA_CAPELLI') == '1'
HAIR_UV = (0.935, 0.955)                 # zona libera in alto a destra dell'atlante
if SENZA_CAPELLI:
    cuoio = []
else:
    corpo_f = [f for g, f in Fm if g == 'body']
    N = np.zeros_like(Vm)
    for f in corpo_f:
        for k in range(1, len(f) - 1):
            a_, b_, c_ = Vm[f[0]], Vm[f[k]], Vm[f[k + 1]]
            n = np.cross(b_ - a_, c_ - a_)
            for t in (f[0], f[k], f[k + 1]):
                N[t] += n
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    in_corpo = np.zeros(len(Vm), bool)
    for f in corpo_f:
        in_corpo[f] = True
    def soglia_capelli(p):
        return z_testa - 0.075 - 0.9 * max(0.0, p[1] - (y_testa - 0.02))
    cuoio = [i for i in range(len(Vm)) if in_corpo[i] and
             (colore(Vm[i], dom[orig[i]], 'body', dom_w[orig[i]]) == CAPELLI).all()]
    cuoio_set = set(cuoio)
    nuovi_v, nuovi_uv, nuovi_o, mappa = [], [], [], {}
    for i in cuoio:
        prof = np.clip((Vm[i][2] - soglia_capelli(Vm[i])) / 0.025, 0.12, 1.0)
        mappa[i] = len(Vm) + len(nuovi_v)
        nuovi_v.append(Vm[i] + N[i] * 0.011 * prof)
        nuovi_uv.append([HAIR_UV[0] + Vm[i][0] * 0.35, HAIR_UV[1] + (Vm[i][1] - y_testa) * 0.25])
        nuovi_o.append(orig[i])
    facce_capelli = [[mappa[i] for i in f] for f in corpo_f if all(i in cuoio_set for i in f)]
    # chignon: ellissoide dietro e sopra la nuca, legato all'osso della testa
    testa_i = [i for i in cuoio]
    y_dietro = max(Vm[i][1] for i in testa_i)
    centro = np.array([0.0, y_dietro + 0.018, z_testa - 0.065]); raggi = np.array([0.046, 0.040, 0.042])
    ancora = min(testa_i, key=lambda i: np.linalg.norm(Vm[i] - centro))
    nl, nm = 14, 22; base = len(Vm) + len(nuovi_v)
    for a_ in range(nl + 1):
        th = np.pi * a_ / nl
        for b_ in range(nm):
            ph = 2 * np.pi * b_ / nm
            d_ = np.array([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)])
            nuovi_v.append(centro + raggi * d_)
            nuovi_uv.append([HAIR_UV[0] + 0.04 * np.cos(ph) * np.sin(th), HAIR_UV[1] + 0.03 * np.cos(th)])
            nuovi_o.append(orig[ancora])
    for a_ in range(nl):
        for b_ in range(nm):
            i0 = base + a_ * nm + b_; i1 = base + a_ * nm + (b_ + 1) % nm
            facce_capelli.append([i0, i0 + nm, i1 + nm, i1])
    Vm = np.vstack([Vm, np.array(nuovi_v)]); UV = np.vstack([UV, np.array(nuovi_uv)])
    orig = orig + nuovi_o
    Fm = Fm + [('capelli', f) for f in facce_capelli]
    # texture dei capelli: base castano scuro con ciocche sottili
    rng = np.random.default_rng(64)
    u0, u1 = int((HAIR_UV[0] - 0.06) * T), int((HAIR_UV[0] + 0.06) * T)
    r0, r1 = int((1 - HAIR_UV[1] - 0.045) * T), int((1 - HAIR_UV[1] + 0.045) * T)
    blocco = np.tile(CAPELLI, (r1 - r0, u1 - u0, 1)).astype(float)
    ciocche = rng.normal(0, 1, u1 - u0); ciocche = np.convolve(ciocche, np.ones(3) / 3, 'same')
    blocco *= (1 + 0.18 * ciocche)[None, :, None]
    blocco *= (1 + 0.05 * rng.normal(0, 1, (r1 - r0, u1 - u0)))[..., None]
    img[r0:r1, u0:u1] = np.clip(blocco, 0, 255).astype(np.uint8)
    print('capelli: vertici', len(nuovi_v), 'facce', len(facce_capelli))

Image.fromarray(img).save(os.path.join(OUT, 'pelle_joi.png'))

with open(os.path.join(OUT, 'pelle_joi.obj'), 'w') as o:
    o.write('# Joi MATRIX: pelle, da MakeHuman/MPFB2 (CC0). Metri, z in alto.\nmtllib pelle_joi.mtl\n')
    for x, y, z in Vm:
        o.write(f'v {x:.6f} {y:.6f} {z:.6f}\n')
    for u, v in UV:
        o.write(f'vt {u:.6f} {v:.6f}\n')
    o.write('usemtl pelle\n')
    for g, f in Fm:
        o.write('f ' + ' '.join(f'{i + 1}/{i + 1}' for i in f) + '\n')
with open(os.path.join(OUT, 'pelle_joi.mtl'), 'w') as o:
    o.write('newmtl pelle\nKd 1 1 1\nKs 0.05 0.05 0.05\nNs 20\nmap_Kd pelle_joi.png\n')

json.dump({'altezza_m': round(altezza, 4), 'vertici_originali': orig,
           'giunti': {k: v.round(5).tolist() for k, v in G.items()}},
          open(os.path.join(OUT, 'giunti_pelle.json'), 'w'))
print('vertici', len(orig), 'facce', len(Fm), 'altezza m', round(altezza, 3))
