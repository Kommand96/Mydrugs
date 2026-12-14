# Joi MATRIX — aspetto esterno di Joi in Blender (bpy): pelle e occhi dai modelli biofisici.
#
# La forma del corpo (MakeHuman/MPFB2, CC0, tratti scelti e simmetria in forma_base.py) e il suo
# legame con lo scheletro MyoSuite non cambiano qui: in Blender si rifà ciò che si vede.
#   - pelle: colore di base e raggio di diffusione per regione (viso, corpo, labbra, orecchie,
#     palmi e piante) dal Monte Carlo del trasporto della luce (biologia/risultati/ottica.json),
#     con base e raggio di Cycles calibrati sul Monte Carlo (biologia/risultati/sss_cycles.json);
#     superficie uniforme e luminosa, grana fine (pori piccoli), nessun trucco;
#   - occhi: modello anatomico (blender_occhio.py): sclera, iride in rilievo con l'albedo MC del
#     genotipo (HERC2 A/A, marrone scuro), pupilla dalla luminanza della scena (Watson-Yellott),
#     cornea di Navarro; lo sguardo punta alla camera;
#   - sopracciglia arcuate e ben definite, ciglia lunghe: fibre vere (curve);
#   - capelli: caschetto ondulato con taglio netto e frangia, castani (blender_capelli.py);
#   - abbigliamento sportivo coordinato (top e leggings a vita alta, verde salvia).
# Uscite:
#   pelle_joi.png        texture cotta (4096²) sulle UV della pelle, per MuJoCo
#   capelli_joi.obj/png  capelli come ciocche-nastro per MuJoCo, legati alla testa
#   capelli_joi.json     per ogni vertice dei capelli, il vertice della base mesh a cui è legato
#   joi_blender_*.png    render Cycles (CPU)
#   aspetto_joi.json     valori usati e controlli (albedo dell'iride, pupilla, scala dell'occhio)
# Uso: python aspetto_blender.py PELLE_DIR MPFB_DATA OUT_DIR [posa_pelle.npy] [campioni]
import sys, os, json, math
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

PELLE, MPFB, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
POSA = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] != '-' else None
CAMPIONI = int(sys.argv[5]) if len(sys.argv) > 5 else 128
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(65)

info = json.load(open(os.path.join(PELLE, 'forma_joi.json')))
gp = json.load(open(os.path.join(PELLE, 'giunti_pelle.json')))
ORIG = np.array(gp['vertici_originali'])
G = {k: np.array(v) for k, v in info['giunti'].items()}
DOM = np.array(info['osso_dominante'], dtype=object)
CO = {k: np.array(v) for k, v in info['centro_occhio'].items()}
ALT = info['altezza_m']


# --------------------------------------------------------------------------------------
# lettura delle mesh
# --------------------------------------------------------------------------------------
def leggi_obj(path):
    V, VT, F = [], [], []
    g = None
    for r in open(path):
        if r.startswith('v '):
            V.append([float(x) for x in r.split()[1:4]])
        elif r.startswith('vt '):
            VT.append([float(x) for x in r.split()[1:3]])
        elif r.startswith('g '):
            g = r.split(None, 1)[1].strip()
        elif r.startswith('f '):
            F.append((g, [tuple(int(p) - 1 for p in t.split('/')[:2]) for t in r.split()[1:]]))
    return np.array(V), np.array(VT), F


def crea_mesh(nome, V, facce, uv=None):
    """facce: liste di (iv, ivt)."""
    me = bpy.data.meshes.new(nome)
    me.from_pydata([tuple(v) for v in V], [], [[c[0] for c in f] for f in facce])
    if uv is not None:
        lay = me.uv_layers.new(name='UVMap')
        k = 0
        for f in facce:
            for c in f:
                lay.data[k].uv = uv[c[1]]
                k += 1
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


bpy.ops.wm.read_factory_settings(use_empty=True)
scena = bpy.context.scene

Vf, VTf, Ff = leggi_obj(os.path.join(PELLE, 'forma_joi.obj'))           # forma completa (riposo)
Vp, VTp, Fp = leggi_obj(os.path.join(PELLE, 'pelle_joi.obj'))           # pelle (corpo + occhi)
facce_corpo = [f for g, f in Fp]
n_corpo = sum(1 for g, f in Ff if g == 'body')
# nella pelle le prime facce sono quelle del corpo, poi quelle degli occhi (stesso ordine della forma)
gruppo_pelle = [g for g, f in Ff if g in ('body', 'helper-l-eye', 'helper-r-eye')]

# --------------------------------------------------------------------------------------
# attributi per vertice usati dai materiali (regioni anatomiche, posizione a riposo)
# --------------------------------------------------------------------------------------
TRONCO = ('spine01', 'spine02', 'spine03', 'breast', 'clavicle', 'shoulder01', 'pectoralis', 'spine04', 'spine05')
GAMBA = ('root', 'pelvis', 'upperleg01', 'upperleg02', 'lowerleg01', 'lowerleg02', 'gluteus')
dom_p = DOM[ORIG]
attr = dict(
    tronco=np.array([1.0 if str(o).startswith(TRONCO) else 0.0 for o in dom_p]),
    gamba=np.array([1.0 if str(o).startswith(GAMBA) else 0.0 for o in dom_p]),
    braccio=np.array([1.0 if str(o).startswith(('upperarm', 'lowerarm', 'wrist', 'metacarpal', 'finger', 'thumb',
                                                 'hand')) else 0.0 for o in dom_p]),
    testa=np.array([1.0 if str(o).startswith(('head', 'neck03', 'temporalis', 'special', 'levator', 'oculi',
                                               'orbicularis', 'oris', 'jaw', 'eye', 'risorius', 'mentalis',
                                               'naso', 'masseter', 'zygomatic', 'depressor', 'nasalis',
                                               'procerus', 'frontalis', 'buccinator')) else 0.0 for o in dom_p]),
)
Vriposo = Vp.copy()


def aggiungi_attributi(ob):
    me = ob.data
    for k, v in attr.items():
        a = me.attributes.new(k, 'FLOAT', 'POINT')
        a.data.foreach_set('value', v.astype(np.float32))
    a = me.attributes.new('riposo', 'FLOAT_VECTOR', 'POINT')       # coordinate a riposo (per le regioni)
    a.data.foreach_set('vector', Vriposo.astype(np.float32).reshape(-1))


# --------------------------------------------------------------------------------------
# materiali: costruttore di nodi
# --------------------------------------------------------------------------------------
def nodo(nt, tipo, **kw):
    n = nt.nodes.new(tipo)
    for k, v in kw.items():
        if k.startswith('i_'):
            n.inputs[k[2:].replace('_', ' ')].default_value = v
        else:
            setattr(n, k, v)
    return n


def link(nt, a, b):
    nt.links.new(a, b)


def srgb(c):
    c = np.array(c, float) / 255
    return tuple(np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)) + (1.0,)


def mix(nt, fac, a, b):
    """mescola due colori (socket o tuple) con un fattore (socket)."""
    m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MIX'
    link(nt, fac, m.inputs['Factor'])
    for s, v in ((m.inputs[6], a), (m.inputs[7], b)):
        if isinstance(v, tuple):
            s.default_value = v
        else:
            link(nt, v, s)
    return m.outputs[2]


def matematica(nt, op, a, b=None, clamp=False):
    m = nt.nodes.new('ShaderNodeMath'); m.operation = op; m.use_clamp = clamp
    for s, v in ((m.inputs[0], a), (m.inputs[1], b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            s.default_value = v
        else:
            link(nt, v, s)
    return m.outputs[0]


def liscio_tra(nt, x, a, b):
    """smoothstep(a, b, x)."""
    m = nt.nodes.new('ShaderNodeMapRange'); m.interpolation_type = 'SMOOTHSTEP'
    link(nt, x, m.inputs['Value']); m.inputs['From Min'].default_value = a; m.inputs['From Max'].default_value = b
    return m.outputs['Result']


def immagine(nt, file, colore=False):
    im = bpy.data.images.load(os.path.join(MPFB, 'textures', file))
    im.colorspace_settings.name = 'sRGB' if colore else 'Non-Color'
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = im
    return n


def sep(nt, sock):
    s = nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt, sock, s.inputs[0]); return s.outputs


# geometria di riferimento (riposo, metri): spalle, anche, caviglie, occhi
z_spalla = G['r-shoulder'][2]; z_anca = G['r-upper-leg'][2]; z_cav = G['r-ankle'][2]
x_spalla = abs(G['r-shoulder'][0])
TESSUTO = srgb((138, 154, 128))           # verde salvia
TESSUTO_SCURO = srgb((108, 122, 100))
UNGHIE = srgb((232, 186, 178))
SOPRAC = srgb((60, 42, 32))

# --------------------------------------------------------------------------------------
# pelle dai modelli biofisici
# --------------------------------------------------------------------------------------
BIO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'biologia', 'risultati')
OTTICA = json.load(open(os.path.join(BIO, 'ottica.json')))
SSS = json.load(open(os.path.join(BIO, 'sss_cycles.json')))['regioni']
PROP = json.load(open(os.path.join(PELLE, 'proporzioni_viso.json')))


def regione_cycles(reg):
    """colore di base e raggio (mm) per Cycles: calibrati sul Monte Carlo per viso e labbra; per le
    altre regioni l'albedo MC con la stessa correzione del viso e il raggio scalato come r medio MC."""
    if reg in SSS:
        f = SSS[reg]['finale']
        return np.array(f['base']), np.array(f['raggio_mm'])
    fv = SSS['viso']['finale']
    corr = np.array(fv['base']) / np.array(SSS['viso']['albedo_mc'])
    alb = np.array(OTTICA['pelle'][reg]['albedo_srgb_lineare'])
    r = np.array(fv['raggio_mm']) * np.array(OTTICA['pelle'][reg]['r_medio_mm_canali']) / \
        np.array(OTTICA['pelle']['viso']['r_medio_mm_canali'])
    return np.clip(alb * corr, 0, 1), r


REG = {k: regione_cycles(k) for k in ('viso', 'corpo', 'labbra', 'orecchio', 'palmo')}
for k, (b_, r_) in REG.items():
    print(f'pelle {k:8s} base {np.round(b_, 4)} raggio mm {np.round(r_, 3)}')


def colore_pelle(nt, per_cottura=False):
    """restituisce (colore, raggio_sss, rugosità, maschera_tessuto) come socket."""
    att = lambda n: nodo(nt, 'ShaderNodeAttribute', attribute_name=n).outputs
    rip = att('riposo')[1]
    x, y, z = sep(nt, rip)
    uv = nodo(nt, 'ShaderNodeUVMap', uv_map='UVMap').outputs[0]
    te = att('testa')[2]
    # regioni: corpo -> viso (testa e collo alto) -> orecchie -> palmi/piante -> labbra
    f_viso = liscio_tra(nt, te, 0.3, 0.7)
    col = mix(nt, f_viso, tuple(REG['corpo'][0]) + (1.0,), tuple(REG['viso'][0]) + (1.0,))
    rag = mix(nt, f_viso, tuple(REG['corpo'][1]) + (1.0,), tuple(REG['viso'][1]) + (1.0,))
    orc = immagine(nt, 'mpfb_ears.jpg'); link(nt, uv, orc.inputs[0])
    f_or = matematica(nt, 'MULTIPLY', liscio_tra(nt, orc.outputs['Color'], 0.2, 0.6), f_viso)
    col = mix(nt, f_or, col, tuple(REG['orecchio'][0]) + (1.0,))
    rag = mix(nt, f_or, rag, tuple(REG['orecchio'][1]) + (1.0,))
    f_pa = liscio_tra(nt, att('palmo')[2], 0.2, 0.8)
    col = mix(nt, f_pa, col, tuple(REG['palmo'][0]) + (1.0,))
    rag = mix(nt, f_pa, rag, tuple(REG['palmo'][1]) + (1.0,))
    lab = immagine(nt, 'mpfb_lips.jpg'); link(nt, uv, lab.inputs[0])
    f_lab = liscio_tra(nt, lab.outputs['Color'], 0.25, 0.75)
    col = mix(nt, f_lab, col, tuple(REG['labbra'][0]) + (1.0,))
    rag = mix(nt, f_lab, rag, tuple(REG['labbra'][1]) + (1.0,))
    # pelle uniforme: variazione di tono appena percettibile (±1,5%), a grana fine
    rumore = nodo(nt, 'ShaderNodeTexNoise', i_Scale=60.0, i_Detail=4.0, i_Roughness=0.5)
    link(nt, rip, rumore.inputs['Vector'])
    var = matematica(nt, 'ADD', 0.985, matematica(nt, 'MULTIPLY', rumore.outputs['Fac'], 0.03))
    m_ = nt.nodes.new('ShaderNodeMix'); m_.data_type = 'RGBA'; m_.blend_type = 'MULTIPLY'
    m_.inputs['Factor'].default_value = 1.0; link(nt, col, m_.inputs[6])
    cc = nt.nodes.new('ShaderNodeCombineColor'); link(nt, var, cc.inputs[0]); link(nt, var, cc.inputs[1]); link(nt, var, cc.inputs[2])
    link(nt, cc.outputs[0], m_.inputs[7]); col = m_.outputs[2]
    # unghie nude lucide
    un = immagine(nt, 'mpfb_fingernails.jpg'); link(nt, uv, un.inputs[0])
    un2 = immagine(nt, 'mpfb_toenails.jpg'); link(nt, uv, un2.inputs[0])
    f_un = matematica(nt, 'MAXIMUM', liscio_tra(nt, un.outputs['Color'], 0.3, 0.7),
                      liscio_tra(nt, un2.outputs['Color'], 0.3, 0.7))
    col = mix(nt, f_un, col, UNGHIE)
    # sopracciglia dipinte (base sotto le fibre; nella texture per MuJoCo sono tutto)
    for lato in ('l', 'r'):
        ex = G[f'{lato}-eye']; sx = float(np.sign(ex[0]))
        cx = float(ex[0] + 0.0035 * sx)
        t = matematica(nt, 'MULTIPLY', matematica(nt, 'DIVIDE', matematica(nt, 'SUBTRACT', x, cx), SOPR_MEZZA), sx)
        arco = matematica(nt, 'ADD', float(ex[2]), arco_sopracciglio_nodi(nt, t))
        spess = matematica(nt, 'SUBTRACT', 0.0034 / 2, matematica(nt, 'MULTIPLY', matematica(nt, 'ADD', t, 1.0), 0.0005))
        dist = matematica(nt, 'ABSOLUTE', matematica(nt, 'SUBTRACT', z, arco))
        dentro = matematica(nt, 'MULTIPLY', liscio_tra(nt, matematica(nt, 'DIVIDE', dist, spess), 1.15, 0.6),
                            liscio_tra(nt, matematica(nt, 'ABSOLUTE', t), 1.0, 0.85))
        davanti = liscio_tra(nt, y, float(ex[1] + 0.016), float(ex[1] + 0.008))
        pel = nodo(nt, 'ShaderNodeTexWave', wave_type='BANDS', bands_direction='X', i_Scale=420.0,
                   i_Distortion=6.0, i_Detail=2.0)
        link(nt, rip, pel.inputs['Vector'])
        f = matematica(nt, 'MULTIPLY', matematica(nt, 'MULTIPLY', dentro, davanti),
                       matematica(nt, 'ADD', 0.55 if per_cottura else 0.04,
                                  matematica(nt, 'MULTIPLY', pel.outputs['Fac'], 0.30 if per_cottura else 0.10)))
        col = mix(nt, f, col, SOPRAC)
    # cuoio capelluto: colore dei capelli sotto le ciocche (copre e serve a MuJoCo)
    cu = att('cuoio')[2]
    col = mix(nt, cu, col, tuple(COLORE_CAPELLI) + (1.0,))
    # abbigliamento: top sportivo e leggings a vita alta
    br = att('braccio')[2]
    non_br = matematica(nt, 'MULTIPLY', liscio_tra(nt, br, 0.6, 0.3), liscio_tra(nt, te, 0.6, 0.3))
    ax = matematica(nt, 'ABSOLUTE', x)
    davanti_t = liscio_tra(nt, y, 0.03, -0.01)               # 1 davanti, 0 dietro
    scollo = matematica(nt, 'MULTIPLY', 0.065, matematica(nt, 'MAXIMUM', matematica(nt, 'SUBTRACT', 1.0,
                        matematica(nt, 'DIVIDE', ax, 0.075)), 0.0))
    sup = mix_f(nt, davanti_t, z_spalla - 0.085, matematica(nt, 'SUBTRACT', z_spalla - 0.045, scollo))
    top_z = matematica(nt, 'MULTIPLY', liscio_tra(nt, z, z_spalla - 0.222, z_spalla - 0.217),
                       liscio_tra(nt, matematica(nt, 'SUBTRACT', z, sup), 0.003, -0.002))
    spalline = matematica(nt, 'MULTIPLY', liscio_tra(nt, matematica(nt, 'ABSOLUTE',
                          matematica(nt, 'SUBTRACT', ax, x_spalla * 0.46)), 0.0135, 0.0105),
                          liscio_tra(nt, z, z_spalla - 0.10, z_spalla - 0.09))
    top = matematica(nt, 'MULTIPLY', non_br, matematica(nt, 'MAXIMUM', top_z, spalline), True)
    legg_z = matematica(nt, 'MULTIPLY', liscio_tra(nt, z, z_anca + 0.105, z_anca + 0.100),
                        liscio_tra(nt, z, z_cav + 0.055, z_cav + 0.060))
    legg = matematica(nt, 'MULTIPLY', non_br, legg_z, True)
    tess = matematica(nt, 'MAXIMUM', top, legg)
    trama = nodo(nt, 'ShaderNodeTexNoise', i_Scale=900.0, i_Detail=2.0)
    link(nt, rip, trama.inputs['Vector'])
    col_t = mix(nt, matematica(nt, 'MULTIPLY', trama.outputs['Fac'], 0.5), TESSUTO, TESSUTO_SCURO)
    bordo = matematica(nt, 'MULTIPLY', tess, matematica(nt, 'SUBTRACT', 1.0, liscio_tra(nt, tess, 0.6, 0.98)))
    col_t = mix(nt, matematica(nt, 'MULTIPLY', bordo, 1.5, True), col_t, srgb((84, 96, 78)))
    col = mix(nt, tess, col, col_t)
    # rugosità: alfa GGX = rugosità², vicina alla pendenza di Beckmann m ~0,25-0,45 misurata sul
    # viso (Weyrich et al. 2006): pelle 0,58, viso 0,55, labbra 0,45; unghie 0,12, tessuto 0,72
    rug = mix_f(nt, f_viso, 0.58, 0.55)
    rug = mix_f(nt, f_lab, rug, 0.45)
    rug = mix_f(nt, f_un, rug, 0.12)
    rug = mix_f(nt, tess, rug, 0.72)
    rug = mix_f(nt, cu, rug, 0.5)
    return col, rag, rug, tess, f_lab


def mix_f(nt, fac, a, b):
    m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'FLOAT'
    link(nt, fac, m.inputs['Factor'])
    for s, v in ((m.inputs[2], a), (m.inputs[3], b)):
        if isinstance(v, (int, float)):
            s.default_value = v
        else:
            link(nt, v, s)
    return m.outputs[0]


# sopracciglia: arco in funzione di t (-1 testa, +1 coda), quota sopra il centro dell'occhio (m)
SOPR_MEZZA = 0.0175
def arco_sopracciglio(t):
    return 0.0168 + 0.0048 * np.exp(-((t - 0.35) / 0.62) ** 2) - 0.0040 * np.maximum(0, t - 0.35) ** 2


def arco_sopracciglio_nodi(nt, t):
    g = matematica(nt, 'EXPONENT', matematica(nt, 'MULTIPLY', -1.0, matematica(nt, 'POWER',
                   matematica(nt, 'DIVIDE', matematica(nt, 'SUBTRACT', t, 0.35), 0.62), 2.0)))
    coda = matematica(nt, 'POWER', matematica(nt, 'MAXIMUM', matematica(nt, 'SUBTRACT', t, 0.35), 0.0), 2.0)
    return matematica(nt, 'SUBTRACT', matematica(nt, 'ADD', 0.0168, matematica(nt, 'MULTIPLY', g, 0.0048)),
                      matematica(nt, 'MULTIPLY', coda, 0.0040))


def materiale_pelle(per_cottura=False):
    mat = bpy.data.materials.new('Pelle_Joi' + ('_cottura' if per_cottura else ''))
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nodo(nt, 'ShaderNodeOutputMaterial')
    col, rag, rug, tess, f_lab = colore_pelle(nt, per_cottura)
    if per_cottura:
        em = nodo(nt, 'ShaderNodeEmission'); link(nt, col, em.inputs['Color'])
        link(nt, em.outputs[0], out.inputs['Surface'])
        return mat
    bs = nodo(nt, 'ShaderNodeBsdfPrincipled')
    bs.subsurface_method = 'RANDOM_WALK_SKIN'
    link(nt, col, bs.inputs['Base Color']); link(nt, rug, bs.inputs['Roughness'])
    link(nt, matematica(nt, 'SUBTRACT', 1.0, tess), bs.inputs['Subsurface Weight'])
    link(nt, rag, bs.inputs['Subsurface Radius'])
    bs.inputs['Subsurface Scale'].default_value = 0.001          # raggi in mm
    bs.inputs['Subsurface IOR'].default_value = 1.4
    bs.inputs['Subsurface Anisotropy'].default_value = 0.8
    bs.inputs['IOR'].default_value = 1.4
    # film sottile di sebo e acqua: secondo lobo speculare stretto, debole (pelle luminosa)
    link(nt, matematica(nt, 'MULTIPLY', matematica(nt, 'SUBTRACT', 1.0, tess), 0.12), bs.inputs['Coat Weight'])
    bs.inputs['Coat Roughness'].default_value = 0.30; bs.inputs['Coat IOR'].default_value = 1.45
    link(nt, tess, bs.inputs['Sheen Weight']); bs.inputs['Sheen Roughness'].default_value = 0.4
    # microrilievo: pori fini e uniformi, righe verticali sottili sulle labbra, trama del tessuto
    rip = nodo(nt, 'ShaderNodeAttribute', attribute_name='riposo').outputs[1]
    pori = nodo(nt, 'ShaderNodeTexVoronoi', i_Scale=5200.0); link(nt, rip, pori.inputs['Vector'])
    grana = nodo(nt, 'ShaderNodeTexNoise', i_Scale=9000.0, i_Detail=2.0); link(nt, rip, grana.inputs['Vector'])
    righe = nodo(nt, 'ShaderNodeTexWave', wave_type='BANDS', bands_direction='X', i_Scale=2400.0, i_Distortion=3.0)
    link(nt, rip, righe.inputs['Vector'])
    h = matematica(nt, 'ADD', matematica(nt, 'MULTIPLY', pori.outputs['Distance'], 0.6),
                   matematica(nt, 'MULTIPLY', grana.outputs['Fac'], 0.4))
    h = mix_f(nt, matematica(nt, 'MULTIPLY', f_lab, 0.7), h, righe.outputs['Fac'])
    bump = nodo(nt, 'ShaderNodeBump', i_Strength=0.05, i_Distance=0.0002)
    link(nt, h, bump.inputs['Height'])
    link(nt, bump.outputs[0], bs.inputs['Normal'])
    link(nt, bs.outputs[0], out.inputs['Surface'])
    return mat


def materiale_occhi_cottura():
    """per la texture MuJoCo: l'iride e la sclera dei modelli proiettate sugli occhi MakeHuman."""
    mat = bpy.data.materials.new('Occhi_Joi_cottura')
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nodo(nt, 'ShaderNodeOutputMaterial')
    loc = nodo(nt, 'ShaderNodeAttribute', attribute_name='occhio').outputs[1]   # (r_mm, angolo, davanti)
    r, ang, av = sep(nt, loc)
    r_mod = matematica(nt, 'DIVIDE', r, SCALA_OCCHIO_MM)                         # mm del modello
    xx = matematica(nt, 'MULTIPLY', r_mod, nodo_trig(nt, 'COSINE', ang))
    yy = matematica(nt, 'MULTIPLY', r_mod, nodo_trig(nt, 'SINE', ang))
    R_img = bo.R_LIMBO + 0.05
    cv = nt.nodes.new('ShaderNodeCombineXYZ')
    link(nt, matematica(nt, 'ADD', 0.5, matematica(nt, 'DIVIDE', xx, 2 * R_img)), cv.inputs[0])
    link(nt, matematica(nt, 'ADD', 0.5, matematica(nt, 'DIVIDE', yy, 2 * R_img)), cv.inputs[1])
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = IMG_IRIDE_BL; tx.extension = 'EXTEND'
    link(nt, cv.outputs[0], tx.inputs[0])
    sclera = tuple(OTTICA['sclera']['albedo_srgb_lineare']) + (1.0,)
    col = mix(nt, matematica(nt, 'MULTIPLY', liscio_tra(nt, r_mod, bo.R_LIMBO + 0.2, bo.R_LIMBO - 0.2), av),
              sclera, tx.outputs['Color'])
    em = nodo(nt, 'ShaderNodeEmission'); link(nt, col, em.inputs['Color'])
    link(nt, em.outputs[0], out.inputs['Surface'])
    return mat


def nodo_trig(nt, op, a):
    return matematica(nt, op, a)


def materiale_invisibile():
    mat = bpy.data.materials.new('Invisibile')
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nodo(nt, 'ShaderNodeOutputMaterial'); tr = nodo(nt, 'ShaderNodeBsdfTransparent')
    link(nt, tr.outputs[0], out.inputs['Surface'])
    return mat


# --------------------------------------------------------------------------------------
# occhio anatomico: dimensione dell'orbita, pupilla, texture dell'iride e della sclera
# --------------------------------------------------------------------------------------
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_occhio as bo
import blender_capelli as bc
idx_gr = {}
for g, f in Ff:
    idx_gr.setdefault(g, set()).update(c[0] for c in f)
# Il bulbo MakeHuman ha raggio ~15,6 mm (guscio su cui sono modellate le palpebre), contro ~12 mm
# dell'occhio adulto. Cornea, iride e pupilla restano a misura umana (Navarro: iride visibile
# 11,7 mm); solo la sclera prende il raggio del bulbo MakeHuman, perché le palpebre vi appoggino.
# L'occhio arretra di quanto la cornea sporgerebbe oltre il guscio al bordo delle palpebre.
R_BULBO = float(np.median([np.linalg.norm(Vf[i] - CO['l']) for i in idx_gr['helper-l-eye']]))
bo.imposta_sclera(R_BULBO * 1000)
SCALA_OCCHIO = 0.001                                   # metri per mm del modello: misura reale
SCALA_OCCHIO_MM = 1.0
_r = 5.0                                               # mm dall'asse: bordo delle palpebre
ARRETRA_MM = max(0.0, math.hypot(_r, bo.Z_APICE - float(bo.sag(_r))) - R_BULBO * 1000) + 0.05
# pupilla: Watson & Yellott (2012) per la luminanza media della scena del ritratto
LUMINANZA_SCENA = float(os.environ.get('JOI_LUMINANZA', '60'))      # cd/m², interno ben illuminato
def diametro_pupilla(L, campo=2827.0, eta=25.0):
    F = L * campo
    x_ = (F / 846.0) ** 0.41
    D = 7.75 - 5.75 * x_ / (x_ + 2)
    return D + (eta - 28.58) * (0.02132 - 0.009562 * D)
D_ENTRATA = diametro_pupilla(LUMINANZA_SCENA)
R_PUPILLA = D_ENTRATA / bo.INGRANDIMENTO_PUPILLA / 2 / SCALA_OCCHIO_MM   # raggio reale, mm del modello
IMG_IRIDE, RILIEVO_IRIDE, CONTROLLO_IRIDE = bo.texture_iride(OTTICA['iride']['albedo_srgb_lineare'], R_PUPILLA)
IMG_SCLERA = bo.texture_sclera(OTTICA['sclera']['albedo_srgb_lineare'])
MAT_SCL, MAT_IRI, MAT_COR, MAT_FON = bo.materiali(bpy, OUT, IMG_IRIDE, IMG_SCLERA, RILIEVO_IRIDE)
IMG_IRIDE_BL = [n for n in MAT_IRI.node_tree.nodes if n.type == 'TEX_IMAGE'][0].image
print(f'occhio: raggio bulbo MakeHuman {R_BULBO * 1000:.2f} mm, arretrato {ARRETRA_MM:.2f} mm; pupilla d\'entrata '
      f'{D_ENTRATA:.2f} mm a {LUMINANZA_SCENA} cd/m²; iride media {np.round(CONTROLLO_IRIDE["media_verificata"], 4)}')
# colore dei capelli (melanina dal genotipo) e colore medio per cuoio capelluto e MuJoCo
MEL_CAPELLI = OTTICA['capelli']['melanina']; ROSSO_CAPELLI = OTTICA['capelli']['rossore']
COLORE_CAPELLI = np.array(srgb((74, 50, 36))[:3])       # provvisorio; misurato sul render più avanti

# --------------------------------------------------------------------------------------
# oggetto pelle (corpo + occhi MakeHuman) con le UV della pelle MuJoCo
# --------------------------------------------------------------------------------------
pelle = crea_mesh('Pelle', Vp, facce_corpo, VTp)
aggiungi_attributi(pelle)
# coordinate locali degli occhi MakeHuman (per la cottura dell'iride sulla texture MuJoCo)
occ = np.zeros((len(Vp), 3), np.float32)
for i, v in enumerate(Vp):
    lato = 'l' if v[0] > 0 else 'r'
    c = CO[lato]
    dx, dz = v[0] - c[0], v[2] - c[2]
    occ[i] = (1000 * math.hypot(dx, dz), math.atan2(dz, dx), 1.0 if v[1] < c[1] - 0.004 else 0.0)
a = pelle.data.attributes.new('occhio', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', occ.reshape(-1))
# palmi e piante: lato palmare della mano (normale opposta al dorso) e pianta del piede
NV = np.array([v.normal[:] for v in pelle.data.vertices])
dom_s = np.array([str(o) for o in DOM[ORIG]])
palmo = np.zeros(len(Vp), np.float32)
MANO = ('metacarpal', 'finger', 'thumb', 'wrist', 'hand')
for sx in (-1, 1):
    m = np.array([d.startswith(MANO) for d in dom_s]) & (np.sign(Vp[:, 0]) == sx)
    if m.sum() < 10:
        continue
    Q = Vp[m]; cq = Q.mean(0)
    _, _, Wt = np.linalg.svd(Q - cq, full_matrices=False)
    n_p = Wt[2]                                          # direzione di minore estensione: normale al palmo
    dita = Vp[m & np.array([d.startswith('finger') for d in dom_s])]
    meta = Vp[m & np.array([d.startswith('metacarpal') for d in dom_s])]
    if len(dita) and len(meta) and np.dot(dita.mean(0) - meta.mean(0), n_p) < 0:
        n_p = -n_p                                       # le dita si piegano verso il palmo
    palmo[m] = np.clip((NV[m] @ n_p - 0.2) / 0.5, 0, 1)
PIEDE = ('foot', 'toe')
m = np.array([d.startswith(PIEDE) for d in dom_s])
palmo[m] = np.maximum(palmo[m], np.clip((-NV[m, 2] - 0.4) / 0.4, 0, 1))
a = pelle.data.attributes.new('palmo', 'FLOAT', 'POINT'); a.data.foreach_set('value', palmo)
n_facce_corpo = sum(1 for g, f in Ff if g == 'body')
# BVH della pelle (riposo)
bvh = BVHTree.FromPolygons([tuple(v) for v in Vp], [[c[0] for c in f] for f in facce_corpo[:n_facce_corpo]])
testa_v = Vp[attr['testa'] > 0.5]
z_occhi = (G['l-eye'][2] + G['r-eye'][2]) / 2
Hc = Vp[(attr['testa'] > 0.5) & (Vp[:, 2] > z_occhi - 0.01)]
centro_t = np.array([0.0, (Hc[:, 1].max() + Hc[:, 1].min()) / 2, z_occhi - 0.005])
semiassi = np.array([np.abs(Hc[:, 0]).max(), (Hc[:, 1].max() - Hc[:, 1].min()) / 2, Hc[:, 2].max() - centro_t[2]])
print('testa: centro', centro_t.round(3), 'semiassi', semiassi.round(3))

# --------------------------------------------------------------------------------------
# capelli: caschetto ondulato con frangia (curve)
# --------------------------------------------------------------------------------------
Z = PROP['z']
Z_TRICHION = Z['trichion']
# radici: campionamento uniforme per area delle facce dell'aiuto capelli, proiettate sulla pelle
facce_h = [[c[0] for c in f] for g, f in Ff if g == 'helper-hair']
tri = []
for f in facce_h:
    for k in range(1, len(f) - 1):
        tri.append((f[0], f[k], f[k + 1]))
tri = np.array(tri)
cen = Vf[tri].mean(1)
vicino_ = np.array([bvh.find_nearest(Vector(c))[3] < 0.02 for c in cen])
tri = tri[vicino_ & (cen[:, 2] > z_occhi - 0.06)]
A_ = np.linalg.norm(np.cross(Vf[tri[:, 1]] - Vf[tri[:, 0]], Vf[tri[:, 2]] - Vf[tri[:, 0]]), axis=1) / 2
N_RADICI = int(os.environ.get('JOI_CIOCCHE', '140000'))
scelti = rng.choice(len(tri), N_RADICI, p=A_ / A_.sum())
u_, v_ = rng.random(N_RADICI), rng.random(N_RADICI)
ri = u_ + v_ > 1; u_[ri], v_[ri] = 1 - u_[ri], 1 - v_[ri]
P = Vf[tri[scelti, 0]] + u_[:, None] * (Vf[tri[scelti, 1]] - Vf[tri[scelti, 0]]) + v_[:, None] * (Vf[tri[scelti, 2]] - Vf[tri[scelti, 0]])
radici, normali = [], []
for p in P:
    loc, nor, _, _ = bvh.find_nearest(Vector(p))
    radici.append(np.array(loc)); normali.append(np.array(nor))
radici = np.array(radici); normali = np.array(normali)
# attaccatura anatomica: al trichion sulla fronte (terzo superiore = terzo medio), più bassa alle
# tempie e sopra le orecchie, bassa sulla nuca; irregolare e rada ai bordi
def attaccatura(P_):
    dxy_ = P_[:, :2] - centro_t[:2]
    av = -dxy_[:, 1] / (np.linalg.norm(dxy_, axis=1) + 1e-9)          # 1 davanti, -1 dietro
    return Z_TRICHION - 0.060 + 0.060 * np.maximum(av, 0) ** 1.6 - 0.075 * np.maximum(-av, 0) ** 1.2
margine = radici[:, 2] - attaccatura(radici)
ok = margine > rng.normal(0.0, 0.0035, len(radici)) + 0.006 * rng.random(len(radici)) ** 3
radici, normali = radici[ok], normali[ok]
NC = len(radici)
from mathutils.kdtree import KDTree
kd = KDTree(NC)
for k, r in enumerate(radici):
    kd.insert(Vector(r), k)
kd.balance()
cuoio = np.array([0.85 * np.clip((0.007 - kd.find(Vector(v))[2]) / 0.007, 0, 1) ** 1.5 if attr['testa'][i] > 0.5 else 0.0
                  for i, v in enumerate(Vp)], np.float32)
a = pelle.data.attributes.new('cuoio', 'FLOAT', 'POINT'); a.data.foreach_set('value', cuoio)

def vicino_pelle(p):
    loc, nor, _, _ = bvh.find_nearest(Vector(p))
    return loc, nor
ex_l = G['l-eye']
Z_FRANGIA = ex_l[2] + float(arco_sopracciglio(0.35)) + 0.0030       # sfiora il punto più alto del sopracciglio
Z_TAGLIO = Z['menton'] + 0.006                                      # caschetto all'altezza del mento
chioma = bc.Chioma(vicino_pelle, centro_t, semiassi, Z_FRANGIA, Z_TAGLIO, rng=np.random.default_rng(21))
N_GUIDE = int(os.environ.get('JOI_GUIDE', '1600'))
curve_pos, raggio, GUIDE, FRANGIA_G = bc.genera(chioma, radici, normali, N_GUIDE, None,
                                                 rng=np.random.default_rng(22))
print(f'capelli: radici {NC}, guide {len(GUIDE)} (frangia {int(FRANGIA_G.sum())}), ciocche {len(curve_pos)}')


def crea_curve(nome, pos, rag, mat):
    hc = bpy.data.hair_curves.new(nome)
    n, m_ = pos.shape[:2]
    hc.add_curves([m_] * n)
    hc.position_data.foreach_set('vector', pos.astype(np.float32).reshape(-1))
    a = hc.attributes.get('radius') or hc.attributes.new('radius', 'FLOAT', 'POINT')
    a.data.foreach_set('value', rag.astype(np.float32).reshape(-1))
    ob = bpy.data.objects.new(nome, hc)
    scena.collection.objects.link(ob)
    hc.materials.append(mat)
    return ob


def materiale_capelli(nome, melanina, rossore, rug=0.28, casuale=0.12):
    mat = bpy.data.materials.new(nome)
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nodo(nt, 'ShaderNodeOutputMaterial')
    h = nodo(nt, 'ShaderNodeBsdfHairPrincipled', parametrization='MELANIN')
    h.inputs['Melanin'].default_value = melanina; h.inputs['Melanin Redness'].default_value = rossore
    h.inputs['Roughness'].default_value = rug; h.inputs['Radial Roughness'].default_value = 0.3
    h.inputs['Coat'].default_value = 0.1; h.inputs['Random Color'].default_value = casuale
    h.inputs['Random Roughness'].default_value = 0.1
    link(nt, h.outputs[0], out.inputs['Surface'])
    return mat


mat_cap = materiale_capelli('Capelli_Joi', MEL_CAPELLI, ROSSO_CAPELLI, 0.26, 0.10)
capelli = crea_curve('Capelli', curve_pos, raggio, mat_cap)


# sopracciglia arcuate e ben definite: testa più folta con peli verso l'alto, poi lungo l'arco
def sopracciglia():
    pos, rag = [], []
    for lato in ('l', 'r'):
        ex = G[f'{lato}-eye']; sx = np.sign(ex[0]); cx = ex[0] + 0.0035 * sx
        for _ in range(650):
            t = rng.uniform(-1, 1)
            arco = ex[2] + arco_sopracciglio(t)
            sp = (0.0034 - 0.0010 * (t + 1)) / 2
            p = np.array([cx + t * sx * SOPR_MEZZA, ex[1] - 0.03, arco + rng.uniform(-1, 1) * sp * (1 - 0.3 * rng.random())])
            hit = bvh.ray_cast(Vector(p), Vector((0, 1, 0)))
            if hit[0] is None:
                continue
            r0 = np.array(hit[0]); n0 = np.array(hit[1])
            dt = 0.01
            pend = (arco_sopracciglio(t + dt) - arco_sopracciglio(t - dt)) / (2 * dt * SOPR_MEZZA)
            tang_arco = np.array([sx, 0, pend])
            su = np.array([0, 0, 1.0])
            w = np.clip((-t + 0.1) / 0.7, 0, 1)                    # testa: verso l'alto
            d = (1 - w) * tang_arco / np.linalg.norm(tang_arco) + w * (su + 0.35 * sx * np.array([1, 0, 0]))
            d = d - n0 * np.dot(d, n0); d /= np.linalg.norm(d)
            L = rng.uniform(0.006, 0.009) * (1 - 0.25 * max(0, t))
            pts = [r0 + n0 * 0.0002 + d * L * s + n0 * 0.0008 * math.sin(math.pi * s * 0.8) for s in np.linspace(0, 1, 5)]
            pos.append(pts); rag.append([0.000045, 0.00004, 0.000035, 0.000025, 0.00001])
    return np.array(pos), np.array(rag)


ps, rs = sopracciglia()
crea_curve('Sopracciglia', ps, rs, materiale_capelli('Sopracciglia_Joi', min(1.0, MEL_CAPELLI + 0.08), ROSSO_CAPELLI, 0.35, 0.05))


# ciglia: radici sul bordo libero delle palpebre, trovato come contorno della rima palpebrale in
# una mappa di profondità frontale (dove il bulbo smette di essere visibile)
import proporzioni_viso as pv


def bordo_palpebre():
    gr = {'body': 0, 'helper-l-eye': 1, 'helper-r-eye': 2}
    tri_, et_ = pv._triangoli(Ff, gr)
    zc = (CO['l'][2] + CO['r'][2]) / 2
    passo = 0.0001
    Y, E, A, xs, zs = pv.mappa_profondita(Vf, tri_, et_, np.zeros((len(Vf), 1)), -0.07, 0.07, zc - 0.02, zc + 0.02, passo)
    bordi = {}
    for lato, e in (('l', 1), ('r', 2)):
        sopra, sotto = [], []
        for i in np.nonzero((E == e).any(0))[0]:
            jj = np.nonzero(E[:, i] == e)[0]
            for j, su in ((jj.max() + 2, True), (jj.min() - 2, False)):
                if 0 <= j < len(zs) and E[j, i] == 0:
                    (sopra if su else sotto).append((xs[i], Y[j, i], zs[j]))
        bordi[lato] = (np.array(sopra), np.array(sotto))
    return bordi


BORDI = bordo_palpebre()


def ciglia():
    pos, rag = [], []
    for lato in ('l', 'r'):
        c = CO[lato]; sx = np.sign(c[0])
        for sopra, B in ((True, BORDI[lato][0]), (False, BORDI[lato][1])):
            if len(B) < 5:
                continue
            B = B[np.argsort(B[:, 0])]
            x0, x1 = B[:, 0].min(), B[:, 0].max()
            # ciuffetti di 3-5 ciglia che convergono in punta (come le ciglia vere)
            for _ in range(34 if sopra else 22):
                u_c = rng.uniform(0.05, 0.96)
                n_c = rng.integers(3, 6) if sopra else rng.integers(2, 5)
                lat = 2 * u_c - 1 if sx > 0 else 1 - 2 * u_c        # -1 canto interno, +1 esterno
                if sopra:
                    Lc = rng.uniform(0.0075, 0.0100) * (0.6 + 0.4 * np.exp(-((lat - 0.35) / 0.7) ** 2))
                else:
                    Lc = rng.uniform(0.0025, 0.0040) * (0.6 + 0.4 * np.exp(-((lat - 0.3) / 0.7) ** 2))
                punte = []
                for k in range(n_c):
                    u = np.clip(u_c + rng.normal(0, 0.012), 0.02, 0.98)
                    xq = x0 + u * (x1 - x0)
                    b = np.array([xq, np.interp(xq, B[:, 0], B[:, 1]), np.interp(xq, B[:, 0], B[:, 2])])
                    b = b + np.array([0, 0.00025 * rng.random(), (0.0003 if sopra else -0.0002) * rng.random()])
                    fuori = np.array([b[0] - c[0], 0, 0]); fuori /= np.linalg.norm(fuori) + 1e-9
                    avanti = np.array([0, -1.0, 0]); ver = np.array([0, 0, 1.0 if sopra else -1.0])
                    L = Lc * rng.uniform(0.85, 1.1)
                    apri = 0.35 * max(0.0, lat) ** 1.5 + rng.normal(0, 0.12)   # ventaglio verso l'esterno, ciglio per ciglio
                    curva = rng.uniform(0.9, 1.9) if sopra else rng.uniform(0.2, 0.6)   # curvatura individuale
                    if not sopra:
                        apri += 0.25 + 0.35 * max(0.0, lat)                   # le inferiori puntano in fuori
                    lato_ = np.array([1.0, 0, 0]) * rng.normal(0, 0.10)
                    pts = [b]
                    for s_ in np.linspace(0, 1, 8)[1:]:
                        # escono in avanti dal bordo e si incurvano verso l'alto (o il basso)
                        d = avanti * (0.8 - 0.7 * s_) + ver * (0.15 + curva * s_ ** 2) + fuori * apri + lato_
                        pts.append(pts[-1] + d / np.linalg.norm(d) * L / 7)
                    punte.append(np.array(pts))
                media = np.mean([q[-1] for q in punte], 0)
                for q in punte:
                    w_ = np.linspace(0, 1, 8) ** 2 * (0.55 if sopra else 0.2)
                    q = q + w_[:, None] * (media - q[-1])
                    pos.append(q); rag.append(np.linspace(0.000045, 0.000008, 8))
    return np.array(pos), np.array(rag)


pc, rc = ciglia()
crea_curve('Ciglia', pc, rc, materiale_capelli('Ciglia_Joi', 1.0, 0.1, 0.55, 0.0))
print('sopracciglia', len(ps), 'ciglia', len(pc))

# occhi anatomici al posto dei bulbi MakeHuman (che restano solo per la texture MuJoCo)
OCCHI = {}
for lato in ('l', 'r'):
    OCCHI[lato] = bo.crea(bpy, bmesh, f'Occhio_{lato}', CO[lato] + np.array([0, ARRETRA_MM / 1000, 0]), SCALA_OCCHIO, MAT_SCL, MAT_IRI, MAT_COR, MAT_FON,
                          (RILIEVO_IRIDE, bo.R_LIMBO + 0.05), R_PUPILLA)
    OCCHI[lato].rotation_mode = 'QUATERNION'


def guarda(punto):
    """ruota gli occhi perché l'asse ottico (+Z locale) punti verso il punto (convergenza)."""
    for lato, ob in OCCHI.items():
        d = Vector(punto) - ob.matrix_world.translation
        ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())


guarda((0, -1.0, z_occhi))
mat_p, mat_inv = materiale_pelle(), materiale_invisibile()
pelle.data.materials.append(mat_p); pelle.data.materials.append(mat_inv)
for k, p in enumerate(pelle.data.polygons):
    p.material_index = 0 if k < n_facce_corpo else 1

# --------------------------------------------------------------------------------------
# colore medio dei capelli misurato in Cycles (per il cuoio capelluto e per MuJoCo):
# un campione di ciocche parallele sotto un cielo bianco uniforme, camera ortografica
# --------------------------------------------------------------------------------------
def colore_medio_capelli():
    sc = bpy.data.scenes.new('campione_capelli')
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 64
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.render.resolution_x = sc.render.resolution_y = 64
    sc.render.image_settings.file_format = 'OPEN_EXR'
    w = bpy.data.worlds.new('bianco'); sc.world = w
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (1, 1, 1, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.0
    n = 4000
    pos = np.zeros((n, 8, 3)); xs = rng.uniform(-0.01, 0.01, n); zs = rng.uniform(-0.002, 0.0, n)
    for k in range(8):
        pos[:, k] = np.c_[xs, np.full(n, -0.02 + 0.04 * k / 7), zs]
    hc = bpy.data.hair_curves.new('campione'); hc.add_curves([8] * n)
    hc.position_data.foreach_set('vector', pos.astype(np.float32).reshape(-1))
    a = hc.attributes.get('radius') or hc.attributes.new('radius', 'FLOAT', 'POINT')
    a.data.foreach_set('value', np.full(n * 8, 0.000055, np.float32))
    hc.materials.append(mat_cap)
    ob = bpy.data.objects.new('campione', hc); sc.collection.objects.link(ob)
    cd = bpy.data.cameras.new('cc'); cd.type = 'ORTHO'; cd.ortho_scale = 0.012; cd.clip_start = 0.001
    co = bpy.data.objects.new('cc', cd); sc.collection.objects.link(co); sc.camera = co
    co.location = (0, 0, 0.05)
    sc.render.filepath = os.path.join(OUT, 'campione_capelli.exr')
    bpy.ops.render.render(write_still=True, scene=sc.name)
    im = bpy.data.images.load(sc.render.filepath)
    px = np.array(im.pixels[:]).reshape(-1, 4)[:, :3].mean(0)
    bpy.data.images.remove(im); bpy.data.scenes.remove(sc)
    os.remove(os.path.join(OUT, 'campione_capelli.exr'))
    return px


COLORE_CAPELLI = colore_medio_capelli()
print('colore medio dei capelli (sRGB lineare, cielo bianco):', COLORE_CAPELLI.round(4))
# il materiale della pelle legge COLORE_CAPELLI al momento della costruzione: si rifà
pelle.data.materials[0] = materiale_pelle()
mat_p = pelle.data.materials[0]

# --------------------------------------------------------------------------------------
# cottura della texture della pelle (4096²) sulle UV MuJoCo
# --------------------------------------------------------------------------------------
scena.render.engine = 'CYCLES'
scena.cycles.device = 'CPU'
TEX = int(os.environ.get('JOI_TEX', '4096'))
img = bpy.data.images.new('pelle_cotta', TEX, TEX, alpha=False)
img.colorspace_settings.name = 'sRGB'
mat_pc, mat_oc = materiale_pelle(True), materiale_occhi_cottura()
pelle.data.materials[0] = mat_pc; pelle.data.materials[1] = mat_oc
for mt in (mat_pc, mat_oc):
    n = mt.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img
    mt.node_tree.nodes.active = n
for o in scena.objects:
    o.select_set(False)
pelle.select_set(True); bpy.context.view_layer.objects.active = pelle
scena.cycles.samples = 1
scena.render.bake.margin = 12
bpy.ops.object.bake(type='EMIT', margin=12, use_clear=True)
img.filepath_raw = os.path.join(OUT, 'pelle_joi.png'); img.file_format = 'PNG'; img.save()
print('texture della pelle cotta', TEX)
pelle.data.materials[0] = mat_p; pelle.data.materials[1] = mat_inv

# --------------------------------------------------------------------------------------
# capelli per MuJoCo: guscio sul cuoio capelluto + una ciocca-nastro per guida (due facce)
# --------------------------------------------------------------------------------------
def capelli_mesh():
    V, UV, F, anc = [], [], [], []
    # guscio: aiuto MakeHuman proiettato appena sopra la pelle, solo dentro l'attaccatura
    mappa = {}
    facce_cap = []
    for f in facce_h:
        c = Vf[f].mean(0)
        if c[2] > attaccatura(c[None])[0] + 0.004 and bvh.find_nearest(Vector(c))[3] < 0.02:
            facce_cap.append(f)
    for i in sorted({i for f in facce_cap for i in f}):
        loc, nor, idx, _ = bvh.find_nearest(Vector(Vf[i]))
        q = np.array(loc) + np.array(nor) * 0.003
        mappa[i] = len(V); V.append(q); UV.append([0.02, 0.5])
    for f in facce_cap:
        F.append([mappa[i] for i in f])
    # nastri: larghezza 12 mm, distesi sulla superficie della chioma
    for k, g in enumerate(GUIDE):
        t = np.gradient(g, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12
        fuori = g - centro_t; fuori /= np.linalg.norm(fuori, axis=1, keepdims=True)
        b = np.cross(t, fuori); b /= np.linalg.norm(b, axis=1, keepdims=True) + 1e-12
        largh = 0.006 * (1 - 0.35 * np.linspace(0, 1, len(g)) ** 2)
        u0 = rng.random() * 0.8
        base = len(V)
        for j, p in enumerate(g):
            V.append(p - b[j] * largh[j] + fuori[j] * 0.0006); V.append(p + b[j] * largh[j] + fuori[j] * 0.0006)
            v_ = 1 - j / (len(g) - 1)
            UV.append([u0, v_]); UV.append([u0 + 0.2, v_])
        for j in range(len(g) - 1):
            a0, a1, b0, b1 = base + 2 * j, base + 2 * j + 1, base + 2 * j + 2, base + 2 * j + 3
            F.append([a0, a1, b1, b0]); F.append([a0, b0, b1, a1])        # due facce
    V = np.array(V)
    # legame: vertice della testa più vicino (rigido con la testa)
    for q in V:
        anc.append(int(np.argmin(np.linalg.norm(testa_v - q, axis=1))))
    return V, np.array(UV), F, anc


Vc, UVc, Fc, ANc = capelli_mesh()
indice_testa = np.where(attr['testa'] > 0.5)[0]
vert_orig_cap = [int(ORIG[indice_testa[a]]) for a in ANc]
with open(os.path.join(OUT, 'capelli_joi.obj'), 'w') as o:
    o.write('# Joi: capelli (guscio + ciocche-nastro del caschetto) da Blender, metri, z in alto\nmtllib capelli_joi.mtl\n')
    for v in Vc:
        o.write(f'v {v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n')
    for u in UVc:
        o.write(f'vt {u[0]:.6f} {u[1]:.6f}\n')
    o.write('usemtl capelli\n')
    for f in Fc:
        o.write('f ' + ' '.join(f'{i + 1}/{i + 1}' for i in f) + '\n')
with open(os.path.join(OUT, 'capelli_joi.mtl'), 'w') as o:
    o.write('newmtl capelli\nKd 1 1 1\nmap_Kd capelli_joi.png\n')
json.dump({'vertici_originali': vert_orig_cap}, open(os.path.join(OUT, 'capelli_joi.json'), 'w'))
# texture a fili: colore medio misurato in Cycles, fili più chiari e più scuri, punte un po' più chiare
T2 = 1024
lin2srgb = lambda c: np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(np.clip(c, 0, None), 1 / 2.4) - 0.055)
base_c = lin2srgb(COLORE_CAPELLI) * 255
fili = rng.normal(0, 1, T2); fili = np.convolve(fili, np.ones(3) / 3, 'same')
tex = np.tile(base_c, (T2, T2, 1))
tex *= (1 + 0.30 * fili)[None, :, None]
lungo = np.linspace(0, 1, T2)[:, None, None]
tex *= 1 + 0.10 * np.sin(lungo * 14 + fili[None, :, None])
tex[:T2 // 50] = base_c * 0.6                                  # bordo sinistro dell'atlante: guscio
from PIL import Image
Image.fromarray(np.clip(tex, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'capelli_joi.png'))
print('capelli MuJoCo: vertici', len(Vc), 'facce', len(Fc))

# --------------------------------------------------------------------------------------
# posa (dalla simulazione MuJoCo) e render Cycles
# --------------------------------------------------------------------------------------
TESTA_OGGETTI = ['Capelli', 'Sopracciglia', 'Ciglia'] + [o.name for o in OCCHI.values()]
# La mesh della pelle (pelle_joi.obj) ha i vertici sdoppiati lungo le cuciture delle UV: per Cycles
# sono fessure (la diffusione random walk ne esce, le normali si spezzano: righe chiare sul viso).
# Si saldano i vertici coincidenti; le UV restano per angolo di faccia, gli attributi coincidono.
n_prima = len(pelle.data.vertices)
bm = bmesh.new(); bm.from_mesh(pelle.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
bm.to_mesh(pelle.data); bm.free(); pelle.data.update()
from scipy.spatial import cKDTree
CO_SALD = np.array([v.co[:] for v in pelle.data.vertices])
DA_SALD = cKDTree(Vp).query(CO_SALD)[1]                  # vertice originale per ogni vertice saldato
print('pelle: vertici', n_prima, '->', len(CO_SALD), '(cuciture UV saldate)')
# Suddivisione Catmull-Clark (2 livelli) solo nel render: sulla mesh a pochi poligoni con normali
# smussate il random walk di Cycles vede le facce piatte e lascia righe chiare lungo gli spigoli.
# Dopo la cottura: la texture per MuJoCo resta sulla mesh originale.
sud = pelle.modifiers.new('suddivisione', 'SUBSURF'); sud.levels = 0; sud.render_levels = 2
sud.uv_smooth = 'PRESERVE_BOUNDARIES'
# La superficie suddivisa si ritira un poco (fino a ~1,5 mm sul bordo delle palpebre): le radici di
# capelli, sopracciglia e ciglia si riappoggiano sul punto più vicino della pelle suddivisa (senza i
# bulbi MakeHuman nascosti), traslando tutto il filo.
sud.levels = 2
_ev = pelle.evaluated_get(bpy.context.evaluated_depsgraph_get()); _me = _ev.to_mesh()
_Vs = [v.co[:] for v in _me.vertices]
_Fs = [p_.vertices[:] for p_ in _me.polygons if p_.material_index == 0]
BVH_SUD = BVHTree.FromPolygons(_Vs, _Fs)
_ev.to_mesh_clear(); sud.levels = 0
for _nome in ('Capelli', 'Sopracciglia', 'Ciglia'):
    _hc = scena.objects[_nome].data; _n = len(_hc.curves); _m = len(_hc.points) // _n
    _P = np.zeros(_n * _m * 3, np.float32); _hc.position_data.foreach_get('vector', _P); _P = _P.reshape(_n, _m, 3)
    _spost = []
    for _i in range(_n):
        _loc, _nor, _idx, _d = BVH_SUD.find_nearest(Vector(_P[_i, 0].tolist()))
        if _loc is not None and _d < 0.004:
            _q = np.array(_loc) + np.array(_nor) * 0.0001
            _spost.append(np.linalg.norm(_q - _P[_i, 0])); _P[_i] += _q - _P[_i, 0]
    _hc.position_data.foreach_set('vector', _P.reshape(-1)); _hc.update_tag()
    print(f'{_nome}: radici riappoggiate sulla pelle suddivisa, spostamento mediano {np.median(_spost) * 1000:.2f} mm, max {np.max(_spost) * 1000:.2f} mm')
if POSA:
    Vposa = np.load(POSA)[:len(Vp)]
    A0 = Vp[indice_testa]; A1 = Vposa[indice_testa]
    c0, c1 = A0.mean(0), A1.mean(0)
    U, S_, Wt = np.linalg.svd((A0 - c0).T @ (A1 - c1))
    D = np.eye(3); D[2, 2] = np.sign(np.linalg.det(Wt.T @ U.T))
    R = Wt.T @ D @ U.T
    M4 = Matrix.Identity(4)
    for i in range(3):
        for j in range(3):
            M4[i][j] = R[i, j]
        M4[i][3] = (c1 - R @ c0)[i]
    pelle.data.vertices.foreach_set('co', Vposa[DA_SALD].astype(np.float32).reshape(-1))
    pelle.data.update()
    for nome in TESTA_OGGETTI:
        ob = scena.objects[nome]
        ob.matrix_world = M4 @ ob.matrix_world

# luci, mondo, camera
mondo = bpy.data.worlds.new('Mondo'); scena.world = mondo
bg = mondo.node_tree.nodes['Background']; bg.inputs['Color'].default_value = srgb((40, 44, 52)); bg.inputs['Strength'].default_value = 0.35


def luce(nome, tipo, pos, energia, colore, dim=1.0, mira=(0, 0, 1.0)):
    l = bpy.data.lights.new(nome, tipo); l.energy = energia; l.color = colore
    if tipo == 'AREA':
        l.size = dim
    ob = bpy.data.objects.new(nome, l); scena.collection.objects.link(ob)
    ob.location = pos
    d = Vector(mira) - Vector(pos)
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return ob


E_LUCI = float(os.environ.get('JOI_LUCE', '1.0'))
luce('Chiave', 'AREA', (-1.5, -2.0, 2.3), 110 * E_LUCI, (1.0, 0.96, 0.92), 2.0, (0, 0, 1.3))
luce('Riempimento', 'AREA', (2.0, -1.8, 1.5), 30 * E_LUCI, (0.92, 0.96, 1.0), 2.5, (0, 0, 1.2))
luce('Controluce', 'AREA', (0.7, 2.2, 2.3), 160 * E_LUCI, (1.0, 0.93, 0.86), 1.2, (0, 0, 1.4))
bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, -0.012))
pav = bpy.context.active_object
m_pav = bpy.data.materials.new('Pavimento'); bs = [n for n in m_pav.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
bs.inputs['Base Color'].default_value = srgb((70, 72, 78)); bs.inputs['Roughness'].default_value = 0.6
pav.data.materials.append(m_pav)

cam_d = bpy.data.cameras.new('Camera'); cam = bpy.data.objects.new('Camera', cam_d); scena.collection.objects.link(cam)
cam_d.clip_start = 0.01
scena.camera = cam
scena.cycles.samples = CAMPIONI
scena.cycles.use_adaptive_sampling = True
scena.cycles.use_denoising = os.environ.get('JOI_DENOISE', '1') == '1'
try:
    scena.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; scena.cycles.denoising_prefilter = 'ACCURATE'
except Exception:
    pass
scena.cycles.max_bounces = 16; scena.cycles.transmission_bounces = 16; scena.cycles.transparent_max_bounces = 32
scena.render.film_transparent = False
scena.view_settings.view_transform = os.environ.get('JOI_VISTA', 'Standard')
scena.view_settings.exposure = float(os.environ.get('JOI_ESPOSIZIONE', '-0.4'))
scena.view_settings.look = 'AgX - Base Contrast' if 'AgX - Base Contrast' in \
    [i.identifier for i in scena.view_settings.bl_rna.properties['look'].enum_items] else 'None'
print('look', scena.view_settings.look)
try:
    scena.cycles_curves.shape = 'THICK'
except Exception:
    pass


def render(nome, pos, mira, lente, w, h, sguardo=True):
    scena.render.resolution_x, scena.render.resolution_y = w, h
    cam.location = pos
    cam.rotation_euler = (Vector(mira) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    cam_d.lens = lente
    if sguardo:
        guarda(pos)
    scena.render.filepath = os.path.join(OUT, nome)
    bpy.ops.render.render(write_still=True)
    print('render', nome, flush=True)


json.dump(dict(regioni_pelle={k: dict(base=b_.tolist(), raggio_mm=r_.tolist()) for k, (b_, r_) in REG.items()},
               occhio=dict(raggio_bulbo_makehuman_mm=R_BULBO * 1000, raggio_sclera_mm=bo.R_SCLERA, arretramento_mm=ARRETRA_MM,
                           diametro_iride_visibile_mm=2 * bo.R_LIMBO,
                           luminanza_cd_m2=LUMINANZA_SCENA, pupilla_entrata_mm=D_ENTRATA,
                           pupilla_reale_mm=D_ENTRATA / bo.INGRANDIMENTO_PUPILLA, iride=CONTROLLO_IRIDE),
               capelli=dict(melanina=MEL_CAPELLI, rossore=ROSSO_CAPELLI, colore_medio_lineare=COLORE_CAPELLI.tolist(),
                            radici=int(NC), guide=int(len(GUIDE)), ciocche=int(len(curve_pos)),
                            z_frangia=float(Z_FRANGIA), z_taglio=float(Z_TAGLIO))),
          open(os.path.join(OUT, 'aspetto_joi.json'), 'w'), indent=1)

zt = float(Z['pupille'])
VISTE = {
    'ritratto': ((-0.16, -0.62, zt + 0.01), (0, 0, zt - 0.035), 85, 1000, 1250, True),
    'occhio': ((CO['r'][0] - 0.03, -0.25, CO['r'][2] + 0.005), tuple(CO['r']), 135, 1200, 700, True),
    'profilo': ((-0.75, -0.30, zt), (0, 0.0, zt - 0.04), 85, 1000, 1250, True),
    'figura': ((-1.4, -3.4, 1.0), (0, 0.02, 0.86), 50, 900, 1500, True),
    'retro': ((0.55, 0.85, zt), (0, 0.05, zt - 0.06), 70, 1000, 1250, False),
}
SCALA_RIS = float(os.environ.get('JOI_SCALA_RIS', '1.0'))
if os.environ.get('JOI_RENDER', '1') != '0':
    scelte = list(VISTE) if os.environ.get('JOI_RENDER', '1') == '1' else os.environ['JOI_RENDER'].split(',')
    for v in scelte:
        pos, mira, lente, w, h, sg = VISTE[v]
        render(f'joi_blender_{v}.png', pos, mira, lente, int(w * SCALA_RIS), int(h * SCALA_RIS), sg)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'joi_aspetto.blend'))
print('fatto')
