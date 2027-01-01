# blocchi della pagina → file.  estrai.py <pagina> <cartella>
import mmap,re,base64,gzip,os,sys
f=open(sys.argv[1],'rb'); m=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ); D=sys.argv[2]; os.makedirs(D,exist_ok=True)
N={'j65_modello_cmc':'joi_cmc.mjb','j65_modello_corpo':'joi_corpo.mjb','j65_parametri':'parametri.bin','j65_pelle':'pelle.json','j65_episodi':'episodi.json','j65_motore_js':'motore_vecchio.js','j65_testa':'testa.json'}
for x in re.finditer(rb'<script type="application/octet-stream" id="(j65_\w+)"([^>]*)>',m):
    i=x.group(1).decode(); e=re.match(r'j65_ep_(\d\d)$',i); n=N.get(i) or (e and f'episodio_{e.group(1)}.bin')
    if not n: continue
    k=x.end(); b=base64.b64decode(m[k:m.find(b'</script>',k)]); b=gzip.decompress(b) if b'data-gz="1"' in x.group(2) else b; open(D+'/'+n,'wb').write(b); print(i,n,len(b))
