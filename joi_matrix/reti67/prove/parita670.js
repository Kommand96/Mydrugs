// il nucleo WebAssembly fa gli stessi conti della classe della 6.6? Stessi pesi nelle due reti, frasi vere: node parita670.js brano670.js conversazione.json [turni]
const fs=require('fs');globalThis.window=globalThis;const [B,C,T]=process.argv.slice(2);
const casuale=s=>{let z=s;Math.random=()=>{z|=0;z=z+0x6D2B79F5|0;let t=Math.imul(z^z>>>15,1|z);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};};
const fa=(f,cambia=x=>x)=>new Function(cambia(fs.readFileSync(f,'utf8'))+'\nreturn {Genome,Brain,textEmbed};')();
const N=fa(B),V=fa(B+'.66',t=>t.replace('const BRAIN651 = { d: 512,','const BRAIN651 = { d: 1024,'));
casuale(7);const gn=new N.Genome();casuale(7);const gv=new V.Genome();const n=new N.Brain(gn,1024,99),v=new V.Brain(gv,1024),d=1024;
v.Win=Array.from({length:d},(_,i)=>Array.from({length:1024},(_,j)=>n.N.Win[j*d+i]));v.Wrec=Array.from({length:d},(_,i)=>Array.from(n.N.Wrec.subarray(i*d,i*d+d)));v.WpredIn=Array.from({length:1024},(_,i)=>Array.from(n.N.Wpred.subarray(i*d,i*d+d)));
const {conv}=JSON.parse(fs.readFileSync(C));let ms=0,tn=0,tv=0,q=0;const camp=['salience','selfConverged','selfIters','anomaly','homeostaticError','hiddenNorm','recGain','energy','tension','continuity','predErrIn','deltaPhi','phiGate'],sc={};
for(let i=0;i<(+T||200);i++)for(const [k,f] of [conv[i][0],conv[i][1]].entries()){const e=N.textEmbed(f,1024),r=k?0:Math.tanh((f.match(/[!?]/g)||[]).length*.3);let t=performance.now();const a=n.step(e,r);tn+=performance.now()-t;t=performance.now();const b=v.step(e,r);tv+=performance.now()-t;q++;for(let j=0;j<d;j++)ms=Math.max(ms,Math.abs(n.s[j]-v.s[j]));for(const c of camp)sc[c]=Math.max(sc[c]||0,Math.abs(a[c]-b[c]));}
console.log(JSON.stringify({passi:q,scarto_massimo_stato:ms,scarti:sc,ms_6_7:+(tn/q).toFixed(1),ms_6_6_a_1024:+(tv/q).toFixed(1)}));
