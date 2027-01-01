#!/usr/bin/env python3
# Joi 7.0 — messaggi veri di persone a un assistente (WildChat-1M, ODC-BY; solo i turni dell'utente), brevi e di conversazione, nelle sette lingue. GPL-3.0.
# Uso: python3 veri.py pezzo.parquet uscita.json     Il filtro è automatico e uguale per sviluppo e prova.
import collections, json, re, sys; import pyarrow.parquet as pq
LN = dict(Italian='it', English='en', Spanish='es', French='fr', German='de', Dutch='nl', Portuguese='pt')
IO = dict(it=r"io|mi|ho|sono|mio|mia|miei|vorrei|sto|tu|ti|sei|hai|puoi|tuo|tua|noi|ciao", en=r"i|i'm|i've|i'd|my|me|you|your|we|hi|hey|hello", es=r"yo|me|mi|mis|estoy|soy|tengo|quiero|tú|te|eres|tienes|puedes|tu|hola", fr=r"je|j'ai|j'aime|me|moi|mon|ma|mes|suis|tu|te|toi|ton|ta|vous|salut|bonjour",
          de=r"ich|mir|mich|mein|meine|bin|habe|du|dir|dich|dein|hast|bist|hallo", nl=r"ik|mij|me|mijn|ben|heb|jij|je|jou|jouw|bent|hebt|hallo|hoi", pt=r"eu|me|mim|meu|minha|estou|sou|tenho|quero|tu|te|você|seu|tens|olá|oi")
COMPITO = re.compile(r"\b(write|rewrite|translate|summari[sz]e|generate|create|code|list|describe|act as|prompt|essay|article|email|paragraph|sentence|words|correct|grammar|python|excel|sql|html|function|scri(vi|vere|vimi)|traduci|traduzione|riassum\w+|genera|crea\w*|elenc\w+|correggi|testo|escrib\w+|tradu\w+|resum\w+|gener\w+|cre[ae]\w*|texto|corrig\w+|écri\w+|rédig\w+|texte|corrige\w*|schreib\w*|übersetz\w*|erstell\w*|text|korrigier\w*|schrijf\w*|vertaal\w*|maak|tekst|verbeter\w*|escrev\w+|corrij\w+|formul\w+|reformul\w+|umformul\w+|chatgpt|gpt|midjourney|openai)\b", re.I)
if __name__ == '__main__':
    out, visti = [], set()
    for b in pq.ParquetFile(sys.argv[1]).iter_batches(2000, columns=['conversation', 'language', 'toxic', 'redacted']):
        for r in b.to_pylist():
            if r['toxic'] or r['redacted'] or r['language'] not in LN: continue
            for k, t in enumerate(r['conversation']):
                if t['role'] != 'user' or t.get('toxic') or t.get('redacted'): continue
                L, s = LN.get(t.get('language')), ' '.join((t['content'] or '').split()); n = len(s.split())
                if L is None or not 3 <= n <= 30 or len(s) > 200 or s.lower() in visti or COMPITO.search(s) or re.search(r'[{}<>=\\|_#*@\[\]]|https?:|\d{4,}|:$', s) or not re.search(r'(?<![\w\'])(' + IO[L] + r")(?![\w'])", s.lower()): continue
                visti.add(s.lower()); out.append(dict(L=L, t=s, turno=k // 2))
    json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False); print(len(out), collections.Counter(x['L'] for x in out), collections.Counter(min(x['turno'], 3) for x in out))
