// tempi del motore in node, senza lavoratore: passi.js <motore.js> <cartella dati> <episodio> [passi]
const fs=require('fs'),D=process.argv[3]+'/',ep=+process.argv[4],N=+(process.argv[5]||300);
(async()=>{const F=require(require('path').resolve(process.argv[2])),W=await F();W.FS.mkdir('/dati');for(const f of ['joi_cmc.mjb','parametri.bin','episodio_'+String(ep).padStart(2,'0')+'.bin'])W.FS.writeFile('/dati/'+f,fs.readFileSync(D+f));
let r=W._jp_carica();if(r<=0)throw r;W._jp_avvia(ep);const T=[];for(let i=0;i<N;i++){const t=performance.now();if(!W._jp_passo())break;T.push(performance.now()-t);}
const p=W._jp_esito()>>3,e=Array.from(W.HEAPF64.subarray(p,p+11));T.sort((a,b)=>a-b);const q=x=>T[Math.floor(x*(T.length-1))].toFixed(2);
console.log('ep',ep,'10%',q(.1),'25%',q(.25),'passi',T.length,'cade',e[0],'errore',e[2].toFixed(6),'| ms: mediana',q(.5),'90%',q(.9),'99%',q(.99),'max',q(1),'| maestro',e[3].toFixed(2),'riflessi',e[4].toFixed(2),'fisica',e[5].toFixed(2),'| iter',e[8].toFixed(2));})();
