# Batch KA - fact check (r12-ka, 2026-12-01)

Every name, date and figure in the KA texts (`texts_KA.tsv`) against an encyclopedia page fetched by me today with
`_work\fetch_ka.py` (Wikipedia API plain-text extracts; the saved copies are `_work\src\*.txt`, each with its URL in line
1). No quotation is used in any text. Help lines describe game rules only (ENGINE_BUILD_R15.md, works.tsv), not history.

| text | claim | source (file, line / passage) | verdict |
|---|---|---|---|
| Channel Works pedia | dry south of Mesopotamia needed irrigation | `en_Irrigation_in_Mesopotamia.txt` (title "Agriculture in Mesopotamia") 4: "Southern or Lower Mesopotamia ... received almost no rain and required large scale irrigation works" | OK |
| | first signs of irrigation about 6000 BC at Choga Mami | same, 37: "The first archaeological signs of irrigation in Mesopotamia appear around 6000 BC at Choga Mami" | OK |
| | largest canals fed from the rivers, smaller canals, down to ditches | same, 38: "The largest of these were fed directly from the rivers and supplied water to smaller canals which supplied yet smaller channels, all the way down to small irrigation ditches" | OK |
| | sediment raised the river beds above the plain, water flowed out | same, 38: "The sediment carried in the rivers meant that their beds were higher than the fields on the floodplain, so the water could be brought to the field..." | OK |
| | Mari tablets, 18th century BC, clay cleared from the canal mouth; barriers of wooden piles and reeds | same, 39: "tablets from the first half of the 18th century BC ... the 'mouth' ... deposits of clay had to be removed ... a barrier made out of wooden piles (tarqullum), reinforced with bundles of reeds and brush" | OK ("held its level": "controlled the flow of water from the river and thus the water level of the canal") |
| Reservoir Works pedia | Sri Lankan tank cascade system, 1st millennium BCE | `en_Tank_cascade_system.txt` 4: "Originating in the 1st millennium BCE" | OK |
| | thousands of small tanks draining to large reservoirs; rain and runoff | same, 3: "a network of thousands of small irrigation tanks ... draining to large reservoirs that store rainwater and surface runoff" | OK |
| | wewa (Sinhala) = tank | same, 3 and Etymology: "wewa ... translated into English as 'tank'" | OK |
| | paddy and livestock in the dry zone, drought and flooding | same, 3: "agriculture possible in the dry-zone, where periods of drought and flooding otherwise make it difficult to support paddy fields and livestock" | OK |
| | central administration 3rd-13th century; small systems kept up later | same, 4: "Centralized bureaucratic management of large-scale systems was implemented from the 3rd to the 13th centuries. Small-scale systems continued to be well-maintained up until the abolishment of compulsory labor" | OK |
| | reservoirs 2.7 percent of the island | same, 4: "The reservoirs total to 2.7% of the country's surface area" | OK |
| Barge Canal pedia | canal = artificial river, levels held by dams and locks | `en_Barge_canal.txt` (title "Canal") 3-4: "can be thought of as artificial rivers ... a series of dams and locks that create reservoirs of low speed current flow ... levels" | OK |
| | Canal du Midi: royal edict October 1666, wheat trade, Riquet, 1666-1681 | `en_Canal_du_Midi.txt` 6: "Colbert authorized the start of work by royal edict in October 1666, with the aim of developing the wheat trade, under the supervision of Pierre-Paul Riquet, and construction lasted from 1666 to 1681" | OK |
| | 240 km, Toulouse to the Mediterranean | same, 3 and 5: "a 240 km (150 mi) long canal"; "the portion initially constructed from Toulouse to the Mediterranean" | OK |
| | water from the Montagne Noire to the Seuil de Naurouze, highest point | same, 6: "to convey water from the Montagne Noire (Black Mountains) to the Seuil de Naurouze, the highest point of the canal" | OK ("so that the summit level never ran dry" is my paraphrase of why water had to be brought to the highest point) |
| | with the Garonne lateral canal joins Atlantic and Mediterranean | same, 4: "along with the 193 km long Canal de Garonne, forms the Canal des Deux Mers, joining the Atlantic to the Mediterranean" | OK |
| | one of the oldest canals of Europe still in use | same, 6: "one of the oldest canals of Europe still in operation" | OK |
| Ship Canal pedia | ship canal vs barge canal: deeper water, higher bridges, ships draw more | `en_Ship_canal.txt` 6: "Ships capable of navigating large bodies of open water typically have more draft, and are higher above the water ... A ship canal therefore typically offers deeper water and higher bridge clearances than a barge canal" | OK |
| | Eider Canal, 1784, Christian VII, 29 m wide, 3 m deep, 300 tonnes | `en_Kiel_Canal.txt` 8: "Completed during the reign of Christian VII of Denmark in 1784 ... only 29 m (95 ft) wide with a depth of 3 m (9.8 ft), which limited the vessels ... to 300 tonnes" | OK |
| | Kiel Canal 1887-1895, 98 km, Elbe mouth to Kiel Fjord, saves 460 km around Jutland | same, 3-4: "98-kilometer-long ... from Brunsbuettel, at the mouth of the Elbe, to Holtenau, on the Kiel Fjord ... constructed between 1887 and 1895"; "reduces the journey ... by 460 km ... bypass the Jutland peninsula" | OK |
| | "across the same peninsula" | same, 3 and 8: both in Schleswig-Holstein, both from Kiel to the North Sea side | OK |
| Empoldering Works pedia | polder = low land enclosed by dikes; three kinds (lake / sea bed, flood plain, drained marsh) | `en_Polder.txt` 3-6 | OK |
| | water pumped out or let out through sluices at low tide; drained peat sinks | same, 7: "pumped out or drained by opening sluices at low tide ... Polder land made up of peat ... will sink" | OK |
| | as much as a fifth of the Netherlands reclaimed | same: "as much as 20% of the land area has at some point in the past been reclaimed from the sea" | OK ("from the water": the source says "from the sea") |
| | word adopted in thirty-six languages | same, Etymology: "The word has been adopted in thirty-six languages" | OK |
| | koogs in Germany | same, 6: "also known as koogs, especially in Germany" | OK |
| Hydraulic Fill Works pedia | land reclamation also called land fill; from sea, river bed, lake | `en_Land_reclamation.txt` 3 | OK |
| | simplest method: heavy rock, then clay and earth | same, 11: "filling the area with large amounts of heavy rock or cement, then filling with clay and dirt until the desired height is reached" | OK |
| | dredgers pump sand ashore through long pipes or blow it in an arc (rainbowing) to make land | `en_Trailing_suction_hopper_dredger.txt`, Discharging: "pumped via long hoses over great distances (f.i. ashore)"; "Rainbowing ... This is often used to create land" | OK |
| | seven islands of Bombay joined over some 150 years | `en_Land_reclamation.txt` 53: "It took over 150 years to join the original Seven Islands of Bombay" | OK |
| | Singapore 581.5 -> 725.7 km2, 1960-2019, a quarter | same, 89: "increased by 25% from 581.5 square kilometres in 1960 to 725.7 in 2019" | OK |
| | Kansai and Hong Kong airports on artificial islands | same, 267: "Kansai International Airport (in Osaka) and Hong Kong International Airport are examples" | OK |
| Levelling Works pedia | cut and fill: rail, road, canal; cuts roughly match fill of nearby embankments | `en_Cut_and_fill.txt` 3 | OK |
| | dig, relocate, compact; keep a grade | same, Overview: "It costs resources to excavate material, relocate it, and to compact ... while also taking into account ... maintaining a specified grade over the route" | OK ("spread" is my word for preparing the fill) |
| | levelling a hill for fields or a town is the same craft | my framing for the game work; no historical claim | - |
| Desert Greening Works pedia | deserts nearly a fifth of Earth's land, some growing | `en_Desert_greening.txt` 3: "make up nearly a fifth of the Earth's landmass, areas that recently have been increasing in size" | OK |
| | purposes: farming, forestry, systems that support life | same, 3 | OK |
| | Negev: research centres, drip irrigation, treated wastewater | same, 58 | OK |
| | Three-North Shelter Forest Program against the Gobi, largest artificial forest | same, 63-64 | OK |
| | Helmand scheme reduced inflow to Lake Hamun; with drought, wetland to salt flats | same, 44: "significantly reduced the water flowing from the Helmand River into Lake Hamun and this, together with drought, was cited as a key reason ... degenerated since 1999 from a wetland ... into salt flats" | OK |
| Mud Mill pedia | bucket dredger one of the oldest tools of hydraulic engineering, first driven by men or animals | `nl_Baggermolen.txt` (title "Emmerbaggermolen") 7: "een van de oudste werktuigen in de waterbouw welke aanvankelijk door spierkracht van mens of dier aangedreven werd" | OK |
| | endless chain of buckets round a ladder, scraping the bottom; spoil tipped into a chute, then into a barge alongside | same, Werking: "emmerladder ... ketting zonder eind ... om de grond van de rivier- of zeebodem af te schrapen"; "bij het kantelen ... opgevangen in een stortbak ... stortgoten voeren de opgebaggerde grond af in een, naast de molen, liggende bak of beun" | OK |
| | harbours and canals silt up again: dredging is mostly maintenance | `en_Dredging.txt` 25: "Most dredging is for this purpose" (waterways threatened to become silted) | OK |
| | 1750 iron buckets in France; first steam dredger 1796 | `nl_Baggermolen.txt` 7: "In 1750 werd in Frankrijk de eerste ladderbaggermolen van ijzeren emmers voorzien. In 1796 werd de eerste stoombaggermolen gebouwd" | OK (the source's "after a design by James Watt" is NOT used) |
| | the name "Mud Mill" (Dutch moddermolen) | the plan (units.tsv) names it; the English and Dutch pages "Moddermolen" could not be fetched (missing); the text never uses the word "moddermolen" or any Amsterdam detail of the plan's idea line, which stays unverified | name kept as a plain English description |
| Suction Dredger pedia | trailing suction hopper dredger: drag head like a vacuum cleaner, water jets, pumps, hopper, water overboard | `en_Trailing_suction_hopper_dredger.txt`, Loading | OK |
| | under way while dredging | same: "The vessel should always have a positive speed over the ground" | OK |
| | discharge by doors (dumping), pumping ashore, rainbowing | same, Discharging | OK |
| | came into use in the 1870s and displaced bucket dredgers | `nl_Baggermolen.txt` 7: "In de jaren 1870 kwamen sleephopperzuigers in gebruik en deze verdrongen de emmerbaggermolens" | OK ("most": the same line says only a few dozen still work) |

Not used although fetched: Beemster (1609-1612 drained by windmills: a KB wonder subject), Embankment dam, Reservoir,
Irrigation, Canal, Steam shovel, Panama Canal, Desert greening's Toyama paragraph (a person's biography not needed).
