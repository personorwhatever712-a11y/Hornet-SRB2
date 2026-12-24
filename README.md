# Hornet SRB2

A full playable-character port of Hornet from *Hollow Knight: Silksong* to
Sonic Robo Blast 2 v2.2, in the spirit of Nick's Tower of Pizza Pack.

## Layout

- `assets/frames/` – curated Silksong frame dumps the build packs into sprites.
- `src/Hornet/S_SKIN` – skin definition (stats, abilities, colours).
- `src/Lua/hornet.lua` – custom movement and combat logic.
- `src/SOC/hornet.txt` – character select entry.
- `tools/build_pk3.py` – builds `dist/HornetSRB2.pk3`.
- `.github/workflows/build.yml` – builds the pk3 on every push and attaches it
  to a release.

## Building

Every push to `main` runs the workflow; the pk3 is uploaded as an artifact and
attached to that run's release. To build locally: `python tools/build_pk3.py`
(needs Pillow).

## Loading in SRB2

Add `HornetSRB2.pk3` as an addon in SRB2 v2.2 and pick Hornet on the character
select screen.
