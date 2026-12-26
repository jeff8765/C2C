# Domain `beast` - the Beast (people and animals)

Scout: `r8-scout-life`, 2026-11-14. Rows: `scout\candidates_r8-scout-life.tsv` (domain `beast`, 12 rows).
Sources READ: live `Assets\XML\Technologies\CIV4TechInfos.xml` + `Assets\Modules\Horizons\Horizons_TX_CIV4TechInfos.xml`
(comment-stripped; 1,085 techs, 120 disabled incl. TECH_DUMMY), names from `r7\names_existing_r7.tsv` + `r7\TECH_PLAN_R7.tsv`,
pedia texts from the live GameText. Columns are the post-round-7 grid. Helper scripts and the full tech dump:
`r8\research\r8-scout-life\` (`techs_live.tsv`, `tq.py`, `nsearch.py`, `bsearch.py`, `checkrows.py`).

## What exists (enabled techs, era, column)

| era | col | tech | what it covers (pedia, READ) |
|---|---|---|---|
| Prehistoric | 6 / 8 / 13 | Trapping, Tracking, Hunting | the hunt |
| Prehistoric | 15 | Animal Husbandry | raising livestock |
| Prehistoric | 16 | Canine, Feline, Poultry, Elephant, Camelid, Equine Domestication | six domestications |
| Prehistoric | 17 / 18 | Animal Riding, Megafauna Domestication | |
| Ancient | 22 | Apiculture | hives, apiaries (Apiary, Apiary of Tel Rehov) |
| Ancient | 22 | Dairying (r7) | milk |
| Ancient | 27 | Falconry, Sericulture | hawks; silkworms |
| Ancient | 30 | Veterinary Medicine | animal healing (Ancient Veterinarian, Stables of Kikkuli) |
| Classical | 35 / 36 | Horse Breeding, Stirrup | |
| Medieval | 45 / 47 / 49 | Horse Collar (r7), Rat Catching, Commercial Whaling | |
| Renaissance | 63 / 64 | Zoology (Zoo, National Zoo, Petting Zoo), Selective Breeding (r7, Bakewell) | |
| Industrial | 67 / 69 | Marine Biology (Aquarium), Wildlife Conservation (National Park, State Park, Yellowstone) | |
| Atomic | 87 | Ecology | the 1960s environmental movement |
| Information | 95 / 96 / 97 | Aquaculture, Conservation Biology (r7), Cloning | |
| Nanotech | 113 / 116 | Mainstream Cloning, De-Extinction (r7; Pleistocene Park) | |
| Transhuman | 123-128 | Species Uplifting, Novo Paleontology, Nutraceutical Animals, Mythological Bestiary | speculative |

Searched (names of every kind + tech names): yoke, draught/draft, pack animal, beast of burden, donkey, onager, honey, bee,
mead, wax, menager, zoo, aviar, vivari, aquari, pigeon, dove, game reserve, deer park, royal forest, gamekeep, hunting
preserve, veterin, epizoot, rinderpest, welfare, cruelty, rspca, etholog, animal behaviour, telemetr, radio collar,
tracking, rewild, reintroduc, wolves, migrat, translocat, space + husbandry. No technology exists for any candidate below.
Content that does exist and could move onto a candidate is named in each row (`unlocks`).

Not proposed, and why: **Beekeeping** and **Falconry** and **Veterinary Medicine** exist; **Dog breeding** is Canine
Domestication plus Selective Breeding; **Pigeon post** has content (Homing Pigeon Coop on Writing, a Pigeon unit) but no
convincing `to` (the medieval Mamluk pigeon post feeds nothing in the tree); **National parks** = Wildlife Conservation
(carries National Park and Yellowstone).

## Candidates in historical order

1. **Honey Hunting** (Prehistoric, B) - from Controlled Fire, to Adhesives and Apiculture. Smoke-and-ladder honey raids
   (Araña rock painting, Spain); beeswax hafting mix at Border Cave c. 40,000 years ago; the nest is hunted before the hive is kept.
2. **Draught Animals** (Ancient, A) - from Agriculture (+ Animal Husbandry), to Plough and Caravan Trade. Oxen yoked and
   donkeys loaded in the 4th millennium BC; repairs an oddity: Plough today needs only Equine Domestication.
3. **Menageries** (Ancient, A) - from Falconry, to Diplomacy and Natural History. Hierakonpolis animal burials (c. 3500 BC),
   Assyrian royal herds and tribute beasts; rare animals as currency between courts.
4. **Royal Forests** (Medieval, B) - from Feudalism (+ Hunting), to Charters and Wildlife Conservation. Forest law (New
   Forest c. 1079), the Charter of the Forest (1217); the reserve and the game warden.
5. **Veterinary Schools** (Renaissance, A) - from Biology (+ Veterinary Medicine), to Vaccination and Germ Theory. Lyon 1762
   against cattle plague; cowpox and anthrax made vaccination and germ theory veterinary discoveries.
6. **Animal Welfare** (Renaissance, B) - from Liberalism, to Wildlife Conservation. Bentham 1789, Martin's Act 1822, SPCA
   1824; bird-protection societies led to the first wildlife laws.
7. **Zoological Gardens** (Renaissance, A) - from Zoology, to Marine Biology and Wildlife Conservation. Schönbrunn 1752,
   London 1828, Naples Zoological Station 1872 (aquarium-funded research); zoo herds saved Père David's deer.
8. **Ethology** (Atomic, A) - hangs from Atomic Lifestyle (+ Psychology, Zoology), to Conservation Biology. Lorenz,
   Tinbergen, von Frisch (Nobel 1973), Goodall; behaviour is what reintroduction and captive breeding need.
9. **Wildlife Telemetry** (Atomic, B) - from Electronics (+ Wildlife Conservation), to Conservation Biology. Bird rings
   1899, Craighead radio collars 1961, Argos 1978; the data reserves are drawn from.
10. **Rewilding** (Information, A) - from Conservation Biology, to Ecological Engineering and De-Extinction. Soulé & Noss
    1998, Yellowstone wolves 1995, Oostvaardersplassen, Pleistocene Park 1996.
11. **Space Husbandry** (Nanotech, B) - from Advanced Environmental Systems, to Closed Ecosystems and Extraterrestrial
    Agriculture. Quail hatched on Mir (1990), fish spawned in orbit (1994), mealworms in Lunar Palace 1.
12. **Assisted Migration** (Transhuman, B) - from Gaia Ecology, to Astroecology and Planetary Terraforming. Real
    conservation proposal (2007-08, Torreya Guardians); on a planetary scale it is how a terraformed world gets its fauna.

## The thread I would pick (8)

Draught Animals - Menageries - Royal Forests - Veterinary Schools - Zoological Gardens - Ethology - Rewilding - Assisted Migration.

Why: it tells one story, the human hand on the animal world, from **using** animals (traction), to **displaying** them
(menageries), **reserving** them (forest law), **healing** them as a science (vet schools), **keeping them for knowledge**
(zoos), **understanding** them (ethology), **giving land back** (rewilding) and finally **moving life to new worlds**.
Every pick has an A-grade `to` except Royal Forests (B, kept because the Medieval era has no other beast step) and
Assisted Migration (B, kept because it is the bridge to the finale). Honey Hunting is the spare if a Prehistoric start is
wanted; Space Husbandry is the spare if Assisted Migration feels too speculative.

## Into the finale "the Garden"

Assisted Migration (Transhuman, col ~129) requires Gaia Ecology and is required by Astroecology and Planetary Terraforming
(Stellar 136-137), i.e. it sits right on the road to the terraforming techs. A finale project could be "seed a world with
animals": it needs Assisted Migration plus the Garden thread's last tech (Ecopoiesis, see `garden.md`) - first microbes and
mosses, then plants, then herds. Existing content to re-home there: Martian Zoo, Interstellar Zoo, Rewilderness.

## Doubts

- **The one that matters: Ethology's cell.** The natural cell after Psychology (col 75) is col 76, still Industrial, but
  ethology is a 1930s-1970s science. I let it hang from the Atomic gateway (col 78) with Psychology and Zoology as AND
  prerequisites; if the weave dislikes gateway-hung techs, the alternative is Industrial col 76 (Heinroth's imprinting 1910
  and von Uexküll 1909 would justify it, but the Nobel trio is later).
- Full columns: the natural cells of Menageries (col 28), Veterinary Schools and Animal Welfare (col 63) and Space Husbandry
  (col 112) already hold 10 techs; the weave must insert columns there.
- Dates to keep soft in the pedia: the Araña painting's age (6,000 to 10,000 years in the literature), the share of England
  under forest law (estimates, not a measurement), rinderpest death tolls (estimates).
- Menageries -> Diplomacy: animal tribute is well attested (Black Obelisk), animal **gifts** between equals mostly later
  (Abul-Abbas 802, Zheng He's giraffe 1414); the sentence is defensible but not the strongest `to` in the set.
- Draught Animals should probably also replace or join Equine Domestication as Plough's prerequisite; that is a change to an
  existing tech's list (the weave's form b), not something I can decide.
