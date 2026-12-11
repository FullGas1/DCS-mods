[← All mods](https://fullgas1.github.io/DCS-mods/) <!-- catalogue-link -->

# FG_large_Helipad

![A UH-1H landed on the large metal helipad](media/FG_large_Helipad.jpg)

## Description

A large metal helipad for DCS World, about 32 x 20 m, raised on pillars. One static object for the mission editor: no
script, no unit to drive.

- A grated deck with a railing, a stair, and one parking spot for a helicopter.
- Camouflage on the walked surfaces, khaki green elsewhere, to match
  [FG_small_Helipad](../FG_small_Helipad).
- Long pillars and stair, so that the deck stays above uneven ground.
- A simpler model beyond 250 m, so that a mission with several of them stays light.
- It can be hidden by draw argument 99 (0 or unset shows it). Nothing in the mission editor or in a script sets it
  yet.

## Installation

1. Download the latest `FG_large_Helipad` archive from the [releases](../../../releases).
2. Quit DCS.
3. Extract it into `Saved Games\DCS...\`, the folder that holds `Config` and `Logs`. The folders that already
   exist are completed, the missing ones are created.
   - With 7-Zip or WinRAR: copy the archive into that folder, then "Extract Here".
   - With Windows alone: "Extract All", and remove the last part of the proposed destination, the folder
     named after the archive.
4. Start DCS.

That is all. The archive adds:

```
Mods\tech\FG_large_Helipad\       the mod
Scripts\Hooks\FG_mods_hook.lua    shared by all FG mods; this mod does not need it
```

If `FG_mods_hook.lua` is already there, replace it.

To uninstall, delete `Mods\tech\FG_large_Helipad`. Delete the hook too if you have no other FG mod.

## Usage

In the mission editor, add a static object:

| Object | Category | Name shown in the editor |
|---|---|---|
| `FG_large_Helipad` | Heliport | `Y_large_Metal_Helipad` |

**If you use the ESCA-8ECV pack.** This is not the pack's `Farp_FG_Grand_Helipad`: it is another object, with another
name. Both can be installed, and a mission built with the old one is not changed.

**Placing it.** The object follows the ground's height and is levelled, and its zero point, the point of the model
that DCS puts on the ground at the spawn point, is at the foot of the structure. The pillars and the foot of the
stair are long on purpose: on flat terrain they go under the ground, and on a slope they make up the difference so
the deck stays above the terrain. The deck is about 3.6 m above the zero point.
