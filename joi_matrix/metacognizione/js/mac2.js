/**
 * MAC 2.1 — Mutual Adaptive Calibration with Contextual Meta-Learning
 * JavaScript puro, nessuna dipendenza esterna.
 *
 * Novità rispetto a MAC 1.x:
 * - affidabilità contestuale per agente (feature/context buckets);
 * - pesi di ensemble condizionati al contesto e basati su loss prequentiali;
 * - shrinkage gerarchico: stima contestuale -> stima globale -> prior uniforme;
 * - meta-calibrazione contestuale (calibratore globale + residuo per contesto);
 * - rilevazione di drift per agente e per sistema, con decadimento esponenziale;
 * - controllo di qualità su validation history prequentiale;
 * - gestione di eventi binari e output diagnostici.
 *
 * Correzioni in 2.1.0 (il metodo di ensemble è invariato):
 * - le previsioni di agenti non registrati vengono ignorate del tutto e segnalate
 *   in diagnostics.ignoredAgents (prima potevano bloccare il motore);
 * - il quality gate giudica il candidato meta, non l'uscita già filtrata dal gate;
 * - drift rilevato per agente e per sistema, con test a due campioni, e memoria
 *   realmente ridotta alle osservazioni recenti. Cambiano due opzioni: driftZ vale
 *   3.5 (era 2.5) e driftMemoryFactor è la frazione di driftWindow da conservare
 *   (era la frazione della capienza massima, quasi mai raggiunta);
 * - exportState/fromState copiano i dati e conservano le previsioni in attesa;
 * - le opzioni null/undefined non cancellano più i valori predefiniti.
 *
 * Importante: i pesi e i calibratori si aggiornano solo dopo l'arrivo dell'esito.
 * Le previsioni future non vengono usate per aggiornare il passato.
 */

'use strict';

const VERSION = '2.1.0';

const clamp = (x, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, x));
const mean = xs => xs.length ? xs.reduce((a, b) => a + b, 0) / xs.length : NaN;
const variance = xs => {
  if (xs.length < 2) return 0;
  const m = mean(xs);
  return xs.reduce((s, x) => s + (x - m) ** 2, 0) / xs.length;
};
const sigmoid = x => 1 / (1 + Math.exp(-x));
const logit = p => Math.log(clamp(p, 1e-8, 1 - 1e-8) / (1 - clamp(p, 1e-8, 1 - 1e-8)));

function assertProbability(p, label = 'probability') {
  if (!Number.isFinite(p) || p < 0 || p > 1) {
    throw new TypeError(`${label} must be finite and in [0,1]`);
  }
}

/** Weighted pool-adjacent-violators isotonic regression. */
function fitIsotonic(samples, minSamples = 10) {
  const valid = samples.filter(s =>
    Number.isFinite(s.x) && Number.isFinite(s.y) &&
    s.x >= 0 && s.x <= 1 && s.y >= 0 && s.y <= 1 &&
    Number.isFinite(s.w ?? 1) && (s.w ?? 1) > 0
  ).sort((a, b) => a.x - b.x);

  if (valid.length < minSamples) return null;

  const grouped = [];
  for (const s of valid) {
    const w = s.w ?? 1;
    const last = grouped[grouped.length - 1];
    if (last && Math.abs(last.x - s.x) < 1e-12) {
      last.w += w;
      last.sy += w * s.y;
    } else {
      grouped.push({ x: s.x, w, sy: w * s.y });
    }
  }

  const blocks = [];
  for (const g of grouped) {
    const b = { minX: g.x, maxX: g.x, w: g.w, sy: g.sy, value: g.sy / g.w };
    blocks.push(b);
    while (blocks.length > 1) {
      const r = blocks[blocks.length - 1];
      const l = blocks[blocks.length - 2];
      if (l.value <= r.value) break;
      const m = {
        minX: l.minX, maxX: r.maxX, w: l.w + r.w,
        sy: l.sy + r.sy
      };
      m.value = m.sy / m.w;
      blocks.splice(blocks.length - 2, 2, m);
    }
  }
  return { blocks, n: valid.length };
}

function predictIsotonic(model, p) {
  if (!model || !model.blocks?.length) return p;
  const b = model.blocks;
  if (p <= b[0].minX) return clamp(b[0].value);
  if (p >= b[b.length - 1].maxX) return clamp(b[b.length - 1].value);
  for (let i = 0; i < b.length; i++) {
    const left = i === 0 ? -Infinity : (b[i - 1].maxX + b[i].minX) / 2;
    const right = i === b.length - 1 ? Infinity : (b[i].maxX + b[i + 1].minX) / 2;
    if (p >= left && p < right) return clamp(b[i].value);
  }
  return clamp(b[b.length - 1].value);
}

function brierScore(records, pKey = 'p') {
  return records.length ? mean(records.map(r => (r[pKey] - r.y) ** 2)) : NaN;
}

function brierDecomposition(records, bins = 10, pKey = 'p') {
  if (!records.length) return {
    brier: NaN, reliability: NaN, resolution: NaN,
    uncertainty: NaN, n: 0, bins: []
  };
  const climatology = mean(records.map(r => r.y));
  const uncertainty = climatology * (1 - climatology);
  const groups = Array.from({ length: bins }, () => []);
  for (const r of records) {
    const p = r[pKey];
    groups[Math.min(bins - 1, Math.floor(clamp(p) * bins))].push(r);
  }
  let reliability = 0, resolution = 0;
  const details = [];
  groups.forEach((g, i) => {
    if (!g.length) return;
    const pBar = mean(g.map(r => r[pKey]));
    const yBar = mean(g.map(r => r.y));
    const weight = g.length / records.length;
    reliability += weight * (pBar - yBar) ** 2;
    resolution += weight * (yBar - climatology) ** 2;
    details.push({ bin: i, count: g.length, meanForecast: pBar, eventRate: yBar });
  });
  return {
    brier: brierScore(records, pKey), reliability, resolution, uncertainty,
    n: records.length, bins: details,
    decompositionApproximation: reliability - resolution + uncertainty
  };
}

function stableContextKey(context, keys) {
  if (!keys.length) return '__global__';
  const out = {};
  for (const key of keys) {
    const value = context?.[key];
    out[key] = value === undefined ? '__missing__' : value;
  }
  return JSON.stringify(out);
}

function decayPush(list, item, maxLength) {
  list.push(item);
  if (list.length > maxLength) list.splice(0, list.length - maxLength);
}

const dropBefore = (records, step) => records.filter(r => r.step >= step);

/** Same as dropBefore for a Map of lists; keys left without records are removed. */
function dropBeforeInEach(map, step) {
  return new Map([...map]
    .map(([key, records]) => [key, dropBefore(records, step)])
    .filter(([, records]) => records.length));
}

/**
 * Contextual MAC engine.
 *
 * `contextFeatures` specifies categorical context fields, e.g.
 * ['domain', 'difficulty', 'language'].
 * Context values should be stable, low-cardinality categories. Do not pass
 * free-form prompts or personal data as context keys.
 */
class MutualAdaptiveCalibrationV2 {
  constructor(options = {}) {
    const defaults = {
      contextFeatures: [],
      windowSize: 2000,
      calibrationWindow: 1500,
      contextWindow: 500,
      minCalibrationSamples: 30,
      minContextSamples: 35,
      minMetaSamples: 60,
      minContextMetaSamples: 40,
      minWeightSamples: 25,
      minContextWeightSamples: 20,
      bins: 10,
      priorStrength: 30,
      peerTemperature: 0.12,
      peerInfluence: 0.35,
      maxPeerInfluence: 0.55,
      contextShrinkage: 25,
      contextMetaShrinkage: 30,
      recencyHalfLife: 500,
      resolutionTolerance: 0.02,
      brierTolerance: 0.01,
      gateWindow: 250,
      minGateSamples: 80,
      driftWindow: 80,
      driftZ: 3.5,
      driftMinIncrease: 0.04,
      driftMemoryFactor: 0.5,
      enableDriftAdaptation: true,
      enableQualityGate: true,
      enableMetaCalibration: true
    };
    // null/undefined mean "use the default"; they must never overwrite it.
    const provided = Object.entries(options).filter(([, value]) => value != null);
    this.options = { ...defaults, ...Object.fromEntries(provided) };

    this.agents = new Map();
    this.pending = new Map();
    this.history = [];
    this.metaSamples = [];
    this.metaModel = null;
    this.contextMeta = new Map();
    this.contextWeights = new Map();
    this.step = 0;
    this.lastDrift = { detected: false };
    this.driftEvents = 0;
    this.driftResetStep = 0;
  }

  addAgent(id, config = {}) {
    if (typeof id !== 'string' || !id.trim()) throw new TypeError('Agent id must be non-empty');
    if (this.agents.has(id)) throw new Error(`Agent "${id}" already exists`);
    this.agents.set(id, {
      id, config, samples: [], model: null, contextSamples: new Map(),
      rawHistory: [], lossHistory: [], contextLoss: new Map(),
      drift: { detected: false }, driftEvents: 0
    });
    return this;
  }

  removeAgent(id) {
    this.agents.delete(id);
    return this;
  }

  _contextKey(context) {
    return stableContextKey(context, this.options.contextFeatures);
  }

  _recencyWeight(step) {
    const age = Math.max(0, this.step - step);
    return Math.pow(0.5, age / Math.max(1, this.options.recencyHalfLife));
  }

  _fit(samples, minN) {
    return fitIsotonic(samples.map(s => ({
      x: s.x, y: s.y, w: (s.w ?? 1) * this._recencyWeight(s.step ?? this.step)
    })), minN);
  }

  _agentPrediction(agent, rawP, contextKey) {
    const globalP = predictIsotonic(agent.model, rawP);
    const cs = agent.contextSamples.get(contextKey) ?? [];
    const cm = fitIsotonic(cs, this.options.minContextSamples);
    if (!cm) return { p: globalP, source: agent.model ? 'global' : 'identity', contextN: cs.length };

    const contextP = predictIsotonic(cm, rawP);
    const n = cs.length;
    const strength = n / (n + this.options.contextShrinkage);
    return {
      p: clamp(strength * contextP + (1 - strength) * globalP),
      source: 'context+global',
      contextN: n,
      contextStrength: strength
    };
  }

  _lossFor(agent, contextKey) {
    const global = agent.lossHistory;
    const contextual = agent.contextLoss.get(contextKey) ?? [];
    const globalN = global.length;
    const localN = contextual.length;
    const globalLoss = globalN ? mean(global.map(x => x.loss)) : 0.25;
    const localLoss = localN ? mean(contextual.map(x => x.loss)) : globalLoss;
    const strength = localN / (localN + this.options.contextShrinkage);
    const contextualLoss = strength * localLoss + (1 - strength) * globalLoss;
    const priorAdjusted = (globalN * contextualLoss + this.options.priorStrength * 0.25) /
      (globalN + this.options.priorStrength);
    return { loss: priorAdjusted, globalN, contextN: localN, contextStrength: strength };
  }

  _weights(activeIds, contextKey) {
    const evidence = activeIds.some(id =>
      (this.agents.get(id).contextLoss.get(contextKey)?.length ?? 0) >= this.options.minContextWeightSamples
    ) || activeIds.some(id => this.agents.get(id).lossHistory.length >= this.options.minWeightSamples);

    if (!evidence) {
      const w = 1 / activeIds.length;
      return Object.fromEntries(activeIds.map(id => [id, w]));
    }

    const scores = {};
    for (const id of activeIds) {
      const info = this._lossFor(this.agents.get(id), contextKey);
      scores[id] = Math.exp(-info.loss / Math.max(1e-5, this.options.peerTemperature));
    }
    const total = Object.values(scores).reduce((a, b) => a + b, 0);
    return Object.fromEntries(activeIds.map(id => [id, scores[id] / total]));
  }

  _contextMetaModel(contextKey) {
    const samples = this.contextMeta.get(contextKey) ?? [];
    return fitIsotonic(samples, this.options.minContextMetaSamples);
  }

  _metaPredict(p, contextKey) {
    if (!this.options.enableMetaCalibration || !this.metaModel) {
      return { p, source: 'uncalibrated-meta' };
    }
    const globalP = predictIsotonic(this.metaModel, p);
    const localModel = this._contextMetaModel(contextKey);
    if (!localModel) return { p: globalP, source: 'global-meta' };
    const localP = predictIsotonic(localModel, p);
    const n = (this.contextMeta.get(contextKey) ?? []).length;
    const strength = n / (n + this.options.contextMetaShrinkage);
    return {
      p: clamp(strength * localP + (1 - strength) * globalP),
      source: 'context+global-meta',
      contextMetaN: n,
      contextMetaStrength: strength
    };
  }

  _qualityGate() {
    if (!this.options.enableQualityGate || this.history.length < this.options.minGateSamples) {
      return { accept: true, reason: 'gate-not-yet-active' };
    }
    const recent = this.history.slice(-this.options.gateWindow);
    const base = recent.map(r => ({ p: r.baseline, y: r.y }));
    // Score the meta candidate itself. `r.final` equals the baseline whenever the
    // gate rejected, so using it would let the gate vindicate a bad candidate.
    const cand = recent.map(r => ({ p: r.meta, y: r.y }));
    const baseBS = brierScore(base);
    const candBS = brierScore(cand);
    const baseRES = brierDecomposition(base, this.options.bins).resolution;
    const candRES = brierDecomposition(cand, this.options.bins).resolution;
    const bsOK = candBS <= baseBS + this.options.brierTolerance;
    const resOK = candRES >= baseRES - this.options.resolutionTolerance;
    return {
      accept: bsOK && resOK,
      reason: bsOK && resOK ? 'accepted-within-tolerances' : 'rejected-by-quality-gate',
      baselineBrier: baseBS, candidateBrier: candBS,
      baselineResolution: baseRES, candidateResolution: candRES
    };
  }

  /** Emit predictions before observing the outcome. */
  predict(forecasts, context = {}) {
    if (!forecasts || typeof forecasts !== 'object') throw new TypeError('forecasts must be an object');
    const activeIds = Object.keys(forecasts).filter(id => this.agents.has(id));
    if (!activeIds.length) throw new Error('No registered agent supplied a forecast');
    const ignoredAgents = Object.keys(forecasts).filter(id => !this.agents.has(id));

    const contextKey = this._contextKey(context);
    const calibrated = {};
    const calibrationInfo = {};
    for (const id of activeIds) {
      assertProbability(forecasts[id], `forecast ${id}`);
      const result = this._agentPrediction(this.agents.get(id), forecasts[id], contextKey);
      calibrated[id] = result.p;
      calibrationInfo[id] = result;
    }

    const weights = this._weights(activeIds, contextKey);
    const values = activeIds.map(id => calibrated[id]);
    const baseline = mean(values);
    const peer = activeIds.reduce((s, id) => s + weights[id] * calibrated[id], 0);

    const nMeta = this.metaSamples.length;
    const evidenceFactor = nMeta / (nMeta + this.options.priorStrength);
    const influence = Math.min(this.options.maxPeerInfluence,
      this.options.peerInfluence * evidenceFactor);
    const graph = clamp((1 - influence) * baseline + influence * peer);
    const meta = this._metaPredict(graph, contextKey);
    const gate = this._qualityGate();
    const finalP = gate.accept ? meta.p : baseline;

    const token = `mac2-${this.step + this.pending.size + 1}-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
    const record = {
      token, context: structuredCloneSafe(context), contextKey,
      // Only agents that were calibrated here may learn from this outcome.
      raw: Object.fromEntries(activeIds.map(id => [id, forecasts[id]])), calibrated, calibrationInfo, weights,
      baseline, peer, influence, graph, meta: meta.p,
      metaSource: meta.source, final: finalP, gate
    };
    this.pending.set(token, record);
    return {
      token, probability: finalP, baselineProbability: baseline,
      calibratedAgentProbabilities: calibrated, contextWeights: weights,
      diagnostics: {
        contextKey, calibrationInfo, peerPool: peer, graphCandidate: graph,
        metaCandidate: meta.p, metaSource: meta.source, peerInfluence: influence, gate,
        ignoredAgents
      }
    };
  }

  /** Reveal the real binary outcome and update all learners. */
  observe(token, outcome) {
    if (outcome !== 0 && outcome !== 1) throw new TypeError('outcome must be 0 or 1');
    const rec = this.pending.get(token);
    if (!rec) throw new Error('Unknown or already resolved prediction token');
    this.pending.delete(token);
    this.step++;
    const y = outcome;

    for (const [id, rawP] of Object.entries(rec.raw)) {
      const agent = this.agents.get(id);
      if (!agent) continue;
      const sample = { x: rawP, y, w: 1, step: this.step };
      decayPush(agent.samples, sample, this.options.calibrationWindow);

      const contextList = agent.contextSamples.get(rec.contextKey) ?? [];
      decayPush(contextList, sample, this.options.contextWindow);
      agent.contextSamples.set(rec.contextKey, contextList);

      const calibratedP = rec.calibrated[id];
      const loss = (calibratedP - y) ** 2;
      decayPush(agent.lossHistory, { loss, step: this.step }, this.options.windowSize);
      const cl = agent.contextLoss.get(rec.contextKey) ?? [];
      decayPush(cl, { loss, step: this.step }, this.options.contextWindow);
      agent.contextLoss.set(rec.contextKey, cl);
      decayPush(agent.rawHistory, { rawP, calibratedP, y, step: this.step, contextKey: rec.contextKey },
        this.options.windowSize);

      this._adaptAgentToDrift(agent);
      agent.model = this._fit(agent.samples, this.options.minCalibrationSamples);
    }

    // Prequential meta-training: graph output was fixed before outcome was revealed.
    const metaSample = { x: rec.graph, y, w: 1, step: this.step };
    decayPush(this.metaSamples, metaSample, this.options.calibrationWindow);

    const contextMetaList = this.contextMeta.get(rec.contextKey) ?? [];
    decayPush(contextMetaList, metaSample, this.options.contextWindow);
    this.contextMeta.set(rec.contextKey, contextMetaList);

    const resolved = {
      step: this.step, y, final: rec.final, baseline: rec.baseline,
      graph: rec.graph, meta: rec.meta, contextKey: rec.contextKey,
      finalLoss: (rec.final - y) ** 2, baselineLoss: (rec.baseline - y) ** 2
    };
    decayPush(this.history, resolved, this.options.windowSize);
    this._adaptSystemToDrift();
    this.metaModel = fitIsotonic(this._weightedMetaSamples(), this.options.minMetaSamples);
    return this.getReport();
  }

  _weightedMetaSamples() {
    return this.metaSamples.map(s => ({
      ...s, w: this._recencyWeight(s.step)
    }));
  }

  /** One-sided two-sample test: is the latest loss window worse than the one before? */
  _testDrift(losses) {
    const n = this.options.driftWindow;
    if (!this.options.enableDriftAdaptation) return { detected: false, reason: 'disabled' };
    if (losses.length < n * 2) return { detected: false, reason: 'insufficient-history' };
    const recent = losses.slice(-n);
    const prior = losses.slice(-2 * n, -n);
    const delta = mean(recent) - mean(prior);
    const se = Math.sqrt((variance(recent) + variance(prior)) / n + 1e-9);
    const detected = delta > Math.max(this.options.driftMinIncrease, this.options.driftZ * se);
    return { detected, step: this.step, lossIncrease: delta };
  }

  /** First step to remember after a drift, given step-ordered records. */
  _driftCutoff(records, minKeep) {
    const keep = Math.max(1, minKeep,
      Math.floor(this.options.driftWindow * this.options.driftMemoryFactor));
    return records[Math.max(0, records.length - keep)].step;
  }

  /** A drifting agent forgets its own stale evidence; the other agents are untouched. */
  _adaptAgentToDrift(agent) {
    agent.drift = this._testDrift(agent.lossHistory.map(r => r.loss));
    if (!agent.drift.detected) return;
    agent.driftEvents++;
    const cutoff = this._driftCutoff(agent.samples, this.options.minCalibrationSamples);
    agent.samples = dropBefore(agent.samples, cutoff);
    agent.contextSamples = dropBeforeInEach(agent.contextSamples, cutoff);
    // Dropping losses also restarts the drift test: it needs two fresh windows.
    agent.lossHistory = dropBefore(agent.lossHistory, cutoff);
    agent.contextLoss = dropBeforeInEach(agent.contextLoss, cutoff);
  }

  /** Drift of the final forecast: the meta-calibrator forgets its stale evidence. */
  _adaptSystemToDrift() {
    // `history` is kept whole for reporting, so the test restarts from a step marker.
    const current = this.history.filter(r => r.step >= this.driftResetStep);
    this.lastDrift = this._testDrift(current.map(r => r.finalLoss));
    if (!this.lastDrift.detected) return;
    this.driftEvents++;
    const cutoff = this._driftCutoff(this.metaSamples, this.options.minMetaSamples);
    this.driftResetStep = cutoff;
    this.metaSamples = dropBefore(this.metaSamples, cutoff);
    this.contextMeta = dropBeforeInEach(this.contextMeta, cutoff);
  }

  getReport() {
    const finalRecords = this.history.map(r => ({ p: r.final, y: r.y }));
    const baselineRecords = this.history.map(r => ({ p: r.baseline, y: r.y }));
    const agents = {};
    for (const [id, a] of this.agents) {
      const raw = a.rawHistory.map(r => ({ p: r.rawP, y: r.y }));
      const cal = a.rawHistory.map(r => ({ p: r.calibratedP, y: r.y }));
      agents[id] = {
        observations: raw.length,
        rawBrier: brierScore(raw),
        calibratedBrier: brierScore(cal),
        calibratedDecomposition: brierDecomposition(cal, this.options.bins),
        drift: { ...a.drift, events: a.driftEvents },
        contexts: [...a.contextSamples.entries()].map(([key, samples]) => ({
          key, n: samples.length,
          calibrationAvailable: samples.length >= this.options.minContextSamples
        }))
      };
    }
    return {
      version: VERSION, step: this.step, pending: this.pending.size,
      ensemble: {
        n: finalRecords.length,
        brier: brierScore(finalRecords),
        decomposition: brierDecomposition(finalRecords, this.options.bins),
        baselineBrier: brierScore(baselineRecords),
        baselineDecomposition: brierDecomposition(baselineRecords, this.options.bins)
      },
      agents, drift: { ...this.lastDrift, events: this.driftEvents },
      metaCalibration: {
        globalReady: Boolean(this.metaModel),
        globalSamples: this.metaSamples.length,
        contextCount: this.contextMeta.size
      },
      options: { ...this.options }
    };
  }

  /** Independent snapshot, pending predictions included. Safe to JSON.stringify. */
  exportState() {
    const agents = {};
    for (const [id, a] of this.agents) {
      agents[id] = {
        // Cloned on its own: user config may hold functions, the rest never does.
        config: structuredCloneSafe(a.config), samples: a.samples, model: a.model,
        contextSamples: [...a.contextSamples.entries()],
        rawHistory: a.rawHistory, lossHistory: a.lossHistory,
        contextLoss: [...a.contextLoss.entries()],
        drift: a.drift, driftEvents: a.driftEvents
      };
    }
    return structuredCloneSafe({
      version: VERSION, options: this.options, step: this.step, agents,
      pending: [...this.pending.values()],
      history: this.history, metaSamples: this.metaSamples,
      metaModel: this.metaModel, contextMeta: [...this.contextMeta.entries()],
      lastDrift: this.lastDrift, driftEvents: this.driftEvents,
      driftResetStep: this.driftResetStep
    });
  }

  /** Restore a 2.1.0 snapshot, or migrate a 2.0.0 one. `state` is never modified. */
  static fromState(state) {
    if (!state || !['2.0.0', VERSION].includes(state.version)) throw new Error('Unsupported MAC state');
    const saved = structuredCloneSafe(state);
    if (saved.version === '2.0.0') migrateFrom200(saved);
    const mac = new MutualAdaptiveCalibrationV2(saved.options);
    mac.step = saved.step ?? 0;
    mac.pending = new Map((saved.pending ?? []).map(rec => [rec.token, rec]));
    mac.history = saved.history ?? [];
    mac.metaSamples = saved.metaSamples ?? [];
    mac.metaModel = saved.metaModel ?? null;
    mac.contextMeta = new Map(saved.contextMeta ?? []);
    mac.lastDrift = saved.lastDrift ?? { detected: false };
    mac.driftEvents = saved.driftEvents ?? 0;
    mac.driftResetStep = saved.driftResetStep ?? 0;
    for (const [id, savedAgent] of Object.entries(saved.agents ?? {})) {
      mac.addAgent(id, savedAgent.config ?? {});
      const a = mac.agents.get(id);
      a.samples = savedAgent.samples ?? [];
      a.model = savedAgent.model ?? null;
      a.contextSamples = new Map(savedAgent.contextSamples ?? []);
      a.rawHistory = savedAgent.rawHistory ?? [];
      a.lossHistory = savedAgent.lossHistory ?? [];
      a.contextLoss = new Map(savedAgent.contextLoss ?? []);
      a.drift = savedAgent.drift ?? { detected: false };
      a.driftEvents = savedAgent.driftEvents ?? 0;
    }
    return mac;
  }
}

/** Adjust, in place, a 2.0.0 snapshot whose meaning changed in 2.1.0. */
function migrateFrom200(state) {
  // 2.0.0 stored its defaults next to user choices. The drift statistic changed, so
  // its old default threshold must not be carried over.
  if (state.options?.driftZ === 2.5) delete state.options.driftZ;
  // Discard the NaN records (null after JSON) that the late-registration bug left behind.
  const finite = (records, key) => (records ?? []).filter(r => Number.isFinite(r[key]));
  const finiteInEach = (entries, key) => (entries ?? []).map(([k, records]) => [k, finite(records, key)]);
  state.history = finite(finite(state.history, 'final'), 'meta');
  state.metaSamples = finite(state.metaSamples, 'x');
  state.contextMeta = finiteInEach(state.contextMeta, 'x');
  for (const agent of Object.values(state.agents ?? {})) {
    agent.rawHistory = finite(agent.rawHistory, 'calibratedP');
    agent.lossHistory = finite(agent.lossHistory, 'loss');
    agent.contextLoss = finiteInEach(agent.contextLoss, 'loss');
  }
}

function structuredCloneSafe(value) {
  try {
    return structuredClone(value);
  } catch {
    // Unavailable, or the value holds functions: keep what JSON can represent.
    return JSON.parse(JSON.stringify(value ?? {}));
  }
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = {
    MutualAdaptiveCalibrationV2,
    fitIsotonic,
    predictIsotonic,
    brierScore,
    brierDecomposition
  };
}
