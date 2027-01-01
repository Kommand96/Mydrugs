# Joi 6.7: le sostituzioni nella classe Brain della 6.6 (testo vecchio, testo nuovo). Le usano sia la pagina (pagina670.py) sia le prove in Node. GPL-3.0.
import os
SEDE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
rd = lambda *p: open(os.path.join(SEDE, *p), encoding='utf-8').read()
def innesti():
    js = rd('js', 'brain670.js').replace('@NUCLEO@', rd('js', 'nucleo670.b64').strip())
    return [
    ("// ---- Joi 6.5.1: dimensioni del Brain, dalla prova di scala", js + "\n// ---- Joi 6.5.1: dimensioni del Brain, dalla prova di scala"),
    ("const BRAIN651 = { d: 512, m: 1024, gSe: 0.25, dRif: 28 };", "// 6.7: 1024 neuroni di adesso, più i 3072 di memoria di BRAIN670\nconst BRAIN651 = { d: 1024, m: 1024, gSe: 0.25, dRif: 28 };"),
    ("  constructor(genome, inputDim) {\n    this.genome = genome; this.inputDim = inputDim;", "  constructor(genome, inputDim, seme) {\n    this.genome = genome; this.inputDim = inputDim;"),
    ("    this.Win = Array.from({ length: this.d }, () => Array.from({ length: inputDim }, () => randn() * s));\n    this.Wrec = Array.from({ length: this.d }, () => Array.from({ length: this.d }, () => randn() * recScale / Math.sqrt(this.d)));\n",
     "    // 6.7: pesi d'ingresso (varianza s) e ricorrenti nel nucleo WebAssembly, rifatti da un seme che si salva al loro posto\n    this.N = new Nucleo670(this.d, inputDim, seme === undefined ? Math.floor(Math.random() * 4294967296) : seme, recScale);\n    this.mem = new Float32Array(BRAIN670.mem);   // 6.7: lo stato dei neuroni di memoria\n"),
    ("this.memory = new KVMemory(this.d, this.d, 0.01", "this.memory = new KVMemoria670(this.N, 0.01"),
    ("this.selfModel = new SelfModel(this.d, (", "this.selfModel = new ModelloSe670(this.N, ("),
    ("    this.selfHistory = { states: [], attnEntropy: [] };\n", "    this.selfHistory = { attnEntropy: [], posto: 0 };   // 6.7: gli stati sono nel nucleo (H)\n"),
    ("    const predScale = 1 / Math.sqrt(this.d);\n    this.WpredIn = Array.from({ length: inputDim }, () => Array.from({ length: this.d }, () => randn() * predScale));\n", ""),
    ("    const predictedInput = matVec(this.WpredIn, sPrev);\n", "    const predictedInput = this.N.prevedi(sPrev);\n"),
    ("    for (let i = 0; i < inputVec.length; i++) {\n      const e = inputVec[i] - predictedInput[i];\n      for (let j = 0; j < this.d; j++) this.WpredIn[i][j] += predLrN * e * sPrev[j];\n    }\n", "    this.N.impara(inputVec.map((v, i) => v - predictedInput[i]), sPrev, predLrN);\n"),
    ("    const xHidden = matVec(this.Win, x);\n", "    const xHidden = this.N.ingresso(inputVec, mean, gate);   // x = (ingresso - media) * cancello\n    this.mem = this.N.memoria(this.mem, inputVec, mean, 1);   // 6.7: senza il cancello Phi, che toglieva alla memoria le frasi poco integrate\n"),
    ("    const rec = matVec(this.Wrec, sPrev);\n", "    const rec = this.N.ricorrenza(sPrev);\n"),
    ("    this.selfHistory.states.push(sNew.slice()); this.selfHistory.attnEntropy.push(attnEntropy);\n    if (this.selfHistory.states.length > 60) { this.selfHistory.states.shift(); this.selfHistory.attnEntropy.shift(); }\n",
     "    { const h = this.selfHistory; this.N.H.set(sNew, h.posto * this.d); h.attnEntropy[h.posto] = attnEntropy; h.posto = (h.posto + 1) % BRAIN670.storia; }   // 6.7: ultimi 60 stati, in cerchio\n"),
    ("    const error = nrm - this.homSetpoint;\n", "    const error = (nrm - this.homSetpoint) * Math.sqrt(512 / this.d);   // 6.7: nella scala di 512 neuroni, quella per cui sono tarati guadagni, tensione e temperatura\n"),
    ("const wNorm = Math.sqrt(this.Wrec.reduce((s, row) => s + row.reduce((a, x) => a + x * x, 0), 0));", "const wNorm = this.N.normaRec();"),
    ]
INGRESSO = [
    ("  const words = text.toLowerCase().split(/\\s+/).filter(Boolean);\n  for (const w of words) {\n    let h = 0;\n    for (let i = 0; i < w.length; i++) h = (h * 31 + w.charCodeAt(i)) >>> 0;\n    v[h % dim] += (h & 1) ? 1 : -1;\n  }\n",
     "  for (const w of parole670(text)) { const [h, s] = posto670(w, dim); v[h] += s; }   // 6.7: parole senza punteggiatura\n"),
]
def innesti_pagina():
    """salvataggio, ripristino, diagnostica e sé predittore: fuori dalla classe Brain"""
    return INGRESSO + [
    ("""    brain: {
      Win: brain.Win, Wrec: brain.Wrec, recGain: brain.recGain, ctxGain: brain.ctxGain, t: brain.t, s: brain.s,
      memory: {
        decayLambda: brain.memory.decayLambda, capacity: brain.memory.capacity,
        keys: brain.memory.keys, values: brain.memory.values,
        ages: brain.memory.ages, salience: brain.memory.salience,
      },
      selfHistory: brain.selfHistory,
      phi: { hist: brain.phi.hist, deltaThreshold: brain.phi.deltaThreshold, lastPhi: brain.phi.lastPhi },
      lastSelfConverged: brain.lastSelfConverged, lastSelfEntropy: brain.lastSelfEntropy,
      energy: brain.energy, tension: brain.tension,
      identityAnchor: brain.identityAnchor, continuity: brain.continuity, normStat: brain.normStat,
      WpredIn: brain.WpredIn,
    },
""", "    brain: salvaBrain670(brain),   // 6.7: numeri binari, i pesi casuali dal seme\n"),
    ("Object.assign({}, payload, { memoria65: null, previsione65: null })", "Object.assign({}, payload, { memoria65: null, previsione65: null, brain: null })"),
    ("  brainRicreato651 = !genomeMigrated && !(saved.brain && saved.brain.Win && saved.brain.Win.length === brain.d && saved.brain.Win[0] && saved.brain.Win[0].length === brain.inputDim);\n  if (!genomeMigrated && !brainRicreato651) restoreBrainState(saved.brain);\n",
     "  // 6.7: lo stesso per un Brain della 6.6 o prima (512 neuroni o meno): riparte a 4096\n  brainRicreato651 = !genomeMigrated && !brainSalvato670(saved.brain, brain.d, brain.inputDim);\n  if (!genomeMigrated && !brainRicreato651) ripristinaBrain670(brain, saved.brain);\n"),
    ("    if (!s || s.d !== this.d || (s.k || s.d) !== this.k || !Array.isArray(s.V) || !s.V.length || s.V.length > SERIE.length || s.V[0].length !== this.n) return false;\n",
     "    if (!s || (s.k || s.d) !== this.k || !Array.isArray(s.V) || !s.V.length || s.V.length > SERIE.length || s.V[0].length !== this.n) return false;\n    if (s.d !== this.d) s.V = s.V.map(v => v.map((x, i) => i < this.k ? 0 : x));   // 6.7: il Brain ha altri neuroni: si azzerano solo i pesi della sua vista, ciò che ha imparato su registri, rami e lunghezze resta\n"),
    ("    ['neuroni del Brain (6.5.1)', brain ? brain.d + ' (ingresso ' + brain.inputDim + ')'", "    ['neuroni del Brain (6.7)', brain ? (brain.d + BRAIN670.mem) + ': ' + brain.d + ' di adesso, ' + BRAIN670.mem + ' di memoria (ingresso ' + brain.inputDim + ')'"),
    ]
def innesti_contesto():
    """la rete di contesto nella catena semi-markoviana"""
    js = rd('js', 'contesto670.js').replace('@CONTESTO@', rd('dati', 'contesto670.b64').strip())
    return [
    ("class SemiMarkovLanguageEngine {\n", js + "class SemiMarkovLanguageEngine {\n"),
    ("  transitionDistribution(from,z,nb) {\n", "  transitionDistribution(from,z,nb,lp) {\n    // lp (6.7): la previsione della rete di contesto, che ha letto la frase fin qui\n"),
    ("    const logits=items.map(([to,count])=>{\n      let bias=0;\n", "    let base=items.map(([to,count])=>Math.log(count+0.25)+(nb && to!==from && nb[to]!==undefined ? nb[to] : 0));\n    if(lp) base=contestoNellaCatena670(items.map(x=>x[0]),base,from,lp);\n    const logits=items.map(([to],i)=>{\n      let bias=0;\n"),
    ("      if(nb && to!==from && nb[to]!==undefined) bias+=nb[to];\n      return Math.log(count+0.25)+bias;\n", "      return base[i]+bias;\n"),
    ("  sampleNextUnit(from,z,nb) {\n    const dist=this.transitionDistribution(from,z,nb);", "  sampleNextUnit(from,z,nb,lp) {\n    const dist=this.transitionDistribution(from,z,nb,lp);"),
    ("    if(net) net.beginPlan();\n    try {\n", "    if(net) net.beginPlan();\n    const ctx=reteContesto670().da_capo(); ctx.passo(0,0); let lp=null;   // 6.7\n    try {\n"),
    ("        const next=this.sampleNextUnit(current,z,nb);\n", "        const next=this.sampleNextUnit(current,z,nb,lp);\n"),
    ("        if(next==='END') { current='START'; nb=null; if(net)", "        if(next==='END') { current='START'; nb=null; lp=null; ctx.da_capo().passo(0,0); if(net)"),
    ("        const d=this.sampleDuration(next,z);\n", "        const d=this.sampleDuration(next,z); lp=ctx.passo(LCN_IDX[next],d);\n"),
    ]
