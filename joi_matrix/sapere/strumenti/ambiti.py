# ConceptNet -> ambito di ogni termine (HasContext, direttamente o attraverso i sinonimi in altre lingue) e perni inglesi
import gzip,collections,pickle
A={'medicina':'medicine pathology surgery immunology pharmacology disease medical dentistry pharmaceutical_drug anatomy neuroanatomy physiology skeleton neurology psychiatry epidemiology oncology cardiology ophthalmology dermatology gynaecology hematology symptom veterinary_medicine médecine anatomie pharmacologie chirurgie maladies nosologie',
'biologia':'biology botany zoology genetics cytology ecology mycology entomology enzyme protein microbiology bacteriology virology taxonomy evolution molecular_biology embryology ornithology ichthyology biologie botanique zoologie génétique écologie mycologie entomologie',
'chimica':'chemistry organic_chemistry organic_compound inorganic_chemistry inorganic_compound biochemistry carbohydrate physical_chemistry chemical_element analytical_chemistry chimie biochimie éléments',
'fisica':'physics quantum_mechanics particle nuclear_physics optics thermodynamics electromagnetism mechanics electricity acoustics relativity fluid_dynamics subatomic_particle physique électricité mécanique optique thermodynamique métrologie metrology',
'matematica':'mathematics geometry maths math algebra statistics logic topology trigonometry analysis calculus category_theory set_theory number_theory graph_theory probability_theory linear_algebra group_theory mathematical_analysis mathématiques géométrie logique statistiques probabilités algèbre analyse',
'astronomia':'astronomy cosmology astrophysics planetology aerospace astronautics astronomie astronautique',
'terra':'geology mineralogy meteorology geography paleontology climatology oceanography seismology petrology geomorphology hydrology soil_science géologie météorologie paléontologie minéralogie climatologie',
'informatica':'computing programming computer_science software electronics computer_graphics cryptography internet machine_learning artificial_intelligence networking databases telecommunications informatique programmation électronique cryptographie réseaux_informatiques télécommunications',
'ingegneria':'engineering architecture mining aviation automotive metallurgy civil_engineering construction electrical_engineering manufacturing technique architecture construction métallurgie aéronautique',
'linguistica':'linguistics grammar phonetics phonology semantics rhetoric syntax morphology linguistique grammaire phonétique rhétorique',
'diritto':'law legal criminal_law copyright_law contract_law droit justice',
'economia':'economics finance business accounting marketing taxation insurance économie finance commerce comptabilité',
'filosofia':'philosophy ethics theology epistemology metaphysics philosophie théologie',
'psicologia':'psychology psychoanalysis psychiatry psychologie psychanalyse',
'societa':'sociology politics anthropology political_science education demography sociologie politique anthropologie',
'storia':'history archaeology historical ancient_rome histoire archéologie',
'arti':'music architecture art arts painting poetry literature film typography musique peinture littérature'}
ctx={}
for a,s in A.items():
    for w in s.split(): ctx.setdefault('en/'+w,a); ctx.setdefault('fr/'+w,a)
V=collections.defaultdict(collections.Counter); syn=collections.defaultdict(dict); forma={}
base=lambda x:'/'.join(x.split('/')[:2])
for l in gzip.open('cn7.tsv.gz','rt'):
    r,a,b,w,ds,_=l.rstrip('\n').split('\t'); w=float(w)
    if r=='HasContext':
        c=ctx.get(base(b)); 
        if c: V[base(a)][c]+=w
    elif r=='Synonym':
        x,y=base(a),base(b)
        if x!=y: syn[x][y]=max(syn[x].get(y,0),w); syn[y][x]=max(syn[y].get(x,0),w)
    elif r=='FormOf':
        x,y=base(a),base(b)
        if x[:2]==y[:2] and x!=y: forma.setdefault(x,[]).append(y)
print('termini con ambito diretto',len(V),'con sinonimi',len(syn),'forme',len(forma))
# propagazione attraverso un sinonimo: metà del peso
P=collections.defaultdict(collections.Counter)
for x,c in V.items():
    for y in syn.get(x,()):
        n=len(syn[x])
        for k,v in c.items(): P[y][k]+=0.5*v/max(1,sum(c.values()))
amb={}
for x in set(V)|set(P):
    c=collections.Counter(V.get(x,{})); 
    for k,v in P.get(x,{}).items(): c[k]+=v
    k,v=c.most_common(1)[0]; amb[x]=(k,round(v,2))
pickle.dump((amb,dict(syn),forma),open('concetti.pkl','wb'))
for L in ['it','en','es','fr','de','nl','pt']:   # versione piccola per lingua, usata da banca.py
    pickle.dump(({k[3:]:v for k,v in amb.items() if k[:3]==L+'/'},{k[3:]:len(v) for k,v in syn.items() if k[:3]==L+'/'}),open(f'ambiti_{L}.pkl','wb'))
print(collections.Counter(x[:2] for x in amb)); print(collections.Counter(v[0] for x,v in amb.items() if x[:2]=='it'))
import random; random.seed(2); print(random.sample([(x,v) for x,v in amb.items() if x[:2]=='it'],40)); print(syn['it/cefalea'],amb.get('it/cefalea'),forma.get('it/gatti'))
