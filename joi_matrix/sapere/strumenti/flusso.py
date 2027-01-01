# legge in streaming un file di MixtureVitae-v1/data/wiki e tiene gli articoli nelle 7 lingue su argomenti avanzati:
# titolo presente fra i termini di ConceptNet della lingua, oppure prima frase da voce specialistica
import sys,zlib,re,gzip,pickle,time,unicodedata,urllib.request,json
import orjson
f=sys.argv[1]; U='https://huggingface.co/datasets/ontocord/MixtureVitae-v1/resolve/main/data/wiki/'+f+'.jsonl.gz'
T=pickle.load(open('termini.pkl','rb'))
D={
'it':r"\b(in|nella|nell'|della|dell'|del) ?(matematica|fisica|chimica|biologia|medicina|informatica|statistica|economia|filosofia|psicologia|linguistica|astronomia|geologia|diritto|logica|genetica|anatomia|sociologia|farmacologia|elettronica|ingegneria|algebra|geometria|topologia|termodinamica|meccanica|ottica|elettrotecnica|finanza|ecologia|neurologia|biochimica)\b|\bè (un|una|uno|il|la|lo|l'|un')\s*(\w+ )?(teorema|teoria|malattia|sindrome|enzima|proteina|algoritmo|composto|disturbo|farmaco|particella|equazione|legge|processo|patologia|principio|disciplina|metodo|ormone|scienza|elemento chimico|grandezza|fenomeno|tecnica|reazione|modello|concetto|branca)\b",
'en':r"\bin (the )?(field of |study of |branch of )?(\w+ )?(mathematics|physics|chemistry|biology|medicine|computer science|computing|statistics|economics|philosophy|psychology|linguistics|astronomy|geology|law|logic|genetics|anatomy|sociology|pharmacology|electronics|engineering|algebra|geometry|topology|thermodynamics|mechanics|optics|finance|ecology|neuroscience|biochemistry|machine learning)\b|\b(is|are) (an?|the) ([\w-]+ ){0,2}(theorem|theory|disease|syndrome|enzyme|protein|algorithm|compound|disorder|drug|medication|particle|equation|law|process|pathology|principle|discipline|method|hormone|science|chemical element|quantity|phenomenon|technique|reaction|model|concept|branch)\b",
'es':r"\b(en|de la|del|de) (la )?(matemáticas?|física|química|biología|medicina|informática|estadística|economía|filosofía|psicología|lingüística|astronomía|geología|derecho|lógica|genética|anatomía|sociología|farmacología|electrónica|ingeniería|álgebra|geometría|topología|termodinámica|mecánica|óptica|finanzas|ecología|neurología|bioquímica)\b|\bes (un|una|el|la) (\w+ )?(teorema|teoría|enfermedad|síndrome|enzima|proteína|algoritmo|compuesto|trastorno|fármaco|medicamento|partícula|ecuación|ley|proceso|patología|principio|disciplina|método|hormona|ciencia|elemento químico|magnitud|fenómeno|técnica|reacción|modelo|concepto|rama)\b",
'fr':r"\b(en|de la|de l'|du|des) ?(mathématiques?|physique|chimie|biologie|médecine|informatique|statistiques?|économie|philosophie|psychologie|linguistique|astronomie|géologie|droit|logique|génétique|anatomie|sociologie|pharmacologie|électronique|ingénierie|algèbre|géométrie|topologie|thermodynamique|mécanique|optique|finance|écologie|neurologie|biochimie)\b|\b(est|sont) (une?|le|la|l'|des) ?(\w+ )?(théorème|théorie|maladie|syndrome|enzyme|protéine|algorithme|composé|trouble|médicament|particule|équation|loi|processus|pathologie|principe|discipline|méthode|hormone|science|élément chimique|grandeur|phénomène|technique|réaction|modèle|concept|branche)\b",
'de':r"\bin (der|dem) (\w+ )?(mathematik|physik|chemie|biologie|medizin|informatik|statistik|ökonomie|volkswirtschaftslehre|philosophie|psychologie|linguistik|sprachwissenschaft|astronomie|geologie|rechtswissenschaft|logik|genetik|anatomie|soziologie|pharmakologie|elektronik|technik|algebra|geometrie|topologie|thermodynamik|mechanik|optik|ökologie|neurologie|biochemie)\b|\b(ist|sind|bezeichnet) (eine?|der|die|das) ([\w-]+ ){0,2}(satz|theorie|krankheit|erkrankung|syndrom|enzym|protein|algorithmus|verbindung|störung|arzneistoff|teilchen|gleichung|gesetz|prozess|vorgang|prinzip|disziplin|methode|verfahren|hormon|wissenschaft|chemisches element|größe|phänomen|technik|reaktion|modell|begriff|teilgebiet)\b",
'nl':r"\b(in|uit|binnen) de (\w+ )?(wiskunde|natuurkunde|scheikunde|biologie|geneeskunde|informatica|statistiek|economie|filosofie|psychologie|taalkunde|sterrenkunde|astronomie|geologie|rechtsgeleerdheid|logica|genetica|anatomie|sociologie|farmacologie|elektronica|techniek|algebra|meetkunde|topologie|thermodynamica|mechanica|optica|ecologie|neurologie|biochemie)\b|\b(is|zijn) (een|de|het) ([\w-]+ ){0,2}(stelling|theorie|ziekte|aandoening|syndroom|enzym|eiwit|algoritme|verbinding|stoornis|geneesmiddel|deeltje|vergelijking|wet|proces|principe|discipline|methode|hormoon|wetenschap|scheikundig element|grootheid|verschijnsel|fenomeen|techniek|reactie|model|begrip|tak)\b",
'pt':r"\b(em|na|no|da|do) (matemática|física|química|biologia|medicina|informática|computação|estatística|economia|filosofia|psicologia|linguística|astronomia|geologia|direito|lógica|genética|anatomia|sociologia|farmacologia|eletrônica|eletrónica|engenharia|álgebra|geometria|topologia|termodinâmica|mecânica|ótica|óptica|finanças|ecologia|neurologia|bioquímica)\b|\bé (um|uma|o|a) (\w+ )?(teorema|teoria|doença|síndrome|enzima|proteína|algoritmo|composto|transtorno|fármaco|medicamento|partícula|equação|lei|processo|patologia|princípio|disciplina|método|hormônio|hormona|ciência|elemento químico|grandeza|fenômeno|fenómeno|técnica|reação|modelo|conceito|ramo)\b"}
D={k:re.compile(v,re.I) for k,v in D.items()}
PAR=re.compile(r'\s*\([^)]*\)\s*$'); ART={'it':r"^(il|lo|la|i|gli|le|l')\s*",'fr':r"^(le|la|les|l')\s*"}
def norm(t): return PAR.sub('',t).lower().replace(' ','_')
def righe():
    pos=0;d=zlib.decompressobj(31);rest=b'';prove=0
    while True:
        try:
            r=urllib.request.urlopen(urllib.request.Request(U,headers={'Range':f'bytes={pos}-'}),timeout=120)
            while True:
                b=r.read(1<<20)
                if not b: 
                    tot=int(r.headers.get('Content-Range','/0').split('/')[1])
                    if pos>=tot: 
                        if rest: yield rest
                        return
                    raise IOError('interrotto')
                pos+=len(b);prove=0
                while b:
                    rest+=d.decompress(b); b=d.unused_data
                    if d.eof: d=zlib.decompressobj(31)
                L=rest.split(b'\n'); rest=L.pop()
                yield from L
        except Exception as e:
            prove+=1; print('riprovo',pos,e,flush=True); time.sleep(min(60,5*prove))
            if prove>12: raise
O={k:gzip.open(f'wiki/{f}_{k}.jsonl.gz','wt',compresslevel=3) for k in D}; n=dict.fromkeys(D,0); vis=dict.fromkeys(D,0); t0=time.time();nr=0;storti=0
for l in righe():
    nr+=1
    if nr%100000==0: print(nr,round(time.time()-t0),n,vis,flush=True)
    try: x=orjson.loads(l); M=orjson.loads(x['metadata']); t=x['text'].split('<|endoftext|>')
    except Exception: continue
    if len(M)!=len(t): storti+=1; continue
    for m,s in zip(M,t):
        k=m.get('language')
        if k not in D or len(s)<250: continue
        vis[k]+=1; ti=m['title']
        if ':' in s[:16] and ' Article: ' in s[:40]: s=s[s.index(' Article: ')+10:]
        c=1 if norm(ti) in T[k] else 0
        if D[k].search(s[:260]): c|=2
        if c: n[k]+=1; O[k].write(json.dumps({'t':ti,'c':c,'x':s[:7000]},ensure_ascii=False)+'\n')
for o in O.values(): o.close()
print('FINE',nr,round(time.time()-t0),n,vis,'storti',storti,flush=True)
