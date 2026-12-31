// tempi del motore mentre cammina, in node: cammino_tempi.js <motore.js> <cartella dati> [cicli]. GPL-3.0.
const fs=require('fs'),D=process.argv[3]+'/',N=+(process.argv[4]||1200);
(async()=>{const F=require(require('path').resolve(process.argv[2])),W=await F();W.FS.mkdir('/dati');for(const f of ['joi_cmc.mjb','parametri.bin','episodio_00.bin'])W.FS.writeFile('/dati/'+f,fs.readFileSync(D+f));
let r=W._jp_carica();if(r<=0)throw r;W._jv_avvia(0,0,0);for(let i=0;i<200;i++)W._jv_passo();const T=[];let mete=[[1.3,-1.4],[-1.2,-1.2],[-1.2,1.2]],k=0,cade=0;W._jv_vai(...mete[k],0.2,0.16);const S=[];
for(let i=0;i<N;i++){const t=performance.now(),r=W._jv_passo();T.push(performance.now()-t);if(r===2)W._jv_vai(...mete[++k%3],0.2,0.16);if(r===0){cade=1;break;}}
let m=0;for(const x of T)m+=x;T.sort((a,b)=>a-b);const q=x=>T[Math.floor(x*(T.length-1))].toFixed(2);console.log('cammino, cicli',T.length,'cade',cade,'| ms media',(m/T.length).toFixed(2),'10%',q(.1),'mediana',q(.5),'90%',q(.9),'99%',q(.99));})();
