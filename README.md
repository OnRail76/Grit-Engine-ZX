# GRIT ENGINE ZX — V2.0

**Tony C. Ware · 2026 · ZX Spectrum 48K / 128K / +3 · Z80**

Banco de desarrollo por perfiles y módulos. Los videojuegos reales son las demostraciones del motor; no se producirán nuevas demos técnicas independientes.

[Descarga V2.0: motor, fuentes y herramientas](https://github.com/OnRail76/Grit-Engine-ZX/releases/tag/v2.0) · [Manual 128K/+3](docs/GRIT_ENGINE_ZX_2.0_128K.md)

## Perfiles 48K
| Perfil | Tecnología |
|---|---|
| 1 | Fixed Platform — Circo Dimensional |
| 2 | Fixed Shooter — Halcones Estelares |
| 3 | Arena Shooter — ERROR 2026 |
| 4 | Ground Combat — Grit Claymore |
| 5 | Vertical Shmup — Neptuno Ataca |
| 6 | Horizontal Run & Gun — Escoria Sideral |

La Technology Demo V1.1 queda como referencia histórica en su [release original](https://github.com/OnRail76/Grit-Engine-ZX/releases/tag/v1.1), no como objetivo de desarrollo nuevo.

## 128K/+3
Nuevas primitivas Z80 y herramientas de formatos basadas en 60 CENT y Papá Noel, con modelos de combate y carga por sectores. Consultar el manual para requisitos y límites de integración. No se afirma que exista un nuevo juego genérico completo ni validación física.

## Desarrollo
- `core/`: formatos y rutinas.
- `profiles/`: perfiles y referencias.
- `provenance/`: procedencia e inventario.
- `docs/`: manuales.
- `tests/`: regresiones.

```sh
python3 -m pip install -r requirements.txt
python3 grit.py verify
```

Para importar referencias y ejecutar los tests específicos, consultar el manual. La V2.0 no redistribuye el ZIP original de 60 CENT.

## Licencias
Código e infraestructura MIT, conservando las atribuciones originales de LICENSE. Los gráficos y contenidos se conservan como referencia; no se amplían sus permisos de reutilización.
