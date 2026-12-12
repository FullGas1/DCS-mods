[← All mods](https://fullgas1.github.io/DCS-mods/) <!-- catalogue-link -->

# FG_BartowBeacon_WWII

![A lit Bartow beacon at night, lighting the grass and the ground around it](media/FG_BartowBeacon_WWII.jpg)

## Description

A runway beacon of the Bartow airfield for DCS World, a dome of glass on a rusty cast foot, as two static objects:
`BartowBeacon_WWII_ON`, lit, and `BartowBeacon_WWII_OFF`, unlit. A script switches a beacon during the mission.

- Lit: the dome glows and a light emitter lights the ground around it.
- Unlit: the lamp shows through the glass.
- A simpler model beyond 250 m, so that a mission with a long row of them stays light.
- It can be hidden by draw argument 99 (0 or unset shows it).
- No MIST: the script is loaded by the common hook at every mission start, nothing to add in the mission editor.

## Installation

1. Download the latest `FG_BartowBeacon_WWII` archive from the [releases](../../../releases).
2. Quit DCS.
3. Extract it into `Saved Games\DCS...\`, the folder that holds `Config` and `Logs`. The folders that already
   exist are completed, the missing ones are created.
   - With 7-Zip or WinRAR: copy the archive into that folder, then "Extract Here".
   - With Windows alone: "Extract All", and remove the last part of the proposed destination, the folder
     named after the archive.
4. Start DCS.

That is all. The archive adds:

```
Mods\tech\FG_BartowBeacon_WWII\     the mod
Scripts\Hooks\FG_mods_hook.lua         loads its script in every mission, shared by all FG mods
```

If `FG_mods_hook.lua` is already there, replace it.

To uninstall, delete `Mods\tech\FG_BartowBeacon_WWII`. Delete the hook too if you have no other FG mod.

The earlier version of this mod lived in a folder of the same name: the new one replaces it.

## Usage

In the mission editor, add static objects:

| Object | Category | Name shown in the editor |
|---|---|---|
| `BartowBeacon_WWII_ON` | Fortifications | `Y_BartowBeacon_WWII_ON` |
| `BartowBeacon_WWII_OFF` | Fortifications | `Y_BartowBeacon_WWII_OFF` |

Give each beacon a name. From a trigger action "DO SCRIPT":

```lua
FG_Lamp.switch("Beacon-1")          -- turns the beacon over: lit becomes unlit, unlit becomes lit
FG_Lamp.switch("Beacon-1", "ON")    -- lights it
FG_Lamp.switch("Beacon-1", "OFF")   -- puts it out
FG_Lamp.switchGroup("Row")          -- the same for every beacon of the group of statics named "Row"
FG_Lamp.switchGroup("Row", "OFF")
```

A beacon is switched by being replaced, at the same place and with the same name. A beacon that was destroyed stays
destroyed. A problem is written in `dcs.log` and shown on screen.

The archive carries a demonstration mission, `Test_FG_Bartow_WWII.miz` (in `Mods\tech\FG_BartowBeacon_WWII`): 24 beacons
lit when the aircraft enters a first zone, put out in a second.

If you use AI aircraft, do not place them too close to the runway: this can block takeoffs.

**If you use the ESCA-8ECV pack.** It carries the same beacon under the same names: install one or the other. The old
call `mist.CdeBartowBeacon_WWIIStatic(name, state)` still works in a mission that loads MIST.
