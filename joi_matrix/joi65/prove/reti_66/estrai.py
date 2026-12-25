import re,mmap,sys
f=open(sys.argv[1],'rb'); h=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
a=h.find(b"\n// core.js \xe2\x80\x94 porting compatto"); b=h.find('\n// ---- generatore linguistico locale'.encode(),a)
i=h.find(b'\nfunction textEmbed(',b); j=h.find(b'\n}\n',i)+2
t=h[a:b]+b'\n'+h[i:j]
k=h.find(b'function lcnCreate(')
open('brano.js','wb').write(t); print(len(t), a,b)
