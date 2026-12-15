# ParaSimNative — parachutage natif pour DCS World

*English version: [README.md](https://github.com/FullGas1/DCS-mods/blob/main/ParaSimNative/README.md).*

ParaSimNative largue **des groupes de vraies unités d'infanterie DCS en parachute depuis un appareil** (IA ou joueur), en utilisant uniquement le mécanisme de parachutage du moteur de DCS (la fonction exportée `woCar::initAirDropCar`) :

- la voile s'ouvre aussitôt ; la descente se fait à environ 4,3 m/s, avec dérive au vent ;
- pendant la descente, DCS affiche son **modèle d'origine « pilote F-15 sous voile »** (voile blanche et orange) ;
- au sol, le **groupe d'origine est reconstitué** sous son nom, avec ses types et ses noms d'unités, chaque unité à son point d'atterrissage ; un signal (callback et événement DCS) prévient le script appelant. Les ordres donnés ensuite au groupe (route, missions) reviennent au script appelant.

Pas de MIST, aucun modèle 3D ni définition d'unité ajoutés. `MissionScripting.lua` peut rester « sanitisé » (réglage par défaut).

## Quoi installer, et où

À installer sur la machine qui **exécute la mission** : le **serveur** en multijoueur, ou votre PC en solo. **Les clients n'installent rien** : le modèle de descente est celui d'origine de DCS, tous les joueurs voient donc la même chose.

1. **Quittez DCS.**
2. **Extrayez l'archive** dans votre dossier de sauvegarde DCS, `C:\Users\<vous>\Saved Games\DCS\` (ou `DCS.openbeta`), celui qui contient `Config` et `Logs`. Les dossiers existants sont complétés, les manquants créés.
3. **Si vous aviez ParaSimNative 0.3.0 ou plus ancien, supprimez `Scripts\Hooks\ParaSimNative_hook.lua`.** L'extraction ne le retire pas, et deux crochets chargeraient le module deux fois.
4. **Démarrez DCS.**

Un serveur dont l'`autoexec.cfg` restreint les autres états Lua demande quelques entrées de plus : voir « Serveurs restreints ».

L'archive ajoute :

| Chemin dans l'archive | Rôle |
|---|---|
| `Mods\tech\ParaSimNative\entry.lua` | déclaration du mod |
| `Mods\tech\ParaSimNative\Scripts\ParaSimNative.lua` | API de mission (`ParaSimNative.dropGroup`, `ParaSimNative.ready`) |
| `Mods\tech\ParaSimNative\bin\paranative.dll` | module natif qui appelle la fonction de parachutage de DCS |
| `Mods\tech\ParaSimNative\fg_loading.lua` | indique au crochet commun ce qu'il doit charger pour ce mod |
| `Scripts\Hooks\FG_mods_hook.lua` | le crochet partagé par tous les mods FG : charge le module et injecte l'API dans chaque mission. S'il est déjà là, remplacez-le |

Après le chargement d'une mission, `Saved Games\DCS...\Logs\dcs.log` doit contenir :

```
FGMods (Main): ParaSimNative: loaded (1 native module(s), 1 script(s))
SCRIPTING (Main): [ParaSimNative] mission API loaded, version 0.3.3
```

**Désinstallation** : supprimez `Mods\tech\ParaSimNative`. Supprimez aussi `Scripts\Hooks\FG_mods_hook.lua` si vous n'avez aucun autre mod FG.

## Serveurs restreints

Cela ne vous concerne que si `autoexec.cfg` définit `net.allow_unsafe_api` ou `net.allow_dostring_in`. Le fichier est
dans `Saved Games\<votre dossier DCS>\Config\` (sur un serveur dédié, le dossier de cette instance). Sans ce fichier,
ou sans ces deux lignes, il n'y a rien à faire : ParaSimNative a été essayé ainsi.

S'il définit l'une des deux, mettez ces entrées dans les deux listes, en plus des vôtres :

```lua
net.allow_unsafe_api  = { "userhooks", "scripting" }
net.allow_dostring_in = { "mission", "gui" }
```

| Entrée | Pourquoi ParaSimNative en a besoin |
|---|---|
| `"userhooks"` | le crochet charge le module et l'API dans chaque mission |
| `"scripting"` | le script de mission atteint le module à chaque saut |
| `"gui"` | le module vit dans cet état |
| `"mission"` | le crochet y injecte l'API |

Redémarrez DCS après la modification. **Sachez ce que vous autorisez :** `"scripting"` permet à n'importe quel script
de mission d'exécuter du code dans les autres états Lua de DCS. Ne l'autorisez que si vous faites confiance aux
missions de votre serveur ; sans elle, ParaSimNative ne peut pas fonctionner.

S'il manque `"userhooks"`, `"gui"` ou `"mission"`, `dcs.log` indique les entrées à ajouter. S'il manque `"scripting"`,
`dcs.log` annonce quand même le mod comme chargé : seul `ParaSimNative.ready()` renvoie `false`, avec les entrées à
ajouter. Essayé en solo sur DCS 2.9.33.31054 : avec ces quatre entrées seules, le mod se charge et largue ; sans `"scripting"`,
il se charge et `ready()` renvoie `false` ; sans `"gui"` ou `"userhooks"`, il ne se charge pas et `dcs.log` dit pourquoi.
La personne qui a signalé le problème a constaté le même besoin de `"scripting"` et `"gui"` sur un serveur dédié.

## Si cela ne marche pas

Cherchez d'abord dans `Logs\dcs.log` les deux lignes ci-dessus. Demandez ensuite à la mission ce qu'elle voit :
`ParaSimNative.ready()` renvoie `false` et une raison (CTLD écrit cette raison dans son journal et largue sans
animation). Les raisons sont en anglais.

| Ce que vous voyez | Ce que cela signifie | Que faire |
|---|---|---|
| aucune ligne `FGMods` | le crochet n'est pas là | extraire à nouveau l'archive, dans le dossier qui contient `Config` et `Logs` ; relancer DCS |
| `the "..." state did not answer` | `autoexec.cfg` le restreint | ajouter toutes les entrées ci-dessus, pas seulement celle nommée ; relancer DCS |
| `net.dostring_in gave no answer` | la même chose, vue de la mission | ajouter les entrées nommées ; relancer DCS |
| `native module not loaded` | la DLL ne s'est pas chargée | lire la ligne `FGMods` de ParaSimNative dans `dcs.log` |
| `luaopen_paranative returned nothing` | la DLL ne s'est pas ouverte | extraire à nouveau l'archive, DCS fermé |
| `engine layout changed` ou `symbol ... not found` | une mise à jour de DCS a changé ce dont le module dépend | attendre une nouvelle version ; signaler la raison |
| `disabled until DCS restarts` | un appel au moteur a levé une exception | relancer DCS ; signaler la ligne |
| `native drop disabled for this mission` | un saut a été refusé | la mission suivante repart ; signaler la ligne si cela se répète |

Signalez un problème sur les [signalements de la vitrine](https://github.com/FullGas1/DCS-mods/issues), avec votre
version de DCS et les lignes de `dcs.log` qui nomment `ParaSimNative` ou `FGMods`.

## Utilisation dans un script de mission

Le contrat complet (garanties, comptes, signal, pièges) est décrit dans [INTEGRATION.md](INTEGRATION.md), publié avec la page du mod (en anglais).

```lua
-- vérifier la disponibilité au moment du largage (pas au démarrage de la mission)
if ParaSimNative and ParaSimNative.ready and ParaSimNative.ready() then
  local drop, err = ParaSimNative.dropGroup('C-130 #1', {    -- nom de l'UNITÉ appareil (IA ou joueur)
      name  = 'Para_Group_1',                                -- nom du groupe, unique dans la mission
      units = {                                              -- liste ordonnée, noms d'unités définitifs
        { type = 'Soldier M4',   name = 'Para_Group_1_1' },
        { type = 'Soldier M249', name = 'Para_Group_1_2' },
        { type = '2B11 mortar',  name = 'Para_Group_1_3' },
        { type = 'Soldier M4',   name = 'Para_Group_1_4', besidePrevious = true },  -- servant : ne saute pas
      },
      -- countryId = country.id.USA,                         -- défaut : pays de l'appareil
  }, {
      onGroupLanded = function(result) end,   -- une seule fois, après la reconstitution du groupe
  })
  -- drop vaut nil (err donne la raison) si l'appel est invalide : rien n'a été largué
  -- drop:cancel()   les sorties pas encore faites sont comptées « refusées »
  -- drop:destroy()  supprime tout ce que ce largage a créé, sans signal
end
```

- Pendant la descente, chaque parachutiste porte **déjà son nom d'unité définitif**.
- Quand toutes les unités sont posées, perdues ou refusées, le groupe est recréé sous `name`, **chaque unité à son point d'atterrissage**, tâche `Ground Nothing`, **sans route**. Une unité perdue ou refusée est absente. Une unité `besidePrevious` est placée à 1 m de l'unité qui la précède.
- Champs de `result` : `groupName`, `group` (groupe DCS ou `nil`), `units` (noms), `points` (point d'atterrissage par nom), `landed`, `lost`, `refused`, `grounded`, `aircraftUnitName`, `dropId`, `duration`.
- Le même signal est envoyé comme événement DCS, d'identifiant `ParaSimNative.EVENT_GROUP_LANDED`, à tous les gestionnaires `world.addEventHandler`.
- Sans `name`, `dropGroup` garde le comportement 0.2 : chaque parachutiste reste au sol dans son propre groupe et `onGroupLanded(landed, n)` reçoit la liste des atterrissages.

La position, l'altitude et la vitesse sont relues sur l'appareil **à chaque sortie**. Chaque sortie reçoit ensuite des écarts aléatoires, pour que les voiles ne soient pas alignées (`ParaSimNative.GROUP_DEFAULTS`, modifiables à chaque appel) :

| Réglage | Défaut |
|---|---|
| Intervalle entre deux sorties | 0,55 à 1,0 s, tiré à chaque sortie |
| Portes | 2, en alternance gauche / droite |
| Écart à l'axe de l'appareil | 3 à 8 m, plus une impulsion de 1 à 2 m/s vers l'extérieur |
| Altitude de sortie | 0 à 15 m **sous** l'appareil |
| Vitesse dans l'axe | celle de l'appareil ± 5 m/s |
| Direction de la vitesse de sortie | cap de l'appareil ± 6° |
| Vitesse verticale | celle de l'appareil, plus 0 à -3 m/s |

Si l'appareil disparaît pendant le largage, les sorties restantes sont annulées et ces soldats sont comptés perdus.

**Quand DCS refuse un saut**, le soldat n'est pas perdu : il reste au sol sous son point de saut, avec son groupe
(`grounded`). Dès lors `ready()` renvoie `false` jusqu'à la fin de la mission, pour que le script appelant revienne à
son propre largage. `keepOnFailure = false` retire les soldats refusés, comme en 0.3.1. Un parachutiste qu'on n'a pas vu
se poser au bout de 30 minutes est compté posé là où il est.

### Types d'infanterie et modèle de descente

| Type | Modèle de descente | Défaut pour |
|---|---|---|
| `Soldier M4`, `JTAC`, `Paratrooper RPG-16` | pilote F-15 | `Soldier M4` : bleus et neutres ; `Paratrooper RPG-16` : rouges |
| `Infantry AK` (et ver2, ver3), `Paratrooper AKS-74` | pilote Su-27 | — |
| tout autre type (`Soldier M249`, `2B11 mortar`…) | non largable par DCS : descend sous un **porteur de voile** (`Soldier M4`, pilote F-15) | — |

Une unité descendue sous un porteur de voile retrouve son vrai type lors de la reconstitution du groupe.

## Exemple complet : embarquement, largage, route ([ParaSimNative_example_group.lua](examples/ParaSimNative_example_group.lua))

Un script appelant qui fonctionne comme CTLD :
1. `ParaSimExample.embark('C-130 #1', 'Para_Group_1')` mémorise un groupe au sol dans le manifeste de l'appareil, puis le retire du sol. Un appareil peut transporter plusieurs groupes.
2. `ParaSimExample.dropFromManifest('C-130 #1', 'Para_Group_1', { destination = { x = ..., z = ... } })` largue ce groupe précis. Options : `destinationZone = 'nom de zone'`, `speed` (km/h, défaut 5), `action` (`'Off Road'` par défaut).
3. ParaSimNative reconstitue le groupe ; au signal, l'exemple lui donne une route vers la destination.
4. Le groupe reconstitué est comparé au groupe embarqué.

Les commentaires et les messages de l'exemple sont en anglais.

## Limites

- La vitesse de descente (`ParaSimNative.DESCENT_RATE`, environ 4,3 m/s) est fixée par DCS et identique pour tous les parachutistes.
- `Unit:inAir()` renvoie `false` pendant la descente : utilisez le signal.
- Les unités reconstituées portent les mêmes noms mais sont de nouveaux objets DCS : relisez-les par leur nom (`Unit.getByName`) après le signal.
- Le module s'appuie sur des fonctions internes de DCS. Il les retrouve par leur nom exporté et vérifie, avant de s'en
  servir, les deux qu'il ne peut appeler que par leur position. Si une mise à jour de DCS en modifie une,
  `ParaSimNative.ready()` renvoie `false` avec la raison, et rien n'est largué, jusqu'à une nouvelle version. Une erreur
  dans un appel au moteur coupe le module jusqu'au redémarrage de DCS. Ces cas de panne ont été essayés hors de DCS par
  la personne qui a signalé le problème, et non rejoués par l'auteur.
- Les messages en jeu et les lignes du journal sont en anglais.
- La 0.3.2 a été essayée sur DCS 2.9.33.31054.

## Ce qui change en 0.3.2

- Les deux fonctions du moteur appelées par leur position sont vérifiées avant tout appel.
- Un saut refusé ne fait perdre aucun soldat, et met fin aux largages natifs de la mission.
- Un parachutiste jamais vu posé, ou une erreur de script pendant un saut, ne bloque plus le groupe.
- Serveurs à l'`autoexec.cfg` restreint : l'entrée manquante est nommée et documentée.

Merci à The-Skull (serveurs BFR), qui a relu la 0.3.1, mesuré les problèmes et proposé la correction
([signalement 21](https://github.com/FullGas1/DCS-mods/issues/21)).
