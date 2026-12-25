# Fortaleza — Diferencias con el juego original

El mundo `fortaleza/` se generó desde `FORT1.PAS` y `FORT2.PAS`.
`fortaleza/tests/test_fidelity.py` lee esos fuentes y comprueba pieza a pieza que
habitaciones, textos, pesos, pasajes, contraseñas, talismanes, criaturas, armas,
cosas ocultas, pantallas y metas coinciden. Aquí solo está lo que **no** es igual.

## La tabla `key` de FORT1

Los textos secretos de la Parte I están cifrados (byte − 20) en `key[1..47]`.
`key[16]` ocupa dos líneas del fuente: contar líneas en vez de cadenas desplaza
todos los índices siguientes. Con el índice correcto no hay «bugs de índices» en
el original: la puerta de cristal es «Agua», la triangular «Rumpelstinskin», los
pulmones mueren con la Espada, el estómago con el Látigo y el corazón con la Daga.

## Diferencias

1. **Una sola aventura.** El original son dos programas; aquí, al ganar la Parte I
   empieza la II. No se conserva nada de una a otra, como en el original.
2. **Cruzar con palabras.** En el original, `ir X con <contraseña correcta>` dice que
   X no existe, pero la abre sin avisar. Aquí dice lo mismo y no la abre: es un
   límite del motor, donde una regla no puede abrir un pasaje.
3. **Puertas que se cierran solas.** En el original, `ir puerta` prueba también lo primero
   que encaje del otro lado; si era una puerta con contraseña ya abierta, la cierra. Aquí
   no se cierra ninguna. Salió una vez en 86.000 órdenes al azar.
4. **Partidas.** `salvar` guarda la partida, no el rastro de comandos, y `ejecutar` la
   carga; no se pregunta por el rastro al terminar. Se añaden `guardar`,
   `cargar` y `partidas`; `deshacer` está apagado (`undo_levels: 0`).
5. **Pantalla.** Sin colores, sonidos ni menú inicial; las líneas las parte la terminal.
   `consejos` muestra la pantalla de consejos del menú.

## Cómo se comprueba

**Contra el programa de 1995.** `fortaleza/tests/original.py` compila con Free Pascal
`FORT1.PAS` y `FORT2.PAS` con sus reglas, su vocabulario y sus textos sin tocar; solo
se sustituye la máquina (pantalla, teclado, sonido y menú: `fortaleza/tests/pascal/`).
`test_original.py` da al programa y a nuestro mundo las mismas órdenes, y las
respuestas han de ser las mismas: las dos soluciones completas y paseos al azar desde
cualquier punto de ellas, con órdenes sensatas y disparatadas, hasta morir. Se
instala con `dnf install fpc` o `apt install fpc`; sin él, esa prueba se salta.

No se comparan dos cosas que acaban con el propio original: una frase de más de diez
palabras se sale de la tabla de `EQSTRING.PAS`, y una comilla sin cerrar deja a
`LEXIC.PAS` dando vueltas. `FORT2.PAS` usa además el juego una línea antes de crearlo;
en DOS no se notaba, y esa línea (el historial del teclado) se quita al compilar.

**Contra una traducción.** `fortaleza/tests/game.py` es una traducción de las reglas de `CASTLES.PAS`,
`EQSTRING.PAS` y `VOCABL.PAS`. `fortaleza/tests/test_side_by_side.py` da a esas reglas
y a nuestro motor los mismos comandos y exige las mismas palabras: las dos
soluciones completas, mirando, listando y midiendo el avance a cada paso, y paseos
al azar por las dos partes.

## Rarezas del original que se conservan

- `porciento` puede pasar de 100 en la Parte I: divide entre 32 aunque hay 50 lugares.
- Al abrir con el nombre a medias (`abrir puerta`), del otro lado se abre lo primero que
  encaje con lo escrito: puede ser otra puerta, y la de vuelta seguir cerrada.
- `inventario` y `porciento` no miran lo que se escriba detrás.
- `los bajos de las cataratas` (Parte II, 30) no tiene entradas ni salidas.
- El túnel del páramo (Parte I, 24) pide un talismán que no existe: siempre mata.
- El ébano y la tercera muralla (Parte II) no se rompen con nada.
- Soltar el pañuelo en la cocina mata, también con «dejar todo».
- Un regalo equivocado se pierde, y ofende a quien ya estaba contento.
