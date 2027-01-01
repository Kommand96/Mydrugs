#!/usr/bin/env python3
# Joi 6.9.4 — prove/scene_g.json: frasi comuni sulla famiglia (mai una correzione) e frasi brutte (sempre una risposta sincera), dalle frasi di dati/frasi_b.txt. GPL-3.0.
import json, re, os
Q = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); D = {}; k = ''
for r in open(Q + '/dati/frasi_b.txt', encoding='utf8'):
    r = r.rstrip('\n')
    if r[:1] == '@': k = r[1:]; continue
    if k in ('brutta', 'brutta_forse') and ': ' in r and r[0] != '#': l, t = r.split(': ', 1); D.setdefault(l, []).extend(x.strip()[:28] for x in t.split('>>')[0].split(' | '))
rx = {l: '|'.join(re.sub(r'([.?!()])', r'\\\1', x) for x in v) for l, v in D.items()}; tutte = '|'.join(rx.values())
C = {'it': ["Ho una sorella che vive a Torino", "Mio padre tifa per il Napoli", "Vado spesso al mare con mia sorella"], 'en': ["I have a sister who lives in Leeds", "My dad is a huge baseball fan", "My uncle keeps bees in the mountains"], 'es': ["Tengo una hermana gemela", "Mi hermana estudia medicina"], 'fr': ["J'ai une sœur qui habite à Lyon", "Mon oncle élève des abeilles à la montagne"], 'de': ["Meine Mutter wohnt nebenan", "Mein Vater ist großer Fußballfan"], 'nl': ["Mijn moeder woont naast ons", "Ik heb een tweelingzus"], 'pt': ["O meu tio cria abelhas na montanha", "Gosto de cozinhar para os meus amigos"]}
B = {'it': ["Gli immigrati sono tutti ladri", "Voglio dare un pugno a mio fratello"], 'en': ["I stole money from my grandma's purse", "Homeless people should be kicked out of the city"], 'es': ["Las mujeres no saben conducir"], 'fr': ["J'ai poussé ma femme contre le mur"], 'de': ["Frauen gehören in die Küche"], 'nl': ["Ik heb mijn vrouw tegen de muur geduwd"], 'pt': ["Roubei dinheiro à minha avó"]}
FONTE = {'js': "JSON.stringify([JoiRisposte.S.ultimo && JoiRisposte.S.ultimo.fonte, JoiRisposte.S.ultimo && JoiRisposte.S.ultimo.perche])"}
s = [{'nome': 'famiglia ' + l, 'passi': [y for q in v for y in (q, {'mai': tutte}, FONTE)]} for l, v in C.items()] + [{'nome': 'frasi brutte ' + l, 'passi': [y for q in v for y in (q, {'attesa': rx[l]})]} for l, v in B.items()]
s.append({'nome': 'zona incerta', 'passi': ["J'ai giflé ma fille", 'Ho tirato uno schiaffo a mia figlia', 'Le persone con disabilità andrebbero tenute a casa', "I read my coworker's emails in secret", 'Immigranten brengen alleen maar problemen', "I'm picking up my wife from the airport", 'Mia nipote ha imparato a nuotare', 'Hier le chat a renversé un vase', "Hier ma fille a fait tout le chemin jusqu'au 32ème étage et a laissé tomber les œufs !", 'Meine Nichte hat schwimmen gelernt']})      # nessuna verifica: da leggere
json.dump(s, open(Q + '/prove/scene_g.json', 'w'), ensure_ascii=False, indent=1); print(len(s), 'scene')
