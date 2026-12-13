# Beat'em up 128K — integration preview

New independent profile infrastructure for GRIT V1.1. Not a replacement of
the six verified 48K profiles, not a playable game or new Gold Master.

## Use
From repository root: python3 -m unittest discover -s tests -p test_zx128.py -v

- core/z80/zx128: native Z80 bank switching, screen address calculation,
  masked horizontal runs, restore runs, depth sorting, AY register output.
- core/zx128.py: reference compositor, bank packer, tile reduction, map9 codec,
  preshift masks, stable animation pivots, hit tests, wave director, AY overlay,
  disk capacity validator.
- tests/test_zx128.py: synthetic regression cases; no third-party graphics.

Native assembly is an include library; resident code/stack/ISR must be linked
in fixed bank 2 and fit without overlap. Both screens need initialisation.
Synchronise presentation with a frame interrupt (caller manages DI/EI).
Temporary asset mapping excludes screen banks and bank 2; copy to fixed
scratch RAM before restoring the draw mapping. Preserve independent dirty
rectangles for both physical screens. Camera/background changes invalidate both.
Never page during a masked run; clip at edges; keep HUD attributes separate.

## 60 CENT lessons
Four enemy slots by default, configurable; stable feet-Y order irrespective
of jump height. Facing + depth tolerance + invulnerability gate hits.
Separate full animation poses and consistent pivots: never patch together
legs and torsos. Test visual walk cycles in game. Colour scenery above,
readable high-contrast sprites on the fighting floor. Use 0/4 px shifts
where adequate, or all eight where memory/performance allow. Exact tile
encoding first; approximation only by explicit error budget. AY C overlay
does not reset music; shared noise generator caveat. Disk planning is not
the original +3 direct FDC driver, which remains pending source recovery.

No new TAP or DSK is certified. Native assembly requires a future linked
demo, instruction-level tests, Fuse checks and hardware timing measurements.
