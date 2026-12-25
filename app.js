// La lógica del juego es una sola; cada temática (temas.js y temas/*.css) pone su estructura y su estilo.
const app = document.getElementById('app'), voz = new Audio();
const $ = (s) => app.querySelector(s), $$ = (s) => app.querySelectorAll(s);
const arch = (l) => (l.letra === 'Ñ' ? 'enie' : l.letra.toLowerCase());
const base = (r) => `roscos/${r.id}`;
const V = '?v=3'; // súbelo (aquí y en index.html) si cambian fotos o voces ya vistas
const aj = { tema: 'tv', rosco: '', nivel: '', segundos: 10, texto: true, sonidos: true };
try { Object.assign(aj, JSON.parse(localStorage.getItem('roscos.menu'))); } catch { /* sin ajustes guardados */ }
let D, j = null, sonido, lectura;

// Tictac de reloj: suena cada segundo y crece hasta el último; los 5 finales suben mucho más.
function tictac(s) {
  if (!sonido || !aj.sonidos) return;
  const n = aj.segundos, f = s <= 5 ? 1 - (s - 1) * 0.15 : 0.12 + 0.2 * (n - s) / Math.max(1, n - 5);
  const t = sonido.currentTime, g = sonido.createGain();
  g.gain.setValueAtTime(0.6 * f, t);
  g.gain.exponentialRampToValueAtTime(0.001, t + 0.07);
  g.connect(sonido.destination);
  for (const [tipo, hz] of [['triangle', s % 2 ? 1150 : 1500], ['square', s % 2 ? 2700 : 3300]]) {
    const o = sonido.createOscillator(), v = sonido.createGain();
    o.type = tipo; o.frequency.value = hz; v.gain.value = tipo === 'square' ? 0.18 : 0.8;
    o.connect(v).connect(g); o.start(t); o.stop(t + 0.08);
  }
}
function tono(hz, s) {
  if (!sonido || !aj.sonidos) return;
  const o = sonido.createOscillator(), g = sonido.createGain(), t = sonido.currentTime;
  o.frequency.value = hz;
  g.gain.setValueAtTime(0.14, t);
  g.gain.exponentialRampToValueAtTime(0.001, t + s);
  o.connect(g).connect(sonido.destination);
  o.start(t); o.stop(t + s);
}
const poner = (k, html) => $$(`[data-${k}]`).forEach((e) => { e.innerHTML = html; });

// Todo cambio de pantalla se funde con el anterior; sin soporte o con movimiento reducido, cambia al instante.
const quieto = matchMedia('(prefers-reduced-motion: reduce)');
function cambiar(f) {
  if (!document.startViewTransition || quieto.matches || document.hidden) { f(); return; }
  const t = document.startViewTransition(f);
  t.ready.catch(() => {}); t.finished.catch(() => {});
}
const mover = (e, k, ms = 320) => (quieto.matches ? null : e.animate(k, { duration: ms, easing: 'cubic-bezier(.2,.8,.2,1)' }));
// Cambia un texto solo si es otro, y así su animación corre una vez.
const cifra = (k, v) => $$(`[data-${k}]`).forEach((e) => { if (e.textContent !== String(v)) e.innerHTML = `<em>${v}</em>`; });

function vestir() {
  if (!TEMAS[aj.tema]) aj.tema = 'tv';
  D = TEMAS[aj.tema];
  document.querySelectorAll('link[data-tema]').forEach((l) => { l.media = l.dataset.tema === aj.tema ? 'all' : 'not all'; });
}

function menu() {
  j = null;
  voz.pause();
  clearTimeout(lectura);
  cambiar(() => verMenu());
}
function verMenu(ajustes) {
  vestir();
  let r = ROSCOS.find((x) => x.id === aj.rosco) ?? ROSCOS[0];
  app.innerHTML = `<form class="menu ${ajustes ? 'quieto' : ''}">${D.menu}${TUERCA}</form>`;
  const radio = (k, v, t, on) => `<label><input type="radio" name="${k}" value="${v}" ${on ? 'checked' : ''}><span>${t}</span></label>`;
  poner('temas', Object.entries(TEMAS).map(([id, t]) => `<label><input type="radio" name="tema" value="${id}" ${id === aj.tema ? 'checked' : ''}><img src="temas/${id}.jpg" alt=""><span>${t.nombre}</span></label>`).join(''));
  poner('roscos', ROSCOS.map((x, i) => `<label class="op" style="--k:${i}"><input type="radio" name="rosco" value="${x.id}" ${x === r ? 'checked' : ''}><img src="${base(x)}/img/${x.niveles[0].id}/${x.portada ?? 's'}.jpg${V}" alt=""><span>${x.titulo}</span></label>`).join(''));
  let visto;
  poner('elegido', '<strong></strong>');
  const mostrar = (x) => {
    if (x === visto) return;
    const c = $('.elegido'), t = c?.querySelector('strong'), antes = visto && t?.offsetWidth;
    visto = x;
    if (!c) return;
    const g = Object.assign(new Image(), { alt: '', src: `${base(x)}/img/${x.niveles[0].id}/${x.portada ?? 's'}.jpg${V}` });
    const viejas = [...c.querySelectorAll('img')];
    t.before(g);
    t.innerHTML = `<em>${x.titulo}</em>`;
    if (!antes) return;
    mover(t, { width: [`${antes}px`, `${t.offsetWidth}px`] });
    const m = mover(g, { opacity: [0, 1], scale: [0.94, 1] }, 380), fuera = () => viejas.forEach((v) => v.remove());
    if (m) m.finished.then(fuera, fuera); else fuera();
  };
  mostrar(r);
  // Con el mouse encima se ve ese rosco; al salir vuelve el elegido.
  $$('.op').forEach((e, i) => {
    e.onpointerenter = (v) => { if (v.pointerType === 'mouse') mostrar(ROSCOS[i]); };
    e.onpointerleave = () => mostrar(r);
  });
  $('.menu').style.setProperty('--n', ROSCOS.length);
  const niveles = () => {
    const n = r.niveles.find((x) => x.id === aj.nivel) ?? r.niveles[0];
    const h = r.niveles.map((x) => radio('nivel', x.id, x.nombre, x === n)).join('');
    if (h !== niveles.h) poner('niveles', niveles.h = h);
  };
  niveles();
  poner('tiempos', [5, 10, 15, 20, 30, 60].map((t) => radio('segundos', t, t, t === aj.segundos)).join(''));
  poner('opciones', [['texto', 'Mostrar la pista escrita'], ['sonidos', 'Sonidos del timer']]
    .map(([k, t]) => `<label class="casilla"><input type="checkbox" name="${k}" ${aj[k] ? 'checked' : ''}><span>${t}</span></label>`).join(''));
  const f = $('form'), a = $('.ajustes');
  $('[data-ajustes]').onclick = () => a.showModal();
  $('[data-cerrar]').onclick = () => a.close();
  a.onclick = (e) => { if (e.target === a) a.close(); };
  a.onkeydown = (e) => { if (e.key === 'Enter' && e.target.matches('input')) { e.preventDefault(); a.close(); } };
  if (ajustes) a.showModal();
  f.onchange = (e) => {
    const d = new FormData(f), k = e.target.name;
    Object.assign(aj, { tema: d.get('tema'), rosco: d.get('rosco'), nivel: d.get('nivel'), segundos: +d.get('segundos'), texto: d.has('texto'), sonidos: d.has('sonidos') });
    try { localStorage.setItem('roscos.menu', JSON.stringify(aj)); } catch { /* modo privado */ }
    if (k === 'rosco') { r = ROSCOS.find((x) => x.id === aj.rosco); niveles(); mostrar(r); }
    if (k === 'tema') cambiar(() => { verMenu(true); $('[name=tema]:checked').focus(); });
  };
  f.onsubmit = (e) => {
    e.preventDefault();
    sonido ??= new AudioContext();
    sonido.resume();
    const d = new FormData(f);
    const n = r.niveles.find((x) => x.id === d.get('nivel'));
    cambiar(() => empezar(r, n));
  };
}

function empezar(rosco, nivel) {
  const n = nivel.letras.length;
  j = { rosco, nivel, i: 0, marcas: [], pausa: false };
  app.innerHTML = `<div class="juego nuevo">${D.juego}</div>`;
  $('.juego').style.setProperty('--n', n);
  poner('letras', nivel.letras.map((l, i) => `<b style="--k:${i};${D.letra?.(i, n) ?? ''}"><u>${l.letra}</u></b>`).join(''));
  poner('titulo', `${rosco.titulo}, ${nivel.nombre.toLowerCase()}`);
  $('.juego').onclick = (e) => { const a = e.target.closest('[data-a]')?.dataset.a; if (a && j) acc[a](); };
  const recien = $('.juego');
  setTimeout(() => recien.classList.remove('nuevo'), 1300);
  narrar(true);
}

const L = () => j.nivel.letras[j.i];
const ruta = (t, l, e) => `${base(j.rosco)}/${t}/${j.nivel.id}/${arch(l)}.${e}${V}`;

function narrar(ya) {
  clearTimeout(lectura); callar();
  Object.assign(j, { fase: 'narrando', pausa: false, resta: aj.segundos * 1000, agotado: false });
  voz.src = ruta('audio', L(), 'mp3');
  sonar();
  if (ya === true) verPista(); else cambiar(() => { if (j) verPista(); });
}
function verPista() {
  if (j.fase === 'narrando') poner('pista', aj.texto || voz.error ? texto() : '');
  poner('resp', L().respuesta);
  poner('tipo', L().tipo);
  $$('img[data-foto]').forEach((g) => {
    g.hidden = false;
    g.onerror = () => { g.hidden = true; };
    // En los retratos verticales, la cara está arriba.
    g.onload = () => { g.style.objectPosition = `${L().foco ?? '50%'} ${g.naturalHeight > g.naturalWidth ? '12%' : '50%'}`; };
    g.src = ruta('img', L(), 'jpg');
  });
  const sig = j.nivel.letras[j.i + 1];
  if (sig) new Image().src = ruta('img', sig, 'jpg');
  pintar();
}
function sonar() {
  const s = voz.src;
  voz.play().catch((e) => { if (e.name !== 'AbortError' && voz.src === s && j?.fase === 'narrando') leer(); });
}
// Sin grabación, la pista siempre se muestra y hay tiempo para leerla antes de que corra el reloj.
const texto = () => L().pista.replace(/\[[^\]]*\]\s*/g, '');
function leer() {
  poner('pista', texto());
  clearTimeout(lectura);
  if (!j.pausa) lectura = setTimeout(contar, texto().length * 60);
}
// Si la voz se queda congelada, la pista se lee y la partida sigue.
let quieta = 0, antesVoz = -1;
setInterval(() => {
  const viva = j?.fase === 'narrando' && !j.pausa && !voz.paused && !voz.error && !document.hidden;
  quieta = viva && voz.currentTime === antesVoz ? quieta + 1 : 0;
  antesVoz = voz.currentTime;
  if (quieta >= 4) { quieta = 0; voz.pause(); leer(); }
}, 1000);
voz.onended = () => { if (j?.fase === 'narrando') contar(); };

// Al mostrar la respuesta, Max la dice; si se acabó el tiempo, espera a que termine el aviso.
const nombre = new Audio();
let turno;
function callar() { clearTimeout(turno); nombre.pause(); }
function decir() {
  callar();
  if (voz.error) return;
  nombre.src = ruta('respuestas', L(), 'mp3');
  turno = setTimeout(() => nombre.play().catch(() => { /* este nivel no tiene respuestas grabadas */ }), j.agotado ? 650 : 250);
}

function contar() {
  j.fase = 'contando'; j.antes = performance.now(); j.seg = 0;
  pintar();
  requestAnimationFrame(tic);
}
function tic(t) {
  if (j?.fase !== 'contando' || j.pausa) return;
  j.resta -= Math.max(0, t - j.antes);
  j.antes = Math.max(j.antes, t);
  if (j.resta <= 0) { tono(180, 0.7); j.agotado = true; acc.revelar(); return; }
  const s = Math.ceil(j.resta / 1000);
  if (s !== j.seg) { tictac(s); j.seg = s; }
  reloj();
  requestAnimationFrame(tic);
}

const acc = {
  pausar() {
    j.pausa = !j.pausa;
    clearTimeout(lectura);
    if (j.fase === 'narrando') { if (j.pausa) voz.pause(); else sonar(); }
    else if (!j.pausa) { j.antes = performance.now(); requestAnimationFrame(tic); }
    pintar();
  },
  revelar() { voz.pause(); clearTimeout(lectura); j.fase = 'respuesta'; j.pausa = false; decir(); cambiar(() => { if (j) pintar(); }); },
  repetir: () => narrar(),
  si() { j.marcas[j.i] = true; pintar(); },
  no() { j.marcas[j.i] = false; pintar(); },
  siguiente() { if (++j.i === j.nivel.letras.length) { callar(); final(); } else narrar(); },
  salir() {
    if (j.fase !== 'respuesta' && !j.pausa) acc.pausar();
    if (confirm('¿Salir del rosco? Se pierde el avance.')) { callar(); menu(); }
  },
};

function reloj() {
  const r = $('.juego'), p = j.fase === 'narrando' ? 1 : j.fase === 'contando' ? j.resta / (aj.segundos * 1000) : 0;
  r.style.setProperty('--p', p);
  r.toggleAttribute('data-poco', j.fase === 'contando' && j.resta <= 5000);
  poner('seg', j.fase === 'respuesta' ? 0 : Math.ceil(j.resta / 1000));
  cifra('centro', j.fase === 'contando' ? Math.ceil(j.resta / 1000) : L().letra);
}

function pintar() {
  const r = $('.juego'), m = j.marcas[j.i];
  const b = (a, t, c = '') => `<button type="button" data-a="${a}" class="${c}">${t}</button>`;
  r.dataset.fase = j.fase;
  r.toggleAttribute('data-pausa', j.pausa);
  r.style.setProperty('--i', j.i);
  $$('[data-letras] b').forEach((e, i) => {
    e.className = [i === j.i && 'ya', j.marcas[i] === true && 'ok', j.marcas[i] === false && 'mal'].filter(Boolean).join(' ');
  });
  poner('letra', L().letra);
  cifra('ok', j.marcas.filter((x) => x === true).length);
  cifra('mal', j.marcas.filter((x) => x === false).length);
  cifra('estado', j.pausa ? 'En pausa' : j.agotado ? 'Se acabó el tiempo' : `${L().contiene ? 'Contiene la' : 'Con la'} ${L().letra}`);
  const bs = j.fase !== 'respuesta'
    ? b('pausar', j.pausa ? 'Continuar' : 'Pausar', 'uno') + b('revelar', 'Ver respuesta', 'dos') + b('repetir', 'Repetir pista', 'txt')
    : m === undefined
      ? '<p class="preg">¿Tu respuesta fue correcta?</p>' + b('si', 'Sí, acerté', 'si') + b('no', 'No, fallé', 'no')
      : b('siguiente', j.i === j.nivel.letras.length - 1 ? 'Ver resultado' : 'Siguiente', 'uno') + b(m ? 'no' : 'si', m ? 'Corregir: fallé' : 'Corregir: acerté', 'txt');
  if (r.bs !== bs) poner('botones', r.bs = bs);
  reloj();
  if (j.fase === 'respuesta') ajustar($('h2.r'));
}

// Una respuesta con una palabra larga se achica hasta caber.
function ajustar(h) {
  h.style.fontSize = '';
  Object.assign(h.style, { minWidth: 0, maxWidth: '100%' });
  // Se repite al cambiar el tamaño de la ventana; la holgura es por los decimales del zoom.
  const ancho = document.documentElement.clientWidth, sale = (e, m) => e.getBoundingClientRect().right > ancho - m;
  const noCabe = () => h.scrollWidth > h.clientWidth + 2 || sale(h, 4) || sale(h.parentElement, -2);
  for (let t = parseFloat(getComputedStyle(h).fontSize); t > 14 && noCabe(); t -= 1) h.style.fontSize = `${t}px`;
}

const reajustar = () => { if (j?.fase === 'respuesta' && $('h2.r')) ajustar($('h2.r')); };
addEventListener('resize', reajustar);
document.addEventListener('visibilitychange', reajustar);

function final() {
  const { nivel, marcas, rosco } = j;
  j = null;
  cambiar(() => {
    app.innerHTML = `<div class="final"><h1>${marcas.filter(Boolean).length} de ${nivel.letras.length} correctas</h1>
    <ul>${nivel.letras.map((l, i) => `<li><b class="${marcas[i] ? 'ok' : 'mal'}">${l.letra}</b>${l.respuesta}</li>`).join('')}</ul>
    <div class="botones"><button class="uno" id="otra">Jugar otra vez</button><button class="dos" id="volver">Volver al menú</button></div></div>`;
    $('#otra').onclick = () => cambiar(() => empezar(rosco, nivel));
    $('#volver').onclick = menu;
    scrollTo(0, 0);
  });
}

document.addEventListener('keydown', (e) => {
  if (!j || e.repeat || e.ctrlKey || e.metaKey || e.altKey) return;
  const resp = j.fase === 'respuesta', tecla = e.key.length === 1 ? e.key.toLowerCase() : e.key;
  const a = resp ? { c: 'si', i: 'no', Enter: j.marcas[j.i] === undefined ? null : 'siguiente' }[tecla] : { ' ': 'pausar', Enter: 'revelar' }[tecla];
  // Con el foco en un botón, Espacio y Enter lo pulsan a él.
  if (!a || (e.target.closest('button') && (tecla === ' ' || tecla === 'Enter'))) return;
  e.preventDefault();
  acc[a]();
});

verMenu();
