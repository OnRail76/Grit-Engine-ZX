# GRIT ZX — Estudio de técnicas SKW (rama experimental)
**17/12/2026 · Base V2.1 / e920ca5347f9adc4ee7422125773ca04a4aae99a**

## Alcance y reproducibilidad
Se analizó el TAP aportado (44.612 bytes, SHA-256
`4838b729e0c8559d7de572af13e257fa39c2de2e8da8af7041ed418590660688`).
No se incluye el TAP, la ROM, gráficos, sonido, mapas, ni el desensamblado
completo del juego en el repositorio. Sólo descripción funcional, direcciones,
mediciones y nuevas implementaciones genéricas propias. El rastreador genera
un informe privado local del binario que aporte el usuario.

```sh
python3 -m pip install -r requirements.txt
python3 -m pip install skoolkit==10.2
python3 grit.py verify
python3 research/skw/bench.py
# Con la copia local del juego (no se sube a Git):
mkdir -p /tmp/skw-study
tap2sna.py --start 62548 -c machine=48 SKW.TAP /tmp/skw-study/entry.z80
trace.py -M 7000000 /tmp/skw-study/entry.z80 /tmp/skw-study/menu.z80
python3 research/skw/verify_original.py /tmp/skw-study/menu.z80
python3 research/skw/profile_snapshot.py /tmp/skw-study/menu.z80 1200 /tmp/skw-study/private48.json
tap2sna.py --start 62548 -c machine=128 SKW.TAP /tmp/skw-study/entry128.z80
trace.py -M 7000000 /tmp/skw-study/entry128.z80 /tmp/skw-study/boot128.z80
trace.py -M 70000000 /tmp/skw-study/boot128.z80 /tmp/skw-study/menu128.z80
python3 research/skw/profile_snapshot.py /tmp/skw-study/menu128.z80 1200 /tmp/skw-study/private128.json
```

SkoolKit 10.2: cargador BASIC simulado y ejecución Z80 con ROM,
puertos y modelo de bancos 128K. Se selecciona 3/0 y se mantiene espacio
a partir del tramo 65 de la secuencia de entradas (activa disparos); dos
ventanas de ~83,8656 millones de T-states cada una, ≈24 s nominales en 48K
y ≈23,6 s en 128K. Se registran accesos de escritura por PC y región;
los conteos de instrucciones incluyen repeticiones LDIR y HALT.
La clasificación de región del perfil es orientativa; las direcciones
de los ensayos aislados son exactas. No se conectó salida de audio
real ni se midió contención ULA; tiempos nominales sin contención.
No se realizaron pruebas físicas ni recorrido completo del juego.

## Carga y memoria
- Tres parejas cabecera/datos: BASIC 69 B; pantalla 6912 B, cabecera
  indica C000 pero BASIC solicita SCREEN$ y el cargador simulado la
  coloca en 4000; bloque de 37556 B en 61B2–F465.
- USR 62548 = F454; copia inicial de 6144 B a 4000 y salto a DC28.
  La imagen ejecutada se transforma/reloca y numerosas posiciones
  del bloque crudo se convierten en código/datos distintos. No tratar
  un barrido de bytes del TAP como desensamblado lineal fiable.
- Runtime: bitmap auxiliar de 4096 B en 8000–8FFF, 32 bytes por
  scanline; área superior 8000–8DFF (112 filas), franja 8E00–8FFF
  (16 filas), patrón repetido en 9300/9320. La presentación usa tabla
  de pares de direcciones a partir de A03E; 128 filas, 28 bytes por fila.
- La primera fila destino empieza en 4081 (y=32, x=8); la última
  en 5761 (y=159, x=8). HUD, bordes y atributos no se copian en esa
  rutina. El render principal observado no depende de la pantalla
  secundaria 128K: acceso a 4000 en ambos modelos.
- En la ventana de juego no se observó escritura 7FFD entre los
  puertos registrados; no generalizar a toda la inicialización.
- No se ha reconstruido la totalidad de la memoria ni formatos
  gráficos/argumento del juego; los rangos inferidos no son un mapa
  de datos completo.

## Catálogo de rutinas verificadas
Direcciones en hexadecimal **después de la carga**, no offsets del TAP.
| Área | Dirección | Evidencia y algoritmo |
|---|---|---|
| Juego | 9421–9483 | Ciclo con entradas, lógica, colisiones, pintado, copia, limpieza y director. 311 entradas en 48K; 307 en 128K. |
| Presentación | A25E–A2AB | Guarda SP, usa SP como lector de pares destino/origen, 27 LDI + último byte explícito por fila; 128 filas x 28. Verificada con datos sintéticos, 61.006 T nominales. |
| Limpieza | 9784–97DC | Bucle de PUSH desenrollados; 56 grupos de 64 bytes; 3584 bytes superiores del búfer. SP real guardado, DI/EI. Escrituras verificadas durante juego, no ensayo aislado de todas las ramas. |
| Suelo repetitivo | 96DB–972C / 973B–974A | Rellena franja por repetición de palabras; rotación circular 16 bits en 16 filas (dos llamadas), prueba aislada 512 palabras sintéticas. |
| Estrellas | 785B–78A3 | 20 pares de posición; tabla de máscaras de bit, OR en dos posiciones, decremento X condicionado. Pasadas observadas. No es un scroll de mapa completo. |
| Sprite fase | A2AC y A3A3 | x & 7, ruta alineada y rutas de desplazamiento; empaqueta máscara/ink en scratch, instrucciones RRD para fase de nibble. 2.533 despachos 48K. No se ensayaron todas las dimensiones/fases originales. |
| Máscara | A9C0–AA09 | 24 filas x 3 bytes, máscara AND y tinta OR en planos separados; stride destino 32. SP reutilizado como constante de avance IX=3. 32 ensayos sintéticos de 72 bytes. |
| Objetos | C1F8–C2BC | 16 registros de 39 bytes desde BF60; flag de actividad, lógica y dibujo, componentes asociados. |
| IA | C2C3–C2E5 | 31 banderas/comandos por objeto, tabla de saltos DDA2; destinos vistos en ejecución. No se reconstruyó cada comportamiento. |
| Colisiones | B657–B887 | 21 entradas de 4 bytes desde E604 vs 16 objetos; actividad, diferencia absoluta X/Y y umbrales, respuesta de daño/desactivación. 59 entradas en ruta aceptada 48K, 58 en 128K. No implica 59 enemigos muertos. |
| Director | 5F66–5F90 | Contador periódico, índice y tabla de punteros, despacho de oleadas; 8 saltos reales en ambos modelos. No se localizó un formato universal de mapas tileados; no se afirma que exista. |
| Sonido | 8065–8073 / FC0E–FC1A | Escrituras AY FFFD/BFFD observadas (109 + 2251 datos en 48K, 107 + 2255 en 128K). En 48K sin AY físico no son audibles; no se verificó un fallback beeper de juego, ni se reconstruyeron melodías. |
| IRQ | 5B00 / 9D63–9DC8 | IM2, I=FE, trampoline FDFD; ISR preserva AF/BC/DE/HL/IX/IY y actualiza contadores/sonido. 604/606 entradas observadas; no se supone 50 Hz efectivos cuando DI prolongado bloquea IRQ. |

Desensamblado derivado del flujo ejecutado; los apartados de mapas,
música/PCM, todas las IA, posibles rutas alternativas y arte comprimido
quedan pendientes. Los bloques de patrón repetitivo sí se aislaron.
La traza no demuestra una técnica de scroll continuo de todo un escenario
complejo. No se distribuye ningún contenido de la obra de referencia.

## Comparativa con GRIT V2.1
| Ya existente | Ampliación nueva | Decisión |
|---|---|---|
| arena/scroll: desplazamiento vertical de 8 px; mapas/tiles | 1/2/4/8 px por scanline, rotación 16 px y preparación de fases | incorporar de forma opcional, zonas estrechas / bandas |
| arena/sprites: celdas AND/OR; circus/preshift: XOR de 8 fases; zx128/span_sprite: AND/OR por tramo | máscara plana alternativa, prueba comparativa | conservar interleaved como valor por defecto (más rápido) |
| arena: dirty flags y shadow RAM; zx128/shadow: pantalla oculta banco 5/7 | copia de filas seleccionadas, sin reusar SP | usar sólo en franjas, no pantalla completa en cada tick |
| arena/actors, ZX128 wave y combat | director temporizado acotado y AABB con coordenadas signed (modelo host) | adaptar al pool existente, no reemplazar |
| zx128/ay11: 11 registros; circus beeper | salida AY por pares sólo cuando cambian; retrigger explícito R13 | 128K opcional, mantener beeper para 48K |
| halcones/irq_im2 | nada nuevo necesario en IM2 | no tocar el controlador estable |

## Código propio y medidas
- `core/z80/stream/scanline.asm`: shifts, rotación de patrón, present28,
  máscara de planos. `ay_delta.asm`: salida AY dispersa.
- `core/stream.py`: direcciones ULA, tabla de filas, referencia de fases,
  hitbox y director temporizado, diferencias AY. Validación de entradas.
- `tests/test_stream.py`: seis pruebas en la suite normal. 35/35 base;
  41/41 final. La referencia Escoria no está importada; se omite como antes.
- `bench.py`: 1349 ejecuciones aisladas de Z80, 320 casos de fase host y
  otras comprobaciones. 179 bytes de nuevas rutinas incluyendo referencia LDIR;
  191 bytes en montaje del banco al añadir máscara existente V2.1.
- 48K y 128K: misma rutina de presentación, destino 4000 o C000 con
  banco 7 mapeado. Se verificó que el banco 5 no cambia en la prueba
  oculta. La rutina no hace paging.
- T-states sin contención, incluye RET, no costes de preparar tablas/filas
  o pintar actores:
| Operación | T |
|---|---:|
| Shift 1 px, 28 bytes | 961 |
| Shift 2 px, 28 bytes | 2004 |
| Shift 4 px, 28 bytes | 1041 |
| Shift 8 px, 28 bytes | 1045 |
| Rotación 16 filas x 16 px | 1253 |
| Present 16 filas x 28 | 8517 vs 10677 LDIR |
| Present 64 filas | 34053 vs 42693 |
| Present 128 filas | 68101 vs 85381 |
| Máscara 28 bytes, plana | 2105 vs 1881 (interleaved V2.1) |
| AY dos pares | 185 |
| AY once pares | 905 |
La copia nueva reduce ~20,2% frente al LDIR equivalente pero es ~11,6%
más lenta que el original del juego (61006 T). A cambio no captura la
pila y permite interrupciones si el ISR respeta registros. Además exige
fuente empaquetada; preparar una nueva fuente cuesta tiempo y RAM.
En 48K, 128 filas consume ~97,4% de un frame nominal de 69888 T;
16 filas consumen 12,2%. En 128K también hay que considerar contención.
No prometer 50 fps. La variante de máscara plana es **más lenta** que
la V2.1, conservar sólo si el formato facilita precálculo.
El shift 4 usa RLD, mucho más eficiente que repetir cuatro shifts de 1;
2 px no es el caso más barato. Para un scroll ancho, precalcular fases
o desplazar únicamente regiones necesarias. Un caché de 4 fases x 28
bytes x 16 filas = 1792 B; no generar todo el mapa de una vez.

## Política de integración
Rama experimental, sin tag/release y sin cambios a `main`, VERSION,
juegos existentes ni demos. Para 48K usar buffer con clipping y
tabla de filas sucias; para 128K mantener la API shadow de GRIT,
banco fijo para rutinas, ISR y pila; el caller elige destino oculto.
No copiar técnicas de SP/DI prolongado por defecto. El siguiente paso
es integrar en un juego propio horizontal (Escoria Sideral o un proyecto
nuevo), medir contención, parpadeo, vídeo/sonido y saturación de actores
con emulación de máquina completa, y sólo después consolidar versión.
