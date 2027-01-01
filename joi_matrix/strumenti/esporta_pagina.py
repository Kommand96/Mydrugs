# Joi MATRIX — dati per la versione nella pagina (WebGL2, pagina/aspetto.html).
#
# Esporta la testa di Joi (pelle con le UV della texture cotta, bulbi oculari MakeHuman, capelli a
# nastri) e i parametri ottici: albedo e kernel di diffusione sottocutanea per canale dal Monte
# Carlo (biologia/risultati/profilo_sss.json), iride e sclera dei modelli dell'occhio, luci e
# camera del ritratto di Cycles (per il confronto).
# Uso: python esporta_pagina.py PELLE_DIR BLENDER_OUT PAGINA_DIR
import sys, os, json, base64
import numpy as np
from PIL import Image

PELLE, BL, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
DATI = os.path.join(OUT, 'dati'); os.makedirs(DATI, exist_ok=True)
QUI = os.path.dirname(os.path.abspath(__file__))
BIO = os.path.join(QUI, '..', 'biologia', 'risultati')


def leggi_obj(path):
    V, VT, F = [], [], []
    for r in open(path):
        if r.startswith('v '):
            V.append([float(x) for x in r.split()[1:4]])
        elif r.startswith('vt '):
            VT.append([float(x) for x in r.split()[1:3]])
        elif r.startswith('f '):
            F.append([int(t.split('/')[0]) - 1 for t in r.split()[1:]])
    return np.array(V), np.array(VT), F


def b64(a, tipo):
    return base64.b64encode(np.ascontiguousarray(a, dtype=tipo).tobytes()).decode()


def triangoli(F):
    T = []
    for f in F:
        for k in range(1, len(f) - 1):
            T.append((f[0], f[k], f[k + 1]))
    return np.array(T)


def normali(V, T):
    N = np.zeros_like(V)
    n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    for k in range(3):
        np.add.at(N, T[:, k], n)
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)


def ritaglia(V, VT, T, tieni):
    """sottomesh dei triangoli con tutti i vertici in 'tieni'."""
    T = T[tieni[T].all(1)]
    usati = np.unique(T)
    mappa = -np.ones(len(V), int); mappa[usati] = np.arange(len(usati))
    return V[usati], VT[usati], mappa[T], usati


fj = json.load(open(os.path.join(PELLE, 'forma_joi.json')))
gp = json.load(open(os.path.join(PELLE, 'giunti_pelle.json')))
prop = json.load(open(os.path.join(PELLE, 'proporzioni_viso.json')))
asp = json.load(open(os.path.join(BL, 'aspetto_joi.json')))
sss = json.load(open(os.path.join(BIO, 'sss_cycles.json')))['regioni']
prof = json.load(open(os.path.join(BIO, 'profilo_sss.json')))
G = {k: np.array(v) for k, v in fj['giunti'].items()}
CO = {k: np.array(v) for k, v in fj['centro_occhio'].items()}
z_sp = G['r-shoulder'][2]

# --- pelle: testa, collo e spalle
V, VT, F = leggi_obj(os.path.join(PELLE, 'pelle_joi.obj'))
T = triangoli(F)
N = normali(V, T)
# vertici sdoppiati lungo le cuciture UV: stessa normale da entrambi i lati
_, inv = np.unique(np.round(V, 7), axis=0, return_inverse=True)
inv = inv.reshape(-1)
Ns = np.zeros((inv.max() + 1, 3)); np.add.at(Ns, inv, N)
N = Ns[inv] / (np.linalg.norm(Ns[inv], axis=1, keepdims=True) + 1e-12)
tieni = V[:, 2] > z_sp - 0.10
Vt, VTt, Tt, usati = ritaglia(V, VT, T, tieni)
Nt = N[usati]
# occhi MakeHuman: vertici più vicini al centro dell'occhio di 17 mm (sfera di 15,6 mm)
occhio = np.zeros(len(Vt), np.float32)
for k, c in CO.items():
    occhio[np.linalg.norm(Vt - c, axis=1) < 0.0165] = 1.0 if k == 'l' else 2.0
# triangoli dell'occhio: tutti e tre i vertici sul bulbo
tri_occhio = (occhio[Tt] > 0).all(1)
pelle = dict(pos=b64(Vt, '<f4'), nor=b64(Nt, '<f4'), uv=b64(VTt, '<f4'), occhio=b64(occhio, '<f4'),
             idx=b64(Tt[~tri_occhio], '<u4'), idx_occhi=b64(Tt[tri_occhio], '<u4'), n=len(Vt))

# --- capelli (nastri)
Vc, VTc, Fc = leggi_obj(os.path.join(BL, 'capelli_joi.obj'))
Tc = triangoli(Fc)
capelli = dict(pos=b64(Vc, '<f4'), uv=b64(VTc, '<f4'), idx=b64(Tc, '<u4'), n=len(Vc))

# --- texture: pelle 2048² (dalla 4096² cotta), capelli, iride, sclera (sRGB 8 bit)
Image.open(os.path.join(BL, 'pelle_joi.png')).convert('RGB').resize((2048, 2048), Image.LANCZOS).save(os.path.join(DATI, 'pelle.png'))
Image.open(os.path.join(BL, 'capelli_joi.png')).convert('RGB').save(os.path.join(DATI, 'capelli.png'))


# iride e sclera: le stesse funzioni (deterministiche) usate in Blender
sys.path.insert(0, QUI)
import blender_occhio as bo
ott = json.load(open(os.path.join(BIO, 'ottica.json')))
bo.imposta_sclera(asp['occhio']['raggio_sclera_mm'])
img_i, _, _ = bo.texture_iride(ott['iride']['albedo_srgb_lineare'], asp['occhio']['pupilla_reale_mm'] / 2)
img_s = bo.texture_sclera(ott['sclera']['albedo_srgb_lineare'])


def lin2srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055)


Image.fromarray((lin2srgb(img_i) * 255 + 0.5).astype(np.uint8)).save(os.path.join(DATI, 'iride.png'))
Image.fromarray((lin2srgb(img_s) * 255 + 0.5).astype(np.uint8)).save(os.path.join(DATI, 'sclera.png'))

# --- parametri ottici e scena
vis = sss['viso']['finale']
# kernel 1D separabile: LSF per canale campionata a passo costante in mm, normalizzata a 1
x = np.array(prof['viso']['x_mm']); lsf = np.array(prof['viso']['lsf'])
lsf = lsf / (2 * np.trapezoid(lsf, x, axis=1)[:, None])
Z = prop['z']
zt = Z['pupille']
# rapporto albedo Monte Carlo / colore di base di Cycles: la texture cotta contiene il colore di
# base di Cycles (tarato perché il random walk renda l'albedo MC); la pagina, che diffonde con il
# kernel MC normalizzato, moltiplica per questo rapporto (viso e labbra, mescolati dalla maschera)
rapporto = {k: (np.array(sss[k]['albedo_mc']) / np.array(sss[k]['finale']['base'])).tolist() for k in ('viso', 'labbra')}
lsf_l = np.array(prof['labbra']['lsf']); lsf_l = lsf_l / (2 * np.trapezoid(lsf_l, x, axis=1)[:, None])
par = dict(
    albedo_mc_viso=sss['viso']['albedo_mc'], base_cycles_viso=vis['base'], rapporto_albedo=rapporto,
    lsf_labbra=lsf_l.tolist(), rugosita=dict(viso=0.55, labbra=0.45, corpo=0.58), rugosita_strato=0.30,
    lsf_x_mm=x.tolist(), lsf=lsf.tolist(), media_x_mm=prof['viso']['media_x_lsf_mm'],
    labbra=dict(albedo_mc=sss['labbra']['albedo_mc'], media_x_mm=prof['labbra']['media_x_lsf_mm']),
    occhio=dict(centri={k: v.tolist() for k, v in CO.items()}, r_limbo_mm=5.85, r_sclera_mm=asp['occhio']['raggio_sclera_mm'],
                arretramento_mm=asp['occhio']['arretramento_mm'], pupilla_reale_mm=asp['occhio']['pupilla_reale_mm'],
                cornea_R_mm=7.72, cornea_Q=-0.26, n_acqueo=1.3374, prof_iride_mm=3.6, r_img_iride_mm=5.9),
    capelli_colore_lineare=asp['capelli']['colore_medio_lineare'],
    luci=[dict(nome='Chiave', pos=[-1.5, -2.0, 2.3], mira=[0, 0, 1.3], potenza_W=110, colore=[1.0, 0.96, 0.92], lato_m=2.0),
          dict(nome='Riempimento', pos=[2.0, -1.8, 1.5], mira=[0, 0, 1.2], potenza_W=30, colore=[0.92, 0.96, 1.0], lato_m=2.5),
          dict(nome='Controluce', pos=[0.7, 2.2, 2.3], mira=[0, 0, 1.4], potenza_W=160, colore=[1.0, 0.93, 0.86], lato_m=1.2)],
    mondo=dict(colore_srgb8=[40, 44, 52], intensita=0.35), esposizione=-0.4,
    camera=dict(pos=[-0.16, -0.62, zt + 0.01], mira=[0, 0, zt - 0.035], lente_mm=85, sensore_mm=36, w=1000, h=1250),
)
json.dump(dict(pelle=pelle, capelli=capelli, parametri=par), open(os.path.join(DATI, 'testa.json'), 'w'))
print('pelle', len(Vt), 'vertici,', len(Tt), 'triangoli (occhi', int(tri_occhio.sum()), '); capelli', len(Vc), 'vertici')
