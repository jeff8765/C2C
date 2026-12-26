ACCEPTED (after fixes, 2026-11-15 00:33) - both FIX applied: Motor Torpedo Boat iCombat 42 at cost 950; its text now reads "MAS 15, one of a pair of boats led by Luigi Rizzo, torpedoed ... Szent Istvan, which capsized off the island of Premuda"; hz_validate 0 / 0, validate_r8 0 / 0, verify_mc 0 errors

# Review of batch MC (fourteen units, Industrial and Atomic)

Reviewer: r8-rev-units. Read: `notes_MC.md` (all), `_work\gen_mc.py` (table), `_work\diff_out.txt` (spot), staged XML,
the pedia texts. Checker: `content\r8\review\_work\r8-rev-units\units_check.py` (output `out_MC.txt`) plus live
collateral / strength values of the guns and ships around x64-x81.

Runs: `hz_validate` 0 / 0; `validate_r8` 0 / 0; `verify_mc` 0 errors; `names_r8 --batch MC` 0 clashes; my checker 0
problems (14 units, 15 merge entries, 14 art defines).

## Findings

1. **FIX - Motor Torpedo Boat is the strongest sea unit per hammer of its columns.** `UNIT_HZ_MOTOR_TORPEDO_BOAT`
   (x80): strength 48 for 950 hammers, 6 moves, withdrawal 40, +50 against Dreadnought / WW2 Battleship / Cruiser /
   Heavy Cruiser. Around it: Torpedo Boat 40 / 710 (x70), WW1 Destroyer 46 / 1,150 (x80), Battlecruiser 48 / 1,100,
   Dreadnought 48 / 1,150 (x78). It matches the capital ships' strength at 15-20 percent less cost, and with the civic
   gate dropped and ATTACK_SEA / RESERVE_SEA opened the AI will build it for every sea role. A motor boat's strength
   is its torpedoes against big ships (the +50 already says so), not its hull. **Do:** `iCombat` 42 (just above the
   Torpedo Boat; still 63 against the capital ships) with cost 950, or keep 48 and raise the cost to about 1,150.
2. **FIX - Motor Torpedo Boat text, one place.** "on 10 June 1918 MAS 15, commanded by Luigi Rizzo, torpedoed and sank
   the Austro-Hungarian battleship Szent Istvan off Pula": she was sunk off the island of Premuda (she had sailed from
   Pola), and Rizzo led the MAS unit while the boat itself was commanded by Armando Gori (en.wikipedia.org "SMS Szent
   Istvan"). **Do:** e.g. "on 10 June 1918 MAS 15, of a flotilla led by Luigi Rizzo, sank the Austro-Hungarian
   battleship Szent Istvan off the island of Premuda".
3. **NOTE - the three deliberate deviations the coordinator asked about.**
   * MTB: dropping the Torpedo Boat's NotUnitAIs is right (the live entry forbids RESERVE_SEA while allowing it, and
     forbids ATTACK_SEA); dropping the civic gate (Mercantilism / Nationalist / Feudal / Monarchy / Despotism) is right
     for a 1940s boat - but together they are why finding 1 matters. `PIRATE_SEA` stays listed though the boat is not
     always-hostile, so the AI's capability test never trains it for that role - harmless.
   * Mounted Rifles keep terrain defence (no `bNoDefensiveBonus`): true to men who fought dismounted; strength 30 at x73
     sits between Cavalry 27 and Trench Cavalry 33, UnitAIs only ATTACK / PILLAGE, so the AI will not turn them into
     city garrisons. Accept.
   * Francs-Tireurs keep the live Partisan's always-hostile, hidden-nationality character and its crime (+15 city /
     +25 plot): consistent with the unit they replace in the line (Partisan x63 -> Guerrilla x80). Accept; the help
     text should (and does) say they raise crime where they stand.
4. **NOTE - model scales** (smaller than each clone: Motor War Car 0.36 vs 0.40, MTB 0.40 vs 0.52, Tramp Steamer 0.72 vs
   0.92, Survey Ship 0.16 vs 0.18) are sensible; untested in the game, cosmetic.
5. **NOTE - engine.** Map category EARTH on all, own group-0 defines, live technologies, UnitAIs consistent, the 15
   merge entries `Type` + `UnitUpgrades` + `FormationType` DEFAULT with no lost tag on any live definition. Collateral of
   the Rifled Field Gun (90 / limit 55 / 5 units) and Flame Pioneers (75 / 25 / 2) sit inside the live range (Heavy
   Cannon 100 / 60 / 7, Light Artillery 75 / 50 / 4, Flamethrower 100 / 30 / 3).
6. **NOTE - quotation and facts.** The one quotation is real and correctly attributed: Encyclopaedia Britannica 11th
   edition, "Mounted Infantry" (vol. 18 p. 940), quoted in en.wikipedia.org "Mounted infantry". Spot-checked: Fiedler
   1901, Reddemann 1907, first use 26 February 1915, Hooge 30 July 1915; 1.5 million bison shipped in the winter of
   1872-73, Martha 1 September 1914, Lacey Act 1900 ("within a decade fewer than a hundred bison" is loose - the low
   point was the late 1880s - acceptable); white rhino and Operation Rhino (Harthoorn, Player, etorphine named at museum
   level); Nansen 1888 and 86 degrees 14 minutes, Amundsen 19 October / 14 December 1911 with 52 dogs; Wien sunk at
   Trieste December 1917; Victorian Mounted Rifles 1885, Beersheba 1917; francs-tireurs and Fontenoy-sur-Moselle
   22 January 1871. ASCII only.
7. **NOTE - cross-batch edges wanted** (to `unit_links.tsv`): MB Survey Barque (x64) -> MC Survey Ship (x68) - same
   EXPLORE_SEA role, the MC author agrees; MB Packet Ship (x63) -> MC Tramp Steamer (x68) - both merchant ships, closes
   Clipper -> Packet -> Tramp -> Liberty; optional MB Sappers (x62) -> MC Rifled Field Gun (x71). Grain Barge and
   Pontoon Train have no MC successor (keep their live targets / none).
