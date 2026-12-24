# Joi MATRIX — occhio anatomico per Blender (bpy): sclera, iride in rilievo, pupilla, cornea.
#
# Geometria dall'occhio schematico di Navarro (1985), lo stesso di biologia/occhio/ottica.py:
#   cornea anteriore R 7,72 mm, conica Q -0,26; spessore 0,55 mm; camera anteriore 3,05 mm
#   (cristallino a 3,6 mm dall'apice); diametro dell'iride visibile 11,7 mm (limbo a r 5,85 mm).
# Sclera: sfera di 11,5 mm che incontra la cornea al limbo (lunghezza assiale ~23,9 mm); con
# imposta_sclera() il raggio si adatta all'orbita del modello senza cambiare cornea e iride.
# Cornea e umor acqueo sono un unico volume trasparente di indice 1,3374 delimitato dalla
# superficie anteriore: la superficie posteriore della cornea (-5,9 D) è omessa, e il potere
# risultante (43,7 D) differisce di circa il 2% da quello della cornea completa (42,8 D).
# Per i raggi d'ombra la camera anteriore è trasparente (Cycles non campiona caustiche):
# l'iride è illuminata senza la rifrazione della cornea, mentre ciò che si vede la include.
# Iride: colore dall'albedo Monte Carlo (biologia/risultati/ottica.json) con la media dell'immagine
# riportata esattamente a quell'albedo; struttura (collaretto, cripte, solchi di contrazione,
# trabecole radiali, orletto pupillare) procedurale, tipo «ipotesi» per la forma, non per il colore.
import math, os
import numpy as np

R_CORNEA, Q_CORNEA = 7.72, -0.26
R_LIMBO = 5.85
R_SCLERA = 11.5
PROF_CRISTALLINO = 3.6           # mm dall'apice della cornea
PROF_RADICE = 3.9
N_ACQUEO = 1.3374
INGRANDIMENTO_PUPILLA = 1.13     # pupilla d'entrata / pupilla reale (cornea + acqueo)


def sag(r, R=R_CORNEA, Q=Q_CORNEA):
    return r * r / (R * (1 + np.sqrt(1 - (1 + Q) * r * r / (R * R))))


Z_APICE = math.sqrt(R_SCLERA ** 2 - R_LIMBO ** 2) + sag(R_LIMBO)      # dal centro del bulbo


def imposta_sclera(r):
    """raggio della sclera adattato all'orbita del modello; cornea e iride restano a misura umana."""
    global R_SCLERA, Z_APICE
    R_SCLERA = r
    Z_APICE = math.sqrt(R_SCLERA ** 2 - R_LIMBO ** 2) + sag(R_LIMBO)
    return Z_APICE


def _rumore(shape, scala, rng, ottave=4):
    """rumore liscio periodico in angolo (asse 1) per sovrapposizione di ottave (FFT)."""
    out = np.zeros(shape)
    for o in range(ottave):
        f = rng.normal(size=shape)
        F = np.fft.fft2(f)
        ky = np.fft.fftfreq(shape[0])[:, None]; kx = np.fft.fftfreq(shape[1])[None, :]
        s = scala / 2 ** o
        F *= np.exp(-(kx ** 2 + ky ** 2) * (s ** 2))
        out += np.real(np.fft.ifft2(F)) * 0.6 ** o
    out -= out.mean(); out /= out.std() + 1e-12
    return out


def texture_iride(albedo, r_pupilla, R=R_LIMBO + 0.05, N=1024, seme=7):
    """immagine planare N×N (lato 2R mm) in sRGB lineare + mappa di rilievo (mm).
    La media del colore sull'anello visibile (r_pupilla..R_LIMBO) è esattamente l'albedo."""
    rng = np.random.default_rng(seme)
    # coordinate polari su una griglia (raggio, angolo) poi campionata sull'immagine
    NR, NA = 256, 1024
    rr = np.linspace(0, R, NR)[:, None] * np.ones((1, NA))
    aa = np.linspace(0, 2 * np.pi, NA, endpoint=False)[None, :] * np.ones((NR, 1))
    t = np.clip((rr - r_pupilla) / (R_LIMBO - r_pupilla), 0, 1)          # 0 pupilla, 1 limbo
    # collaretto: anello a zigzag a ~1/3 della larghezza dell'iride
    zig = 0.035 * np.sin(aa * 14 + 1.3 * _rumore((NR, NA), 6, rng)[0:1, :]) + 0.02 * _rumore((NR, NA), 12, rng)[0:1, :]
    tc = 0.33 + zig
    coll = np.exp(-((t - tc) / 0.035) ** 2)
    # trabecole radiali: rumore stirato lungo il raggio (fine in angolo)
    radiali = _rumore((NR, NA), 1.5, rng, 3)
    radiali = np.roll(radiali, 0, 0)
    fibre = 0.5 * (radiali + _rumore((NR // 8, NA), 1.0, rng, 2).repeat(8, 0))
    # cripte: depressioni ellittiche allungate radialmente, vicino al collaretto
    cripte = np.zeros((NR, NA))
    for _ in range(46):
        a0 = rng.uniform(0, 2 * np.pi); t0 = rng.normal(0.42, 0.10)
        sa = rng.uniform(0.05, 0.12); st = rng.uniform(0.04, 0.10)
        da = np.angle(np.exp(1j * (aa - a0)))
        cripte += np.exp(-(da / sa) ** 2 - ((t - t0) / st) ** 2) * rng.uniform(0.5, 1.0)
    cripte = np.clip(cripte, 0, 1)
    # solchi di contrazione: anelli concentrici nella zona ciliare
    solchi = sum(np.exp(-((t - tt - 0.01 * _rumore((NR, NA), 20, rng)) / 0.012) ** 2) for tt in (0.62, 0.76, 0.88))
    # orletto pupillare (epitelio pigmentato) e anello limbare
    orletto = np.exp(-((rr - r_pupilla - 0.06) / 0.07) ** 2)
    limbo = 1 / (1 + np.exp(-(t - 0.93) / 0.025))
    # rilievo in mm (verso la cornea)
    h = 0.55 * (0.06 * (t < tc) + 0.13 * coll + 0.035 * fibre * (0.4 + 0.6 * (t > tc)) - 0.10 * cripte
         - 0.03 * solchi + 0.05 * orletto - 0.04 * limbo) * (rr >= r_pupilla) * (rr <= R)
    # colore: marrone scuro, collaretto e zona pupillare un po' più caldi e chiari,
    # cripte e solchi più scuri (stroma sottile sopra l'epitelio pigmentato), limbo più scuro
    lum = (1.0 + 0.18 * coll + 0.20 * fibre * 0.5 - 0.45 * cripte - 0.20 * solchi - 0.55 * orletto - 0.45 * limbo)
    caldo = 1.0 + 0.10 * coll + 0.06 * (t < tc)
    alb = np.array(albedo, float)
    col = np.clip(lum, 0.05, None)[..., None] * alb[None, None, :]
    col[..., 0] *= caldo; col[..., 1] *= 1 + 0.5 * (caldo - 1)
    # normalizzazione esatta all'albedo Monte Carlo (media pesata per area sull'anello visibile)
    w = rr * ((rr >= r_pupilla) & (rr <= R_LIMBO))
    media = (col * w[..., None]).sum((0, 1)) / w.sum()
    col *= (alb / media)[None, None, :]
    # campionamento sull'immagine planare
    u = np.linspace(-R, R, N)
    X, Y = np.meshgrid(u, -u)
    r_ = np.hypot(X, Y); a_ = np.mod(np.arctan2(Y, X), 2 * np.pi)
    ir = np.clip(r_ / R * (NR - 1), 0, NR - 1).astype(int); ia = (a_ / (2 * np.pi) * NA).astype(int) % NA
    img = col[ir, ia]; H = h[ir, ia]
    img[r_ > R] = alb * 0.5
    img[r_ < r_pupilla] = 0.004
    return img, H, dict(media_verificata=((img[(r_ >= r_pupilla) & (r_ <= R_LIMBO)]).mean(0)).tolist(), albedo_mc=alb.tolist())


def texture_sclera(albedo, N=1024, seme=11):
    """sclera (mappa sferica equirettangolare): albedo MC con vasi congiuntivali tenui verso i canti
    e una velatura grigio-azzurra al limbo (sclera sottile sopra l'uvea)."""
    rng = np.random.default_rng(seme)
    lat = np.linspace(-np.pi / 2, np.pi / 2, N // 2)[:, None]; lon = np.linspace(-np.pi, np.pi, N)[None, :]
    alb = np.array(albedo, float)
    img = np.ones((N // 2, N, 3)) * alb
    # vasi: cammini casuali dai canti verso il limbo, rossi, a bassa opacità
    vasi = np.zeros((N // 2, N))
    for lato in (-1, 1):
        for _ in range(9):
            p = np.array([rng.uniform(-0.25, 0.25), lato * rng.uniform(1.25, 1.5)])     # (lat, lon)
            d = np.array([rng.normal(0, 0.3), -lato * 1.0]); d /= np.linalg.norm(d)
            w = rng.uniform(0.6, 1.0)
            for k in range(120):
                d = d + rng.normal(0, 0.25, 2); d /= np.linalg.norm(d)
                p = p + d * 0.006
                i = int((p[0] + np.pi / 2) / np.pi * (N // 2 - 1)); j = int((p[1] + np.pi) / (2 * np.pi) * (N - 1))
                if 0 <= i < N // 2 and 0 <= j < N:
                    vasi[max(0, i - 1):i + 2, max(0, j - 1):j + 2] = np.maximum(vasi[max(0, i - 1):i + 2, max(0, j - 1):j + 2], w * (1 - k / 120))
                ang = math.hypot(p[0], p[1])
                if ang < 0.62:
                    break
    rosso = np.array([0.55, 0.12, 0.10])
    img = img * (1 - 0.35 * vasi[..., None]) + rosso * 0.35 * vasi[..., None] * alb.mean()
    # limbo: la sclera si assottiglia sopra l'uvea e la cornea; velatura grigio-azzurra su ~1,5 mm
    ang = np.arccos(np.clip(np.cos(lat) * np.cos(lon), -1, 1))
    th0 = math.asin(R_LIMBO / R_SCLERA)
    f = np.exp(-np.clip(ang - th0, 0, None) / math.radians(4.0))[..., None]
    img = img * (1 - 0.45 * f) + np.array([0.30, 0.34, 0.38]) * 0.45 * f * alb.mean()
    return img


def crea(bpy, bmesh, nome, centro, scala, mat_sclera, mat_iride, mat_camera, mat_fondo, img_rilievo, r_pupilla):
    """crea l'occhio come oggetti figli di un vuoto (da ruotare per lo sguardo). Coordinate del
    modello in mm, asse ottico +Z locale; scala = metri per mm (include l'adattamento all'orbita)."""
    vuoto = bpy.data.objects.new(nome, None)
    bpy.context.scene.collection.objects.link(vuoto)
    vuoto.location = tuple(centro)
    vuoto.scale = (scala, scala, scala)

    def oggetto(n, verts, facce, mat, liscio=True):
        me = bpy.data.meshes.new(n); me.from_pydata(verts, [], facce); me.update()
        for p_ in me.polygons:
            p_.use_smooth = liscio
        ob = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(ob)
        ob.parent = vuoto; me.materials.append(mat)
        return ob

    # sclera: sfera senza la calotta davanti al limbo
    th0 = math.asin(R_LIMBO / R_SCLERA)
    nth, nph = 64, 128
    V, F = [], []
    for i in range(nth + 1):
        th = th0 + (math.pi - th0) * i / nth
        for j in range(nph):
            ph = 2 * math.pi * j / nph
            V.append((R_SCLERA * math.sin(th) * math.cos(ph), R_SCLERA * math.sin(th) * math.sin(ph), R_SCLERA * math.cos(th)))
    for i in range(nth):
        for j in range(nph):
            a, b = i * nph + j, i * nph + (j + 1) % nph
            F.append((a, a + nph, b + nph, b))
    sclera = oggetto(nome + '_sclera', V, F, mat_sclera)
    bm = bmesh.new(); bm.from_mesh(sclera.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(sclera.data); bm.free()
    uv = sclera.data.uv_layers.new(name='UVMap')
    k = 0
    for f in sclera.data.polygons:
        for li in f.loop_indices:
            x, y, z = sclera.data.vertices[sclera.data.loops[li].vertex_index].co
            lat = math.asin(max(-1, min(1, y / R_SCLERA))); lon = math.atan2(x, z)
            uv.data[li].uv = ((lon + math.pi) / (2 * math.pi), (lat + math.pi / 2) / math.pi)
    # iride: anello in rilievo tra pupilla e radice, appoggiato al cristallino
    H, Rimg = img_rilievo
    nr, na = 96, 384
    V, F, UVs = [], [], []
    r_rad = R_LIMBO - 0.05
    for i in range(nr + 1):
        r = r_pupilla + (r_rad - r_pupilla) * i / nr
        z_base = Z_APICE - PROF_CRISTALLINO - (PROF_RADICE - PROF_CRISTALLINO) * ((r - r_pupilla) / (r_rad - r_pupilla)) ** 1.5
        for j in range(na):
            a = 2 * math.pi * j / na
            x, y = r * math.cos(a), r * math.sin(a)
            N_ = H.shape[0]
            ii = int(np.clip((Rimg - y) / (2 * Rimg) * (N_ - 1), 0, N_ - 1)); jj = int(np.clip((x + Rimg) / (2 * Rimg) * (N_ - 1), 0, N_ - 1))
            V.append((x, y, z_base + float(H[ii, jj])))
            UVs.append(((x + Rimg) / (2 * Rimg), (y + Rimg) / (2 * Rimg)))
    for i in range(nr):
        for j in range(na):
            a, b = i * na + j, i * na + (j + 1) % na
            F.append((a, b, b + na, a + na))
    iride = oggetto(nome + '_iride', V, F, mat_iride)
    uv = iride.data.uv_layers.new(name='UVMap')
    for f in iride.data.polygons:
        for li in f.loop_indices:
            uv.data[li].uv = UVs[iride.data.loops[li].vertex_index]
    # fondo dietro la pupilla (cristallino e camera vitrea: quasi nero)
    V = [(0, 0, Z_APICE - PROF_CRISTALLINO - 0.12)]
    for j in range(64):
        a = 2 * math.pi * j / 64
        V.append(((r_pupilla + 0.4) * math.cos(a), (r_pupilla + 0.4) * math.sin(a), Z_APICE - PROF_CRISTALLINO - 0.12))
    F = [(0, 1 + j, 1 + (j + 1) % 64) for j in range(64)]
    oggetto(nome + '_fondo', V, F, mat_fondo)
    # camera anteriore: superficie anteriore della cornea + parete e fondo (chiusa, normali verso fuori)
    nr, na = 40, 128
    z_fondo = Z_APICE - PROF_RADICE - 0.35
    V = [(0, 0, Z_APICE)]
    for i in range(1, nr + 1):
        r = R_LIMBO * i / nr
        for j in range(na):
            a = 2 * math.pi * j / na
            V.append((r * math.cos(a), r * math.sin(a), Z_APICE - float(sag(r))))
    F = [(0, 1 + j, 1 + (j + 1) % na) for j in range(na)]
    for i in range(nr - 1):
        for j in range(na):
            a, b = 1 + i * na + j, 1 + i * na + (j + 1) % na
            F.append((a, a + na, b + na, b))
    base = len(V); ult = 1 + (nr - 1) * na
    for j in range(na):
        a = 2 * math.pi * j / na
        V.append((R_LIMBO * math.cos(a), R_LIMBO * math.sin(a), z_fondo))
    for j in range(na):
        F.append((ult + j, base + j, base + (j + 1) % na, ult + (j + 1) % na))
    c = len(V); V.append((0, 0, z_fondo))
    for j in range(na):
        F.append((c, base + (j + 1) % na, base + j))
    camera = oggetto(nome + '_cornea', V, F, mat_camera)
    # normali coerenti verso l'esterno
    bm = bmesh.new(); bm.from_mesh(camera.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(camera.data); bm.free()
    return vuoto


def materiali(bpy, cartella, img_iride, img_sclera, rilievo_iride=None):
    def nuovo(n):
        m = bpy.data.materials.new(n)
        nt = m.node_tree
        return m, nt, nt.nodes.get('Principled BSDF'), nt.nodes.get('Material Output')

    def immagine(nome, arr):
        h, w = arr.shape[:2]
        im = bpy.data.images.new(nome, w, h, float_buffer=True, alpha=True)
        im.colorspace_settings.name = 'Non-Color'        # salvataggio senza conversioni di colore
        rgba = np.concatenate([arr[::-1], np.ones((h, w, 1))], 2).astype(np.float32)
        im.pixels.foreach_set(rgba.reshape(-1))
        im.filepath_raw = os.path.join(cartella, nome + '.exr'); im.file_format = 'OPEN_EXR'
        im.save()
        im2 = bpy.data.images.load(im.filepath_raw); bpy.data.images.remove(im)
        im2.colorspace_settings.name = 'Non-Color' if 'rilievo' in nome else 'Linear Rec.709'
        return im2

    # sclera: albedo MC, diffusione sottopelle corta, congiuntiva bagnata (strato lucido)
    m_s, nt, bs, out = nuovo('Sclera')
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = immagine('sclera_tex', img_sclera)
    nt.links.new(tx.outputs['Color'], bs.inputs['Base Color'])
    bs.subsurface_method = 'RANDOM_WALK_SKIN'
    bs.inputs['Subsurface Weight'].default_value = 1.0
    bs.inputs['Subsurface Radius'].default_value = (0.8, 0.5, 0.35)
    bs.inputs['Subsurface Scale'].default_value = 0.001
    bs.inputs['Roughness'].default_value = 0.35
    bs.inputs['Coat Weight'].default_value = 1.0; bs.inputs['Coat Roughness'].default_value = 0.02
    bs.inputs['Coat IOR'].default_value = 1.336
    # iride: colore normalizzato all'albedo MC, rilievo geometrico + micro-rilievo
    m_i, nt, bs, out = nuovo('Iride')
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = immagine('iride_tex', img_iride)
    nt.links.new(tx.outputs['Color'], bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = 0.6
    bs.inputs['Specular IOR Level'].default_value = 0.1        # interfaccia stroma/acqueo debole
    if rilievo_iride is not None:
        th = nt.nodes.new('ShaderNodeTexImage'); th.image = immagine('iride_rilievo', np.repeat(rilievo_iride[..., None], 3, 2) * 4 + 0.5)
        bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 0.2; bu.inputs['Distance'].default_value = 0.00005
        nt.links.new(th.outputs['Color'], bu.inputs['Height']); nt.links.new(bu.outputs['Normal'], bs.inputs['Normal'])
    # fondo della pupilla
    m_f, nt, bs, out = nuovo('Fondo_occhio')
    bs.inputs['Base Color'].default_value = (0.012, 0.004, 0.003, 1); bs.inputs['Roughness'].default_value = 0.8
    bs.inputs['Specular IOR Level'].default_value = 0.0
    # cornea + acqueo: dielettrico liscio (film lacrimale), trasparente ai raggi d'ombra
    m_c = bpy.data.materials.new('Cornea')
    nt = m_c.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    vetro = nt.nodes.new('ShaderNodeBsdfGlass'); vetro.inputs['IOR'].default_value = N_ACQUEO
    vetro.inputs['Roughness'].default_value = 0.0
    trasp = nt.nodes.new('ShaderNodeBsdfTransparent')
    lp = nt.nodes.new('ShaderNodeLightPath')
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Shadow Ray'], mix.inputs['Fac'])
    nt.links.new(vetro.outputs[0], mix.inputs[1]); nt.links.new(trasp.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    return m_s, m_i, m_c, m_f
