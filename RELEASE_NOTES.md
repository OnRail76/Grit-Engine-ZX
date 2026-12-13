# GRIT ENGINE ZX V2.1 — 48K / 128K / +3

Tony C. Ware · 2026. Ampliación acumulativa del motor V2.0.

## ENCOFREITOR — perfil 07
- Terreno dinámico 32×24, parches de celdas y tramos, deduplicación, RLE, diccionario gráfico con atributos, dibujo diferencial.
- Modelos de ascensor, salto/caída, recogida persistente, entradas contextuales, aparición segura, apilamiento y puntuación.
- Decodificadores Z80, búsqueda de rutas y adaptador de pruebas del juego original.

## Circus Tony — perfil 08
- Rutinas Z80 originales de celdas, predesplazamiento, XOR, ranking, beeper y detección Kempston.
- Ensamblador Python original, modelos de presupuesto de peligro, runner, rachas y proyectiles de jefes grandes.
- Compilación y comprobación estructural TAP/SNA del juego original.

## Validación y alcance
- Regresiones de GRIT 48K/128K, compilación del juego Circus con el ensamblador recuperado, comparación de los parches compilados de ENCOFREITOR y pruebas cortas de sus modos, chispas, muerte, fuentes y finales.
- Los recorridos largos de ENCOFREITOR se pueden ejecutar con --long. No se afirma una nueva validación de hardware.
- Los subsistemas ligados al estado particular de cada juego se conservan como referencias fijadas; los modelos Python no equivalen a un motor Z80 completo listo para enlazar.
- Ocho perfiles 48K y ampliación 128K/+3 de V2.0 (60 CENT, Santa, AY, doble búfer y FDC). El ZIP original de 60 CENT se importa localmente.
- Los juegos reales son las demostraciones. Sin nuevas demos técnicas ni copias de ENCOFREITOR/Circus Tony en el paquete. La V1.1 histórica conserva su TAP en su propia release.

Documentación: provenance/arcade48_sources.md y docs/GRIT_ENGINE_ZX_2.0_128K.md.
