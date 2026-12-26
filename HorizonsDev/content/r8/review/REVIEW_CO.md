ACCEPTED (after fixes, 2026-11-15) - 7 fixes applied by the reviewer through `_work\gen_co.py` (texts, one quotation, three population gates); no redesign needed

# Review of batch CO (the Home: 7 technologies, 10 ordinary buildings incl. 2 space, 4 World Wonders, capstone)

Reviewer: r8-rev-threads-4, 2026-11-15 (lean rules of `DECISIONS_R8.md`). Read: `notes_CO.md`, the generator's table,
the generated XML, `rehome_CO.tsv`, `staging\YP\preparedness_block.md`. Generator re-run against the final plan
(Suburbia now Industrial, cost column 70: Zoning Board and Adventure Playground 870, Levittown 5,220). Tools at the
end: `verify_co.py` 0 problems; `validate_r8.py` 0 errors / 0 warnings; `names_r8.py --batch CO` 0 clashes.
Scratch: `content\r8\review\_work\r8-rev-threads-4\peers_CO.txt`.

## Findings

1. FIX (applied) - `TECH_HZ_SUBURBIA`: after the plan's move it leads to Franchises and New Urbanism, no longer to
   Megacities (the checker failed on it). Pedia: the last sentence now has the highway motel and drive-in chains
   growing "by selling Franchises" and keeps the Congress for the New Urbanism; strategy names both technologies.
2. FIX (applied, coordinator's instruction) - `TECH_HZ_AIR_CONDITIONING` quotation: the Lee Kuan Yew sentence rests on a
   secondary source only (NPQ interview not reachable). Replaced by the opening of Carrier's patent 808,897 "Apparatus
   for Treating Air" (granted 2 January 1906), checked on Google Patents: "The object of the invention is to provide an
   efficient practical apparatus... which will thoroughly separate all solid impurities, floating particles, and
   noxious material from the air..." - Willis Carrier, 1906 (217 characters). The pedia's last clause (Singapore's
   prime minister cooling his civil service first) came from the same interview and was dropped too.
3. FIX (applied) - same pedia, against Wikipedia "Air conditioning": Galson's window unit sold more than 43,000 "by
   1947" (not "in 1947"); the Sun Belt share rose from 24 to 30 percent: "three in ten", not "almost a third".
4. FIX (applied, story rule) - `TECH_HZ_WATER_CLOSETS_PEDIA` told Harington's privy and The Metamorphosis of Ajax, the
   anecdote of story `ZG_E04_AJAX`, as one example among several: now "Flushing privies were built here and there from
   the end of the sixteenth century"; Cumming, Bramah, Jennings and the Great Stink stay. (Harington stays a great-
   person name.)
5. FIX (applied, story rule) - `TECH_HZ_HOME_APPLIANCES_PEDIA`: Booth's horse-drawn cleaner driven to customers' houses
   is story `ZG_E05_PUFFING_BILLY`; reduced to "Powered suction cleaners appeared in England in 1901".
6. FIX (applied, story rule) - `TECH_HZ_GROWN_ARCHITECTURE_PEDIA`: the mycelium tower at MoMA PS1 (2014) is story
   `ZG_E08_MUSHROOM_TOWER`; now "architects have raised pavilions of them".
7. FIX (applied, round-7 finding 9) - Saltaire (a model village: +2 health), Levittown (growth threshold -20 percent) and
   Living Root Bridges (+2 health in the area) carried a continuous `iPrereqPopulation` (8 / 10 / 12): a dip below it
   would switch the housing, health and growth effects off. Now the one-time gate round 7 adopted:
   `ConstructCondition` Greater ATTRIBUTE_POPULATION 7 / 9 / 11 (same sizes, asked only while building). The Frankfurt
   Kitchen keeps its gate (happiness only).
8. NOTE - engine: capstone `BUILDING_HZ_CAPSTONE_HOME` (Deutscher Werkbund) has `bNeverCapture`, no ObsoleteTech, no
   replacement, the tradition block directly before `<MapCategoryTypes>`, counts on Glazier's Shop (3) and Valve Closets
   (2), neither obsolete; per-city pay +3 at most (Glazier +1 gold +1 culture, Valve Closets +1 gold). Home Appliances is
   now the 4th of 7 technologies by column - the middle, as the guide asks. The Werkbund still exists, but as a
   cultural association founded in 1907 it falls under the "long standing" exception of DECISIONS item 2.
9. NOTE - Preparedness: 5 sources [Zoning Board 2, Telecare 2, Cooling Centre 5, Mycelium Habitat 10 (Moon / Mars, the
   space source YP asked for), capstone 10], each a constant `PropertySource` without object type inside the building's
   single `PropertyManipulators` block, behind `USE_PREPAREDNESS` - as `preparedness_block.md` prescribes.
10. NOTE - play: ordinary buildings sit inside their columns' envelopes (peers file). Mycelium Joinery's happiness of 5
    percent of population (+20 in a 400-citizen orbital city) lies on the live ladder of round 3's habitats (Stanford
    Torus 4 percent at c108, Cylinder Archipelago 6 at c119). Two whitelist effects in seven (Water Closets iHealth 1,
    Air Conditioning iHappiness 1). Player-wide `BuildingHappinessChanges` on three wonders name live auto-built
    Housing buildings: +1 per such city, bounded.
11. NOTE - re-homes (all earlier, checked by hand): Appliance Store c74 -> c70 (still waits for its Shopping District),
    Living Buildings c114 -> c109 (needs a Megatower), Smart Home District c99 -> c93. Nothing can be stranded by an
    earlier move.
12. NOTE - quotations Seneca Ep. 86 (Gummere), Disraeli 15 July 1858 (Hansard), Rosling (TEDWomen 2010), Mumford (The
    City in History p. 486), Weiser (Scientific American 1991) and Thoreau (Walden, "Economy") are genuine and correctly
    attributed.
