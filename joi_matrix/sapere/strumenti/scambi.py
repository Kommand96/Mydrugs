# StackExchange dentro MixtureVitae: domande scritte da persone su argomenti avanzati, senza codice, con la prima risposta
import sys,re,json,gzip,pickle,time,collections,orjson
import importlib.util
src=open('flusso.py').read(); i=src.index('def righe'); j=src.index("O={k:gzip"); 
import zlib,urllib.request
f=sys.argv[1]; U='https://huggingface.co/datasets/ontocord/MixtureVitae-v1/resolve/main/data/stackexchange/'+f+'.jsonl.gz'; exec(src[i:j])
amb=pickle.load(open('concetti.pkl','rb'))[0]; EN={k[3:]:v for k,v in amb.items() if k[:3]=='en/' and v[1]>=1.0 and v[0]!='arti' and len(k)>6}; del amb
COD=re.compile(r'<code>|```|python|\bjava|c\+\+|c#|\bcodes?\b|script|\bsql|function\(|\bapi\b|excel|\bbugs?\b|linux|ubuntu|windows|\bhtml|\bcss|docker|\bapps?\b|android|iphone|\bios\b|\bmac\b|\bfiles?\b|install|\berrors?\b|\bphp|\bgit|data ?frame|\bquery|latex|\\begin|wordpress|drupal|plugin|\bfield\b.*\bform\b|magento|sharepoint|arduino|matlab|unity|blender|photoshop|\bgame\b|D&D|\bDM\b|spell|minecraft|\[IDX\].*\[IDX\]',re.I)
WH=re.compile(r"^(what|why|how|when|where|which|who|is|are|do|does|did|can|could|would|should|was|were|has|have|will|if)\b",re.I)
o=gzip.open(f'wiki/se_{f[-1]}.jsonl.gz','wt',compresslevel=3); n=0;tot=0;nr=0;t0=time.time();C=collections.Counter()
for l in righe():
    nr+=1
    if nr%200000==0: print(nr,round(time.time()-t0),tot,n,flush=True)
    try: x=orjson.loads(l)
    except Exception: continue
    for s in x['text'].split('<|endoftext|>'):
        tot+=1
        if len(s)<200 or COD.search(s[:2500]) or s.count('$')>6: continue
        if s.startswith('Q: '):
            g=re.match(r'Q: (.*?\?) (.*?)\n\s*A: (.*)',s,re.S)
            if not g: continue
            q,c,a=g.groups()
        else:
            g=re.match(r'(.*?)\n+Question: (.*?)\nAnswer: (.*)',s,re.S)
            if not g: continue
            q,c,a=g.groups()
        a=re.split(r'\n(?:Comment|Answer|A): ',a)[0].strip(); c=c.split('\nComment: ')[0]
        w=q.split()
        if not(3<=len(w)<=22) or not (q.rstrip().endswith('?') and WH.match(q)) or not 120<=len(a)<=4000 or '\n' in q: continue
        k=re.findall(r"[a-z0-9'-]+",q.lower()); z=collections.Counter()
        for u in range(len(k)):
            for m in (3,2,1):
                e=EN.get('_'.join(k[u:u+m])) if u+m<=len(k) else None
                if e is None and m==1 and k[u].endswith('s'): e=EN.get(k[u][:-1])
                if e: z[e[0]]+=e[1]*m; break
        if not z: continue
        b,v=z.most_common(1)[0]; C[b]+=1; n+=1
        o.write(json.dumps({'q':q.strip(),'c':c[:400],'a':a[:1600],'d':b,'v':round(v,1)},ensure_ascii=False)+'\n')
o.close(); print('FINE',nr,round(time.time()-t0),tot,n,C.most_common(),flush=True)
