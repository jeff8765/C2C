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
