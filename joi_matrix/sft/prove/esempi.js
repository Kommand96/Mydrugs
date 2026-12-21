// Esempi qualitativi: le prime 3 risposte per alcune frasi. Uso: node esempi.js <cartella> <lingua> [frasi...]
const fs = require('fs'), zlib = require('zlib'), path = require('path');
require(path.join(__dirname, '..', 'js', 'sft655.js'));
const S = globalThis.JoiSFT, [cart, L, ...fr] = process.argv.slice(2);
S.usaModello(S.daBuffer(new Uint8Array(zlib.gunzipSync(fs.readFileSync(path.join(cart, 'modello.bin.gz'))))));
S._bancaDa(L, JSON.parse(zlib.gunzipSync(fs.readFileSync(path.join(cart, `banca_${L}.json.gz`))).toString('utf8')));
for (const f of fr) {
  console.log('» ' + f);
  for (const c of S.migliori(L, f, '', 3)) console.log(`   ${c.cos.toFixed(3)} [${c.fonte}] ${c.testo}`);
}
