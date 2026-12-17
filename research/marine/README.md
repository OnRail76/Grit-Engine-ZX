# GRIT ZX — Marine: motor lateral por bandas y geometría compacta
**17/12/2026 · Investigación acumulativa sobre SKW y SWV · no modifica V2.1 estable.**

## Alcance y reproducción
Se estudió exclusivamente la copia TAP aportada. Se publica análisis funcional,
direcciones, resultados numéricos y código GRIT original; no TAP, ROM, imagen,
audio, datos de niveles, clave ni desensamblado completo. Los ficheros privados
se denominan Marine1.tap y Marine2.tap. SkoolKit 10.2, emulación sin contención.
Cada cara contiene 1.596 bloques, cero errores XOR; 1.592 registros de 36 bytes
(flag + 32 bytes de datos + ID de 16 bits + checksum). Tres intervalos de IDs:
216, 1.184 y 192 registros; los primeros 216 registros de ambas caras son
idénticos, 6.912 bytes de carga útil (tamaño SCR). No son 1.592 cabeceras ROM.
La semántica de todos los bloques y su ubicación final no se reconstruyó.
La cara 1 incluye cargador CODE de 2.048 B a F800h; la cara 2, 5.120 B a EC00h.
El límite inicial de 900 s simulados sólo alcanzó ~17% de la cinta: aumentarlo
a 7.500 permitió llegar al final auténtico de ambas cintas. En 48K y 128K la
cara 1 llega al menú y permite jugar. Cara 2, en 48K, llega a la petición de
parar cinta y pulsar tecla; con entrada 1 alcanza petición de clave. No se
ha validado la clave ni el juego de cara 2, ni la carga de cara 2 en 128K.

```sh
python3 -m pip install -r requirements.txt
python3 -m pip install skoolkit==10.2
python3 research/marine/tape_audit.py Marine1.tap Marine2.tap
mkdir -p /tmp/marine
tap2sna.py -c machine=48 -c timeout=7500 Marine1.tap /tmp/marine/c1_48.z80
tap2sna.py -c machine=128 -c timeout=7500 Marine1.tap /tmp/marine/c1_128.z80
tap2sna.py -c machine=48 -c timeout=7500 Marine2.tap /tmp/marine/c2_48.z80
trace.py -M 7000000 /tmp/marine/c1_48.z80 /tmp/marine/menu48.z80
trace.py -M 7000000 /tmp/marine/c1_128.z80 /tmp/marine/menu128.z80
python3 research/marine/profile_snapshot.py /tmp/marine/menu48.z80 600
python3 research/marine/profile_snapshot.py /tmp/marine/menu128.z80 600
python3 research/marine/verify_original.py /tmp/marine/menu48.z80
python3 research/marine/bench.py
python3 grit.py verify
```

Entradas automatizadas: tecla 1 al inicio, liberación, P y SPACE se mantienen
desde intervalo 65. Capturas privadas muestran juego lateral, personaje,
enemigos, cambio de fondo, proyectiles y explosiones. No se pretende haber
completado la primera fase, todas las animaciones, teclas redefinidas, modo
2P, boss, finales o audio audible. Los contadores son pasos del simulador
(incluyen HALT/iteraciones de instrucciones repetidas), no instrucciones
retiradas de hardware. Las dos ejecuciones usan la duración real de frame
de cada modelo.

| Métrica | 48K | 128K |
|---|---:|---:|
| Intervalos | 600 | 600 |
| T nominales | 41932803 | 42544808 |
| Pasos Z80 | 4422163 | 4537452 |
| PCs distintos | 3113 | 3289 |
| IRQ aceptadas | 516 | 518 |
| Llamadas lógica 9FE1 | 83 | 81 |
| Scroll grueso BA50 | 69 | 69 |
| Presentación BC7C | 84 | 82 |
| Consultas geometría BE75 | 1107 | 607 |
| Colisión actor ABF2 | 76 | 59 |

Los datos se pueden reproducir con las herramientas del estudio. Los puntos
de entrada y operaciones fueron identificados con desensamblado Z80 local y
trazas de ejecución. No se afirma que cada llamada corresponda a un enemigo
muerto o que todos los PC representen funciones distintas.

## Arquitectura: tres niveles de terreno, atributos y pantalla
- 5C00–5FFF: rejilla de IDs, 32 filas de 32 bytes; 6000–63FF: rejilla
  de subcomponentes, 16 filas de 64 bytes. BA50 desplaza 2.048 bytes
  contiguos con 32 LDI desenrolladas por grupo; repone última columna de
  ambas rejillas. Se observa avance en unidades de celda de render, no un
  scroll de framebuffer bit a bit. B06F es origen horizontal de 11 bits
  (vuelta en 2.048 unidades); B071 desplazamiento vertical de la ventana.
- BB2C transforma rejillas en bandas de celdas, no en un SCR completo.
  Cada banda 288 B = 8×32 bytes de bitmap + 32 bytes de atributos.
  16 bandas ocupan EE00–FFFF (4.608 B) y se corresponden con la parte
  superior de 256×128 píxeles. La parte inferior de 64 px queda estable
  durante la presentación verificada. El texto y actores se componen
  antes de transferir. Los atributos contienen el color real ULA, no
  color por píxel.
- Si ID de capa principal no es cero, toma un registro de 9 bytes; si es
  cero, consulta dos IDs de la segunda rejilla. Si ambos son cero, escribe
  atributo cero y evita las ocho escrituras de pixel; esto depende de
  atributos negros y no garantiza que el bitmap quede borrado. Si hay
  subcomponentes, combina sus píxeles mediante selector F0h y elige
  atributo no nulo. Con un solo atributo por celda, no puede conservar
  simultáneamente dos pares independientes de ink/paper.
- BC7C–BD52 copia las 144 líneas de 32 B (128 bitmap y 16 atributos);
  la tabla BD55 contiene destinos intercalados ULA. Usa SP como cursor
  de tabla, desenrollado de 32 LDI y restaura SP por código automodificado.
  El coste medido es 75.718 T nominales, antes de añadir lógica/composición.
  La entrada se produce tras espera/sincronización BC54, no como render
  completo a 50 Hz. Se ha medido la rutina, no un FPS de hardware.

## Catálogo de funciones observadas
| Área | Dirección | Evidencia |
|---|---|---|
| Bucle | 9FE1–9FFF | Director, entrada, actualización, colisiones, scroll, composición, actores, HUD y espera |
| Cámara/scroll | B998–B9E1, BA50–BB2B | Comparación de coordenada objetivo y actual, desplazamiento de rejillas, reponer columna, wrap |
| Mapas | BA9C–BB2B, D100/D000 | Índice dividido por cuatro, tablas compactas, columna de componentes y tiles; no decodificado todo el formato de niveles |
| Capa directa | BB77–BBB3 | 14.651 escrituras iniciales de celda en 48K; registro 9 B |
| Capa compuesta | BBC6–BC51 | 6.795 pasos por primer byte en 48K; selección de mitades y atributo |
| Sprites compuestos | B2B8–B395 | Lista de piezas de 5 B, final FF, offsets relativos, ancho/alto empaquetados; recursión para grupos, ruta espejo. 1.261 despachos B396 y 24 B3C4 en 48K |
| Clipping/despacho | B396–B445 | Recorte en 32 columnas y 17 filas de margen, ajuste de origen/alto, salto indirecto a variantes. No se verificaron todas las combinaciones de espejo y máscara |
| Máscaras | B446 y tablas de variantes | Despacho por ancho, rutinas de mezcla/copias y clipping. Mezcla de capas verificada aparte; formato completo de máscaras de actor no reconstruido |
| Geometría | BE75–BEC8 | X modular, índice de mapa, cuatro nibbles de dos bytes, expansión a cuatro niveles. La altura/semántica exacta de cada ID no se asignó a todo el nivel |
| Movimiento | AD0E–ADAA, ADB1–AE30 | Pasos por posición, prueba de geometría, diferencias de altura, comandos/rutas de movimiento; ruta de corrección de altura observada |
| Director | AA5B–AB42 | Registros de 11 B terminados por FFFF, rango horizontal y tiempo/condición; asignador AC61. No se publican patrones de oleadas |
| Actores | AB47–AB7B | 20 slots de 25 B, FF libre; actualización con puntero de rutina; AC2C inicializa pool |
| Colisiones | AB7C–AC2B | Parejas 10×10, filtros de estado/tipo, comparación de extensiones X/Y, X circular; 76 consultas ABF2 48K |
| Texto/HUD | A61E–A69C | Texto por registros, caracteres ROM trasladados a formato de banda |
| IM2 | C1C1–C1F9 | I=C0, bus FF -> C1C1, preserva AF/BC/DE/HL/IX/IY; tick B078, audio. Presentación salta también a C1C1 (84/82 veces): IRQ físicas simuladas + salto explícito = 600 actualizaciones |
| Beeper | A6AC–A74x | 16 punteros de efectos, arbitraje de un efecto por pasada, períodos y deltas; 1.280 OUT con byte bajo FE en 48K. No se copiaron melodías ni datos |
| AY 128K | AFA2–B00B, página 1:D302–D327 | Selección 7FFD=11h, restauración 10h; 664 pares paginación, 8.400 selecciones y 8.400 datos AY (FFFD/BEFD). El bit de pantalla no cambia; no es doble pantalla |
| Carga | cara 1 F800, cara 2 EC00 | Ambas cintas completas en 48K; cara 1 también en 128K. Cara 2 espera clave; no se ha eludido |

## Ensayos aislados del código de referencia
251 comprobaciones con datos sintéticos, modelo 48K. No se ha modificado la
cinta. Se cargan snapshots privados sólo en memoria. 48 mezclas de 8 filas,
4 presentaciones de 16 bandas con guardas completas de pantalla y SP,
64 consultas de geometría, 7 desplazamientos (incluido wrap), 128 parejas
de límites con posiciones normales y próximas a la costura horizontal.
T nominales: mezcla 448 (sin atributos), presentación 75718, geometría
302–327, avance grueso 37155, solapamiento 144–267.

## Implementaciones GRIT originales
- `core/marine.py`: compositor de 32 celdas a banda; tabla ULA con atributos;
  presentación parcial de bandas; anillo horizontal de columnas,
  perfiles de altura de 2 bytes/16×8 px y caída con detección continua de
  cruce de suelo; AABB circular. El perfil propio **no es** el formato de
  Marine. No proporciona todavía motor de saltos, paredes o trayectoria
  completa. El AABB y la caída son referencias host (no Z80).
- `core/z80/marine/bands.asm`: copia y mezcla de celda (atributo explícito),
  presentación de bandas con tabla externa, consulta de altura de
  4 subcolumnas y escritura de columna circular. Código nativo común a
  48K/128K, 262 B incluyendo la variante de referencia. Sin SMC,
  sin SP como puntero de datos, ni cambios DI/EI, ni paginación interna.
  El IRQ del juego consumidor debe preservar los registros utilizados.
  El destino oculto C000 requiere banco 7 ya seleccionado por el caller.
- `research/marine/bench.py`: 1.826 llamadas nativas verificadas,
  pruebas de máscara exhaustivas de 0–255 en ambos modelos, canaries,
  desplazamientos con wrap y pantalla oculta sin tocar banco 5.
  `tests/test_marine.py`: 9 tests host; regresión global 59/59,
  verificación de TAPs existentes; Escoria upstream no importado y
  explícitamente omitido. No se ha creado ninguna demo ni release nueva.
- Bench de presentación: 16 bandas **86.453 T** frente a 108.773 T
  del LDIR con la misma ABI (20,5% menos). El original 75.718 T es más
  rápido, pero secuestra SP y usa SMC; no prometemos superarlo en copia
  completa. 4 bandas 21.617 T; recomendable dirty bands.
- Copia celda 292 T; mezcla con atributo 465 T; altura 64–76 T.
- Avance circular capa 32×32 = 1.825 T; capa 64×16 = 913 T; total 2.738 T
  para insertar ambas columnas vs. 37.155 T de movimiento + reposición
  originales. **No son trabajos equivalentes:** el anillo elimina el
  movimiento de IDs, pero requiere resolver wrap durante composición y
  no incluye obtener la columna del mapa, ni pintado. No sumar esta
  mejora al render total sin integrar y medir.

## Comparación y aplicación a GRIT
| Técnica | Ya presente | Marine añade |
|---|---|---|
| Scroll | SKW scanline horizontal; SWV anillo vertical de filas | Anillo de columnas de IDs; terreno y fondo separados, no mover 2 KB |
| Pintado | SKW/SWV 28/24 bytes por línea, sprites máscara/tinta | Banda 32 bytes + atributo, selección de subceldas, actualización por bandas |
| Plataformas | ENCOFREITOR rejilla, parches RLE, rutas/lifts | Perfil granular 4 alturas/16 px, cruce de suelo y bounds en costura |
| Actores | pools y máscaras previos | Patrón de piezas con recursión y espejo documentado, no nuevo renderer de sprites compuesto |
| Sonido | SKW AY delta; SWV pool AY | Separar actualización barata de música 128K y efectos 48K; no añadir otro mixer sin medir |
| IRQ | gestores GRIT existentes | Contador y reloj común; evitar copiar secuestro de SP, SMC y salto a ISR |

Orden aconsejado: (1) integrar anillo con consumidor de celdas, medir
coste de wrap y de composición; (2) dirty bands y preservación HUD;
(3) terreno independiente, pendientes y bordes, validar en un juego propio;
(4) sprites compuestos y director de eventos sólo tras pruebas de recorte;
(5) perfilar sonido con contención ULA y grabación audible. No convertir
las cifras aisladas en FPS ni comprometer 48K con un búfer adicional sin
presupuesto. Prioridad: juego propio de acción lateral con scroll, no
nueva demo técnica. Para pasar a estable falta integración real, QA de
jugabilidad, hardware o emulador con contención y revisión de memoria.
