// la classe Brain vera della 6.6, resa veloce (stessi conti) e con la ricorrenza ricalcolata. Uso: node vero.js uscita d variante(vera|pagina|nuova) rho a gSe ctx seme [nTurni]
const fs=require('fs');let testo=fs.readFileSync(__dirname+'/brano.js','utf8'); globalThis.window=globalThis;
const [OUT,D_,V,RHO,A,GSE,CTX,SEME,NT,CV]=process.argv.slice(2); const d=+D_, seme=+SEME||1;
let z=20261217+seme; Math.random=function(){z|=0;z=z+0x6D2B79F5|0;let t=Math.imul(z^z>>>15,1|z);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};
const sost=(v,n)=>{const c=testo.split(v).length-1;if(c!==1)throw new Error(c+' volte: '+v);testo=testo.replace(v,()=>n);};
sost('const BRAIN651 = { d: 512, m: 1024, gSe: 0.25, dRif: 28 };',`const BRAIN651 = { d: ${d}, m: 1024, gSe: ${V==='nuova'?GSE:0.25}, dRif: 28 };`);
if(V!=='vera'){
  sost('this.Win = Array.from({ length: this.d }, () => Array.from({ length: inputDim }, () => randn() * s));','{const W_=Array.from({ length: this.d }, () => Array.from({ length: inputDim }, () => randn() * s));this.Wc=Array.from({length:inputDim},(_,j)=>Float64Array.from(W_,r=>r[j]));this.Wsom=Float64Array.from(W_,r=>r.reduce((a,b)=>a+b,0));this.Win=null;}');
  sost('const xHidden = matVec(this.Win, x);','const xHidden=new Array(this.d).fill(0);for(let j=0;j<inputVec.length;j++){if(!inputVec[j])continue;const c=this.Wc[j],q=inputVec[j]*gate;for(let i=0;i<this.d;i++)xHidden[i]+=c[i]*q;}for(let i=0;i<this.d;i++)xHidden[i]-=this.Wsom[i]*mean*gate;');
  sost('const predictedInput = matVec(this.WpredIn, sPrev);','const P_=this.WpP||(this.WpP=(()=>{const F=new Float32Array(inputVec.length*this.d);for(let i=0;i<inputVec.length;i++)F.set(this.WpredIn[i],i*this.d);this.WpredIn=null;return F;})()),d_=this.d,sF=Float32Array.from(sPrev);const predictedInput=new Array(inputVec.length);for(let i=0,o=0;i<inputVec.length;i++,o+=d_){let q=0;for(let j=0;j<d_;j++)q+=P_[o+j]*sF[j];predictedInput[i]=q;}');
  sost('for (let j = 0; j < this.d; j++) this.WpredIn[i][j] += predLrN * e * sPrev[j];','{const q=predLrN*e,o=i*d_;for(let j=0;j<d_;j++)P_[o+j]+=q*sF[j];}');
  if(V==='nuova'){
    sost('this.Wrec = Array.from({ length: this.d }, () => Array.from({ length: this.d }, () => randn() * recScale / Math.sqrt(this.d)));','this.Wrec=null;');
    sost('const rec = matVec(this.Wrec, sPrev);',`const r0=this._r||sPrev;const nM=Math.round(this.d*${process.env.Q||1});const rec=new Array(this.d).fill(0);for(let i=0;i<nM;i++)rec[i]=r0[(i+nM-1)%nM];`);
    if(process.env.SEP)sost('this.memory.write(sPrev, sNew, salience);','this._r=sNew;this.memory.write(sPrev, sNew, salience);');
    sost('pre[i] = (this.recGain * rec[i] + xHidden[i] + this.ctxGain * context[i]) / Math.sqrt(3);',`pre[i] = ${RHO} * rec[i] + (i<nM?${A}:0.577) * xHidden[i] + ${CTX} * context[i];`);
  }
}
sost('let sFinal = sNew.map(','this._sNew=sNew;this._gate=gate;let sFinal = sNew.map(');
const E=new Function(testo+'\nreturn {Genome,Brain,BRAIN651,textEmbed};')();
const {conv}=JSON.parse(fs.readFileSync(CV||'/home/user/mydrugs/joi_matrix/joi65/prove/scala_brain/conversazione.json'));
const g=new E.Genome(); let b=new E.Brain(g,1024);
if(process.env.SEP){ let q=0,k=0; const h0=b.homSetpoint/BR(); b.homGain=0; for(let i=0;i<80;i++){const [u,r]=conv[i];const x=b.step(E.textEmbed(u,1024),0);b.step(E.textEmbed(r,1024),0);if(i>30){q+=x.hiddenNorm;k++;}} const nat=q/k; b=new E.Brain(g,1024); b.homSetpoint=nat*(b.homSetpoint/BR())/2; console.error('norma naturale',nat,'fattore del genoma',h0); }
function BR(){return E.BRAIN651.scalaNorma;}
const n=Math.min(+NT||conv.length,conv.length), S=new Float32Array(n*d); let tt=0, err=0, conv_=0, an=0, gm=0, nor=0;
for(let i=0;i<n;i++){ const [u,r]=conv[i]; let t=performance.now(); let q=b.step(E.textEmbed(u,1024),Math.tanh((u.match(/[!?]/g)||[]).length*.3)); S.set(b.s,i*d); err+=q.homeostaticError; conv_+=q.selfConverged; an+=q.anomaly; gm+=b._gate; nor+=q.hiddenNorm; b.step(E.textEmbed(r,1024),0); tt+=performance.now()-t; }
fs.writeFileSync(OUT+'.f32',Buffer.from(S.buffer)); console.log(OUT,JSON.stringify({d,V,RHO,A,GSE,CTX,seme,n,ms_passo:+(tt/n/2).toFixed(1),norma:+(nor/n).toFixed(2),setpoint:+b.homSetpoint.toFixed(2),errore_medio:+(err/n).toFixed(2),converge:+(conv_/n).toFixed(3),anomalie:+(an/n).toFixed(3),cancello:+(gm/n).toFixed(3),recGain:+b.recGain.toFixed(3)}));
