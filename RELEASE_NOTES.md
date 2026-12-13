# GRIT ENGINE ZX V2.0 — 48K / 128K / +3

Tony C. Ware · 2026. Release del motor y herramientas de desarrollo.

- Conserva los seis perfiles 48K, con sus referencias y regresiones.
- Incorpora las técnicas de 60 CENT V0.28 y Papá Noel: doble pantalla, restauración selectiva, bancos, sprites enmascarados, compresión, mapas de 9 bits, AY, modelos de combate y director de oleadas.
- Núcleo FDC uPD765 aislado, constructor DSK 720 KiB y adaptador de referencia local de 60 CENT.
- Código, documentación, procedencia y pruebas automatizadas.
- Los juegos publicados son las demostraciones del motor. No se crea una nueva Technology Demo ni se añade al paquete el directorio histórico demo.
- La V1.1 conserva su TAP histórico en su propia release. La V2.0 no es un juego ni certifica una nueva ROM/TAP/DSK genérica. Los modelos de combate en Python y las nuevas primitivas Z80 requieren integración nativa por juego y validación en emulador/hardware. El ZIP de 60 CENT se importa localmente; no se redistribuye.

Manual: docs/GRIT_ENGINE_ZX_2.0_128K.md
Pruebas: python3 grit.py verify
Regla de producción: nunca parchear sprites; rehacer poses completas.
