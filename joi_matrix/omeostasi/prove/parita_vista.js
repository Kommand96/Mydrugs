// Joi 6.5.3 — la vista compressa del se' omeostatico e' la stessa del se' predittore. GPL-3.0.
// Verifica che la proiezione di omeostasi65.js sia la stessa di previsione65.js (6.5.2).
'use strict';
const fs = require('fs');
const src = fs.readFileSync('/home/user/mydrugs/joi_matrix/joi65/previsione65.js', 'utf8');
const a = src.indexOf('function proiezione(k, d) {');
const b = src.indexOf('function SePredittore(d, k)');
const proiezioneA = eval('(' + src.slice(a, b).trim().replace('function proiezione', 'function') + ')');
const src2 = fs.readFileSync('/home/user/mydrugs/joi_matrix/omeostasi/js/omeostasi65.js', 'utf8');
const a2 = src2.indexOf('  function proiezione(k, d) {');
const b2 = src2.indexOf('  // Lo stato del Brain:');
const proiezioneB = eval('(' + src2.slice(a2, b2).trim().replace('function proiezione', 'function') + ')');
const A = proiezioneA(8, 512), B = proiezioneB(8, 512);
let max = 0;
for (let i = 0; i < 8; i++) for (let j = 0; j < 512; j++) max = Math.max(max, Math.abs(A[i][j] - B[i][j]));
console.log('differenza massima su 8x512 elementi: ' + max);
