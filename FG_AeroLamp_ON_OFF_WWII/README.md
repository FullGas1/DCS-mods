[← All mods](https://fullgas1.github.io/DCS-mods/) <!-- catalogue-link -->

# FG_AeroLamp_ON_OFF_WWII

![A lit WWII lamp post at night, its bulb under the rusty reflector](media/FG_AeroLamp_ON_OFF_WWII.jpg)

## Description

A wooden lamp post for DCS World, about 14 m high, with a floodlight on an arm, as two static objects:
`AeroLamp_WWII_ON`, lit, and `AeroLamp_WWII_OFF`, unlit. A script switches a lamp, or every lamp of a group, during the
mission.

- Lit: the bulb shines and two light emitters light the ground around the post.
- A simpler model beyond 250 m, so that a mission with a row of them stays light.
- It can be hidden by draw argument 99 (0 or unset shows it).
- No MIST: the script is loaded by the common hook at every mission start, nothing to add in the mission editor.

## Installation

1. Download the latest `FG_AeroLamp_ON_OFF_WWII` archive from the [releases](../../../releases).
2. Quit DCS.
3. Extract it into `Saved Games\DCS...\`, the folder that holds `Config` and `Logs`. The folders that already
   exist are completed, the missing ones are created.
   - With 7-Zip or WinRAR: copy the archive into that folder, then "Extract Here".
   - With Windows alone: "Extract All", and remove the last part of the proposed destination, the folder
     named after the archive.
4. Start DCS.

That is all. The archive adds:

```
Mods\tech\FG_AeroLamp_ON_OFF_WWII\     the mod
Scripts\Hooks\FG_mods_hook.lua         loads its script in every mission, shared by all FG mods
```

If `FG_mods_hook.lua` is already there, replace it.

To uninstall, delete `Mods\tech\FG_AeroLamp_ON_OFF_WWII`. Delete the hook too if you have no other FG mod.

An earlier version of this mod lived in `Mods\tech\FG_AeroLamps_ON_OFF_WWII` (with an "s"): delete that folder, it
declares the same two objects.

## Usage

In the mission editor, add static objects:

| Object | Category | Name shown in the editor |
|---|---|---|
| `AeroLamp_WWII_ON` | Fortifications | `Y_AeroLamp_WWII_ON` |
| `AeroLamp_WWII_OFF` | Fortifications | `Y_AeroLamp_WWII_OFF` |

Give each lamp a name; lamps that go together can be put in one group of statics. From a trigger action
"DO SCRIPT":

```lua
FG_Lamp.switch("Lamp-1")            -- turns the lamp over: lit becomes unlit, unlit becomes lit
FG_Lamp.switch("Lamp-1", "ON")      -- lights it
FG_Lamp.switch("Lamp-1", "OFF")     -- puts it out
FG_Lamp.switchGroup("Row")          -- the same for every lamp of the group of statics named "Row"
FG_Lamp.switchGroup("Row", "OFF")
```

A lamp is switched by being replaced, at the same place and with the same name. A lamp that was destroyed stays
destroyed. A problem is written in `dcs.log` and shown on screen.

The archive carries a demonstration mission, `Test_FG_Lamp_WWII.miz` (in `Mods\tech\FG_AeroLamp_ON_OFF_WWII`): two
lamps lit one after the other, then put out.

**If you use the ESCA-8ECV pack.** It carries the same post under the same names: install one or the other. The old
calls `mist.CdeAeroLampWWII(name, state)` and `mist.CdeAeroLampWWIIStatic(name, state)` still work in a mission that
loads MIST.

## Credits

The wood of the post is Poly Haven's "Bark Brown 01" by Rob Tuytel, released under CC0 (no credit is required, it is
named here all the same): [polyhaven.com](https://polyhaven.com/). The rusty metal and the other pictures are made for the
mod. The list of every picture with its source is in `sources/TEXTURES.md`.
