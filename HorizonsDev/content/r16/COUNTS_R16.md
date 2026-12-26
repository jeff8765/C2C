# Round 16 "Sunward" - the numbers (from HZ\final, 2026-12-08)

Counted by `content\r16\tools\count_r16.py` from the `final\` that Stage B assembled (the files an install copies; step S6 of
`INSTALL_R16.md`). It covers the module and text files of the six batches of the unit (SW SU ST MF DY SF), MF's model files,
the round-16 pictures and the generated entries in the shared art-define file. SP is pictures only and has no files of its own.

Definitions:
- **Marker building:** a building with no PrereqTech and an iCost of 0 or less. HzSunward sets and clears it in a city; nobody builds it.
- **Sparse merge entry:** an entry in a `zDepend_` file. It restates one or two tags of a Type that already exists, and adds no new thing.

Round 16 has **no technology, no World or National Wonder, no project and no civic of its own**: the tech unit stays round 15's.
What a player meets:
- four kinds of map feature, with their variants (fields, berths, veils, quarries);
- two worker builds with their improvements;
- one unit, the Collector Cohort;
- the stage markers;
- 18 stories;
- the Swarm tab.

## By kind

| Kind | Number |
|---|---:|
| marker building | 34 |
| map feature | 10 |
| improvement | 2 |
| worker build | 2 |
| unit | 1 |
| event trigger | 19 |
| event outcome | 37 |
| building art define | 33 |
| feature art define | 10 |
| unit art define | 1 |
| hint | 6 |
| Pedia concept | 1 |
| model / texture files | 48 |
| technologies of its own | 0 (the tech unit stays round 15's) |
| sparse merge entries (zDepend_ files, onto existing Types) | 5 |
| text entries | 244 |
| generated entries in the shared building art-define file (final) | 1 |
| pictures in final: buttons / event pictures | 13 / 6 |

## By batch

| Batch | Files in final (module + text) | What | Model files | Python | Text entries |
|---|---:|---|---:|---|---:|
| SW | 3 | 1 event outcome, 1 event trigger | 0 | HzSunward.py (71,044 bytes, 2404 lines); HzSunwardData.py (11,002 bytes, 169 lines) | 19 |
| SU | 1 | - | 0 | HzSunwardScreen.py (28,334 bytes, 865 lines) | 38 |
| ST | 3 | 33 building art define, 33 marker building | 0 | - | 99 |
| MF | 10 | 1 Pedia concept, 10 feature art define, 6 hint, 2 improvement, 10 map feature, 1 unit, 1 unit art define, 2 worker build | 48 | - | 31 |
| DY | 4 | 1 marker building | 0 | - | 3 |
| SF | 3 | 36 event outcome, 18 event trigger | 0 | - | 54 |

## The buildings

| Batch | Kind | Type | Technology | iCost |
|---|---|---|---|---:|
| ST | marker building | BUILDING_HZ_SW_FIRST_FIELD | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_STAGE_1 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_STAGE_2 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_STAGE_3 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_STAGE_4 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_STAGE_5 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_BEAM_R_B1 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_BEAM_R_B2 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_BEAM_R_B4 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_BEAM_R_B8 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_BEAM_R_B16 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_BEAM_R_B32 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_BEAM_R_B64 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_BEAM_R_B128 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_BEAM_I_B1 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_RECTENNA_B1 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_BEAM_I_B2 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_RECTENNA_B2 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_BEAM_I_B4 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_RECTENNA_B4 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_BEAM_I_B8 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_RECTENNA_B8 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_BEAM_I_B16 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_RECTENNA_B16 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_BEAM_I_B32 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_RECTENNA_B32 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_BEAM_M_B1 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_BEAM_M_B2 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_BEAM_M_B4 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_BEAM_M_B8 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_BEAM_M_B16 | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_FEED_LEDGER | NONE | -1 |
| ST | marker building | BUILDING_HZ_SW_FEEDSTOCK | NONE | -1 |
| DY | marker building | BUILDING_HZ_SW_KEYSTONE | NONE | -1 |

## Sparse merge entries (zDepend_ files)

| Batch | Entry | Type | Tags it sets |
|---|---|---|---|
| MF | UnitInfo | UNIT_HZ_SWARM_RIGGER | Builds BUILD_HZ_SW_OPEN_QUARRY, FormationType FORMATION_TYPE_DEFAULT |
| MF | UnitInfo | UNIT_HZ_ORBITAL_ASSEMBLY_SWARM | Builds BUILD_HZ_SW_OPEN_QUARRY, FormationType FORMATION_TYPE_DEFAULT |
| MF | UnitInfo | UNIT_HZ_BELT_PROSPECTOR | Builds BUILD_HZ_SW_OPEN_QUARRY, FormationType FORMATION_TYPE_DEFAULT |
| DY | BuildingInfo | BUILDING_DYSON_SWARM_COORDINATOR | iCost 80000 |
| DY | TechInfo | TECH_KARDASHEV_ASCENSION | iCost 650000 |

## Pictures in final

Buttons (`Art/Interface/Buttons/Horizons`): hz_sw_beam_industry.dds, hz_sw_beam_mirror.dds, hz_sw_beam_research.dds, hz_sw_collector_cohort.dds, hz_sw_feat_berth.dds, hz_sw_feat_field.dds, hz_sw_feat_quarry.dds, hz_sw_feat_veil.dds, hz_sw_feedstock.dds, hz_sw_first_field.dds, hz_sw_keystone.dds, hz_sw_receiver.dds, hz_sw_stage.dds

Event pictures (`Art/Event_Images/Horizons`): hz_sw_ev_beam.dds, hz_sw_ev_fields.dds, hz_sw_ev_glitter.dds, hz_sw_ev_mirrors.dds, hz_sw_ev_quarry.dds, hz_sw_ev_rings.dds

MISSING in final: none

## Cross-checks at Stage B

- **`final\` against before the assembly:** 95 files added (18 module, 6 text, 3 Python, 48 model, 13 buttons, 6 event pictures, plus SW's payload `patches\SW\blocks_SW.md`).
  - Changed: the shared `Horizons_CIV4ArtDefines_Building.xml`, which gains the Keystone's generated entry, and `weave\emit_summary.json`.
  - Removed: 0.
  - Logs: `tools\_stageb\live\s6_final_diff.txt`.
- **Cross-references** (`tools\_stageb\xref_final_r16.py`): 18 module files of the round, with 144 art paths, 46 ArtDefineTags and 197 text keys. 0 problems.
  - Paths of core unit art inside the FPK packs count as resolved when an installed art-define file already names them.
- **Validators:** `validate_r16.py` reports ERRORS 0 on each batch alone and on the six together (warnings: 2 for SU, `[+]` / `[-]` markup in one hint; 7 for MF's layer check, about older rounds' improvement pairs). Log: `tools\_stageb\live\s4_validate.txt`.
