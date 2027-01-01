import re,sys
L=open(sys.argv[1]).read().split('\n'); t0,t1,p=float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4])
for a,b in zip(L[:-1],L[1:]):
    m=re.match(r'([\d.]+) fase (\d).* dcm ([\d.]+) mm z ([-\d.]+)',a)
    if not m or not t0<=float(m[1])<=t1 or round(float(m[1])*100)%p: continue
    g=re.search(r'giri (\d+).*? J (\d+) \(att (\d+).*?carico (\S+) vuole (\S+) promette (\S+);.*?F (.*?) errori: (.*?) \|',b); e=' '.join(g[8].split()[:8])
    print(m[1],'f'+m[2],'dcm',m[3],'z',m[4],'giri',g[1],'J',g[2],'att',g[3],'car',g[4],'v',g[5],'p',g[6],'F',g[7],'|',re.sub(r'\(vuole (-?\d+)\)',r'(\1)',re.search(r'peggiori righe:(.*?)(\||$)',b)[1]),'| err',e)
print(L[-2])
