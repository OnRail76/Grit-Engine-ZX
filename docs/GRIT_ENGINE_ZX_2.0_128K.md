# GRIT ENGINE ZX — 2.0 development branch

The 48K V1.1 release, six profiles and SHA256 list remain intact. This is
an opt-in 128K/+3 development layer, not a released Gold Master.

## Source-based update
60 CENT V0.28 sources supplied by Tony C. Ware, archive SHA256
c7c9f09040c2dde10c5eb24c0a395c6bb63be567b3ad61b12de68ebd247bf68b.
Original project used as the primary reference; Santa is complementary.
No characters, maps, music, or third-party assets copied into GRIT.

| Technology | Reusable implementation / reference |
|---|---|
| Bank 5/7 flipping, dirty history and masked composition | core/z80/zx128 + core/zx128.py |
| Bank 7 tail after DB00, fixed bank 2 at A200, best fit and sprite dedup | core/cent128.py |
| Native span coding, 0/4 px shifts, 56px special pad | core/cent128.py |
| Row-shared 9-bit map, exact 128-column format | core/cent128.py |
| RLE/LZ loading-screen codec | core/cent128.py |
| 11 AY registers/IRQ, 4-tick row advance, dictionaries | core/cent128.py |
| Actor separation, complete walk cycles, guard/counter, objects, campaign | core/beat_em_up.py reference models |
| Native original rendering, collision, AI, director, AY, IM2, HUD | pinned import and regression adapter |
| CPCEMU 720KiB disk builder | core/dsk128.py |
| Original native uPD765 emitter | core/z80/zx128/fdc_emit.py; game-specific boot/service are in reference |

## Run
    python -m unittest discover -s tests -v
    python profiles/beat_em_up_128k/reference.py import /path/to/FUENTES.zip
    python profiles/beat_em_up_128k/reference.py test
    python profiles/beat_em_up_128k/reference.py extract-fdc /path/to/fdc-source

Original archive import is local only. It preserves all original sources and
tests as a distinct reference, not a dependency of the 48K build. It is
deliberately not publicly redistributed.

## Evidence and limits
Executed against supplied original V0.28 phase 1 sources/binaries: 244 combat
frames, no visible VRAM writes, exact bitmap and attributes against clean
reference and no corruption of bank 7 tail; four-step walk and retreat,
160 crowded updates; 41 normal enemies per phase, 10 reserves per ordinary
room; selective berserker, three-burst pickup, boss guard/counter/healthbar,
food collection, exact AY register rows. Original DSK reproduced byte for
byte in a previous check; FDC model covers 46 block hashes, CRC retry,
four transitions, ending/restart, 320 gameplay frames with service intact.
Not cycle accurate, not a test of ROM boot or physical floppy speed.

Generic host models are NOT the extracted native combat engine. A new
game still needs native linking and assets, explicit memory map, timing
budget, integration tests, Fuse and ideally hardware. The original source
reference is the basis for this native work; the complete original FDC
service is tightly coupled to phase data and must not be used blindly.
Use complete poses (never patch sprites), stable feet anchors, opaque black
silhouettes and high contrast on the fighting floor. Do not prescribe
Santa's two-enemy limit. Four slots are the tested 60 CENT baseline, not a
claim that an arbitrary game sustains more.

Additional native includes: span_sprite.asm and ay11.asm. These are not yet linked or instruction-tested in a new generic demo. The isolated FDC emitter has a relocation regression; the full original FDC service is tested by the imported reference.

Source regression rerun: 14 current original scripts passed. Historical test_arcade08.py fails its exact original font assertion because V0.28 alters glyphs; preserved, explicitly excluded from the current gate. The original DSK was rebuilt again: SHA256 c5f625507f55a2e45729f733ba9ccfb8fffc8fcfc2ae40277726995de19816fe, all original FDC tests passed. verify_formats.py compares new formats against the local source archive; requires the pinned archive and is not included in public CI.
