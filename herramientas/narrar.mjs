// Graba las pistas de un rosco: node herramientas/narrar.mjs <id> [--letras facil/A,medio/B] [--enviar]
// Sin --enviar solo dice cuántos caracteres costaría. Solo graba lo que cambió.
import { readFileSync, writeFileSync, existsSync, mkdirSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { homedir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import vm from 'node:vm';

const args = process.argv.slice(2);
const carpeta = join(dirname(fileURLToPath(import.meta.url)), '..', 'roscos', args[0]);
const solo = args.includes('--letras') ? args[args.indexOf('--letras') + 1].split(',') : null;
let rosco;
vm.runInNewContext(readFileSync(join(carpeta, 'rosco.js'), 'utf8'), { registrarRosco: (r) => { rosco = r; } });

for (const n of rosco.niveles) mkdirSync(join(carpeta, 'audio', n.id), { recursive: true });
const registro = join(carpeta, 'audio', 'grabado.json');
const hechos = existsSync(registro) ? JSON.parse(readFileSync(registro, 'utf8')) : {};
const pendientes = rosco.niveles.flatMap((n) => n.letras.map((l) => {
  const text = `${rosco.voz.estilo} ${l.pista}`;
  const archivo = join(carpeta, 'audio', n.id, `${l.letra === 'Ñ' ? 'enie' : l.letra.toLowerCase()}.mp3`);
  return { letra: `${n.id}/${l.letra}`, text, archivo, huella: createHash('sha256').update(JSON.stringify([rosco.voz, text])).digest('hex') };
})).filter((p) => (solo ? solo.includes(p.letra) : hechos[p.letra] !== p.huella || !existsSync(p.archivo)));

console.log(`${pendientes.length} pistas, ${pendientes.reduce((n, p) => n + p.text.length, 0)} caracteres`);
if (!args.includes('--enviar')) process.exit();
const key = process.env.ELEVENLABS_API_KEY || readFileSync(join(homedir(), '.config/elevenlabs/api_key_5'), 'utf8').trim();
for (const p of pendientes) {
  const r = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${rosco.voz.id}?output_format=mp3_44100_128`, {
    method: 'POST', headers: { 'xi-api-key': key, 'Content-Type': 'application/json' },
    body: JSON.stringify({ text: p.text, model_id: rosco.voz.modelo, language_code: 'es' }),
  });
  if (!r.ok) { console.error(p.letra, r.status, (await r.text()).slice(0, 300)); process.exit(1); }
  writeFileSync(p.archivo, Buffer.from(await r.arrayBuffer()));
  hechos[p.letra] = p.huella;
  writeFileSync(registro, JSON.stringify(hechos, null, 2));
  console.log(p.letra, 'ok');
}
