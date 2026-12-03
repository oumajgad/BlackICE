# Broken OOB upgrade chains

Upgrade decisions (`OOB_Decisions.txt`, `Soviet_Decisions.txt`, `ss_decisions.txt` and the
rest) check for each old subunit by name with `brigade_exist`, behind `ai = no`. The event
removes the old subunits with `remove_brigade` and loads the new OOB. So a wrong check only
blocks a **human** player; the AI skips it. A decision that can never pass looks no different
from one that isn't due yet.

This file tracks the chains that are broken for some reason **other than** a required name
that exists in no OOB at all (those are typos or leftovers, fixed directly). Found on
2026-12-03 by simulating a human player per country: start from the country's 1936 OOB, take
every decision on its earliest production-mode date once all its subunits exist, apply its
removes and loads, and do this once for production mode (`_build` files) and once for spawn
mode. Names are counted, so two units of one name survive one `remove_brigade`.

A **conflict** below means two decisions both require and remove the same single unit, and
neither OOB brings it back. Whichever is taken second is blocked for good.

## Germany

### Feldherrnhalle chain - blocked at the first step
- `60_FHH_MOT_decision` requires `Aufkl.-Abt. 160`, which only its own result
  (`GER/GER_FHH_60_MOT.txt`) creates. It also requires `Panzerabwehr-Abt. 160`, which exists
  nowhere. The 60. ID it converts (`GER/GER_FHH_60_INF.txt`) has 5 subunits, neither of them.
- Everything after it is blocked with it: `60_FHH_PzG_decision`, `FHH_Pz_Korps_decision`.
  The Panzerkorps decision also requires `Panzer-Aufkl.-Abt. Feldherrnhalle`, which exists
  nowhere.

### Hermann Göring chain
- `GER/GER_HG_brigade.txt` has **no HQ**, but `division_Goering_decision` requires
  `Stab Brigade Hermann Göring`. Likewise `brigade_Goering_decision` requires
  `Stab Regiment (mot) Hermann Göring`, which exists nowhere.
- Conflict: `Pz_division_Goering_decision` removes `Aufklarungs-Abteilung HG` and its OOB
  (`GER/GER_Pz_HG_division.txt`) doesn't bring it back, but `Fj_Pz_division_Goering_decision`
  requires it.
- `Fj_Pz_korps_Goering_decision` requires `Fallschirm-Panzer-Füsilier-Bataillon 1 HG`
  (exists nowhere) without removing it, removes `Flak-Regiment HG` without requiring it, and
  requires `Fallschirm-Panzer-Aufklärungs-Abteilung` (exists nowhere).
- `GER/GER_Fj_Pz_HG_division.txt` and its `_build` contain a brigade with an empty name.

### Luftwaffe
- Conflict over `I/KG 254`: `KG157_decision` removes it, `KG254_II_decision` and
  `KG54_decision` require it.
- Conflict over `III/JG 134`: `IILG_decision` removes it, `zg142_decision` requires it.

### Others
- `22_Korps_decision` (1939.04.26) requires `Ewald von Kleist`, whom
  `retirement_kleist_decision` (1938.02.18) has removed. The 22. AK's own OOB
  (`GER/GER_22_AK_mot.txt`) brings him back, so the requirement is probably the mistake.
- `I_Fallschirmkorps_1944_decision` requires five units of the 7. Flieger-Division that only
  `ITA/ITA_C3_Herkules.txt` creates, loaded by an Italian event in `eventOOBs_ITA.txt`. If
  those go to Italy, Germany can never take it. Needs a check.
- `find_stalin` requires `§RStalin§W`, which exists only in `SOV_1936.txt`. Depends on whether
  `brigade_exist` sees another country's units. Probably intended.
- `Brandenburger_white_Kill_Stalin` (in `zDD-tag-GER-Decisions.txt`, tag `OMG`) requires
  `§RBrandenburg-Gruppe-Weiss§W`, which only `Stalin_Brandenburgers.txt` creates (loaded by an
  event in `zBI_GER_Events.txt`). Needs a check.

### Build file and spawn file disagree
In production mode the player gets something other than in spawn mode.
- `GER/GER_15_PzGren_build.txt` is a different division (Sizilien) from
  `GER/GER_15_PzGren.txt` (33).
- `GER/GER_FHH_60_PzG.txt`: `Pz.-Abt. 2106` and `Pz.Grenadier-Bat. 2106` have each other's
  type and model compared with the `_build`.
- `GER/GER_24_mPzDiv_build.txt` has `Pz-Pionier-Batt 40`, the spawn file `Pz-Pionier-Bat. 40`.
- `zDD-SS-Florian_Geyer`: `SS-Flak/Abt.8` model 3 in the `_build`, 4 in the spawn file.
- `Luftinf_III`: the two Flak-Abt. are model 5 in the `_build`, 3 in the spawn file.

## Soviet Union

The Soviet conflicts interlock: fixing one can move the block to the other side of the next.

- Conflict over `Shtab-K. 15-y Mot. Brigady`: one copy (`SOV/Old_Tank_Corps_10_1938_May.txt`),
  required and removed by `1_Mechanized_Corps_decision` (production from 1940.02.01) and
  `Motorized_Brigades_1940_Nov_decision` (from 1940.07.01). The second has to wait until
  `16_Tank_Corps_decision` (1942.06) makes a new one, which delays `22_Mechanized_Corps_decision`
  (1941) and everything after it.
- Conflict over `Istrebitel'no-Protivotankovyy B-n 36-y TB`: one copy
  (`SOV/Tank_Brigade_36_1941_Dec.txt`), required and removed by `22_Tank_Corps_decision`
  (1942.04.10) and `2nd_Mech_Corps_1942_decision` (1942.05.01). If the 22. TC is lost, so are
  `5th_Mech_Corps_1942`, `5th_Mech_Corps_1943`, `6th_Guards_Mechanized_Corps_1943`,
  `Guards_TB_32_33`, `8th_Mech_Corps_1943` and `9th_Guards_Mechanized_Corps_1944`; if the
  2. MC is lost, so is `7th_Guards_Mechanized_Corps_1943`.
- `7th_Guards_Mechanized_Corps_1943_decision` requires and removes
  `Transportnyy B-n 219-y Tank. Brigady`, which only the 1. MC's OOBs create
  (`SOV/Mech_Corps_1_1942_Sept.txt`). That breaks `1st_Mech_Corps_1943_decision` and
  `1st_Mech_Corps_1944_decision`. It also requires `12-y Tankovyy Polk` and
  `13-y Tankovyy Polk`, which `2_Guards_Cav_Corps_decision` and `4_Guards_Cav_Corps_decision`
  remove.
- Conflict over the 49. Mech. Brigade (`Shtab-K. 49-y Mekh. Brigady` and its units):
  `5th_Mech_Corps_1943_decision` removes them, `6th_Guards_Mechanized_Corps_1945_decision`
  requires them.
- `SOV/Guards_Cavalry_Division_7_1942_Jan_build.txt` is the **1st Guards Moscow Rifle
  Division**, not the 7th Guards Cavalry Division: production mode builds the wrong unit.

### Duplicate names - work today, fragile
With two units of one name, `remove_brigade` may take the one in the other formation.
- `Batal'on Boevogo Obecpecheniya 21-y TTB` appears twice in
  `SOV/Heavy_Tank_Brigades_1939_upgrade.txt`; the 10th heavy tank brigade's should presumably
  be `10-y`.
- `39-y Otdel'nyy Sap'ornyy B-n` is in both `SOV/Mech_Corps_5_1943_Aug.txt` and
  `SOV/Mech_Corps_9_1943_Aug.txt`.
- `406-y Otdel'nyy Gv. Minomotnyy D-n` is in both `SOV/Mech_Corps_5_1943_Aug.txt` and
  `SOV/Tank_Corps_18_1943_June.txt`.

### Build file and spawn file disagree - nothing requires these names yet
- `D-ny` in the `_build`, `B-ny` in the spawn file: `Guards_Mech_Corps_7_1943_Aug`,
  `Mech_Corps_1_1944_Aug`, `Guards_Mech_Corps_9_1944_Sept`.
- `Tyazhelyy` / `Tyazholyy`: `Tank_Corps_9_1944_march`.
- `Old_Mech_Corps_25_1941_March_build.txt` and `Old_Mech_Corps_26_1941_March_build.txt`
  contain units their spawn files don't. Needs a look.

## Other countries
- Romania: `Divizia_1_Blindata_1944_decision` requires `Rgt. 8 Pioneri Moto`, which only its
  own result creates.
- Italy: `ITA/ITA_Albania_occupation.txt` spells `3o Rgt. Granatieri` with a non-breaking
  space, the `_build` with a normal one. Nothing requires it yet.
- Probably intended, listed so they aren't chased again: Japan's `japan_rebel_hack_2`
  requires `02Hack`, a lock that never passes. The battleship and carrier `_build` files
  (ENG, USA, FRA, GER, ITA) create model 0 where the spawn files create model 4.
