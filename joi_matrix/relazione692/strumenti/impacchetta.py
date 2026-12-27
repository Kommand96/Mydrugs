# zip a parti scritto in un colpo solo, senza copie intermedie: l'intestazione si completa alla fine nella prima parte
import zlib, struct, os, time, hashlib
P='/home/user/joi65/Joi_6_9_2_relazione_gpl-3.0.html'; D='/home/user/joi65/invio692/Joi_6_9_2.zip.'; T=390*1048576; nome=os.path.basename(P).encode(); t=time.localtime(); dt=(t.tm_year-1980)<<25|t.tm_mon<<21|t.tm_mday<<16|t.tm_hour<<11|t.tm_min<<5|t.tm_sec//2
class W:
    def __init__(s): s.k=0; s.f=None; s.n=0; s.tot=0
    def write(s,b):
        while b:
            if s.f is None or s.n==T:
                if s.f: s.f.close()
                s.k+=1; s.f=open(D+f'{s.k:03d}','wb'); s.n=0
            c=b[:T-s.n]; s.f.write(c); s.n+=len(c); s.tot+=len(c); b=b[len(c):]
w=W(); loc=lambda crc,nz,n: struct.pack('<IHHHIIIIHH',0x04034b50,20,0x800,8,dt,crc,nz,n,len(nome),0)+nome
w.write(loc(0,0,0)); z=zlib.compressobj(6,zlib.DEFLATED,-15); crc=0; n=nz=0; h=hashlib.sha256()
with open(P,'rb') as f:
    while b:=f.read(1<<24): crc=zlib.crc32(b,crc); n+=len(b); h.update(b); c=z.compress(b); nz+=len(c); w.write(c)
c=z.flush(); nz+=len(c); w.write(c); off=w.tot; cen=struct.pack('<IHHHHIIIIHHHHHII',0x02014b50,20|3<<8,20,0x800,8,dt,crc,nz,n,len(nome),0,0,0,0,0o644<<16,0)+nome; w.write(cen); w.write(struct.pack('<IHHHHIIH',0x06054b50,0,0,1,1,len(cen),off,0)); w.f.close()
with open(D+'001','r+b') as f: f.write(loc(crc,nz,n))
pesi=[os.path.getsize(D+f'{i+1:03d}') for i in range(w.k)]; print(h.hexdigest(),n,pesi)
s=open('/home/user/joi65/invio691/Joi_6_9_1_riunisci.html',encoding='utf8').read(); a='const PESI = '
import re
o=re.search(r'PESI = \[[^\]]*\]',s).group(0); s=s.replace(o,'PESI = '+str(pesi)); s=s.replace('6_9_1_cenni_e_ascolto','6_9_2_relazione').replace('6_9_1','6_9_2').replace('6.9.1','6.9.2').replace('Scegli i 4 file',f'Scegli i {w.k} file').replace('Scarica i 4 file',f'Scarica i {w.k} file').replace('.zip.004',f'.zip.{w.k:03d}')
open('/home/user/joi65/invio692/Joi_6_9_2_riunisci.html','w',encoding='utf8').write(s)
