// Cada temática: su menú, su pantalla de juego y, si hace falta, dónde va cada letra.
// Clases: q = solo durante la pregunta, r = solo con la respuesta.
const campo = (k, t, c = '') => `<fieldset class="c-${k} ${c}"><legend>${t}</legend><div data-${k}></div></fieldset>`;
const SALIR = '<button type="button" data-a="salir" class="salir">Salir</button>';
const FOTO = '<img data-foto class="r foto" alt="">';
const BOTONES = '<div class="botones" data-botones></div>';
const TUERCA = `<button type="button" class="tuerca" data-ajustes aria-label="Ajustes" title="Ajustes"><svg viewBox="0 0 24 24" aria-hidden="true"><g fill="none" stroke="currentColor"><circle cx="12" cy="12" r="5.200" stroke-width="3.600"/><path stroke-width="3.800" d="M12 1.500v4M12 18.500v4M1.500 12h4M18.500 12h4M4.600 4.600l2.800 2.800M16.600 16.600l2.800 2.800M4.600 19.400l2.800-2.800M16.600 7.400l2.800-2.800"/></g></svg></button>
  <dialog class="ajustes" aria-labelledby="t-ajustes"><h2 id="t-ajustes">Ajustes</h2>${campo('temas', 'Temática')}${campo('opciones', 'Ayudas')}<button type="button" class="uno" data-cerrar>Listo</button></dialog>`;

tema('tv', {
  nombre: 'Plató de TV',
  menu: `<div class="focos"></div><h1>El rosco</h1><div class="elegir">${campo('roscos', 'Elige tu rosco')}<div class="elegido" data-elegido aria-hidden="true"></div></div>
    <div class="atril">${campo('niveles', 'Nivel')}${campo('tiempos', 'Segundos por letra')}<button class="uno">Empezar</button></div>`,
  juego: `<div class="focos"></div>${SALIR}
    <div class="puntaje bien"><span data-ok></span><small>aciertos</small></div><div class="puntaje fallo"><span data-mal></span><small>errores</small></div>
    <div class="aro"><div data-letras></div><div class="pantalla"><div class="num q" data-centro></div>${FOTO}<div class="num r debajo" data-letra></div></div></div>
    <div class="zocalo"><div class="q"><strong data-estado></strong><p data-pista></p></div><h2 class="r" data-resp></h2>${BOTONES}</div>`,
});

tema('mesa', {
  nombre: 'Juego de mesa',
  menu: `<div class="caja"><h1>Rosco</h1><p>De la A a la Z, una casilla a la vez</p></div><div class="tapete">${campo('roscos', 'Elige el tablero')}${campo('niveles', 'Nivel')}${campo('tiempos', 'Segundos por casilla')}<button class="uno">Mover la ficha</button></div>`,
  juego: `<div class="tablero"><div class="casillas" data-letras></div><div class="medio">
      <div class="q reloj"><span data-centro></span></div><p class="q pista" data-pista></p>${FOTO}<h2 class="r" data-resp></h2>${BOTONES}
      <p class="cuenta"><b class="si" data-ok></b><b class="no" data-mal></b>${SALIR}</p></div></div>`,
  // 28 casillas de borde: 27 letras y la meta. Escritorio 10 × 6, celular 6 × 10.
  letra: (k) => {
    const pos = (c, f) => (k < c ? [k + 1, 1] : k < c + f - 1 ? [c, k - c + 2] : k < 2 * c + f - 2 ? [2 * c + f - 2 - k, f] : [1, 2 * c + 2 * f - 3 - k]);
    const [x, y] = pos(10, 6), [mx, my] = pos(6, 10);
    return `--x:${x};--y:${y};--mx:${mx};--my:${my}`;
  },
});

tema('retro', {
  nombre: 'Videojuego',
  menu: `<h1>ROSCO</h1><div class="elegir">${campo('roscos', 'Elige tu mundo')}</div><div class="ops">${campo('niveles', 'Dificultad')}${campo('tiempos', 'Tiempo')}</div><button class="uno">Jugar</button>`,
  juego: `<header><span class="si">Bien <b data-ok></b></span><div class="vida"><i></i></div><span class="no">Mal <b data-mal></b></span></header>
    <div class="arena"><div class="bloques" data-letras></div><div class="jefe"><span class="q" data-centro></span>${FOTO}</div></div>
    <div class="dialogo"><p class="q" data-pista></p><h2 class="r" data-resp></h2>${BOTONES}</div>${SALIR}`,
});
