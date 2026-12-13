# GRIT ZX 2.0 — Beat'em up 128K/+3 (development)

The existing six 48K profiles and V1.1 release are unchanged.
Read [architecture, provenance and validation](../../docs/GRIT_ENGINE_ZX_2.0_128K.md).

Core code: core/z80/zx128 (bank switching, masked runs, depth order,
span decoder, bank7 read-only tail copy, 11-register AY writer,
original isolated uPD765 emitter); core/cent128.py (source-compatible
asset formats); core/zx128.py (reference renderer); core/beat_em_up.py
(combat reference); core/dsk128.py (disk builder).

Run python -m unittest discover -s tests -v from the repository root.
For the original native reference, import the pinned FUENTES.zip with
reference.py and run its test command. The source archive is not included
in the public engine. Native code must be linked with a valid memory map,
fixed scratch, stack and ISR; a generic playable demo is not yet certified.
