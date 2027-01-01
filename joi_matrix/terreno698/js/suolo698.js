// ---- Joi 6.9.8: il suolo che si vede — la stessa griglia di quote che usa la fisica, disegnata al posto della stanza. GPL-3.0 ----
'use strict';
class JoiSuolo {
  constructor(gl, compila) {
    this.gl = gl; this.attivo = null; this.vao = null;
    this.pr = compila(`#version 300 es
layout(location=0) in vec3 aP; layout(location=1) in vec3 aN; layout(location=2) in vec4 aC; uniform mat4 uVP; out vec3 vP, vN; out vec4 vC; void main() { vP = aP; vN = aN; vC = aC; gl_Position = uVP * vec4(aP, 1.0); }`, `#version 300 es
precision highp float; in vec3 vP, vN; in vec4 vC; uniform vec3 uCam, uSole, uCielo, uAmb; uniform float uEsp; uniform highp sampler2DShadow uOmbra; uniform mat4 uLuceVP; uniform vec4 uPiedi[2]; out vec4 o;
float caso(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float liscio(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(caso(i), caso(i + vec2(1, 0)), f.x), mix(caso(i + vec2(0, 1)), caso(i + vec2(1, 1)), f.x), f.y); }
float ombra(vec3 p, vec3 n) { vec4 h = uLuceVP * vec4(p + n * 0.01, 1.0); vec3 s = h.xyz / h.w * 0.5 + 0.5; if (any(lessThan(s, vec3(0.0))) || any(greaterThan(s, vec3(1.0)))) return 1.0; float q = 0.0; for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) q += texture(uOmbra, vec3(s.xy + vec2(i, j) * 0.003, s.z - 0.002)); return q / 9.0; }
void main() {
  vec3 n = normalize(vN); float g = liscio(vP.xy * 60.0) * 0.5 + liscio(vP.xy * 17.0) * 0.3 + liscio(vP.xy * 4.0) * 0.2; vec3 c = vC.rgb * (0.72 + 0.56 * g);
  vec2 q = abs(fract(vP.xy * 2.0 + 0.5) - 0.5) / fwidth(vP.xy * 2.0); c *= 1.0 - 0.10 * (1.0 - min(min(q.x, q.y), 1.0));      // una riga ogni mezzo metro, per leggere la pendenza
  float k = 1.0; for (int i = 0; i < 2; i++) { vec2 d = uPiedi[i].xy - vP.xy; k *= 1.0 - 0.45 * exp(-dot(d, d) / 0.012); }
  vec3 L = c * (uSole * max(dot(n, normalize(vec3(-0.5, -0.35, 0.8))), 0.0) * mix(0.25, 1.0, ombra(vP, n)) + uCielo * (0.5 + 0.5 * n.z) + uAmb) * k;
  vec3 x = L * uEsp; x = x * (2.51 * x + 0.03) / (x * (2.43 * x + 0.59) + 0.14); float lon = smoothstep(7.0, 14.0, distance(uCam, vP)); o = vec4(mix(pow(clamp(x, 0.0, 1.0), vec3(1.0 / 2.2)), vec3(0.078, 0.086, 0.10), lon), 1.0);
}`);
  }
  /** g: { nx, ny, x0, y0, cella, quote, materiali } — un punto su due se la griglia è fitta */
  metti(g, nome) {
    const gl = this.gl; this.attivo = nome || null; this.g = g; if (!g) return; const K = { 0: [.42, .41, .39], 1: [.20, .33, .12], 2: [.36, .25, .16], 3: [.78, .68, .48], 4: [.50, .42, .29], 5: [.22, .17, .12], 6: [.25, .26, .27], 7: [.45, .30, .18], 8: [.9, .92, .95] };
    const N = g.nx * g.ny, V = new Float32Array(N * 10), I = new Uint32Array((g.nx - 1) * (g.ny - 1) * 6); let k = 0;
    for (let j = 0; j < g.ny; j++) for (let i = 0; i < g.nx; i++) { const q = j * g.nx + i, z = g.quote[q], zx = (g.quote[j * g.nx + Math.min(i + 1, g.nx - 1)] - g.quote[j * g.nx + Math.max(i - 1, 0)]) / (2 * g.cella), zy = (g.quote[Math.min(j + 1, g.ny - 1) * g.nx + i] - g.quote[Math.max(j - 1, 0) * g.nx + i]) / (2 * g.cella), l = Math.hypot(zx, zy, 1); V.set([g.x0 + i * g.cella, g.y0 + j * g.cella, z, -zx / l, -zy / l, 1 / l, ...K[g.materiali ? g.materiali[q] : 0], 1], q * 10); }
    for (let j = 0; j < g.ny - 1; j++) for (let i = 0; i < g.nx - 1; i++) { const a = j * g.nx + i; I[k++] = a; I[k++] = a + 1; I[k++] = a + g.nx; I[k++] = a + 1; I[k++] = a + g.nx + 1; I[k++] = a + g.nx; }
    if (this.vao) { gl.deleteVertexArray(this.vao); gl.deleteBuffer(this.b); gl.deleteBuffer(this.i); } this.vao = gl.createVertexArray(); gl.bindVertexArray(this.vao); this.b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, this.b); gl.bufferData(gl.ARRAY_BUFFER, V, gl.STATIC_DRAW); [[0, 3, 0], [1, 3, 12], [2, 4, 24]].forEach(([l, n, o]) => { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, n, gl.FLOAT, false, 40, o); });
    this.i = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, this.i); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, I, gl.STATIC_DRAW); gl.bindVertexArray(null); this.n = k;
  }
  quota(x, y) { const g = this.g; if (!this.attivo || !g) return 0; const i = Math.max(0, Math.min(g.nx - 1, Math.round((x - g.x0) / g.cella))), j = Math.max(0, Math.min(g.ny - 1, Math.round((y - g.y0) / g.cella))); return g.quote[j * g.nx + i]; }
  disegna(VP, cam, scala, stanza) {
    const gl = this.gl, U = this.pr.U; gl.useProgram(this.pr.p); gl.uniformMatrix4fv(U.uVP, false, VP); gl.uniform3fv(U.uCam, cam); gl.uniform1f(U.uEsp, scala); const a = stanza.lux / Math.PI; gl.uniform3fv(U.uSole, [1.05, 1, .9].map(x => x * a * 1.5)); gl.uniform3fv(U.uCielo, [.8, .92, 1.1].map(x => x * a * .45)); gl.uniform3fv(U.uAmb, [a * .15, a * .15, a * .15]);
    gl.uniform4fv(U['uPiedi[0]'] || U.uPiedi, new Float32Array((stanza.piedi || [[0, 0, 0, 0], [0, 0, 0, 0]]).flat())); gl.uniform1i(U.uOmbra, 5); if (stanza.ombra) { gl.activeTexture(gl.TEXTURE5); gl.bindTexture(gl.TEXTURE_2D, stanza.ombra.tex); gl.uniformMatrix4fv(U.uLuceVP, false, stanza.ombra.VP); } gl.bindVertexArray(this.vao); gl.drawElements(gl.TRIANGLES, this.n, gl.UNSIGNED_INT, 0); gl.bindVertexArray(null);
  }
}
