# Le prove del PROTOCOLLO: scrive una riga di comando per prova.  cieco.py <A|A2|B|C2|D|D2> <cartella> ; poi: xargs -P 4 -I{} sh -c '{}'
import random, sys, math
M, O = sys.argv[1:3]; B = '/dev/shm/tmp'
if M in ('A', 'A2'):      # A2: il secondo tentativo, con un altro seme del pensiero (solo per chi non ce l'ha fatta al primo)
    for s in range(10000, 10012):
        r = random.Random(s); a = r.uniform(0, 360); d = r.uniform(0, 10); w = r.uniform(0, 2 * math.pi)
        print(f'SEME={s + (500 if M == "A2" else 0)} SCOSSA={s} SECONDI=900 POSX={d * math.cos(w):.3f} POSY={d * math.sin(w):.3f} {B}/pensa 0 0 0 g {a:.1f} > {O}/{M}_{s}.txt 2>&1')
    for s in range(10100, 10112):
        r = random.Random(s); print(f'SEME={s + (500 if M == "A2" else 0)} SECONDI=900 {B}/pensa 0 0 0 s {r.uniform(0, 360):.1f} {r.uniform(300, 600):.0f} > {O}/{M}_{s}.txt 2>&1')
elif M == 'B':
    for s in range(10200, 10224): r = random.Random(s); print(f'{B}/pendenza {r.uniform(0, 35):.2f} {r.uniform(-180, 180):.1f} {r.randrange(9)} 10 0 0 > {O}/B_{s}.txt 2>&1')
elif M == 'C2':
    for s in range(10250, 10262):
        r = random.Random(s); p = r.uniform(0, 30); d = r.uniform(0, 2 * math.pi); x, y = 1.5 * math.sin(d), 1.5 * math.cos(d); open(f'{O}/s_{s}.txt', 'w').write(f'{s} 0 0 {math.atan2(x, -y)} 1 {x} {y}\n')
        print(f'PENSA=1 {B}/camp p:{p:.2f}:90:0 {O}/s_{s}.txt 1 3 > {O}/C2_{s}.txt 2>&1')
elif M == 'D':
    for s in range(10400, 10412): r = random.Random(s); print(f'SEME={s} SCOSSA={s} SECONDI=900 {B}/pensa {5 if s % 2 else 10} {r.uniform(-180, 180):.1f} 0 g {r.uniform(0, 360):.1f} > {O}/D_{s}.txt 2>&1')
elif M == 'D2':      # cadute vere sui sei terreni: le griglie {O}/D2_<terreno>.bin si scrivono prima con scrivi_terreno.js, semi 10500-10505
    for s in range(10500, 10512):
        r = random.Random(s); t = ['prato', 'colline', 'dune', 'sassi', 'gradini', 'riva'][(s - 10500) % 6]
        print(f'TERRENO={O}/D2_{t}.bin PX={r.uniform(-1.5, 1.5):.3f} PY={r.uniform(-1.5, 1.5):.3f} PG={r.uniform(0, 2 * math.pi):.3f} SEME={s} SECONDI=900 {B}/pensa_t 0 0 0 s {r.uniform(0, 360):.1f} {r.uniform(300, 600):.0f} > {O}/D2_{s}.txt 2>&1')
