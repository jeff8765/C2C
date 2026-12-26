# Round 8 civics plan - notes (r8-civ-plan, 2026-11-14)

The plan: `content\r8\CIVICS_PLAN_R8.tsv` (48 rows: VP 14, VA 14, VB 20; columns as round 7's plan plus `charter`).
Checker: `research\r8-civ-plan\check_plan.py` (columns, two per category, technology live-enabled / draft / rank-A
scouted with the stated era, quotas, one Stellar charter row, Types and names not live, ASCII) - last run: `OK`.
Names: `research\coordinator\names_r8.py --exact` on all 48 Type=name pairs - exit 0, no clash (the tool does not yet
read the scouts' candidate files: see doubt 1). Era tables below come from `era_table.py` + `era_md.py` (core civic
file + the installed TV / TI module files + the plan; grid columns from `tech_tree_r8.tsv`).

## Quotas (VA + VB, 34 civics)

| era | Classical | Renaissance | Atomic | Information | Nanotech | Transhuman | Stellar |
|---|---|---|---|---|---|---|---|
| civics | 1 | 1 | 5 | 5 | **6** (>= 5) | 12 | 4 (T + S = **16**, >= 16) |

Themes: G62 space law - Asteroid Homesteading, Debris Mitigation, Planetary Protection, Planetary Defense Coalition,
Sol Commons (charter); G63 rights of minds - Cognitive Liberty, Morphological Freedom, Upload Citizenship, Franchise
of Minds, Right to Disconnect, Plural Personhood; G47 unions - Collective Bargaining (round 7 already has
Cooperatives, so no cooperative civic).

## Placement per category (gap = grid columns between neighbouring live / round-7 civics)

* **Government** - Information 104 -> Transhuman 131 (27) is the longest gap: Futarchy (Nanotech 121) and Demarchy
  (Transhuman 125) both fall in it. The Industrial hole (65 -> 79, 14) is shorter and stays.
* **Rule** - Atomic 85 -> Nanotech 112 (27, longest): Open Government (Information, E-Government). Second: quota,
  Stellar (Polycentric Governance, Colony Governance 139; Rule's late gaps are 15-16 everywhere).
* **Power** - Atomic 79 -> Nanotech 113 (34, longest): Trustees of Posterity (Information, Existential Risk Studies);
  Nanotech 113 -> Stellar 141 (28, second): Franchise of Minds (128).
* **Military** - Renaissance 65 -> Information 108 (43, longest): Deterrence (Atomic 81); Nanotech 113 -> Stellar 140
  (27, second): Meaningful Human Control (129).
* **Religion** - Industrial 76 -> Transhuman 125 (49, the longest gap of all 17 categories): split by Interfaith
  Dialogue (84) and Ecotheology (119).
* **Society** - no gap over 17; quota-driven: Morphological Freedom (128) in Nanotech 113 -> Transhuman 129 (16, the
  longest late gap) and Plural Personhood (143, Stellar).
* **Justice** (round 7's) - nothing after 118 (open end, longest): Cognitive Liberty (123); Atomic 85 -> Nanotech 112
  (27): Restorative Justice (Information 105).
* **Economy** - Ancient 26 -> Medieval 47 (21) and Information 103 -> Transhuman 124 (21) tie; quota picks the late
  one: Peer Production (Nanotech, Commons Governance). Second, quota: Asteroid Homesteading (131) in 124 -> 136.
  The Classical hole stays (doubt 6).
* **Welfare** - Industrial 72 -> Information 100 (28, longest): National Insurance (86); Information 100 -> Nanotech
  119 (19, second): Longevity Dividend (116).
* **Currency** - Information 100 -> Transhuman 124 (24, longest): Clearing Union (121); Transhuman 124 -> Stellar 145
  (21, second): Water Standard (129). The Industrial hole (64 -> 81, 17) stays.
* **Workforce** - Industrial 75 -> Information 96 (21, longest): Collective Bargaining (85); Transhuman 128 -> Stellar
  145 (17, second): Right to Disconnect (129, Terra Computer).
* **Education** - Atomic 78 -> Information 100 (22, longest): Mass Higher Education (81). Second, quota: Lifelong
  Learning (Stellar 143) on Gerontocracy, the technology of very long lives; gaps there are 11-13.
* **Language** - Atomic 90 -> Nanotech 120 (30, longest): Plain Language (101); Medieval 50 -> Industrial 76 (26,
  second): Language Academies (62). Language has no late gap worth filling (126, 144 exist).
* **Immigration** - Atomic 85 -> Nanotech 121 (36, longest): Climate Passport (111); Nanotech 121 -> Stellar 139 (18):
  Upload Citizenship (126). (Ancient-Medieval holes stay: doubt 6.)
* **Agriculture** - Nanotech 113 -> Stellar 141 (28, longest): Bioregenerative Farming (129); Ancient 22 -> Medieval
  45 (23, second): Latifundia (34).
* **Garbage** - Atomic 90 -> Nanotech 120 (30, longest): Debris Mitigation (Information, Space Domain Awareness);
  Nanotech 120 -> Stellar 138 (18): Planetary Protection (123).
* **Foreign Affairs** (round 7's) - nothing after Information 105 (open end, longest): Planetary Defense Coalition
  (131) and Sol Commons (Stellar). The Classical-Medieval hole (32 -> 60, 28) stays; Proxeny (the Greek proxenos, a
  citizen who represented another city) was the candidate for it.

## Purpose (VP)

* Default **Endurance**, no technology, no effect. "Survival" is taken: it is the live Welfare default
  `CIVIC_SURVIVAL`. "Self-Preservation" was free but sits next to the live promotion line "Self Preservation
  Promotion Line". Ancient to Information follow the coordinator's seeds; "the eternal city" is Tibullus' urbs
  aeterna (Elegies 2.5.23), Augustus' marble from Suetonius (Augustus 28); "workshop of the world" is used without
  an attributed quotation (its first use is disputed).
* The five destinies sit on technologies of their roads, all live or draft: Swarm - Megastructure Engineering
  (Transhuman 125); Voyage - Beamed Propulsion (r7, Transhuman 130); Garden - Gaia Ecology (Transhuman 128; the
  Garden's first station needs Ecopoiesis); Concord - Interplanetary Federalism (draft, Stellar); Chronicle -
  Cultural Evolution (Stellar 139). When the destiny batches' own technologies exist the coordinator may move them.
* The Concord civic was to be "Perpetual Peace"; the stellar scout proposes a rank-A technology
  `TECH_HZ_PERPETUAL_PEACE` "Perpetual Peace", so the civic is **League of Peace** (Kant's foedus pacificum, second
  definitive article of Toward Perpetual Peace, 1795).
* Purpose has no live anarchy value to inherit (new category). Suggestion for VP: `iAnarchyLength` 1 for the era
  civics and 2 for the destinies, so a civilization does not flip its purpose for free (round 7 run F4: 17 free new
  civics doubled the ordinary AIs' revolutions).

## The Charter civic: Sol Commons (VB, Foreign Affairs, Stellar)

Engine (read): a passed `ForceCivics` resolution raises a GAME-wide counter (`CvGame::processVote`,
`CvGame.cpp:7687-7690`), and `CvPlayer::canDoCivics` (`CvPlayer.cpp:8553-8556`) returns `isForceCivic` for every civic
of a forced category BEFORE the technology test. So once the Charter passes, EVERY player in the game - members, non
members, NPCs - must run Sol Commons and may run it without its technology; a single "never" vote blocks the
resolution (`CvGame.cpp:9357-9364`). Live precedent: the UN's Environmentalism forces `CIVIC_GREEN` (Economy). Hence a
Foreign Affairs civic (the lowest-stakes category with a fitting subject) and a brief for VB: Sol Commons must be
bearable for anyone forced into it - trade, goodwill, no hard negative, no `iCivicPercentAnger`. Technology: the
scouted rank-A `TECH_HZ_STELLAR_COMMONS (scouted)`; fallback if the coordinator drops it: `TECH_HZ_ASTROETHICS`
(draft, Stellar) - the tech hardly matters for the forced case. It differs from round 7's Solar Compact (Information,
the Outer Space Treaty's non-appropriation): Sol Commons is the later benefit-sharing regime with a common authority.

## Sources for the speculative civics (all named in the idea column; the authors check them again)

Futarchy: R. Hanson, "Shall We Vote on Values, But Bet on Beliefs?" (2000; J. Political Philosophy 2013). Demarchy:
J. Burnheim, Is Democracy Possible? (1985) (Hayek used the word earlier in another sense - say so in the pedia).
Polycentric Governance: V. Ostrom, C. Tiebout, R. Warren, APSR 1961; E. Ostrom. Franchise of Minds and Upload
Citizenship: C. Shulman and N. Bostrom, "Sharing the World with Digital Minds" (2020); A. Sandberg and N. Bostrom,
Whole Brain Emulation: A Roadmap (2008). Meaningful Human Control: Article 36 (2013), CCW expert meetings from 2014,
ICRC position (2021). Cognitive Liberty: Center for Cognitive Liberty and Ethics (2000), M. Ienca and R. Andorno (2017),
Chile's constitutional amendment (Law 21.383, 2021). Morphological Freedom: M. More (1993), A. Sandberg (2001). Plural
Personhood: Great Ape Project (1993), Te Awa Tupua (Whanganui River) Act 2017. Asteroid Homesteading: US CSLCA Title
IV (2015), Luxembourg (2017), UAE (2019), Japan (2021). Longevity Dividend: S. J. Olshansky et al., The Scientist
(2006). Clearing Union: Keynes's plan (1941-44), European Payments Union (1950-58). Water Standard: B. Graham, Storage
and Stability (1937) - the "water" part is my analogy, so the pedia must present it as a proposal by analogy. Climate
Passport: WBGU policy paper (2018), Nansen passport (1922). Right to Disconnect: France (2017), Portugal (2021),
Australia (2024). Bioregenerative Farming: BIOS-3, Biosphere 2, MELiSSA, Lunar Palace 1. Debris Mitigation: Kessler
and Cour-Palais (1978), IADC (2002), UN COPUOS (2007). Planetary Protection: OST Art. IX, COSPAR policy, Apollo
quarantine. Planetary Defense Coalition: IAWN and SMPAG (2013-14), DART (2022). Sol Commons: A. Pardo at the UN (1967),
Moon Agreement Art. 11 (1979), ISA (1994).

## Doubts

1. **Names tool gap**: `names_r8.py` does not read `scout\candidates_*.tsv`; it reported "Perpetual Peace" free
   although the stellar scout proposes it as a technology. I checked my 48 names against that file by eye (only that
   one clashed); the other scouts' files were not cross-checked by the tool either.
2. Five draft technologies carry civics (E-Government, Existential Risk Studies, Commons Governance, Space Domain
   Awareness, Interplanetary Federalism) and one scouted one (Stellar Commons). If the architect renames or moves
   any, re-run `check_plan.py`. The Purpose civics of the destinies may be moved onto the D? batches' technologies
   once those exist.
3. G47 is listed for batch XA in ROUND8_GUIDE 4.2 but my brief names it for the civics; I used it only for one civic
   (Collective Bargaining) - XA keeps the buildings (union halls, Rochdale).
4. Planetary Protection in **Garbage** is a stretch (contamination control rather than refuse). Alternative: put it in
   Immigration or drop it for a Garbage civic of the Transhuman era such as reaction-mass recovery.
5. Manifest Destiny is a loaded name: the pedia must say what it cost the peoples displaced (the brief's seed;
   neutral alternative "Continental Expansion", free). "Memory of the World" is UNESCO's programme name used for a
   purpose - alternative "Keepers of Memory" (free).
6. Holes the quotas leave: Economy Classical, Currency Industrial, Immigration Ancient-Medieval, Foreign Affairs
   Classical-Medieval, Government / Power / Rule / Garbage / Military Industrial.
7. Near names that are NOT clashes but should be known: the live core building "Futarchy Market" (on Cybersocial
   Integration - I put Futarchy on the same technology so the author can tie them with `BuildingHappinessChanges`);
   the Horizons National Wonder "Lifelong Learning Endowment" (FW, Knowledge Mercantilism); the FutureBuildings
   "Planetary Defense Command"; the scouted technology "Stellar Commons" (Sol Commons is meant to come with it).
8. Interfaith Dialogue (Globalization) and Restorative Justice (Computational Sociology) sit on technologies with
   only a loose tie; better homes may appear in the thread plan (the Altar's Comparative Religion is Industrial,
   too early for the gap).
9. Restorative Justice and round 7's Rehabilitative Justice are different institutions (repairing the harm with the
   victim vs reforming the offender) - the VA author must keep their effect profiles apart.

## Era tables (live core civics, round 7 = "(r7)", round 8 plan in bold; grid column after the name)

**CIVICOPTION_GOVERNMENT**

| era | civics (grid column; r7 = round 7; **bold** = round 8 plan) |
|---|---|
| Prehistoric | Chiefdom 14 |
| Ancient | Despotism 30; Monarchy 32 |
| Classical | Republic 36; Oligarchy (r7) 40 |
| Medieval | Theocracy 44; Merchant Republic (r7) 50 |
| Renaissance | Constitutional Monarchy (r7) 63; Democracy 65 |
| Industrial | - |
| Atomic | Totalitarianism 79 |
| Information | Liquid Democracy (r7) 103; Technocracy 104 |
| Nanotech | **Futarchy** 121 |
| Transhuman | **Demarchy** 125; Gestalt Mind 131 |
| Stellar | Gerontocracy 143; Sol Federation 145; Sol Imperium 145 |

**CIVICOPTION_RULE**

| era | civics (grid column; r7 = round 7; **bold** = round 8 plan) |
|---|---|
| Prehistoric | - |
| Ancient | City States 24 |
| Classical | Magistrates 35; Meritocracy 37; Satrapies (r7) 37 |
| Medieval | Bureaucracy 44; Vassalage 44 |
| Renaissance | Confederacy 55; Federalism 63 |
| Industrial | - |
| Atomic | Martial Law 79; Subsidiarity (r7) 85 |
| Information | **Open Government** (r8 tech) |
| Nanotech | Grid 112; Polystate 112 |
| Transhuman | Machine Rule 123; Mind Control 124 |
| Stellar | Societal Molding 139; Phronesis 139; **Polycentric Governance** 139 |

**CIVICOPTION_POWER**

| era | civics (grid column; r7 = round 7; **bold** = round 8 plan) |
|---|---|
| Prehistoric | Council of Elders (r7) 9 |
| Ancient | Matriarchy 29; Patriarchy 30; Junta 30; Sovereignty 32 |
| Classical | Legislature 36; Mandate of Heaven (r7) 36 |
| Medieval | Rule of Law (r7) 46 |
| Renaissance | Divine Right 56; Separation of Power 65 |
| Industrial | - |
| Atomic | Single Party 79 |
| Information | **Trustees of Posterity** (r8 tech) |
| Nanotech | Plutocracy 113 |
| Transhuman | **Franchise of Minds** 128 |
| Stellar | Protocol 141; Computation 146; Ascendancy 149 |

**CIVICOPTION_MILITARY**

| era | civics (grid column; r7 = round 7; **bold** = round 8 plan) |
|---|---|
| Prehistoric | Banditry 9; Tribal Warfare 15 |
| Ancient | Warrior Caste (r7) 21 |
| Classical | Conscription 34; Mercenaries 34; Pacifism 39 |
| Medieval | Vassal Levies 45 |
| Renaissance | Standing Army (r7) 58; Voluntary 59; Mass Mobilization (r7) 65 |
| Industrial | - |
| Atomic | **Deterrence** 81 |
| Information | Robotic 108 |
| Nanotech | Cloned 113 |
| Transhuman | **Meaningful Human Control** 129 |
| Stellar | Autonomous Swarms 140; Starfaring 145 |

**CIVICOPTION_RELIGION**

| era | civics (grid column; r7 = round 7; **bold** = round 8 plan) |
|---|---|
| Prehistoric | Folklore 5; Divine Cult 17 |
| Ancient | Prophets 28; State Church 30 |
| Classical | Mystery Cults (r7) 34 |
| Medieval | Free Church 45; Inquisitorial 45; Monastic Orders (r7) 48 |
| Renaissance | Secularism 54; Religious Toleration (r7) 57 |
| Industrial | Antireligion 76 |
| Atomic | **Interfaith Dialogue** 84 |
| Information | - |
| Nanotech | **Ecotheology** 119 |
| Transhuman | Neo-Syncretism 125 |
| Stellar | Cosmic Enlightening 140; Apotheosis 147 |

**CIVICOPTION_SOCIETY**

| era | civics (grid column; r7 = round 7; **bold** = round 8 plan) |
|---|---|
| Prehistoric | Tribal 13 |
| Ancient | Caste System 21 |
| Classical | Bourgeois 34; Proletariat 36; Citizen Body (r7) 40 |
| Medieval | Feudal 45; Estates of the Realm (r7) 51 |
| Renaissance | Egalitarian 62; Nationalist 64 |
| Industrial | Marxist 71 |
| Atomic | Open Society (r7) 85 |
| Information | Network Society (r7) 96 |
| Nanotech | Corpor-Nation 113 |
| Transhuman | **Morphological Freedom** 128; Biological Castes 129 |
| Stellar | Adapted Lineages 142; **Plural Personhood** 143; Immaterial 147 |

**CIVICOPTION_ECONOMY**

| era | civics (grid column; r7 = round 7; **bold** = round 8 plan) |
|---|---|
| Prehistoric | Subsistence 8; Barter 11 |
| Ancient | Trade 25; Palace Economy (r7) 26 |
| Classical | - |
| Medieval | Guilds 47 |
| Renaissance | Mercantilism 58; Free Market 63 |
| Industrial | Cooperatives (r7) 68 |
| Atomic | Corporatism 78; Planned 79; Regulated 81; Green 87 |
| Information | Platform Economy (r7) 103 |
| Nanotech | **Peer Production** (r8 tech) |
| Transhuman | Post-Scarcity 124; **Asteroid Homesteading** 131 |
| Stellar | Habitat Autarky 136; Swarm Economics 144 |

**CIVICOPTION_WELFARE**

| era | civics (grid column; r7 = round 7; **bold** = round 8 plan) |
|---|---|
| Prehistoric | - |
| Ancient | Charity 20 |
| Classical | Church 34; Public Works 36; Grain Dole (r7) 40 |
| Medieval | Philanthropic 47 |
| Renaissance | Poor Laws (r7) 57; Friendly Societies (r7) 60; Subsidized 65 |
| Industrial | Privatized 70; Socialized 72 |
| Atomic | **National Insurance** 86 |
| Information | Universal Basic Income (r7) 100 |
| Nanotech | **Longevity Dividend** 116; Eco-Friendly 119 |
| Transhuman | Superhuman 124 |
| Stellar | Cornucopia 141; Eudaimonia 143 |

**CIVICOPTION_CURRENCY**

| era | civics (grid column; r7 = round 7; **bold** = round 8 plan) |
|---|---|
| Prehistoric | - |
| Ancient | Metals 22; Commodity Money (r7) 26 |
| Classical | Coinage 34 |
| Medieval | Letters of Credit (r7) 50; Certified 51 |
| Renaissance | Paper Money 54; Managed Currency (r7) 60; Gold Standard 64; Fiat Money 64 |
| Industrial | - |
| Atomic | Credit 81 |
| Information | Digital 97; Cryptocurrency (r7) 100 |
| Nanotech | **Clearing Union** 121 |
| Transhuman | Post-Currency 124; **Water Standard** 129 |
| Stellar | Energy 145; Knowledge 146 |

**CIVICOPTION_WORKFORCE**

| era | civics (grid column; r7 = round 7; **bold** = round 8 plan) |
|---|---|
| Prehistoric | Communal 4 |
| Ancient | Corvee Labor (r7) 21; Specialized 29 |
| Classical | - |
| Medieval | Serfdom 45 |
| Renaissance | Capitalist 58 |
| Industrial | Collectivist 72; Eight-Hour Day (r7) 74; Centralized 75 |
| Atomic | **Collective Bargaining** 85 |
| Information | Remote Work (r7) 96 |
| Nanotech | Automated 119 |
| Transhuman | Engineered 128; **Right to Disconnect** 129 |
| Stellar | Hyperintelligent 145; Emulated Labor 146 |

**CIVICOPTION_EDUCATION**

| era | civics (grid column; r7 = round 7; **bold** = round 8 plan) |
|---|---|
| Prehistoric | Oral Tradition 3 |
| Ancient | Written Tradition 29; Tablet Houses (r7) 31 |
| Classical | Martial 34; Liberal Arts (r7) 38 |
| Medieval | Religious 44; Apprenticeship 47 |
| Renaissance | Corporate 58 |
| Industrial | Academic Freedom (r7) 67; Compulsory 76 |
| Atomic | Propaganda 78; **Mass Higher Education** 81 |
| Information | Open Learning (r7) 100; Online 104 |
| Nanotech | Fast 117 |
| Transhuman | Instant 128 |
| Stellar | Total Archive 141; **Lifelong Learning** 143; Omniscience 144 |

**CIVICOPTION_LANGUAGE**

| era | civics (grid column; r7 = round 7; **bold** = round 8 plan) |
|---|---|
| Prehistoric | Native Language 1 |
| Ancient | Trade Language 25; Interpreters 29 |
| Classical | Sacred Language (r7) 38 |
| Medieval | Vernacular Literature (r7) 50 |
| Renaissance | **Language Academies** 62 |
| Industrial | Codified 76 |
| Atomic | World Language 84; Multilingualism (r7) 90 |
| Information | **Plain Language** 101 |
| Nanotech | Universal Translator 120 |
| Transhuman | Telepathic 126 |
| Stellar | Pansemiotics 144 |

**CIVICOPTION_IMMIGRATION**

| era | civics (grid column; r7 = round 7; **bold** = round 8 plan) |
|---|---|
| Prehistoric | - |
| Ancient | - |
| Classical | Open Borders 34; Closed Borders 34; Resident Aliens (r7) 40 |
| Medieval | - |
| Renaissance | Settler Charters (r7) 54 |
| Industrial | Secured Borders 75 |
| Atomic | Guest Workers (r7) 83; Skilled Workers 84; Right of Asylum (r7) 85 |
| Information | - |
| Nanotech | **Climate Passport** 111; Virtual Citizenship 121 |
| Transhuman | **Upload Citizenship** 126 |
| Stellar | Post-Borders 139; Open Habitats 141 |

**CIVICOPTION_AGRICULTURE**

| era | civics (grid column; r7 = round 7; **bold** = round 8 plan) |
|---|---|
| Prehistoric | - |
| Ancient | Smallholding 20; Pastoralism (r7) 22 |
| Classical | **Latifundia** 34 |
| Medieval | Open-Field System (r7) 45; Agricultural Guilds 47 |
| Renaissance | Private Owned 63; Improving Landlords (r7) 64; Incentivized 65 |
| Industrial | Corporate Owned 71 |
| Atomic | State Owned 79; Organic Farming 87 |
| Information | Precision Farming (r7) 103 |
| Nanotech | Lab-Grown Food 113 |
| Transhuman | **Bioregenerative Farming** 129 |
| Stellar | Nutrient Replication 141; Ecosynthetic Farming 144 |

**CIVICOPTION_GARBAGE**

| era | civics (grid column; r7 = round 7; **bold** = round 8 plan) |
|---|---|
| Prehistoric | Burn Garbage 10 |
| Ancient | Night Soil Collection (r7) 28; Waste to Sea 31 |
| Classical | Landfills 41 |
| Medieval | Rag-and-Bone Trade (r7) 48 |
| Renaissance | Waste Exportation 63; Waste Importation 63 |
| Industrial | - |
| Atomic | Waste to Energy 78; Recycled 90 |
| Information | **Debris Mitigation** (r8 tech) |
| Nanotech | Off-Planet Dumping 120 |
| Transhuman | **Planetary Protection** 123 |
| Stellar | Closed Loop 138; Atomized 140 |

**CIVICOPTION_HZ_JUSTICE**

| era | civics (grid column; r7 = round 7; **bold** = round 8 plan) |
|---|---|
| Prehistoric | - |
| Ancient | Trial by Ordeal (r7) 28 |
| Classical | Written Codes (r7) 35 |
| Medieval | Jury Trial (r7) 46 |
| Renaissance | Inquisitorial Courts (r7) 56; Penal Colonies (r7) 56 |
| Industrial | Penitentiaries (r7) 73 |
| Atomic | Rehabilitative Justice (r7) 85 |
| Information | **Restorative Justice** 105 |
| Nanotech | Predictive Policing (r7) 112; Synthetic Jurists (r7) 118 |
| Transhuman | **Cognitive Liberty** 123 |
| Stellar | - |

**CIVICOPTION_HZ_FOREIGN**

| era | civics (grid column; r7 = round 7; **bold** = round 8 plan) |
|---|---|
| Prehistoric | Tribute (r7) 15 |
| Ancient | Marriage Alliances (r7) 32; Treaty Diplomacy (r7) 32 |
| Classical | - |
| Medieval | - |
| Renaissance | Balance of Power (r7) 60 |
| Industrial | Gunboat Diplomacy (r7) 73; Collective Security (r7) 74 |
| Atomic | Non-Alignment (r7) 84; Soft Power (r7) 84 |
| Information | Solar Compact (r7) 105 |
| Nanotech | - |
| Transhuman | **Planetary Defense Coalition** 131 |
| Stellar | **Sol Commons** (r8 tech) |

**CIVICOPTION_HZ_PURPOSE**

| era | civics (grid column; r7 = round 7; **bold** = round 8 plan) |
|---|---|
| Prehistoric | **Endurance** (default, no technology) |
| Ancient | **Ancestral Glory** 22 |
| Classical | **Eternal City** 36 |
| Medieval | **Holy Mission** 44 |
| Renaissance | **Mercantile Ambition** 59 |
| Industrial | **Manifest Destiny** 68; **Workshop of the World** 69 |
| Atomic | **Great-Power Rivalry** 81 |
| Information | **The High Frontier** 104 |
| Nanotech | - |
| Transhuman | **Harvest of the Sun** 125; **Biophilia** 128; **Beyond the Cradle** 130 |
| Stellar | **Memory of the World** 139; **League of Peace** (r8 tech) |


