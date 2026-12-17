# GRIT ZX — Estudio SWV (vertical streaming)
**17/12/2026 · Base V2.1 + SKW (rama experimental publicada)**

## Alcance
Estudio del TAP aportado localmente, 144.955 bytes, SHA-256
`8122284e646caed677b4a6acb8248c08b7dc211f6d4608d8f84cbe4779878c00`.
Se publica únicamente análisis funcional, direcciones y nuevas rutinas
genéricas propias; no se incluye cinta, ROM, arte, música, datos de
niveles, capturas ni desensamblado completo del programa de referencia.

15 bloques TAP; los 15 pasan checksum XOR. Dos BASIC (79/278 B);
bloques iniciales 49152, 15360 y 16384 B con flags 10/20/30h.
Cuatro parejas de cabecera personalizada de 6 B y datos de
15568/16224 B, flags 02/03/06/07h. No son cabeceras Spectrum estándar.
El cargador requiere interacción (arranque, cambio a la cara de datos y
parada de cinta); no confundir un timeout en una espera de botón con
una prueba de ejecución fallida. No se verificó la carga de todo el TAP:
sí la primera pareja de datos posterior al menú y el inicio de área 1.
En modelo 48K no se alcanzó el menú (se quedó en ROM); esta copia
depende de paginación 128K. No se afirma que exista soporte 48K del
original. Las nuevas primitivas propias sí son agnósticas al modelo.

## Reproducción privada
SkoolKit 10.2. Renombrar la copia personal del TAP a SWV.TAP.
```sh
python3 -m pip install -r requirements.txt
python3 -m pip install skoolkit==10.2
python3 grit.py verify
python3 research/swv/bench.py
mkdir -p /tmp/swv-study
tap2sna.py -c machine=128 -c timeout=900 --press 8:SPACE SWV.TAP /tmp/swv-study/sideb.z80
# Espera de "parar cinta y pulsar espacio" tras cargar bloques 8..11.
python3 research/swv/verify_original.py /tmp/swv-study/sideb.z80
python3 research/swv/profile_snapshot.py /tmp/swv-study/sideb.z80 1200 /tmp/swv-study/private.json
```
El cargador informa timeout PC=81F9h, espera de teclado, no una partida
completa. El rastreador pulsa SPACE en frames nominales 10..24
y vuelve a mantener SPACE/otras teclas desde 60. Entrada automatizada:
se observó área 1, vehículo, scroll, enemigos, impactos y pérdida de
vidas. No se probó una partida completa, 2P, todas las áreas o audio
audible. 1200 intervalos nominales de 70908 T, aproximadamente 24 s
en 128K. 8.139.020 instrucciones, 2814 pares banco/PC distintos.
Las instrucciones se agrupan por la página C000 cuando corresponde;
la región fija se marca -1. Se capturaron escrituras de memoria y
puertos. Sin contención de ULA, ni pruebas de hardware real.

## Diferencia clave respecto a SKW
SWV desplaza un escenario vertical con terreno complejo mediante un
anillo de líneas. La ventana física es 192x192 píxeles (24 bytes x
192 líneas). El HUD de 64 píxeles (8 columnas) queda fijo. El bitmap
de juego usa un tono común; atributos y HUD se administran aparte.
En lugar de mover todos los bytes del fondo, se actualizan un puntero
y una línea de tiles nueva. El resto del trabajo es dibujar entidades,
presentar y restaurar rectángulos.

### Memoria/gráficos (ejecución 128K)
- Código fijo en banco 2 (8000–BFFF), código paginado principal en
  banco 1, datos gráficos en bancos 0/3/4 y música en 7 según accesos
  observados; no se reconstruyó el inventario exacto de todos los bancos.
- Puntero de ventana B2C2, decrementado por 32 bytes por paso;
  contador B299 de 193 posiciones. Al concluir vuelve de 801C a 981C.
  El origen efectivo de la copia es puntero +8 en la primera fila.
- Dos zonas separadas 1820h (193*32=6176 bytes), límite B03F.
  Total 12352 bytes para dos planos/anillos de stride 32; la rutina
  de borrado lee del plano limpio asociado con wrap. No se afirma
  que sean dos copias permanentemente iguales: durante composición
  uno recibe los sprites; el fondo se restaura por rectángulos.
- Tabla de direcciones ULA en B7F5: 192 palabras, desde 4000,
  4100,... hasta 57E0. Se comprueba cada dirección en el ensayo aislado.
- Copia por presentación de 4608 bytes, sólo bitmap de juego,
  sin tocar los 8 bytes de HUD por fila ni los atributos.
- Escrituras 7FFD observadas: valores 0,1,3,4,7, todas con bit 3=0.
  Mapeo de recursos, no cambio de pantalla visible. Banco 5 visible.
  La nueva rutina GRIT sí admite destino oculto C000 cuando corresponde.

### Catálogo de rutinas
Direcciones runtime: indicar banco para direcciones C000+.
| Área | Dirección | Evidencia |
|---|---|---|
| Bucle principal | BC00–BC68 | 554 entradas en la ventana, orden lógico/renderizado/presentación/limpieza |
| Scroll/tiles | BC8A–BD67 | 746 entradas; 47 nuevas filas de tiles (cada 16 pasos), 12 índices, 32 B/tile de 16x16, escribe la línea de 24 B y copia al plano asociado. El formato completo/compresión de mapas no reconstruido. |
| Generación de tiles | BD23–BD64 | Tabla/puntero B2CA, 12 entradas; selección de tile por índice*32; actualización -12 en mapa. BD67 trata una ruta especial, 4 accesos; significado de todos los IDs pendiente. |
| Ventana circular | 1:C12C–C15E | 745 pasos, 3 wraps vistos. Verificación aislada de 390 pasos y 2 wraps. |
| Presentación | 1:C0D3–C12B | 555 llamadas; 192 filas, 24 LDI desenrolladas por línea, SP usado para leer direcciones; 106512 ejecuciones del primer LDI. Aislado y validado 192x24, 83115 T nominales incl. avance/retorno. |
| Máscaras | BDC9–BF1C | 2627 despachos con clipping vertical; AND/OR alternados, 3/4 bytes por fila, también OR sin máscara. 32 ensayos aislados de 4 bytes por línea en datos sintéticos. |
| Limpieza de actores | 1:C15F–C1FB | 553 entradas. Cola de regiones B5D5; plano original a +/-1820; restaura sólo rectángulos con wrap y bucle LDI. 32 ensayos sintéticos de 3/4 bytes de ancho. |
| Preshift | 74A2–75CD | Prepara gráficos por desplazamientos de 2/4 bits y pares máscara/tinta, escribe a banco seleccionado. No reutilizamos gráficos ni reconstruimos todo el formato. |
| Proyectiles | 1:C901–C94A / C959 / CE67 | Actualización con tablas de velocidad, posiciones y estado FF libre; XOR de dos bytes x cuatro filas, aplicado antes/después de presentar. 3006 llamadas de XOR. |
| Enemigos | 1:D4B6–D5B9 / D5BA / D60B | Director comparando tick de B214 con evento, 8 registros de 10 bytes en B21C/B21D; otro pool de 8 registros de 5 bytes B2F0 para actividades temporizadas. 21 rutas de asignación observadas; no equivale a 21 enemigos muertos. |
| Colisiones | 1:C9CA–CAE3 | 553 pasadas, rangos Y/X, flags y tipo de impacto; 290 accesos a CA82 tras solapamiento, 4 accesos a ruta CA D9 de invulnerabilidad/impacto. |
| Sonido | 1:F8A6–F9C6 | 554 actualizaciones: tres slots de 10 B, asignación de efectos, tono/envolvente temporal, volumen y ruido. 492 grupos de 4 escrituras AY de datos (1968), más 13 de inicialización. No se verificó audio audible. |
| IRQ | 5CAF / B0B0–B0D9 | IM2, I=B0, vector FF→B0B0 observado; 275 IRQ aceptadas, 64 ramas de música con guardado de página, bank7:EA06, restauración de página anterior. La tabla no es uniforme; no copiar esquema como IM2 robusto de GRIT. |
| Carga | AB9B–AC04 / 81F6–8208 | Prueba de RAM bancable, carga inicial y espera de teclado después de los dos bloques de área. Bloques posteriores y todas las áreas no verificados. |

## Aportaciones originales nuevas (no port)
### Búfer anular de filas compactas
`core/z80/ring/ring.asm` y `core/ring.py`.
- 24 bytes por línea, 193 filas, dos mitades: **9264 B**. Ventana
  contigua de 192 filas. Se escribe una sola fila nueva en ambas mitades.
- Se conserva una imagen *limpia*; para componer actores, usar otra
  superficie de 4608 B o restauración por franjas y rectángulos. La
  doble copia limpia por sí sola no mantiene un plano de actores.
- `grit_ring_prev24`: retrocede el puntero con wrap.
- `grit_ring_write24`: copia nueva fila en ambas posiciones.
- `grit_tileline16`: reunir los pares de bytes de 12 tiles mediante
  tabla de punteros ya preparada. El coste de crear tabla no está incluido.
- `grit_ring_present24`: presentación con filas seleccionadas, LDI
  desenrollado; base de destino arbitraria, no utiliza SP como lector
  de tablas. Variante LDIR de referencia.
- `grit_restore_rect24`: restauración de rectángulo de ancho 1..24
  y alto 1..192, stride 24. Caller valida y divide wrap si procede.
- Modelos host: ventana y espejo, tiles, unión de intervalos sucios
  por línea, clipping y restauración limpia. No duplican los perfiles
  por celdas que ya existen: son para scroll subcarácter vertical.

### Sonido: efectos simultáneos
`core/sfx_pool.py`: modelo host de tres canales independientes con
prioridad, expiración, arbitraje del ruido compartido y conservación de
registros de música no ocupados. Puede alimentar `ay_delta` de SKW;
no es driver nativo ni contiene efectos/melodías del original. En 48K
mantener beeper; no emitir AY si no hay hardware.

## Mediciones y decisiones
`benchmark.json`: 1206 casos ejecutados en código máquina con SkoolKit,
160 B de rutinas nativas (incluye baseline LDIR). También 600 avances
de anillo en test host y pruebas de clipping, tile gather, intervalos y
SFX. 50/50 suite completa (35 V2.1 +6 SKW +9 SWV). Escoria no importada
como en base. Tests banda oculta banco 7 confirman que el banco 5
no se modifica; modelo 48K usa RAM lineal y 4000.

| Operación | T nominales |
|---|---:|
| Paso de puntero normal / wrap | 68 / 62 |
| Dos copias de una fila nueva | 1074 |
| Paso + fila duplicada (normal) | 1142 |
| Mover 191 filas de 24 B con LDDR, modelo teórico, sólo movimiento | 96259 |
| Reunir 12 tiles (una scanline) | 1277 |
| Presentar 16 filas | 7493 vs 9333 LDIR |
| Presentar 64 filas | 29957 vs 37317 LDIR |
| Presentar 128 filas | 59909 vs 74629 LDIR |
| Presentar 192 filas | 89861 vs 111941 LDIR |
| Restaurar 4 bytes x 8 filas | 1844 |
| Restaurar 4 bytes x 16 filas | 3788 |

La actualización del anillo no es una simulación de cuadro entero.
Comparar 1142 con 96259 sólo cuantifica la diferencia conceptual
de mover físicamente una ventana vs avanzar puntero + escribir fila,
sin incluir generación, composición, presentación, memoria o
contención. La copia de 192 filas nueva es ~19,7% más barata que el
LDIR equivalente, pero ~8,1% más lenta que la rutina original
(83115 T), que captura la pila. Aun así supera un cuadro 48/128K
nominal; usar franjas, división temporal o buffer oculto; no prometer
50 fps. No hay medición física o con contención.
En 48K, 9264 B + hasta 4608 B de plano de actores + tablas requiere
presupuesto previo; opción de ventana pequeña o ring de una sola
copia con dos segmentos. No sustituir automáticamente el scroll de
8px estable. En 128K conservar API shadow/IM2 de GRIT, código fijo
y recursos bancables.

## Estado
Rama experimental acumulativa sobre SKW, no merge de main,
no release, no demo ni copia de juegos. Integrar primero en un
shoot'em up vertical propio (Neptuno/Halcones o futuro proyecto),
validando contención, frame pacing, sprites cruzando el wrap y audio
con juego completo. Después evaluar graduar las rutinas a estable.
