#!/usr/bin/env python3
# Falsi allarmi della memoria prospettica su messaggi veri: ogni messaggio da solo, registro vuoto. Uso: allarmi.py <programma> <quanti per lingua> <seme>    GPL-3.0.
import sys, json, random, subprocess; from concurrent.futures import ThreadPoolExecutor
P, N, s = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); random.seed(s); T = {}
for l in ('it', 'es', 'fr', 'de', 'nl', 'pt'):
    with open(f'/home/user/hannah/sft/traduzioni_{l}.jsonl') as f: R = random.sample(f.readlines(), N)
    T[l] = [json.loads(x)['t'] for x in R]
T['en'] = [t['text'] for l in open('/home/user/v692/dati/msc_valid.jsonl') for se in json.loads(l)['sessions'][:1] for t in se['dialogue']]; T['en'] = random.sample(T['en'], min(N, len(T['en'])))
W = json.load(open('/home/user/v700/w07.json')); T['wild'] = [(x['L'], x['t']) for x in W if x['L'] in ('it', 'en', 'es', 'fr', 'de', 'nl', 'pt') and len(x['t']) < 600]
def gira(l):
    R = [(l, t) if l != 'wild' else t for t in T[l]]; o = subprocess.run([P, 'solo'], input='\n'.join(f'{i}\t{a}\t' + t.replace('\t', ' ').replace('\n', ' ').replace('@', '') for i, (a, t) in enumerate(R)), capture_output=True, text=True).stdout.split('\n'); return l, len(R), [x.split('\t') for x in o if '\tpasso\t' in x and '\tpasso\tniente\t' not in x]
with ThreadPoolExecutor(4) as E:
    for l, n, A in E.map(gira, T): print(f'== {l}: {len(A)} su {n} ({100 * len(A) / n:.2f} %)'); [print('   ', a[2], '|', a[4][:170]) for a in random.sample(A, min(14, len(A)))]
