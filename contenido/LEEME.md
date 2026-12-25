# Cómo se escribe un rosco

Un archivo por tema: `contenido/<id>.txt`. Se valida con `node herramientas/armar.mjs <id> --validar` y se arma sin `--validar`.

```
titulo: Animales
portada: León            (artículo de Wikipedia para la foto del menú)
== facil | Fácil
A|Mamífero|Armadillo||Tiene un caparazón duro hecho de placas.|Cuando se asusta, algunas especies... ¡se enrollan como una pelota!|¿Qué animal es?|es:Dasypodidae
Ñ|Ave|Ñandú||...
== medio | Medio
== dificil | Difícil
```

Columnas: `letra|tipo|respuesta|c|frase 1|frase 2|pregunta|wiki`

- **letra**: los tres niveles llevan las 27, en orden: A B C D E F G H I J K L M N Ñ O P Q R S T U V W X Y Z (Inglés: 26, sin Ñ).
- **tipo**: una a tres palabras que clasifican la respuesta (Personaje, Batalla, Órgano, País...). Se ve junto a la respuesta.
- **respuesta**: corta (máximo 28 caracteres), tal como se diría en voz alta. Empieza con la letra. Si no hay una buena, `c` = contiene la letra en cualquier parte. Usa "contiene" solo en letras difíciles (K, Ñ, W, X, Y, Z y alguna otra).
  Sin artículo inicial. Para personas, empieza por el nombre o el apellido con que se las conoce (Bolívar, Marie Curie).
- **frase 1**: dato que orienta. **frase 2**: el dato curioso o decisivo, con ritmo de presentador de concurso; puede llevar `...` y un remate entre `¡!`. **pregunta**: corta (¿Quién es?).
  Las tres juntas: entre 110 y 240 caracteres. Se leen en voz alta: nada de paréntesis, abreviaturas, símbolos ni números romanos (escribe "Luis catorce", "siglo quince"); los años, con cifras.
- **wiki**: artículo de Wikipedia que ilustra la respuesta, con prefijo de idioma: `es:Machu Picchu` o `en:Time-Turner`. Su foto principal debe mostrar la respuesta. Título exacto.

## Reglas de calidad

1. Cada dato es verdadero y comprobable. Si dudas de uno, cámbialo por otro del que estés seguro. Nada de mitos populares presentados como hechos.
2. Una sola respuesta correcta posible con esa letra. Si hay dos candidatas, añade un dato que descarte la otra.
3. La pista nunca contiene la respuesta ni una palabra de su misma raíz.
4. Ninguna respuesta se repite entre los tres niveles del mismo tema.
5. Español latino neutro, de tú; ortografía y tildes impecables, signos ¡! ¿? de apertura y cierre. Sin voseo.
6. Variedad: no más de dos pistas seguidas con la misma estructura ni la misma pregunta; reparte épocas, regiones, mujeres y hombres.
7. Apto para jugar en familia o en clase.
