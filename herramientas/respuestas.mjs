// Graba el nombre de cada respuesta que ya tiene pista con voz: node herramientas/respuestas.mjs [--max N] [--enviar]
// Un mismo nombre se graba una sola vez y se copia. Se detiene antes de quedarse sin créditos.
import { readFileSync, writeFileSync, existsSync, mkdirSync, readdirSync, copyFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import vm from 'node:vm';

const args = process.argv.slice(2), base = join(dirname(fileURLToPath(import.meta.url)), '..', 'roscos');
const max = args.includes('--max') ? +args[args.indexOf('--max') + 1] : Infinity;
const roscos = [];
for (const d of readdirSync(base)) if (existsSync(join(base, d, 'rosco.js'))) vm.runInNewContext(readFileSync(join(base, d, 'rosco.js'), 'utf8'), { registrarRosco: (r) => roscos.push(r) });
const todas = roscos.flatMap((r) => r.niveles.flatMap((n) => n.letras.map((l) => {
  const a = `${l.letra === 'Ñ' ? 'enie' : l.letra.toLowerCase()}.mp3`;
  return { texto: l.respuesta, voz: r.voz, pista: join(base, r.id, 'audio', n.id, a), dir: join(base, r.id, 'respuestas', n.id), archivo: join(base, r.id, 'respuestas', n.id, a) };
}))).filter((p) => existsSync(p.pista));
const hechas = new Map(todas.filter((p) => existsSync(p.archivo)).map((p) => [p.texto, p.archivo]));
const pendientes = todas.filter((p) => !existsSync(p.archivo));
const nuevas = new Set(pendientes.filter((p) => !hechas.has(p.texto)).map((p) => p.texto));
console.log(`${pendientes.length} pendientes, ${nuevas.size} por grabar, ${[...nuevas].join('').length} caracteres`);
if (!args.includes('--enviar')) process.exit();
const key = readFileSync(join(homedir(), '.config/elevenlabs/api_key_5'), 'utf8').trim();
const saldo = async () => { const d = await (await fetch('https://api.elevenlabs.io/v1/user/subscription', { headers: { 'xi-api-key': key } })).json(); return d.character_limit - d.character_count; };
let n = 0, gasto = 0; const antes = await saldo();
for (const p of pendientes) {
  mkdirSync(p.dir, { recursive: true });
  if (hechas.has(p.texto)) { copyFileSync(hechas.get(p.texto), p.archivo); continue; }
  if (n >= max) break;
  const r = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${p.voz.id}?output_format=mp3_44100_128`, {
    method: 'POST', headers: { 'xi-api-key': key, 'Content-Type': 'application/json' },
    body: JSON.stringify({ text: `${p.texto}.`, model_id: p.voz.modelo, language_code: 'es' }),
  });
  if (!r.ok) { console.error(p.texto, r.status, (await r.text()).slice(0, 300)); break; }
  const costo = r.headers.get('character-cost'); gasto += +costo || 0;
  writeFileSync(p.archivo, Buffer.from(await r.arrayBuffer())); hechas.set(p.texto, p.archivo); n++;
  console.log(p.texto, p.texto.length, 'costo', costo, p.archivo.replace(base, ''));
}
console.log(`grabadas ${n}, costo según cabecera ${gasto}, saldo ${antes} → ${await saldo()}`);
