// Valida contenido/<id>.txt y arma roscos/<id>/rosco.js: node herramientas/armar.mjs <id> [--validar]
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const raiz = join(dirname(fileURLToPath(import.meta.url)), '..');
const id = process.argv[2];
const ABC = [...'ABCDEFGHIJKLMNÑOPQRSTUVWXYZ'].filter((l) => id !== 'ingles' || l !== 'Ñ');
const NOMBRE = { Ñ: 'eñe', W: 'doble ve', X: 'equis', Y: 'ye', Z: 'zeta' };
const plano = (t) => t.toLowerCase().replace(/ñ/g, '\u0001').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/\u0001/g, 'ñ');
const COMUNES = new Set('santo santa grande gran nuevo nueva primer primera guerra batalla imperio reino ciudad pais republica sistema entre sobre para como desde hasta segunda mundial'.split(' '));
const errores = [], avisos = [], meta = {}, niveles = [], vistas = new Map();

for (const [i, linea] of readFileSync(join(raiz, 'contenido', `${id}.txt`), 'utf8').split('\n').entries()) {
  const t = linea.trim(), donde = `línea ${i + 1}`;
  if (!t || t.startsWith('#')) continue;
  const n = t.match(/^== (\w+) \| (.+)$/), m = t.match(/^(titulo|portada): (.+)$/);
  if (n) { niveles.push({ id: n[1], nombre: n[2], letras: [] }); continue; }
  if (m) { meta[m[1]] = m[2]; continue; }
  const c = t.split('|').map((x) => x.trim());
  if (c.length !== 8) { errores.push(`${donde}: ${c.length} columnas, deben ser 8`); continue; }
  const [letra, tipo, respuesta, con, uno, dos, pregunta, wiki] = c, e = (x) => errores.push(`${donde} (${letra}, ${respuesta}): ${x}`);
  const nivel = niveles.at(-1), r = plano(respuesta), l = plano(letra);
  if (con && con !== 'c') e('la cuarta columna es vacía o "c"');
  if (con ? !r.includes(l) : !r.startsWith(l)) e(con ? 'no contiene la letra' : 'no empieza con la letra');
  if (con && r.startsWith(l)) e('empieza con la letra: quita la "c"');
  if (respuesta.length > 28) e(`respuesta de ${respuesta.length} caracteres`);
  if (vistas.has(r)) e(`repetida (${vistas.get(r)})`); else vistas.set(r, donde);
  const texto = `${uno} ${dos} ${pregunta}`, p = plano(texto);
  if (texto.length < 110 || texto.length > 240) e(`pista de ${texto.length} caracteres`);
  if (/[()[\]"/&%°]|\b[IVX]{2,}\b/.test(texto)) e('símbolos, paréntesis o números romanos en la pista');
  if (!/^¿.+\?$/.test(pregunta)) e('la pregunta va entre ¿ ?');
  for (const [a, b] of ['¡!', '¿?']) if (texto.split(a).length !== texto.split(b).length) e(`falta un signo ${a} o ${b}`);
  for (const w of r.split(/[^a-zñ]+/).filter((x) => x.length > 3 && !COMUNES.has(x))) if (p.includes(w.slice(0, Math.max(5, w.length - 2)))) e(`la pista delata "${w}"`);
  if (!/^(es|en):\S/.test(wiki)) e('falta el artículo con es: o en:');
  if (!tipo) e('falta el tipo');
  nivel?.letras.push({ letra, tipo, ...(con && { contiene: true }), respuesta, pista: `¡${con ? 'Contiene' : 'Con'} la ${NOMBRE[letra] ?? letra}! [playful] ${uno} [dramatic] ${dos} [excited] ${pregunta}`, wiki });
}
for (const k of ['titulo', 'portada']) if (!meta[k]) errores.push(`falta ${k}`);
if (niveles.length < 3) errores.push(`${niveles.length} niveles`);
for (const n of niveles) {
  if (n.letras.map((l) => l.letra).join('') !== ABC.join('')) errores.push(`nivel ${n.id}: letras ${n.letras.map((l) => l.letra).join('')}`);
  const cs = n.letras.filter((l) => l.contiene).length;
  if (cs > 9) avisos.push(`nivel ${n.id}: ${cs} letras con "contiene", intenta que sean menos`);
}
console.log([...errores.map((x) => `ERROR ${x}`), ...avisos.map((x) => `aviso ${x}`), `${id}: ${niveles.map((n) => n.letras.length).join(' + ')} preguntas, ${errores.length} errores`].join('\n'));
if (errores.length) process.exit(1);
if (process.argv.includes('--validar')) process.exit();

mkdirSync(join(raiz, 'roscos', id), { recursive: true });
const q = (v) => (typeof v === 'string' ? `'${v.replace(/\\/g, '\\\\').replace(/'/g, "\\'")}'` : v);
writeFileSync(join(raiz, 'roscos', id, 'rosco.js'), `// Generado desde contenido/${id}.txt con herramientas/armar.mjs: edita ese archivo, no este.
registrarRosco({
  id: ${q(id)},
  titulo: ${q(meta.titulo)},
  portada: 'portada',
  voz: { id: '7B7e1dWP7WCCRYfEDt1t', modelo: 'eleven_v4', estilo: '[excited, energetic game show host]' },
  niveles: [
${niveles.map((n) => `    { id: ${q(n.id)}, nombre: ${q(n.nombre)}, letras: [\n${n.letras.map((l) => `      { ${Object.entries(l).map(([k, v]) => `${k}: ${q(v)}`).join(', ')} },`).join('\n')}\n    ] },`).join('\n')}
  ],
});
`);
