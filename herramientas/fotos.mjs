// Baja de Wikipedia la foto de cada respuesta: node herramientas/fotos.mjs <id> [--rehacer facil/A,medio/B]
// Solo baja las que faltan o cuyo artículo cambió (img/fuentes.json). Las que no consigue quedan listadas para buscarlas a mano.
import { readFileSync, writeFileSync, mkdirSync, existsSync, rmSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const raiz = join(dirname(fileURLToPath(import.meta.url)), '..');
const id = process.argv[2], k = process.argv.indexOf('--rehacer');
const rehacer = new Set(k > 0 ? process.argv[k + 1].split(',') : []);
const UA = { 'User-Agent': 'rosco-personal-game/1.0' };
const espera = (ms) => new Promise((r) => setTimeout(r, ms));
let rosco;
new Function('registrarRosco', readFileSync(join(raiz, 'roscos', id, 'rosco.js'), 'utf8'))((r) => { rosco = r; });
const portada = readFileSync(join(raiz, 'contenido', `${id}.txt`), 'utf8').match(/^portada: (.+)$/m)[1];
const dir = join(raiz, 'roscos', id, 'img');
const pedidos = [{ clave: 'portada', wiki: /^(es|en):/.test(portada) ? portada : `es:${portada}`, destino: join(dir, rosco.niveles[0].id, 'portada.jpg') }];
for (const n of rosco.niveles) {
  mkdirSync(join(dir, n.id), { recursive: true });
  for (const l of n.letras) pedidos.push({ clave: `${n.id}/${l.letra}`, nombre: l.respuesta, wiki: l.wiki, destino: join(dir, n.id, `${l.letra === 'Ñ' ? 'enie' : l.letra.toLowerCase()}.jpg`) });
}

const registro = join(dir, 'fuentes.json');
const fuentes = existsSync(registro) ? JSON.parse(readFileSync(registro, 'utf8')) : {};

async function pide(url) {
  for (let i = 0; i < 4; i++) {
    const r = await fetch(url, { headers: UA });
    if (r.ok) return r;
    if (r.status !== 429 && r.status < 500) throw new Error(`HTTP ${r.status}`);
    await espera((Number(r.headers.get('retry-after')) || 5 * (i + 1)) * 1000);
  }
  throw new Error('Wikipedia pide esperar');
}

const faltan = pedidos.filter((p) => rehacer.has(p.clave) || !existsSync(p.destino) || (fuentes[p.clave] && fuentes[p.clave] !== p.wiki)), sin = [];
for (const idioma of ['es', 'en']) {
  const lote = faltan.filter((p) => p.wiki.startsWith(`${idioma}:`));
  for (let i = 0; i < lote.length; i += 50) {
    const parte = lote.slice(i, i + 50);
    const q = new URLSearchParams({ action: 'query', format: 'json', formatversion: 2, prop: 'pageimages', piprop: 'thumbnail', pithumbsize: 960, pilimit: 50, redirects: 1, titles: [...new Set(parte.map((p) => p.wiki.slice(3)))].join('|') });
    const { query } = await (await pide(`https://${idioma}.wikipedia.org/w/api.php?${q}`)).json();
    const sigue = new Map([...(query.normalized ?? []), ...(query.redirects ?? [])].map((x) => [x.from, x.to]));
    const fotos = new Map(query.pages.map((x) => [x.title, x.thumbnail?.source]));
    for (const p of parte) {
      let t = p.wiki.slice(3);
      for (let v = 0; sigue.has(t) && v < 5; v++) t = sigue.get(t);
      const src = fotos.get(t);
      if (!src) { rmSync(p.destino, { force: true }); sin.push(`${p.clave} ${p.nombre ?? ''} (${p.wiki}): sin foto`); continue; }
      const tmp = `${p.destino}.tmp`;
      try {
        writeFileSync(tmp, Buffer.from(await (await pide(src)).arrayBuffer()));
        // Fondo blanco para los esquemas con transparencia.
        execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', tmp, '-filter_complex', '[0]format=rgba,split[a][b];[a]drawbox=c=white:t=fill:replace=1[f];[f][b]overlay,format=yuvj420p', '-frames:v', '1', '-q:v', '3', p.destino]);
        fuentes[p.clave] = p.wiki;
        writeFileSync(registro, JSON.stringify(fuentes, null, 1));
      } catch (e) { sin.push(`${p.clave} ${p.nombre ?? ''}: ${e.message.split('\n')[0]}`); } finally { rmSync(tmp, { force: true }); }
      await espera(250);
    }
  }
}
console.log([`${id}: ${faltan.length - sin.length} fotos nuevas, ${sin.length} sin foto`, ...sin].join('\n'));
