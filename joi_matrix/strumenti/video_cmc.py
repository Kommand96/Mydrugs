# Joi MATRIX — video del corpo mosso dal maestro CMC (solo muscoli, residui e riserve ≈ 0).
# uso: MUJOCO_GL=osmesa python strumenti/video_cmc.py corpo/joi_corpo.xml uscita.mp4 mov1[,mov2...]
import os, sys, subprocess, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'matrix'))
import numpy as np, mujoco
import addestra as AD, cmc as C, movimenti as M, dati_cmc as D

xml, uscita, movs = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
FPS, W, H = 30, 960, 720
m = C.modello_cmc(xml, **AD.LIMITI); cin = M.Cinematica(m)
r = mujoco.Renderer(m, H, W)
vis = mujoco.MjvOption()                     # si vede la pelle: niente ossa (gruppo 1) né tendini
vis.geomgroup[1] = 0; vis.flags[mujoco.mjtVisFlag.mjVIS_TENDON] = 0
cartella = tempfile.mkdtemp(); n = 0
for nome in movs:
    a, T = AD.BASE.get(nome, (0, 1))
    rif = D.riferimento(m, cin, nome, dict(ampiezza=a, periodo=T), AD.DURATA)
    cmc = C.CMC(m); d = mujoco.MjData(m)
    q, qd, _ = rif(0); d.qpos[:] = q; d.qvel[:] = qd; mujoco.mj_forward(m, d); C.inizializza(m, cmc, d, rif)
    prossimo = 0.0
    while d.time < AD.DURATA - 1e-9:
        if d.time >= prossimo - 1e-9:
            cam = mujoco.MjvCamera(); cam.lookat[:] = [d.subtree_com[1][0], d.subtree_com[1][1], 0.85]
            cam.distance, cam.azimuth, cam.elevation = 2.7, 125, -8
            r.update_scene(d, cam, scene_option=vis)
            img = r.render()
            from PIL import Image, ImageDraw
            im = Image.fromarray(img); dr = ImageDraw.Draw(im)
            a_med = float(cmc.ultimo['a'].mean()) if cmc.ultimo else 0.0
            dr.text((16, 14), f"{nome}  t={d.time:.2f}s  CMC solo muscoli (416)  attivazione media {100*a_med:.1f}%", fill=(255, 255, 255))
            im.save(os.path.join(cartella, f'{n:05d}.png')); n += 1; prossimo += 1.0 / FPS
        d.ctrl[:] = cmc.passo(d, *rif(d.time + cmc.dt))
        for _ in range(5):
            mujoco.mj_step(m, d)
    print(nome, 'fotogrammi', n, flush=True)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(cartella, '%05d.png'),
                '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', uscita], check=True)
print('video', uscita)
