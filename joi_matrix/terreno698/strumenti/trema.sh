# trema.sh "VAR=.. VAR=.." ... : per ogni configurazione, gli 8 stati senza pensare: fin dove arrivano e quanto tremano le forze d'appoggio
cd /dev/shm/tmp; for c in "$@"; do echo "== $c"; env $c TREMA=1 J=${J:-/home/user/v698/c0.json} bash /home/user/v698/pz.sh | python3 -I -c '
import sys,re
f={};t={}
for l in sys.stdin:
    i,r=l.split(":",1)
    if "fino a" in r: f[i]=r.strip()[7:]
    m=re.search(r"s +(\d+) .*= (\d+)$",r.strip())
    if m: t.setdefault(i,[]).append(int(m[2]))
print("   "+" | ".join(f"{i} {re.sub(r".*\((.*) s\)",r"\1",f[i])}s" for i in sorted(f))); n=sum(float(re.sub(r".*\((.*) s\)",r"\1",x)) for x in f.values())/len(f)
v=[x for k in t.values() for x in k[2:-1]]; print("   durata media %.2f  tremore medio (dopo 2 s, senza l ultimo) %.0f"%(n,sum(v)/max(1,len(v))))'; done
