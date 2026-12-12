# Joi MATRIX — aspetto esterno di Joi rifatto in Blender (bpy), anatomia invariata.
#
# La forma del corpo (MakeHuman/MPFB2, CC0) e il suo legame con lo scheletro MyoSuite NON
# cambiano: le posizioni dei vertici e le UV della pelle restano quelle di costruisci_pelle.py.
# In Blender si rifà tutto ciò che si vede:
#   - pelle: materiale fisico (subsurface, microrilievo, variazioni di tono), trucco naturale
#     ("clean girl": incarnato luminoso, blush leggero, labbra nude rosate lucide, palpebre
#     appena ombreggiate), unghie nude lucide;
#   - occhi: iride nocciola procedurale con anello limbare, cornea lucida;
#   - sopracciglia folte e pettinate verso l'alto, ciglia lunghe: fibre vere (curve);
#   - capelli: coda di cavallo alta e liscia, castano scuro con riflessi caldi, ~14 000 ciocche;
#   - abbigliamento sportivo coordinato (top e leggings a vita alta, verde salvia).
# Uscite:
#   pelle_joi.png        texture cotta (4096²) sulle UV della pelle, per MuJoCo
#   capelli_joi.obj/png  capelli come mesh (calotta + coda + elastico) per MuJoCo, legati alla testa
#   capelli_joi.json     per ogni vertice dei capelli, il vertice della base mesh a cui è legato
#   joi_blender_*.png    render Cycles (CPU)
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
PELLE_BASE = srgb((220, 172, 142))        # incarnato chiaro-medio caldo
PELLE_ROSA = srgb((212, 152, 132))
LABBRA = srgb((190, 112, 112))            # nude rosato
OMBRETTO = srgb((150, 110, 98))
UNGHIE = srgb((232, 176, 168))
SOPRAC = srgb((76, 54, 40))


def colore_pelle(nt, per_cottura=False):
    """restituisce (colore, rugosità, maschera_tessuto) come socket."""
    att = lambda n: nodo(nt, 'ShaderNodeAttribute', attribute_name=n).outputs
    rip = att('riposo')[1]
    x, y, z = sep(nt, rip)
    uv = nodo(nt, 'ShaderNodeUVMap', uv_map='UVMap').outputs[0]
    # variazione di tono della pelle (macchie, venature leggere)
    rumore = nodo(nt, 'ShaderNodeTexNoise', i_Scale=38.0, i_Detail=6.0, i_Roughness=0.55)
    link(nt, rip, rumore.inputs['Vector'])
    col = mix(nt, matematica(nt, 'MULTIPLY', rumore.outputs['Fac'], 0.35), PELLE_BASE, PELLE_ROSA)
    # blush sulle guance (posizione: sotto e di lato agli occhi)
    for lato in ('l', 'r'):
        c = CO[lato] + np.array([0.012 * np.sign(CO[lato][0]), -0.004, -0.030])
        d = nodo(nt, 'ShaderNodeVectorMath', operation='DISTANCE')
        link(nt, rip, d.inputs[0]); d.inputs[1].default_value = tuple(c)
        f = matematica(nt, 'MULTIPLY', liscio_tra(nt, d.outputs['Value'], 0.030, 0.006), 0.35)
        col = mix(nt, f, col, srgb((214, 130, 122)))
    # labbra (maschera MakeHuman sulle UV)
    lab = immagine(nt, 'mpfb_lips.jpg'); link(nt, uv, lab.inputs[0])
    f_lab = liscio_tra(nt, lab.outputs['Color'], 0.25, 0.75)
    col = mix(nt, f_lab, col, LABBRA)
    # palpebre: ombretto taupe appena accennato
    pal = immagine(nt, 'mpfb_eyelids.jpg'); link(nt, uv, pal.inputs[0])
    col = mix(nt, matematica(nt, 'MULTIPLY', liscio_tra(nt, pal.outputs['Color'], 0.2, 0.8), 0.45), col, OMBRETTO)
    # unghie nude lucide
    un = immagine(nt, 'mpfb_fingernails.jpg'); link(nt, uv, un.inputs[0])
    un2 = immagine(nt, 'mpfb_toenails.jpg'); link(nt, uv, un2.inputs[0])
    f_un = matematica(nt, 'MAXIMUM', liscio_tra(nt, un.outputs['Color'], 0.3, 0.7),
                      liscio_tra(nt, un2.outputs['Color'], 0.3, 0.7))
    col = mix(nt, f_un, col, UNGHIE)
    # sopracciglia dipinte (base sotto le fibre; nella texture per MuJoCo sono tutto)
    for lato in ('l', 'r'):
        ex = G[f'{lato}-eye']; sx = np.sign(ex[0])
        # distanza dall'arco del sopracciglio nel piano frontale
        dx = matematica(nt, 'DIVIDE', matematica(nt, 'SUBTRACT', x, float(ex[0])), 0.024)
        dxs = matematica(nt, 'MULTIPLY', dx, float(sx))                          # >0 verso l'esterno
        arco = matematica(nt, 'ADD', float(ex[2] + 0.0165),
                          matematica(nt, 'SUBTRACT',
                                     matematica(nt, 'MULTIPLY', matematica(nt, 'SUBTRACT', 1.0,
                                                matematica(nt, 'POWER', dx, 2.0)), 0.004),
                                     matematica(nt, 'MULTIPLY', matematica(nt, 'MAXIMUM', dxs, 0.0), 0.004)))
        spess = matematica(nt, 'MULTIPLY', 0.0029,
                           matematica(nt, 'SUBTRACT', 1.0, matematica(nt, 'MULTIPLY',
                                      matematica(nt, 'ABSOLUTE', matematica(nt, 'SUBTRACT', dxs, -0.35)), 0.55)))
        dist = matematica(nt, 'ABSOLUTE', matematica(nt, 'SUBTRACT', z, arco))
        dentro = matematica(nt, 'MULTIPLY', liscio_tra(nt, matematica(nt, 'DIVIDE', dist, spess), 1.0, 0.55),
                            liscio_tra(nt, matematica(nt, 'ABSOLUTE', dx), 1.0, 0.85))
        davanti = liscio_tra(nt, y, float(ex[1] + 0.016), float(ex[1] + 0.008))
        # trama di peli sottili
        pel = nodo(nt, 'ShaderNodeTexWave', wave_type='BANDS', bands_direction='X', i_Scale=420.0,
                   i_Distortion=6.0, i_Detail=2.0)
        link(nt, rip, pel.inputs['Vector'])
        f = matematica(nt, 'MULTIPLY', matematica(nt, 'MULTIPLY', dentro, davanti),
                       matematica(nt, 'ADD', 0.45 if per_cottura else 0.18,
                                  matematica(nt, 'MULTIPLY', pel.outputs['Fac'], 0.4)))
        col = mix(nt, f, col, SOPRAC)
    # cuoio capelluto: colore dei capelli sotto le ciocche (copre e serve a MuJoCo)
    cu = att('cuoio')[2]
    col = mix(nt, cu, col, srgb((52, 34, 24)))
    # abbigliamento: top sportivo e leggings a vita alta
    br = att('braccio')[2]; te = att('testa')[2]
    non_br = matematica(nt, 'MULTIPLY', liscio_tra(nt, br, 0.6, 0.3), liscio_tra(nt, te, 0.6, 0.3))
    ax = matematica(nt, 'ABSOLUTE', x)
    davanti_t = liscio_tra(nt, y, 0.03, -0.01)               # 1 davanti, 0 dietro
    # bordo superiore: scollo a U davanti, dritto dietro; bordo inferiore sotto il seno
    scollo = matematica(nt, 'MULTIPLY', 0.065, matematica(nt, 'MAXIMUM', matematica(nt, 'SUBTRACT', 1.0,
                        matematica(nt, 'DIVIDE', ax, 0.075)), 0.0))
    sup = mix_f(nt, davanti_t, z_spalla - 0.085, matematica(nt, 'SUBTRACT', z_spalla - 0.045, scollo))
    top_z = matematica(nt, 'MULTIPLY', liscio_tra(nt, z, z_spalla - 0.212, z_spalla - 0.207),
                       liscio_tra(nt, matematica(nt, 'SUBTRACT', z, sup), 0.003, -0.002))
    spalline = matematica(nt, 'MULTIPLY', liscio_tra(nt, matematica(nt, 'ABSOLUTE',
                          matematica(nt, 'SUBTRACT', ax, x_spalla * 0.46)), 0.0135, 0.0105),
                          liscio_tra(nt, z, z_spalla - 0.10, z_spalla - 0.09))
    top = matematica(nt, 'MULTIPLY', non_br, matematica(nt, 'MAXIMUM', top_z, spalline), True)
    legg_z = matematica(nt, 'MULTIPLY', liscio_tra(nt, z, z_anca + 0.105, z_anca + 0.100),
                        liscio_tra(nt, z, z_cav + 0.055, z_cav + 0.060))
    legg = matematica(nt, 'MULTIPLY', non_br, legg_z, True)
    tess = matematica(nt, 'MAXIMUM', top, legg)
    # cuciture e trama del tessuto
    trama = nodo(nt, 'ShaderNodeTexNoise', i_Scale=900.0, i_Detail=2.0)
    link(nt, rip, trama.inputs['Vector'])
    col_t = mix(nt, matematica(nt, 'MULTIPLY', trama.outputs['Fac'], 0.5), TESSUTO, TESSUTO_SCURO)
    bordo = matematica(nt, 'MULTIPLY', tess, matematica(nt, 'SUBTRACT', 1.0, liscio_tra(nt, tess, 0.6, 0.98)))
    col_t = mix(nt, matematica(nt, 'MULTIPLY', bordo, 1.5, True), col_t, srgb((84, 96, 78)))
    col = mix(nt, tess, col, col_t)
    # rugosità: pelle 0.42, labbra lucide 0.18, unghie 0.12, tessuto 0.7
    rug = mix_f(nt, f_lab, 0.42, 0.18)
    rug = mix_f(nt, f_un, rug, 0.12)
    rug = mix_f(nt, tess, rug, 0.72)
    rug = mix_f(nt, cu, rug, 0.5)
    return col, rug, tess


def mix_f(nt, fac, a, b):
    m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'FLOAT'
    link(nt, fac, m.inputs['Factor'])
    for s, v in ((m.inputs[2], a), (m.inputs[3], b)):
        if isinstance(v, (int, float)):
            s.default_value = v
        else:
            link(nt, v, s)
    return m.outputs[0]


def materiale_pelle(per_cottura=False):
    mat = bpy.data.materials.new('Pelle_Joi' + ('_cottura' if per_cottura else ''))
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nodo(nt, 'ShaderNodeOutputMaterial')
    col, rug, tess = colore_pelle(nt, per_cottura)
    if per_cottura:
        em = nodo(nt, 'ShaderNodeEmission'); link(nt, col, em.inputs['Color'])
        link(nt, em.outputs[0], out.inputs['Surface'])
        return mat
    bs = nodo(nt, 'ShaderNodeBsdfPrincipled')
    link(nt, col, bs.inputs['Base Color']); link(nt, rug, bs.inputs['Roughness'])
    link(nt, matematica(nt, 'MULTIPLY', matematica(nt, 'SUBTRACT', 1.0, tess), 0.35), bs.inputs['Subsurface Weight'])
    bs.inputs['Subsurface Radius'].default_value = (1.0, 0.38, 0.22)
    bs.inputs['Subsurface Scale'].default_value = 0.006
    link(nt, tess, bs.inputs['Sheen Weight']); bs.inputs['Sheen Roughness'].default_value = 0.4
    # microrilievo: pori della pelle, trama del tessuto
    rip = nodo(nt, 'ShaderNodeAttribute', attribute_name='riposo').outputs[1]
    pori = nodo(nt, 'ShaderNodeTexVoronoi', i_Scale=2600.0); link(nt, rip, pori.inputs['Vector'])
    bump = nodo(nt, 'ShaderNodeBump', i_Strength=0.08, i_Distance=0.0004)
    link(nt, pori.outputs['Distance'], bump.inputs['Height'])
    link(nt, bump.outputs[0], bs.inputs['Normal'])
    link(nt, bs.outputs[0], out.inputs['Surface'])
    return mat


def materiale_occhi(per_cottura=False):
    mat = bpy.data.materials.new('Occhi_Joi' + ('_cottura' if per_cottura else ''))
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nodo(nt, 'ShaderNodeOutputMaterial')
    loc = nodo(nt, 'ShaderNodeAttribute', attribute_name='occhio').outputs[1]   # (r_mm, angolo, davanti)
    r, ang, av = sep(nt, loc)
    striature = nodo(nt, 'ShaderNodeTexNoise', i_Scale=6.0, i_Detail=8.0)
    cm = nodo(nt, 'ShaderNodeCombineXYZ'); link(nt, matematica(nt, 'MULTIPLY', ang, 8.0), cm.inputs[0])
    link(nt, matematica(nt, 'MULTIPLY', r, 0.6), cm.inputs[1])
    link(nt, cm.outputs[0], striature.inputs['Vector'])
    iride = mix(nt, striature.outputs['Fac'], srgb((52, 34, 22)), srgb((118, 88, 54)))       # nocciola scuro
    iride = mix(nt, liscio_tra(nt, r, 2.2, 1.4), iride, srgb((96, 64, 34)))                 # alone interno caldo
    iride = mix(nt, liscio_tra(nt, r, 4.9, 5.9), iride, srgb((40, 30, 24)))                  # anello limbare
    sclera = mix(nt, liscio_tra(nt, r, 9.0, 12.0), srgb((236, 232, 228)), srgb((226, 200, 196)))
    col = mix(nt, matematica(nt, 'MULTIPLY', liscio_tra(nt, r, 6.2, 5.8), av), sclera, iride)
    col = mix(nt, matematica(nt, 'MULTIPLY', liscio_tra(nt, r, 1.85, 1.6), av), col, srgb((8, 6, 6)))
    if per_cottura:
        em = nodo(nt, 'ShaderNodeEmission'); link(nt, col, em.inputs['Color'])
        link(nt, em.outputs[0], out.inputs['Surface'])
        return mat
    bs = nodo(nt, 'ShaderNodeBsdfPrincipled', i_Roughness=0.03)
    bs.inputs['Coat Weight'].default_value = 1.0; bs.inputs['Coat Roughness'].default_value = 0.0
    link(nt, col, bs.inputs['Base Color'])
    link(nt, bs.outputs[0], out.inputs['Surface'])
    return mat


# --------------------------------------------------------------------------------------
# oggetto pelle (corpo + occhi) con le UV della pelle MuJoCo
# --------------------------------------------------------------------------------------
pelle = crea_mesh('Pelle', Vp, facce_corpo, VTp)
aggiungi_attributi(pelle)
# coordinate locali degli occhi
occ = np.zeros((len(Vp), 3), np.float32)
for i, v in enumerate(Vp):
    lato = 'l' if v[0] > 0 else 'r'
    c = CO[lato]
    dx, dz = v[0] - c[0], v[2] - c[2]
    occ[i] = (1000 * math.hypot(dx, dz), math.atan2(dz, dx), 1.0 if v[1] < c[1] - 0.004 else 0.0)
a = pelle.data.attributes.new('occhio', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', occ.reshape(-1))
mat_p, mat_o = materiale_pelle(), materiale_occhi()
pelle.data.materials.append(mat_p); pelle.data.materials.append(mat_o)
for k, (g, f) in enumerate(Fp):
    pass
n_facce_corpo = sum(1 for g, f in Ff if g == 'body')
for k, p in enumerate(pelle.data.polygons):
    p.material_index = 0 if k < n_facce_corpo else 1

# --------------------------------------------------------------------------------------
# capelli: coda alta liscia (curve), sopracciglia e ciglia
# --------------------------------------------------------------------------------------
idx_gr = {}
for g, f in Ff:
    idx_gr.setdefault(g, set()).update(c[0] for c in f)
aiuto_capelli = np.array(sorted(idx_gr['helper-hair']))
# BVH della pelle (riposo) per proiettare le radici sulla superficie
bvh = BVHTree.FromPolygons([tuple(v) for v in Vp], [[c[0] for c in f] for f in facce_corpo[:n_facce_corpo]])
testa_v = Vp[attr['testa'] > 0.5]
# ellissoide della testa (centro e semiassi) dai vertici della calotta
# (l'aiuto MakeHuman dei capelli scende fino alle spalle: per la testa si usano i vertici della
# pelle della testa sopra gli occhi)
z_occhi = (G['l-eye'][2] + G['r-eye'][2]) / 2
H = Vp[(attr['testa'] > 0.5) & (Vp[:, 2] > z_occhi - 0.01)]
centro_t = np.array([0.0, (H[:, 1].max() + H[:, 1].min()) / 2, z_occhi - 0.005])
semiassi = np.array([np.abs(H[:, 0]).max(), (H[:, 1].max() - H[:, 1].min()) / 2, H[:, 2].max() - centro_t[2]])
print('testa: centro', centro_t.round(3), 'semiassi', semiassi.round(3))


def su_ellissoide(d, extra=0.0):
    d = d / np.linalg.norm(d)
    s = 1.0 / np.linalg.norm(d / semiassi)
    return centro_t + d * (s + extra)


# radici: campionamento uniforme per area delle facce dell'aiuto capelli, proiettate sulla pelle;
# l'attaccatura segue l'aiuto MakeHuman (fronte, tempie, nuca)
facce_h = [[c[0] for c in f] for g, f in Ff if g == 'helper-hair']
tri = []
for f in facce_h:
    for k in range(1, len(f) - 1):
        tri.append((f[0], f[k], f[k + 1]))
tri = np.array(tri)
# solo la parte dell'aiuto che riveste il cranio (sopra le orecchie, a ridosso della pelle)
cen = Vf[tri].mean(1)
vicino = np.array([bvh.find_nearest(Vector(c))[3] < 0.02 for c in cen])
tri = tri[vicino & (cen[:, 2] > z_occhi - 0.06)]
A_ = np.linalg.norm(np.cross(Vf[tri[:, 1]] - Vf[tri[:, 0]], Vf[tri[:, 2]] - Vf[tri[:, 0]]), axis=1) / 2
N_CIOCCHE = int(os.environ.get('JOI_CIOCCHE', '40000'))
scelti = rng.choice(len(tri), N_CIOCCHE, p=A_ / A_.sum())
u_, v_ = rng.random(N_CIOCCHE), rng.random(N_CIOCCHE)
ri = u_ + v_ > 1; u_[ri], v_[ri] = 1 - u_[ri], 1 - v_[ri]
P = Vf[tri[scelti, 0]] + u_[:, None] * (Vf[tri[scelti, 1]] - Vf[tri[scelti, 0]]) + v_[:, None] * (Vf[tri[scelti, 2]] - Vf[tri[scelti, 0]])
radici, normali = [], []
for p in P:
    loc, nor, _, _ = bvh.find_nearest(Vector(p))
    radici.append(np.array(loc)); normali.append(np.array(nor))
radici = np.array(radici); normali = np.array(normali)
# niente capelli sul viso: l'aiuto MakeHuman arriva già all'attaccatura; si scartano radici sotto le orecchie davanti
# attaccatura anatomica: alta sulla fronte (≈ 7,5 cm sopra gli occhi), più bassa alle tempie,
# sopra le orecchie, bassa sulla nuca
dxy = radici[:, :2] - centro_t[:2]
avanti = -dxy[:, 1] / (np.linalg.norm(dxy, axis=1) + 1e-9)           # 1 davanti, -1 dietro
def attaccatura(P_):
    dxy_ = P_[:, :2] - centro_t[:2]
    av = -dxy_[:, 1] / (np.linalg.norm(dxy_, axis=1) + 1e-9)          # 1 davanti, -1 dietro
    return z_occhi + 0.016 + 0.060 * np.maximum(av, 0) ** 1.6 - 0.075 * np.maximum(-av, 0) ** 1.2
# attaccatura irregolare e rada ai bordi (come quella vera), non una linea netta
margine = radici[:, 2] - attaccatura(radici)
ok = margine > rng.normal(0.0, 0.0035, len(radici)) + 0.006 * rng.random(len(radici)) ** 3
radici, normali = radici[ok], normali[ok]
NC = len(radici)
# maschera del cuoio capelluto sulla pelle: vicino alle radici
from mathutils.kdtree import KDTree
kd = KDTree(NC)
for k, r in enumerate(radici):
    kd.insert(Vector(r), k)
kd.balance()
cuoio = np.array([0.85 * np.clip((0.007 - kd.find(Vector(v))[2]) / 0.007, 0, 1) ** 1.5 if attr['testa'][i] > 0.5 else 0.0
                  for i, v in enumerate(Vp)], np.float32)
a = pelle.data.attributes.new('cuoio', 'FLOAT', 'POINT'); a.data.foreach_set('value', cuoio)
# punto dell'elastico: dietro e in alto sulla calotta
TIE = su_ellissoide(np.array([0.0, 0.62, 0.62]), 0.006)
# profilo della schiena (per la caduta della coda): y massima del corpo per fasce di z
dorso = {}
for v in Vp[:]:
    k = int(v[2] / 0.02)
    dorso[k] = max(dorso.get(k, -1), v[1])
def y_dorso(z):
    return dorso.get(int(z / 0.02), centro_t[1])
L_CODA = 0.36
cp = [TIE, TIE + np.array([0, 0.075, 0.035]), np.array([0, max(y_dorso(TIE[2] - 0.14), TIE[1]) + 0.05, TIE[2] - 0.12]),
      np.array([0, y_dorso(TIE[2] - L_CODA) + 0.045, TIE[2] - L_CODA])]
def bezier(t):
    t = np.asarray(t)[:, None]
    return ((1 - t) ** 3) * cp[0] + 3 * ((1 - t) ** 2) * t * cp[1] + 3 * (1 - t) * t * t * cp[2] + t ** 3 * cp[3]
tt = np.linspace(0, 1, 200); linea = bezier(tt)
tan = np.gradient(linea, axis=0); tan /= np.linalg.norm(tan, axis=1, keepdims=True)

pts_calotta, pts_coda = 14, 28
curve_pos = np.zeros((NC, pts_calotta + pts_coda, 3))
raggio = np.zeros((NC, pts_calotta + pts_coda))
d_tie = TIE - centro_t
for i in range(NC):
    r0 = radici[i]; d0 = r0 - centro_t
    strato = 0.0008 + 0.0026 * rng.random()
    for k in range(pts_calotta):                             # sulla calotta verso l'elastico
        s = k / (pts_calotta - 1)
        dd = (1 - s) * d0 / np.linalg.norm(d0) + s * d_tie / np.linalg.norm(d_tie)
        p = su_ellissoide(dd, 0.0)
        loc, nor, _, _ = bvh.find_nearest(Vector(p))            # aderente al cranio vero
        p = np.array(loc) + np.array(nor) * (0.0006 + strato * min(1.0, 3 * s))
        if k == 0:
            p = r0 + normali[i] * 0.0005
        curve_pos[i, k] = p
        raggio[i, k] = 0.00006
    # coda: offset nel piano perpendicolare alla linea centrale
    th = rng.uniform(0, 2 * np.pi); rr = math.sqrt(rng.random())
    lung = 0.72 + 0.28 * rng.random(); fase = rng.uniform(0, 2 * np.pi)
    for k in range(pts_coda):
        s = (k + 1) / pts_coda * lung
        j = min(199, int(s * 199))
        t_ = tan[j]; a_ = np.cross(t_, [1.0, 0, 0]); a_ /= np.linalg.norm(a_); b_ = np.cross(t_, a_)
        R = 0.006 + 0.022 * min(1.0, s / 0.12) - 0.012 * max(0.0, (s - 0.5) / 0.5)
        onda = 0.0035 * max(0.0, s - 0.45) / 0.55 * math.sin(28 * s + fase)
        curve_pos[i, pts_calotta + k] = linea[j] + (a_ * math.cos(th) + b_ * math.sin(th)) * R * rr + a_ * onda
        raggio[i, pts_calotta + k] = 0.00006 * (1 - 0.6 * (k / pts_coda) ** 2)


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


mat_cap = materiale_capelli('Capelli_Joi', 0.9, 0.35)
capelli = crea_curve('Capelli', curve_pos, raggio, mat_cap)
print('ciocche dei capelli', NC)

# elastico della coda
bpy.ops.mesh.primitive_torus_add(major_radius=0.0085, minor_radius=0.0032, location=tuple(TIE + tan[0] * 0.004))
elastico = bpy.context.active_object; elastico.name = 'Elastico'
elastico.rotation_mode = 'QUATERNION'
elastico.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(tan[0]))
m_el = bpy.data.materials.new('Elastico'); bs = [n for n in m_el.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
bs.inputs['Base Color'].default_value = srgb((30, 28, 28)); bs.inputs['Roughness'].default_value = 0.5
elastico.data.materials.append(m_el)


# sopracciglia: fibre corte pettinate verso l'alto all'interno, lungo l'arco all'esterno
def sopracciglia():
    pos, rag = [], []
    for lato in ('l', 'r'):
        ex = G[f'{lato}-eye']; sx = np.sign(ex[0])
        for _ in range(750):
            dx = rng.uniform(-1, 1)
            dxs = dx * sx
            arco = ex[2] + 0.0165 + 0.004 * (1 - dx * dx) - 0.004 * max(0.0, dxs)
            sp = 0.0029 * (1 - 0.55 * abs(dxs + 0.35))
            p = np.array([ex[0] + dx * 0.024, ex[1] - 0.03, arco + rng.uniform(-1, 1) * sp])
            hit = bvh.ray_cast(Vector(p), Vector((0, 1, 0)))
            if hit[0] is None:
                continue
            r0 = np.array(hit[0]); n0 = np.array(hit[1])
            tang_arco = np.array([sx, 0, -0.004 * 2 * dx / 0.024 * 0.024 - 0.15 * (dxs > 0)])
            su = np.array([0, 0, 1.0])
            w = np.clip((-dxs + 0.2) / 0.8, 0, 1)                   # interno: verso l'alto
            d = (1 - w) * tang_arco / np.linalg.norm(tang_arco) + w * (su + 0.3 * sx * np.array([1, 0, 0]))
            d = d - n0 * np.dot(d, n0); d /= np.linalg.norm(d)
            L = rng.uniform(0.005, 0.008)
            pts = [r0 + n0 * 0.0002 + d * L * s + n0 * 0.0007 * math.sin(math.pi * s * 0.8) for s in np.linspace(0, 1, 5)]
            pos.append(pts); rag.append([0.00007, 0.00006, 0.00005, 0.00004, 0.00002])
    return np.array(pos), np.array(rag)


ps, rs = sopracciglia()
crea_curve('Sopracciglia', ps, rs, materiale_capelli('Sopracciglia_Joi', 0.8, 0.4, 0.35, 0.05))


# ciglia: lungo il bordo delle palpebre (aiuti MakeHuman), curvate verso l'alto/il basso
def ciglia():
    pos, rag = [], []
    for lato in ('l', 'r'):
        c = CO[lato]
        gruppi = [g for g in idx_gr if g.startswith(f'helper-{lato}-eyelashes')]
        for g in gruppi:
            ii = np.array(sorted(idx_gr[g])); Q = Vf[ii]
            sopra = Q[:, 2].mean() > c[2]
            # bordo palpebrale: punti più vicini all'occhio nell'aiuto
            dd = np.linalg.norm(Q - c, axis=1)
            bordo = Q[dd < np.percentile(dd, 40)]
            for _ in range(70 if sopra else 35):
                b = bordo[rng.integers(len(bordo))]
                fuori = b - c; fuori[1] = 0; fuori /= np.linalg.norm(fuori) + 1e-9
                avanti = np.array([0, -1.0, 0])
                L = rng.uniform(0.0075, 0.0105) if sopra else rng.uniform(0.0035, 0.005)
                ver = np.array([0, 0, 1.0 if sopra else -1.0])
                pts = []
                for s in np.linspace(0, 1, 6):
                    d = avanti * (1 - s) * 0.9 + ver * (0.3 + s) + fuori * 0.25
                    pts.append(b + d / np.linalg.norm(d) * L * s)
                pos.append(pts); rag.append(np.linspace(0.00005, 0.00001, 6))
    return np.array(pos), np.array(rag)


pc, rc = ciglia()
crea_curve('Ciglia', pc, rc, materiale_capelli('Ciglia_Joi', 1.0, 0.1, 0.55, 0.0))
print('sopracciglia', len(ps), 'ciglia', len(pc))

# --------------------------------------------------------------------------------------
# cottura della texture della pelle (4096²) sulle UV MuJoCo
# --------------------------------------------------------------------------------------
scena.render.engine = 'CYCLES'
scena.cycles.device = 'CPU'
TEX = int(os.environ.get('JOI_TEX', '4096'))
img = bpy.data.images.new('pelle_cotta', TEX, TEX, alpha=False)
img.colorspace_settings.name = 'sRGB'
mat_pc, mat_oc = materiale_pelle(True), materiale_occhi(True)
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
pelle.data.materials[0] = mat_p; pelle.data.materials[1] = mat_o

# --------------------------------------------------------------------------------------
# capelli per MuJoCo: calotta (guscio) + coda (tubo) + elastico, con texture a ciocche
# --------------------------------------------------------------------------------------
def capelli_mesh():
    V, UV, F, anc = [], [], [], []
    # calotta: guscio dell'aiuto MakeHuman proiettato appena sopra la pelle
    mappa = {}
    facce_cap = []
    for f in facce_h:
        c = Vf[f].mean(0)
        if c[2] > attaccatura(c[None])[0] + 0.004 and bvh.find_nearest(Vector(c))[3] < 0.02:
            facce_cap.append(f)
    for i in sorted({i for f in facce_cap for i in f}):
        p = Vf[i]
        loc, nor, idx, _ = bvh.find_nearest(Vector(p))
        q = np.array(loc) + np.array(nor) * 0.0045
        mappa[i] = len(V); V.append(q)
        d = q - centro_t
        UV.append([0.5 + 0.45 * math.atan2(d[0], -d[1]) / math.pi, 0.5 + 0.5 * d[2] / semiassi[2]])
        # vertice della base mesh più vicino (tra quelli della pelle) per il legame
        j = int(np.argmin(np.linalg.norm(testa_v - q, axis=1)))
        anc.append(j)
    for f in facce_cap:
        F.append([mappa[i] for i in f])
    # coda: tubo lungo la linea centrale, raggio come la chioma
    nseg, nang = 40, 16
    base = len(V)
    for k in range(nseg + 1):
        s = k / nseg * 0.95
        j = min(199, int(s * 199))
        t_ = tan[j]; a_ = np.cross(t_, [1.0, 0, 0]); a_ /= np.linalg.norm(a_); b_ = np.cross(t_, a_)
        R = (0.006 + 0.022 * min(1.0, s / 0.12) - 0.012 * max(0.0, (s - 0.5) / 0.5)) * 0.85 + 0.002
        if s > 0.85:
            R *= max(0.15, 1 - (s - 0.85) / 0.1 * 0.85)
        for a in range(nang):
            th = 2 * np.pi * a / nang
            V.append(linea[j] + (a_ * math.cos(th) + b_ * math.sin(th)) * R)
            UV.append([a / nang, 1 - s])
            anc.append(-1)
    for k in range(nseg):
        for a in range(nang):
            i0 = base + k * nang + a; i1 = base + k * nang + (a + 1) % nang
            F.append([i0, i1, i1 + nang, i0 + nang])
    # vertice di legame per la coda: il vertice della testa più vicino all'elastico
    j_tie = int(np.argmin(np.linalg.norm(testa_v - TIE, axis=1)))
    anc = [j_tie if a < 0 else a for a in anc]
    return np.array(V), np.array(UV), F, anc


Vc, UVc, Fc, ANc = capelli_mesh()
indice_testa = np.where(attr['testa'] > 0.5)[0]
vert_orig_cap = [int(ORIG[indice_testa[a]]) for a in ANc]
with open(os.path.join(OUT, 'capelli_joi.obj'), 'w') as o:
    o.write('# Joi: capelli (calotta + coda) da Blender, metri, z in alto\nmtllib capelli_joi.mtl\n')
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
# texture a ciocche (colore medio della chioma resa in Cycles, con fili più chiari e più scuri)
T2 = 1024
fili = rng.normal(0, 1, T2); fili = np.convolve(fili, np.ones(5) / 5, 'same')
base_c = np.array([50, 34, 25], float)
tex = np.tile(base_c, (T2, T2, 1))
tex *= (1 + 0.28 * fili)[None, :, None]
lungo = np.linspace(0, 1, T2)[:, None, None]
tex *= 1 + 0.12 * np.sin(lungo * 9 + fili[None, :, None]) * 0.5
tex[..., 0] *= 1.02                                         # riflessi caldi appena accennati
from PIL import Image
Image.fromarray(np.clip(tex, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'capelli_joi.png'))
print('capelli MuJoCo: vertici', len(Vc), 'facce', len(Fc))

# --------------------------------------------------------------------------------------
# posa (dalla simulazione MuJoCo) e render Cycles
# --------------------------------------------------------------------------------------
if POSA:
    Vposa = np.load(POSA)[:len(Vp)]
    # trasformazione rigida della testa (Kabsch) per capelli, sopracciglia, ciglia, elastico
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
    pelle.data.vertices.foreach_set('co', Vposa.astype(np.float32).reshape(-1))
    pelle.data.update()
    for nome in ('Capelli', 'Sopracciglia', 'Ciglia', 'Elastico'):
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


luce('Chiave', 'AREA', (-1.6, -2.2, 2.4), 260, (1.0, 0.95, 0.9), 1.6, (0, 0, 1.1))
luce('Riempimento', 'AREA', (2.0, -1.8, 1.4), 70, (0.9, 0.95, 1.0), 2.0, (0, 0, 1.0))
luce('Controluce', 'AREA', (0.6, 2.2, 2.2), 260, (1.0, 0.92, 0.85), 1.2, (0, 0, 1.3))
# pavimento
bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, -0.012))
pav = bpy.context.active_object
m_pav = bpy.data.materials.new('Pavimento'); bs = [n for n in m_pav.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
bs.inputs['Base Color'].default_value = srgb((70, 72, 78)); bs.inputs['Roughness'].default_value = 0.6
pav.data.materials.append(m_pav)

cam_d = bpy.data.cameras.new('Camera'); cam = bpy.data.objects.new('Camera', cam_d); scena.collection.objects.link(cam)
scena.camera = cam
scena.cycles.samples = CAMPIONI
scena.cycles.use_adaptive_sampling = True
scena.cycles.use_denoising = False
scena.render.film_transparent = False
scena.view_settings.view_transform = 'AgX'
scena.view_settings.look = 'AgX - Base Contrast' if 'AgX - Medium High Contrast' in \
    [i.identifier for i in scena.view_settings.bl_rna.properties['look'].enum_items] else 'None'
print('look', scena.view_settings.look)
try:
    scena.cycles_curves.shape = 'THICK'
except Exception:
    pass


def render(nome, pos, mira, lente, w, h):
    scena.render.resolution_x, scena.render.resolution_y = w, h
    cam.location = pos
    cam.rotation_euler = (Vector(mira) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    cam_d.lens = lente
    scena.render.filepath = os.path.join(OUT, nome)
    bpy.ops.render.render(write_still=True)
    print('render', nome)


zt = ALT - 0.12
if os.environ.get('JOI_RENDER', '1') == '1':
    render('joi_blender_ritratto.png', (-0.32, -0.95, zt + 0.02), (0, 0, zt - 0.01), 85, 900, 1125)
    render('joi_blender_figura.png', (-1.4, -3.4, 1.0), (0, 0.02, 0.86), 50, 900, 1500)
    render('joi_blender_retro.png', (1.0, 1.6, zt), (0, 0.05, zt - 0.1), 70, 900, 1125)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'joi_aspetto.blend'))
print('fatto')
