# sintesi di una traccia: dove cresce lo scarto dell'equilibrio (nel riferimento del piede), per fase
import re,sys
for f in sys.argv[1:]:
    L=open(f).read().split('\n'); print(f,L[-2]); o=[]
    for a,b in zip(L[:-1],L[1:]):
        m=re.match(r'([\d.]+) fase (\d) passi (\d+).* dcm ([\d.]+) mm z ([-\d.]+)',a)
        if not m: continue
        g=re.search(r'giri (\d+).*? J (\d+) \(att (\d+).*?carico (\S+) vuole (\S+)',b); o.append((float(m[1]),m[2],int(m[3]),float(m[4]),float(m[5]),int(g[1]),int(g[2]),g[4],g[5]))
    i=0
    while i<len(o):
        j=i
        while j<len(o) and o[j][1:3]==o[i][1:3]: j+=1
        s=o[i:j]; print('  %.2f–%.2f f%s p%d dcm %4.1f→%4.1f (max %.1f) z %5.1f J med %d max %d a %.2f giri max %d'%(s[0][0],s[-1][0],s[0][1],s[0][2],s[0][3],s[-1][3],max(x[3] for x in s),s[-1][4],sum(x[6] for x in s)/len(s),max(x[6] for x in s),max(s,key=lambda x:x[6])[0],max(x[5] for x in s))); i=j
