# Joi MATRIX — corpo di Joi per MuJoCo.
#
# Scheletro e 416 muscoli: MyoSuite "myofullbody" (Apache-2.0), riscalato a una donna adulta.
# Pelle: MakeHuman/MPFB2 (CC0), agganciata ai segmenti ossei con i pesi di skinning MakeHuman.
# Muscoli modulati dai geni del cromosoma C5 di Joi (ACTN3, MYH7, MYOD1, DMD).
#
# Uso: python costruisci_corpo.py MYOFULLBODY_XML PELLE_DIR MPFB_DATA OUT_DIR [fenotipo.json]
#   fenotipo.json: {"ACTN3": z, "MYH7": z, "MYOD1": z, "DMD": z} (punteggi z di espressione,
#   come li calcola il genoma di Joi; 0 = individuo di riferimento).
import sys, os, json, shutil
import numpy as np
import mujoco

XML, PELLE, MPFB, OUT = sys.argv[1:5]
FEN = json.load(open(sys.argv[5])) if len(sys.argv) > 5 else {}
z = {g: float(FEN.get(g, 0.0)) for g in ('ACTN3', 'MYH7', 'MYOD1', 'DMD')}
os.makedirs(os.path.join(OUT, 'mesh'), exist_ok=True)

GIUNTI = json.load(open(os.path.join(PELLE, 'giunti_pelle.json')))
GM = {k: np.array(v) for k, v in GIUNTI['giunti'].items()}

# --------------------------------------------------------------------------------------
# 1. Fattori di scala
# --------------------------------------------------------------------------------------
# s: rapporto fra i centri articolari della pelle (donna di 1,59 m) e quelli dello scheletro.
# Si stima con i minimi quadrati sulle altezze di anca, ginocchio e spalla (vedi stima_s).
m0 = mujoco.MjModel.from_xml_path(XML); d0 = mujoco.MjData(m0); mujoco.mj_forward(m0, d0)
def xp(m, d, nome): return d.xpos[m.body(nome).id].copy()
coppie = [('r-upper-leg', 'femur_r'), ('l-upper-leg', 'femur_l'), ('r-knee', 'tibia_r'),
          ('l-knee', 'tibia_l'), ('r-shoulder', 'humerus_r'), ('l-shoulder', 'humerus_l'),
          ('r-elbow', 'ulna_r'), ('l-elbow', 'ulna_l')]
hm = np.array([GM[a][2] for a, _ in coppie]); hs = np.array([xp(m0, d0, b)[2] for _, b in coppie])
S = float((hm @ hs) / (hs @ hs))
MASSA_ORIG = float(m0.body_subtreemass[0])
MASSA = 20.5 * GIUNTI['altezza_m'] ** 2           # IMC 20,5: donna adulta atletica, normopeso
K = MASSA / MASSA_ORIG                              # fattore di massa (≈ S³)

# Forza: la sezione fisiologica scala con S²; in più le donne hanno, a parità di taglia,
# meno massa muscolare. Rispetto agli uomini: circa 52% della forza nella parte superiore
# del corpo e 66% in quella inferiore (Miller et al. 1993, Eur J Appl Physiol 66:254).
# Divisi per S² (già applicato) danno i fattori di sesso qui sotto.
SUP = min(1.0, 0.52 / S ** 2); INF = min(1.0, 0.66 / S ** 2)

# Geni C5 (ipotesi di lavoro, dichiarate):
#  MYOD1 (miogenesi)        -> massa muscolare: forza × (1 + 0,05 z)
#  ACTN3 (fibre rapide)     -> forza × (1 + 0,03 z), velocità massima × (1 + 0,05 z),
#                              attivazione più rapida
#  MYH7 (fibre lente)       -> velocità massima × (1 − 0,03 z), affaticamento (per J)
#  DMD (distrofina)         -> integrità: sotto z = −2 la forza cala (× (1 + 0,1 (z+2)))
f_gen = (1 + 0.05 * z['MYOD1']) * (1 + 0.03 * z['ACTN3']) * (1 + 0.1 * min(0.0, z['DMD'] + 2))
v_gen = (1 + 0.05 * z['ACTN3']) * (1 - 0.03 * z['MYH7'])
t_gen = 1 - 0.03 * z['ACTN3']

# --------------------------------------------------------------------------------------
# 2. Riscalatura dello scheletro con MjSpec
# --------------------------------------------------------------------------------------
spec = mujoco.MjSpec.from_file(XML)
meshdir_orig = os.path.join(os.path.dirname(XML), spec.meshdir or '')
spec.meshdir = os.path.abspath(meshdir_orig)
spec.texturedir = os.path.abspath(os.path.join(os.path.dirname(XML), spec.texturedir or ''))
spec.modelname = 'joi_corpo'
spec.compiler.balanceinertia = True
spec.visual.global_.offwidth = 1920; spec.visual.global_.offheight = 1080

for b in spec.bodies:
    if b.name == 'world':
        continue
    b.pos = np.array(b.pos) * S
    b.ipos = np.array(b.ipos) * S
    b.mass = b.mass * K
    b.inertia = np.array(b.inertia) * K * S * S
    b.fullinertia = np.array(b.fullinertia) * K * S * S
for g in spec.geoms:
    g.pos = np.array(g.pos) * S
    if g.type != mujoco.mjtGeom.mjGEOM_MESH:
        g.size = np.array(g.size) * S
    if not np.isnan(g.fromto[0]):
        g.fromto = np.array(g.fromto) * S
    if g.mass > 0:
        g.mass = g.mass * K
for s_ in spec.sites:
    s_.pos = np.array(s_.pos) * S
    s_.size = np.array(s_.size) * S
    if not np.isnan(s_.fromto[0]):
        s_.fromto = np.array(s_.fromto) * S
for j in spec.joints:
    j.pos = np.array(j.pos) * S
    if j.type == mujoco.mjtJoint.mjJNT_SLIDE:
        j.range = np.array(j.range) * S
        j.ref = j.ref * S
        j.springref = j.springref * S
for me in spec.meshes:
    me.scale = np.array(me.scale) * S
for c in spec.cameras:
    c.pos = np.array(c.pos) * S
for l in spec.lights:
    l.pos = np.array(l.pos) * S
for t in spec.tendons:
    t.springlength = np.array(t.springlength) * S
    if t.limited or t.range[1] > t.range[0]:
        t.range = np.array(t.range) * S
    t.margin = t.margin * S

# vincoli polinomiali fra articolazioni: y = Σ a_k x^k
tipi = {j.name: j.type for j in spec.joints}
for e in spec.equalities:
    if e.type != mujoco.mjtEq.mjEQ_JOINT:
        continue
    a = np.array(e.data[:5], dtype=float)
    if tipi.get(e.name1) == mujoco.mjtJoint.mjJNT_SLIDE:
        a = a * S
    if e.name2 and tipi.get(e.name2) == mujoco.mjtJoint.mjJNT_SLIDE:
        a = a / S ** np.arange(5)
    dd = np.array(e.data); dd[:5] = a; e.data = dd

# muscoli: lunghezze × S, forza × S² × sesso × geni, velocità e attivazione dai geni
GAMBA = ('femur', 'tibia', 'calcn', 'talus', 'toes', 'pelvis', 'patella')
for a in spec.actuators:
    if a.gaintype != mujoco.mjtGain.mjGAIN_MUSCLE:
        continue
    lr = np.array(a.lengthrange)
    if lr[1] > lr[0]:
        a.lengthrange = lr * S
    n = a.name.lower()
    gamba = n.endswith(('_r', '_l')) and any(k in n for k in (
        'glut', 'add', 'bf', 'semi', 'rect', 'vas', 'gas', 'sol', 'tib', 'per', 'fdl', 'fhl',
        'edl', 'ehl', 'ilia', 'psoas', 'sart', 'tfl', 'grac', 'pect', 'piri', 'gem', 'quad',
        'obt', 'popli'))
    fs = INF if gamba else SUP
    g = np.array(a.gainprm); b = np.array(a.biasprm)
    for p in (g, b):
        if p[2] > 0:
            p[2] *= S * S * fs * f_gen
        p[6] *= v_gen                     # vmax
    a.gainprm = g; a.biasprm = b
    dp = np.array(a.dynprm); dp[0] *= t_gen; dp[1] *= t_gen; a.dynprm = dp

# --------------------------------------------------------------------------------------
# 3. Mondo minimo: pavimento, luce, materiale della pelle
# --------------------------------------------------------------------------------------
w = spec.worldbody
spec.add_texture(name='scacchi', type=mujoco.mjtTexture.mjTEXTURE_2D,
                 builtin=mujoco.mjtBuiltin.mjBUILTIN_CHECKER, width=512, height=512,
                 rgb1=[0.32, 0.34, 0.38], rgb2=[0.26, 0.28, 0.31])
mt = spec.add_material(name='pavimento', texrepeat=[6, 6], reflectance=0.05)
mt.textures[mujoco.mjtTextureRole.mjTEXROLE_RGB] = 'scacchi'
w.add_geom(name='pavimento', type=mujoco.mjtGeom.mjGEOM_PLANE, size=[10, 10, 0.1],
           material='pavimento', contype=0, conaffinity=0, group=0)
w.add_light(name='sole', pos=[0, -2, 4], dir=[0, 0.5, -1], type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL,
            castshadow=False, diffuse=[0.42, 0.42, 0.4], specular=[0.1, 0.1, 0.1])
w.add_light(name='spot', pos=[1.2, -2.2, 3.2], dir=[-0.35, 0.6, -0.75], castshadow=True,
            cutoff=35, exponent=2, diffuse=[0.3, 0.3, 0.3], specular=[0.05, 0.05, 0.05])
w.add_light(name='riempimento', pos=[-2, -1, 2.5], dir=[1, 0.5, -1], castshadow=False,
            diffuse=[0.15, 0.15, 0.18])
spec.visual.quality.shadowsize = 8192
spec.visual.headlight.diffuse = [0.2, 0.2, 0.2]; spec.visual.headlight.ambient = [0.14, 0.14, 0.14]
spec.visual.headlight.specular = [0.05, 0.05, 0.05]
spec.add_texture(name='pelle_tex', type=mujoco.mjtTexture.mjTEXTURE_2D,
                 file=os.path.abspath(os.path.join(PELLE, 'pelle_joi.png')),
                 colorspace=mujoco.mjtColorSpace.mjCOLORSPACE_LINEAR)   # già pronta per lo schermo
mp = spec.add_material(name='pelle', specular=0.12, shininess=0.3)
mp.textures[mujoco.mjtTextureRole.mjTEXROLE_RGB] = 'pelle_tex'
if os.path.exists(os.path.join(PELLE, 'capelli_joi.png')):
    spec.add_texture(name='capelli_tex', type=mujoco.mjtTexture.mjTEXTURE_2D,
                     file=os.path.abspath(os.path.join(PELLE, 'capelli_joi.png')),
                     colorspace=mujoco.mjtColorSpace.mjCOLORSPACE_LINEAR)
    mc = spec.add_material(name='capelli', specular=0.35, shininess=0.6)
    mc.textures[mujoco.mjtTextureRole.mjTEXROLE_RGB] = 'capelli_tex'
# ossa (mesh visive) nel gruppo 1: si vedono solo se richiesto; pavimento MyoSuite nascosto
for g in spec.geoms:
    if g.type == mujoco.mjtGeom.mjGEOM_MESH:
        g.group = 1
    if g.name == 'floor':
        g.group = 2; g.rgba = [0, 0, 0, 0]

# --------------------------------------------------------------------------------------
# 4. Pelle: posizione di legame e pesi
# --------------------------------------------------------------------------------------
m1 = spec.compile(); d1 = mujoco.MjData(m1); mujoco.mj_forward(m1, d1)
P = lambda nome: d1.xpos[m1.body(nome).id].copy()
mid = lambda a, b: (a + b) / 2

def telaio(u, hint):
    u = u / np.linalg.norm(u)
    w_ = hint - (hint @ u) * u; w_ /= np.linalg.norm(w_)
    return np.stack([u, w_, np.cross(u, w_)], 1)

AVANTI = np.array([0, -1.0, 0]); SU = np.array([0, 0, 1.0])
def lato(x, l):  # nomi MakeHuman "r-…/l-…" e MyoSuite "…_r/…_l"
    return x.replace('X', l)

ALLINEA = {}     # corpo MyoSuite -> (a_mesh, b_mesh, a_sk, b_sk, hint_mesh, hint_sk)
for l in 'rl':
    L = lambda s_: s_.replace('#', l)
    ALLINEA[L('femur_#')] = (GM[L('#-upper-leg')], GM[L('#-knee')], P(L('femur_#')), P(L('tibia_#')), AVANTI, AVANTI)
    ALLINEA[L('patella_#')] = ALLINEA[L('femur_#')]
    ALLINEA[L('tibia_#')] = (GM[L('#-knee')], GM[L('#-ankle')], P(L('tibia_#')), P(L('talus_#')), AVANTI, AVANTI)
    piede = (GM[L('#-ankle')], GM[L('#-foot-1')], P(L('talus_#')), P(L('toes_#')), SU, SU)
    for c in ('talus_#', 'calcn_#', 'toes_#'):
        ALLINEA[L(c)] = piede
    spalla = (GM[L('#-clavicle')], GM[L('#-shoulder')], P(L('clavicle_#')), P(L('humerus_#')), SU, SU)
    for c in ('myoarm_#_root', 'clavicle_#', 'clavphant_#', 'scapula_#', 'scapphant_#', 'humphant_#', 'humphant1_#'):
        ALLINEA[L(c)] = spalla
    pollice_m = GM[L('#-finger-1-1')]; pollice_s = P(L('firstmc_#'))
    ALLINEA[L('humerus_#')] = (GM[L('#-shoulder')], GM[L('#-elbow')], P(L('humerus_#')), P(L('ulna_#')), pollice_m - GM[L('#-hand')], pollice_s - P(L('lunate_#')))
    avamb = (GM[L('#-elbow')], GM[L('#-hand')], P(L('ulna_#')), P(L('lunate_#')), pollice_m - GM[L('#-hand')], pollice_s - P(L('lunate_#')))
    ALLINEA[L('ulna_#')] = avamb; ALLINEA[L('radius_#')] = avamb
    traverso_m = GM[L('#-finger-2-1')] - GM[L('#-finger-5-1')]
    traverso_s = P(L('2proxph_#')) - P(L('5proxph_#'))
    mano = (GM[L('#-hand')], GM[L('#-finger-3-1')], P(L('lunate_#')), P(L('3proxph_#')), traverso_m, traverso_s)
    for c in ('lunate_#', 'scaphoid_#', 'pisiform_#', 'triquetrum_#', 'capitate_#', 'trapezium_#',
              'trapezoid_#', 'hamate_#', 'secondmc_#', 'thirdmc_#', 'fourthmc_#', 'fifthmc_#'):
        ALLINEA[L(c)] = mano
    ALLINEA[L('firstmc_#')] = (GM[L('#-finger-1-1')], GM[L('#-finger-1-2')], P(L('firstmc_#')), P(L('proximal_thumb_#')), traverso_m, traverso_s)
    ALLINEA[L('proximal_thumb_#')] = (GM[L('#-finger-1-2')], GM[L('#-finger-1-3')], P(L('proximal_thumb_#')), P(L('distal_thumb_#')), traverso_m, traverso_s)
    ALLINEA[L('distal_thumb_#')] = (GM[L('#-finger-1-3')], GM[L('#-finger-1-4')], P(L('distal_thumb_#')),
                                    P(L('distal_thumb_#')) + (P(L('distal_thumb_#')) - P(L('proximal_thumb_#'))) * 0.8, traverso_m, traverso_s)
    nomi_dito = {2: ('2proxph_#', 'midph2_#', 'distph2_#'), 3: ('3proxph_#', 'midph3_#', 'distph3_#'),
                 4: ('4proxph_#', 'midph4_#', 'distph4_#'), 5: ('5proxph_#', 'midph5_#', 'distph5_#')}
    for n, (pp, mm, dd) in nomi_dito.items():
        a_, b_, c_ = P(L(pp)), P(L(mm)), P(L(dd)); punta = c_ + (c_ - b_) * 0.8
        ALLINEA[L(pp)] = (GM[L(f'#-finger-{n}-1')], GM[L(f'#-finger-{n}-2')], a_, b_, traverso_m, traverso_s)
        ALLINEA[L(mm)] = (GM[L(f'#-finger-{n}-2')], GM[L(f'#-finger-{n}-3')], b_, c_, traverso_m, traverso_s)
        ALLINEA[L(dd)] = (GM[L(f'#-finger-{n}-3')], GM[L(f'#-finger-{n}-4')], c_, punta, traverso_m, traverso_s)

anca_m = mid(GM['r-upper-leg'], GM['l-upper-leg']); anca_s = mid(P('femur_r'), P('femur_l'))
lat_m = GM['l-upper-leg'] - GM['r-upper-leg']; lat_s = P('femur_l') - P('femur_r')
spalle_m = mid(GM['r-shoulder'], GM['l-shoulder']); spalle_s = mid(P('humerus_r'), P('humerus_l'))
CENTRO = {}
bacino = (anca_m, spalle_m, anca_s, spalle_s, lat_m, lat_s)
for c in ('Full Body', 'sacrum', 'myolegs_root', 'pelvis'):
    ALLINEA[c] = bacino; CENTRO[c] = (anca_m, anca_s)
for c in ('lumbar5', 'lumbar4', 'Abdomen', 'lumbar3', 'lumbar2', 'lumbar1'):
    ALLINEA[c] = bacino; CENTRO[c] = (mid(anca_m, spalle_m), mid(anca_s, spalle_s))
clav_m = mid(GM['r-clavicle'], GM['l-clavicle']); clav_s = mid(P('clavicle_r'), P('clavicle_l'))
lat2_m = GM['l-shoulder'] - GM['r-shoulder']; lat2_s = P('humerus_l') - P('humerus_r')
tronco = (anca_m, spalle_m, anca_s, spalle_s, lat2_m, lat2_s)
for c in ('torso', 'Arm_attachment', 'chest_r', 'cervical_spine'):
    ALLINEA[c] = tronco; CENTRO[c] = (spalle_m, spalle_s)
# testa e collo: viso dritto (nessuna rotazione), posizione coerente con il tronco
R_t = telaio(tronco[3] - tronco[2], tronco[5]) @ telaio(tronco[1] - tronco[0], tronco[4]).T
collo_s = R_t @ (GM['neck'] - spalle_m) + spalle_s
DRITTO = {}
for c in ('head_attach', 'neck', 'head'):
    DRITTO[c] = (GM['neck'], collo_s); ALLINEA[c] = tronco

def trasformazione(a_m, b_m, a_s, b_s, h_m, h_s):
    R = telaio(b_s - a_s, h_s) @ telaio(b_m - a_m, h_m).T
    c_m, c_s = mid(a_m, b_m), mid(a_s, b_s)
    return R, c_m, c_s                      # x_s = R (x_m − c_m) + c_s

# pesi MakeHuman -> corpi MyoSuite
def corpo_myo(osso):
    lato_ = '_l' if osso.endswith('.L') else '_r' if osso.endswith('.R') else ''
    base = osso.split('.')[0]
    if base in ('root', 'pelvis'): return 'pelvis'
    if base in ('spine05', 'spine04'): return 'lumbar5' if base == 'spine05' else 'lumbar3'
    if base == 'spine03': return 'lumbar1'
    if base in ('spine02', 'spine01', 'breast'): return 'torso'
    if base == 'clavicle': return 'clavicle' + lato_
    if base == 'shoulder01': return 'scapula' + lato_
    if base.startswith('upperarm'): return 'humerus' + lato_
    if base == 'lowerarm01': return 'ulna' + lato_
    if base == 'lowerarm02': return 'radius' + lato_
    if base == 'wrist': return 'lunate' + lato_
    if base.startswith('metacarpal'):
        return ['secondmc', 'thirdmc', 'fourthmc', 'fifthmc'][int(base[-1]) - 1] + lato_
    if base.startswith('finger'):
        n, k = int(base[6]), int(base[8])
        if n == 1: return ['firstmc', 'proximal_thumb', 'distal_thumb'][k - 1] + lato_
        return [f'{n}proxph', f'midph{n}', f'distph{n}'][k - 1] + lato_
    if base.startswith('upperleg'): return 'femur' + lato_
    if base.startswith('lowerleg'): return 'tibia' + lato_
    if base == 'foot': return 'calcn' + lato_
    if base.startswith('toe'): return 'toes' + lato_
    if base.startswith('neck'): return 'neck'
    return 'head'                                # testa, mandibola, occhi, muscoli mimici

PESI = json.load(open(os.path.join(MPFB, 'rigs/standard/weights.default.json')))['weights']
TR = {}


def leggi_obj_pelle(path):
    V_, F_, UV_ = [], [], []
    for riga in open(path):
        if riga.startswith('v '):
            V_.append([float(x) for x in riga.split()[1:4]])
        elif riga.startswith('vt '):
            UV_.append([float(x) for x in riga.split()[1:3]])
        elif riga.startswith('f '):
            ii = [int(t.split('/')[0]) - 1 for t in riga.split()[1:]]
            for k in range(1, len(ii) - 1):
                F_.append([ii[0], ii[k], ii[k + 1]])
    return np.array(V_), np.array(F_), np.array(UV_)


def aggiungi_pelle(nome, obj, materiale, orig):
    """skin MuJoCo: ogni vertice segue i corpi MyoSuite con i pesi MakeHuman del vertice
    della base mesh a cui è legato (orig)."""
    idx_skin = {}
    for i, v in enumerate(orig):
        idx_skin.setdefault(v, []).append(i)
    nv = len(orig)
    W = {}                                         # corpo -> array pesi per vertice
    for osso, lista in PESI.items():
        c = corpo_myo(osso)
        for vi, peso in lista:
            for i in idx_skin.get(vi, ()):
                W.setdefault(c, np.zeros(nv))[i] += peso
    tot = sum(W.values()); orfani = np.where(tot <= 1e-9)[0]
    if len(orfani):
        W.setdefault('torso', np.zeros(nv))[orfani] = 1.0; tot = sum(W.values())
    for c in W:
        W[c] = W[c] / tot
    Vp, Fp, UVp = leggi_obj_pelle(obj)
    # posa di legame: ogni vertice va dove lo porta la media pesata delle trasformazioni
    # dei suoi corpi; la posa di legame di ciascun corpo è T_b espressa nel telaio della mesh.
    for c in W:
        if c in TR:
            continue
        R, c_m, c_s = trasformazione(*ALLINEA[c])
        if c in CENTRO:
            c_m, c_s = CENTRO[c]
        if c in DRITTO:
            R = np.eye(3); c_m, c_s = DRITTO[c]
        TR[c] = (R, c_m, c_s)
    skin = spec.add_skin(name=nome, material=materiale, inflate=0.0)
    skin.vert = Vp.reshape(-1).tolist()
    skin.face = Fp.reshape(-1).tolist()
    UVp = UVp.copy(); UVp[:, 1] = 1 - UVp[:, 1]     # MuJoCo: origine della texture in alto
    skin.texcoord = UVp.reshape(-1).tolist()
    nomi_c, bpos, bquat, vid, vw = [], [], [], [], []
    for c, pesi in W.items():
        sel = np.where(pesi > 1e-4)[0]
        if not len(sel):
            continue
        R, c_m, c_s = TR[c]
        xb, Xb = d1.xpos[m1.body(c).id], d1.xmat[m1.body(c).id].reshape(3, 3)
        pos_m = R.T @ (xb - c_s) + c_m               # origine del corpo nel telaio della mesh
        rot_m = R.T @ Xb
        q = np.zeros(4); mujoco.mju_mat2Quat(q, rot_m.reshape(-1))
        nomi_c.append(c); bpos.extend(pos_m.tolist()); bquat.extend(q.tolist())
        vid.append(sel.tolist()); vw.append(pesi[sel].tolist())
    skin.bodyname = nomi_c
    skin.bindpos = bpos; skin.bindquat = bquat
    skin.vertid = vid; skin.vertweight = vw
    return Vp, Fp


Vp, Fp = aggiungi_pelle('pelle_joi', os.path.join(PELLE, 'pelle_joi.obj'), 'pelle', GIUNTI['vertici_originali'])
CAPELLI = os.path.exists(os.path.join(PELLE, 'capelli_joi.obj'))
if CAPELLI:                                        # capelli di Blender: seconda pelle legata alla testa
    aggiungi_pelle('capelli_joi', os.path.join(PELLE, 'capelli_joi.obj'), 'capelli',
                   json.load(open(os.path.join(PELLE, 'capelli_joi.json')))['vertici_originali'])

# --------------------------------------------------------------------------------------
# 4b. Contatti esclusi e posa "in piedi" coerente con i vincoli
# --------------------------------------------------------------------------------------
# le capsule degli omeri compenetrano il torace a riposo (coppie esplicite di MyoSuite)
for pr in list(spec.pairs):
    if {pr.geomname1, pr.geomname2} in ({'thorax_coll1', 'humerus_coll_r'}, {'thorax_coll1', 'humerus_coll_l'}):
        spec.delete(pr)
mk = spec.compile(); dk = mujoco.MjData(mk)
q = mk.qpos0.copy()
def imposta(nome, val):
    q[mk.jnt_qposadr[mk.joint(nome).id]] = val
for l in 'rl':                     # ginocchia appena flesse (6°), braccia appena scostate, compensate da anca e caviglia
    imposta(f'knee_angle_{l}', 0.10); imposta(f'hip_flexion_{l}', 0.05); imposta(f'ankle_angle_{l}', 0.05)
    imposta(f'shoulder_elv_{l}', 0.15); imposta(f'elbow_flexion_{l}', 0.15)   # fuori dalla singolarità
for _ in range(3):                 # articolazioni dipendenti: q1 = Σ a_k q2^k
    for e in range(mk.neq):
        if mk.eq_type[e] == mujoco.mjtEq.mjEQ_JOINT and mk.eq_obj2id[e] >= 0:
            x = q[mk.jnt_qposadr[mk.eq_obj2id[e]]]
            q[mk.jnt_qposadr[mk.eq_obj1id[e]]] = sum(mk.eq_data[e, k] * x ** k for k in range(5))
dk.qpos[:] = q
for _ in range(20):                # appoggio: i piedi toccano il pavimento senza compenetrarlo
    mujoco.mj_forward(mk, dk)
    dist = [c.dist for c in dk.contact[:dk.ncon]
            if 'floor' in (mk.geom(c.geom1).name, mk.geom(c.geom2).name)]
    dz = (min(dist) if dist else 0.02) - 0.0005
    if abs(dz) < 1e-4:
        break
    dk.qpos[2] -= dz
# equilibrio: il baricentro deve cadere a metà dell'appoggio e i piedi devono essere piatti.
# Si inclina tutto il corpo attorno alle caviglie (θ), si compensa con la caviglia (δ) e si
# regola l'altezza (dz); tre incognite, minimizzate con Nelder–Mead.
from scipy.optimize import minimize
pav = mk.geom('floor').id
tall = [g for g in range(mk.ngeom) if mk.geom_contype[g] and 'calcn' in mk.body(mk.geom_bodyid[g]).name]
punte = [g for g in range(mk.ngeom) if mk.geom_contype[g] and 'toes' in mk.body(mk.geom_bodyid[g]).name]
qbase = dk.qpos.copy()
mujoco.mj_forward(mk, dk)
perno = (dk.xpos[mk.body('talus_r').id] + dk.xpos[mk.body('talus_l').id]) / 2
def posa(v):
    th, de, dz = v
    q2 = qbase.copy()
    rq = np.zeros(4); mujoco.mju_axisAngle2Quat(rq, np.array([1.0, 0, 0]), th)
    nuovo = np.zeros(4); mujoco.mju_mulQuat(nuovo, rq, q2[3:7]); q2[3:7] = nuovo
    Rm_ = np.zeros(9); mujoco.mju_quat2Mat(Rm_, rq)
    q2[:3] = Rm_.reshape(3, 3) @ (q2[:3] - perno) + perno + [0, 0, dz]
    for l in 'rl':
        q2[mk.jnt_qposadr[mk.joint(f'ankle_angle_{l}').id]] += de
    return q2
def costo(v):
    dk.qpos[:] = posa(v); mujoco.mj_forward(mk, dk)
    dt = np.mean([mujoco.mj_geomDistance(mk, dk, g, pav, 0.3, None) for g in tall])
    dp = np.mean([mujoco.mj_geomDistance(mk, dk, g, pav, 0.3, None) for g in punte])
    y_mid = np.mean([dk.geom_xpos[g][1] for g in tall + punte])
    return (dk.subtree_com[0][1] - y_mid) ** 2 * 100 + (dt - dp) ** 2 * 1e4 + (min(dt, dp) - 0.0005) ** 2 * 1e4
ris = minimize(costo, [0.0, 0.0, 0.0], method='Nelder-Mead',
               options=dict(xatol=1e-5, fatol=1e-10, maxiter=600))
dk.qpos[:] = posa(ris.x); mujoco.mj_forward(mk, dk)
EQUILIBRIO = dict(inclinazione_gradi=round(float(np.degrees(ris.x[0])), 2),
                  caviglia_gradi=round(float(np.degrees(ris.x[1])), 2),
                  baricentro_y=round(float(dk.subtree_com[0][1]), 4),
                  appoggio_y=[round(float(min(dk.geom_xpos[g][1] for g in punte)), 4),
                              round(float(max(dk.geom_xpos[g][1] for g in tall)), 4)])
print('equilibrio della posa in piedi:', EQUILIBRIO)
spec.add_key(name='in_piedi', qpos=dk.qpos.copy())

# calibrazione della lunghezza di riposo dei tendini (come lo "scaling" dei tendini in OpenSim):
# nel modello MyoSuite composto 44 muscoli sono già tesi in piedi (l'obliquo esterno EO1 al
# 226% della forza massima solo di tensione passiva), e il busto deve lottare contro sé stesso.
# Si sposta l'intervallo di lunghezza (= tendine più lungo) finché la fibra è a lunghezza
# ottimale 1,0 in piedi; ossa, percorsi, inserzioni, forze massime e fibre restano invariati.
CALIBRATI = []
for a in spec.actuators:
    if a.gaintype != mujoco.mjtGain.mjGAIN_MUSCLE:
        continue
    k = mk.actuator(a.name).id
    lr = np.array(a.lengthrange); g = np.array(a.gainprm)
    L0 = (lr[1] - lr[0]) / (g[1] - g[0])
    ln = g[0] + (dk.actuator_length[k] - lr[0]) / L0
    F = g[2] if g[2] > 0 else -g[2] * mk.actuator_acc0[k]
    if -dk.actuator_force[k] > 0.05 * F and ln > 1.0:
        a.lengthrange = lr + (ln - 1.0) * L0
        CALIBRATI.append((a.name, round(float(ln), 2)))
print('tendini calibrati:', len(CALIBRATI))

# --------------------------------------------------------------------------------------
# 5. Salvataggio: XML, mesh delle ossa, metadati
# --------------------------------------------------------------------------------------
texdir_orig = spec.texturedir
for me in spec.meshes:
    src = os.path.join(meshdir_orig, me.file)
    dst = os.path.join(OUT, 'mesh', os.path.basename(me.file))
    if os.path.exists(src) and not os.path.exists(dst):
        shutil.copy(src, dst)
    me.file = os.path.basename(me.file)
for t in spec.textures:
    if t.file:
        for cand in (os.path.join(texdir_orig, t.file), os.path.join(meshdir_orig, t.file)):
            if os.path.exists(cand):
                shutil.copy(cand, os.path.join(OUT, 'mesh', os.path.basename(t.file))); break
        t.file = os.path.basename(t.file)
ass = os.path.abspath(os.path.join(OUT, 'mesh'))
spec.meshdir = ass; spec.texturedir = ass
open(os.path.join(OUT, 'joi_corpo.xml'), 'w').write(spec.to_xml().replace(f'"{ass}"', '"mesh"')
    .replace('<compiler ', '<compiler balanceinertia="true" ', 1))
mf = mujoco.MjModel.from_xml_path(os.path.join(OUT, 'joi_corpo.xml'))
for f in ('pelle_joi.obj', 'pelle_joi.mtl', 'pelle_joi.png'):
    pass
shutil.copy(os.path.join(PELLE, 'pelle_joi.png'), os.path.join(OUT, 'mesh', 'pelle_joi.png'))
for f in ('pelle_joi.obj', 'pelle_joi.mtl', 'pelle_joi.png', 'capelli_joi.obj', 'capelli_joi.mtl',
          'capelli_joi.png', 'capelli_joi.json', 'giunti_pelle.json'):
    if os.path.exists(os.path.join(PELLE, f)):
        shutil.copy(os.path.join(PELLE, f), os.path.join(OUT, f))
info = dict(altezza_m=GIUNTI['altezza_m'], massa_kg=round(float(mf.body_subtreemass[0]), 2),
            scala_scheletro=round(S, 4), fattore_massa=round(K, 4),
            fattore_forza_sup=round(SUP, 3), fattore_forza_inf=round(INF, 3),
            geni_C5=z, fattore_forza_geni=round(f_gen, 4), fattore_vmax_geni=round(v_gen, 4),
            muscoli=int(mf.nu), articolazioni=int(mf.njnt), segmenti=int(mf.nbody - 1),
            forza_muscolare_totale_N=round(float(mf.actuator_gainprm[:, 2].sum()), 1),
            forza_originale_N=round(float(m0.actuator_gainprm[:, 2].sum()), 1),
            posa_in_piedi=EQUILIBRIO, tendini_calibrati=CALIBRATI, vertici_pelle=int(len(Vp)), triangoli_pelle=int(len(Fp)),
            fonti={'scheletro_muscoli': 'MyoSuite myo_sim myofullbody (Apache-2.0)',
                   'pelle_pesi': 'MakeHuman/MPFB2 (CC0)'})
json.dump(info, open(os.path.join(OUT, 'joi_corpo_info.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps(info, indent=1, ensure_ascii=False))
