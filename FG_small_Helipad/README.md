[← All mods](https://fullgas1.github.io/DCS-mods/) <!-- catalogue-link -->

# FG_small_Helipad

![A UH-1H parked on the small metal helipad](media/FG_small_Helipad.jpg)

## Description

A small metal helipad for DCS World, raised on pillars, and a variant of it **under construction**. Two static
objects for the mission editor: no script, no unit to drive.

- **The helipad**: a grated deck with a railing, a stair, and one parking spot for a helicopter.
- **The helipad under construction**: the same structure still in pieces, beams and panels lying on the ground.

## New in 1.2.0

The khaki parts, beams, pillars, railings and stair, are weathered: faded and darker patches, dust, rain streaks and a
little rust.

Both models have a second level of detail beyond 250 m, where each grating is a plain sheet: far fewer triangles to draw.
Up close, the models and the camouflage are those of 1.1.0.

## New in 1.1.0

Both models are rebuilt. The names of the two objects are unchanged.

- **Longer pillars and stair on the helipad**: they now reach 65 m under the zero point, as those of the
  construction site already did.
- **Railings** stand on the beams of the deck, on both models.
- **Camouflage**: the walked surfaces, deck, grating panels and the top of the stair, are camouflaged; everything
  else is khaki green.
- **The construction site is solid**: its beams, pillars, stair, railing and parts can be bumped into.
- **A model can be hidden** by draw argument 99 (0 or unset shows it). Nothing in the mission editor or in a script
  sets it yet.

## Installation

1. Download the latest `FG_small_Helipad` archive from the [releases](../../../releases).
2. Quit DCS.
3. Extract it into `Saved Games\DCS...\`, the folder that holds `Config` and `Logs`. The folders that already
   exist are completed, the missing ones are created.
   - With 7-Zip or WinRAR: copy the archive into that folder, then "Extract Here".
   - With Windows alone: "Extract All", and remove the last part of the proposed destination, the folder
     named after the archive.
4. Start DCS.

That is all. The archive adds:

```
Mods\tech\FG_small_Helipad\       the mod
Scripts\Hooks\FG_mods_hook.lua    shared by all FG mods; this mod does not need it
```

If `FG_mods_hook.lua` is already there, replace it.

To uninstall, delete `Mods\tech\FG_small_Helipad`. Delete the hook too if you have no other FG mod.

## Usage

In the mission editor, add a static object. The mod gives two:

| Object | Category | Name shown in the editor |
|---|---|---|
| `FG_small_Helipad` | Heliport | `Y_small_Metal_Helipad` |
| `FG_small_Helipad_Under_Construction` | Fortification | `Y_small_Metal_Helipad_Construction` |

The helipad declares one parking spot, for a helicopter.

![The helipad under construction, its beams and panels on the ground](media/FG_small_Helipad_Under_Construction.jpg)

**Placing it.** The object follows the ground's height and is levelled, and its zero point, the point of the model
that DCS puts on the ground at the spawn point, is at the foot of the structure. The pillars and the foot of the
stairs are long on purpose: on flat terrain they go under the ground, and on a slope, in the mountains for
instance, they make up the difference so the deck stays above the terrain. The deck is about 3.6 m above the
zero point.
