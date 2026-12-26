ACCEPTED (r8-rev-units, 2026-11-15) - no BLOCKER, no FIX; notes only (NS's own two fixes are in REVIEW_NS)

# Review of batch MS ("the Fleet of Sol": 20 role units + 6 flagships, 6 merge edges), read together with NS

Reviewer: r8-rev-units. Read: `notes_MS.md` (all), `_work\gen_ms.py` (table, edges), `_work\text_ms.py` (all 26
texts), staged XML. Checker: `content\r8\review\_work\r8-rev-units\units_check.py` (output `out_MS.txt`). Engine read
for this review: `CvGlobals.h` 272-294 / `CvGlobals.cpp` 2833-2875 (delayed resolution of merged lists),
`CvUnitInfo.cpp` 383-407 (destructor), `CvUnit.cpp` 10274-10394 (trade mission), 13111-13131 / 13612-13616 (combat
modifiers), 11598-11640 / 12029 (upgrade, canMove), `CvUnitAI.cpp` / `CvPlayerAI.cpp` (carrier AI roles).

Runs: `hz_validate` 66 errors - all six `UNITCOMBAT_HZ_SPACE_*` of NS, a tool limit; `validate_r8` 0 errors / 5
warnings (costs against column medians inflated by worldships - explained in the notes); `verify_ms` all checks
passed; `names_r8 --batch MS` 0 clashes; my checker: only "MERCHANT-only" on Ice Hauler and Shuttle Courier
(human-only by design, as UN's freighters).

## Findings

1. **NOTE - NS and MS merges on the same six live units unite correctly (the coordinator's check).** Load order in
   `Modules\Horizons`: `zDepend_Horizons_MS_...` before `zDepend_Horizons_NS_...`. The MS entry (Type + UnitUpgrades +
   FormationType DEFAULT) is read into a new object that copies the live one (`copyNonDefaults`); the NS entry
   (Type + SubCombatTypes + FormationType DEFAULT) then copies that merged object. `SubCombatTypes` is a plain vector
   union (`CvUnitInfo.cpp` 5539). `UnitUpgrades` is a delayed-resolution vector: `copyNonDefaultDelayedResolutionVector`
   re-registers the target's own pending names at their new addresses and registers every copied element under the
   source's pending name (`CvGlobals.h` 272-294), and the deleted old object unregisters its elements in its destructor
   (`CvUnitInfo.cpp` 397) - so a chain of two (or more) merges keeps every upgrade, with no write into freed memory at
   `resolveDelayedResolution`. `FormationType` DEFAULT in both entries hands the live value through. The same holds for
   the other doubly merged live units (Worker: MA + MB + Megafauna; Clipper Merchant and Falconet: MB + MC). Game test
   (notes test 3): the Patrol Corvette's pedia shows both sub-combats and the Escort Frigate upgrade.
2. **NOTE - sub-combats exactly per NS's rule** (`staging\NS\subcombats_NS.tsv`, row "ms"): escorts, interceptors,
   probe and police HULL+ESCORT; monitors and flagships HULL+CAPITAL (Korolev and Ride also CARRIER); carriers, repair
   and hospital ships HULL+CARRIER; marines INFANTRY only; civil craft HULL+CIVIL. The interceptors' `UnitCombatMods`
   against SPACE_CAPITAL / SPACE_CARRIER work on sub-combats: combat modifiers are summed over every unit combat the
   opponent has (`CvUnit.cpp` 13111-13131), so they hit the Attack Ship once NS's merge gives it CAPITAL.
3. **NOTE - interceptors and land carriers (the coordinator's question).** The AI loads aircraft onto carriers only
   through the pair UNITAI_CARRIER_AIR (DOMAIN_AIR) -> UNITAI_CARRIER_SEA (`CvUnitAI.cpp` 9622-9635, 10030 ff., 23281);
   a DOMAIN_LAND interceptor can never hold CARRIER_AIR (domain test of `AI_unitValue`). So the AI never loads them -
   the notes' guess is right. Nothing is wasted: the AI still trains and uses interceptors as COUNTER / ATTACK hulls
   (their +50 / +60 against capital ships gives COUNTER its required combat bonus) and carriers as RESERVE / ESCORT /
   CITY_DEFENSE hulls that heal spacecraft. Carrying is a human-only convenience by design; making the AI use it would
   need a new carrier routine in the DLL - not worth it. Accept as is.
4. **NOTE - Shuttle Courier trade mission in megacities (the coordinator's question).** `getTradeGold` =
   (iBaseTrade + profit) x foreign city population / 10 x up to 2 for distance x the trade-mission modifiers x game
   speed; only in another team's city; the unit returns to its city of origin (+0.1 XP) and can go again. At 60 it
   is half the live Freight (120) and equal to the Supply Train (60) on the same formula, so megacity scaling is the
   live mechanic, not a new one; human-only; the player's treasury (over a billion gold) is not moved by it. Accept.
5. **NOTE - Final Frontier hulls never shown in C2C** (Destroyer, Cruiser, Battleship, Fighter, Bomber, Planetary
   Defense, Construction Ship, the II / III variants): `fScale` and the other art values are the Final Frontier mod's
   own; the hulls UN / OU already use from the same set (Carrier, Stealth Ship, Colony Ship, Invasion Ship, Starbase,
   Scout) were seen in the game. Team colour follows the BtS model. Cosmetic; keep notes test 8 (pictures).
6. **NOTE - play.** The new warships are dearer per point of strength than the live P2K hulls (Attack Ship 180 / 4,850
   is the cheapest strength in space; Escort Frigate 190 / 8,000, Bombardment Monitor 225 / 9,800), so nothing outclasses
   the live line; they bring the roles the live hulls lack (counter, collateral, healing, police, recon) and the
   cislunar / Jovian yards that cannot build the SOLAR_SYSTEM-only Attack Ship. Flagships are world units
   (`iMaxGlobalInstances` 1, not purchasable). Ice Hauler 2,520 food for 3,600 = the Volatiles Tanker's 70 percent.
   Bombard 25 / 40 / 50 and collateral 60-100 sit with the Earth Stellar units (Diamondoid Tank and Arsenal Ship 45).
7. **NOTE - immobile edges.** Cislunar Infantry -> Swarm Guardian (decided by the coordinator): `canUpgrade` needs
   `canMove()` (moves used < max moves, `CvUnit.cpp` 12029); an immobile unit with zero max moves can therefore never
   upgrade, one with moves (Deep Space Infantry has 3) can. Harmless either way.
8. **NOTE - facts.** No quotation; all six flagship namesakes dead (Gagarin 1968, Goddard 1945, Johnson 2020, Ride
   2012, Korolev 1966, Tsiolkovsky 1935). Checked: Project Orion July 1958 - 1964 (en.wikipedia.org "Project Orion
   (nuclear propulsion)": cancelled 1964 after the 1963 treaty, among other reasons - the text's "ended the project" is
   a fair short form); Macon 1933-1935 and 12 February 1935; Ely 1910 / 1911, Argus 1918; ASM-135 and Solwind
   13 September 1985; Brilliant Pebbles 1987-1993; Lunar Orbiter 1966-67; New Horizons 14 July 2015; Leonov 18 March
   1965, McCandless 7 February 1984; Skylab 1973 and Hubble servicing 1993-2009; MEV-1 25 February 2020; X-38 1999-2002;
   Revenue Cutter act 4 August 1790, Outer Space Treaty art. VIII, ISS agreement 1998; Hayabusa 13 June 2010,
   OSIRIS-REx 24 September 2023; LCROSS 9 October 2009; Pony Express, Regulus mail 8 June 1959; Goddard 16 March 1926
   (12 m, 2.5 s) and the Times correction 17 July 1969. The ASM-135 text names the pilot (Wilbert D. Pearson): an
   officer in an official test, public record - acceptable; drop the name if you prefer the rule's safe side. Korolev
   "survived the Soviet labour camps of the 1930s": he was arrested in 1938 and held until 1944 - "of the late 1930s
   and the war years" would be exact (optional).
