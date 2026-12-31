import re,sys
L=open(sys.argv[1]).read().split('\n'); t0,t1=map(float,sys.argv[2:4]); pas=int(sys.argv[4]) if len(sys.argv)>4 else 1; n=0
for a,b in zip(L[:-1],L[1:]):
    m=re.match(r'([\d.]+) fase (\d) passi (\d+).* dcm ([\d.]+) mm z ([-\d.]+)',a)
    if not m or not (t0<=float(m[1])<=t1): continue
    n+=1
    if n%pas: continue
    g=re.search(r'giri (\d+) scarto (\S+) J (\d+) \(att (\d+) ins (-?\d+) cont (-?\d+)\) carico (\S+) vuole (\S+) promette (\S+); pressioni N·m (.*?); F (.*?) errori: (.*?)\|(.*)',b)
    print(m[1],'f'+m[2],'dcm %5s z %5s'%(m[4],m[5]),'giri %3s J %6s att %3s | carico %s vuole %s prom %s | F %s |%s|%s'%(g[1],g[3],g[4],g[7],g[8],g[9],g[11],' '.join(g[12].split()[:8]),g[13]))
print(L[-2])
