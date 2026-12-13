# Arcade 48K source audit — ENCOFREITOR and Circus Tony

Pinned original commits:
- ENCOFREITOR V1.1: 4acfa58eda7a96fe6165c5acd1b7a586f1c8ef31, game/ENCOFREITOR_V1.1.
- Circus Tony V1.1: 58e091a1d39f223b9b0daa3471241b2bbee52a30, 02_Fuentes.
- Base GRIT 2.0: d4d7bcee494f8bbd36c240e783e2f00afe0b05d6.

Both codebases use MIT; original credits are retained, art excluded from
new GRIT files. ENCOFREITOR grew from GRIT 48K profile 07. Exact duplicate
blobs: formats.py, frame_sync.asm, space_edge.asm. emitter.py and
build_demo.py also match the historical GRIT versions; cpu_model.py has
one added M-key mapping, retained in the pinned reference rather than
copying a demo-dependent CPU model.

## ENCOFREITOR
Reviewed source generator build.py, blueprints, collect, modes, endings,
ending_code, font/asset helpers and all seven regression entry points.
Exact patch stream with single/run records, shared patch pool, collision
terrain separate from actors/HUD, 768-cell differential rendering,
dictionary bitmap+attribute final screens, RLE, 17-tick jump arc,
six-cell lethal fall, context-sensitive down edge, lift timing, collectible
persistence, safe far-edge spawning, timed audio, crane stages/cooldowns,
multiple modes, stacking/score rules, death freeze/grace, director and
route verifier. Ported format tools/native decoders, route search helper
and reference models. Complete game-specific native generator, modes,
crane, collision, death and endings remain accessible via pinned upstream;
no claim that they are already generic linkable routines.
Existing game evidence: 603 terrain states and 24 routes per campaign,
hazards/clock disabled. Original V1.1 tests can be rerun through adapter.

## Circus Tony
Reviewed circus.asm, giant.asm, arte.py, giant_art.py, construir.py,
verificar.py and assembler. 15 acts with procedural director (threat
budget, lane masks, repeat suppression, bursts, breather), lane combat,
whip reach, XOR redraw, eight preshifts in RAM, runner, three giant
projectile slots with difficulty-dependent cadence and origin bands,
multiphase bosses, crowd wave, attract input, ranks/combos, audio
sequencing, Kempston detection, TAP/SNA and memory limit checks.
Extracted exact native cell rendering, pre-shift and rank insertion,
assembler and host helpers. The original complete boss/runner/director
and audio subsystems reference game state and art, so are retained in
the pinned original source rather than copied as purported generic ABI.
The assembler is for trusted local source, not a sandbox (original eval).
Original structural verification is not a full Z80 or hardware test.
Attract mode is part of a game, not a standalone GRIT tech demo.

The two actual games are the demonstrations; no new TAP, art or technical
demo has been added. Historical V2.0 release remains reproducible.

Additional native Circus modules: clipped XOR rows, Kempston detection heuristic and frame-sliced beeper with explicit CPU budget. Additional reference rules: obstacle crossing/jump window, boss projectile cadence, stack overlap, multi-hit scoring and crane tolerance. The game-reference adapter verifies compiled original ENCOFREITOR map patches and compares the recovered assembler's output on the entire Circus source. Full route suites remain available with --long; not part of quick CI.
