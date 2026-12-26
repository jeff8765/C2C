# Batch EA - round 11 "Grandeur": stories of the Sword, Powder, Saddle, Crown, Forum, Trek, Guild, Bazaar, Courier, Jewel

Author r11-ea, 2026-11-28. Twenty stories (random event triggers told as short true stories, ONE choice each, a modest
local reward), two per thread (RW RP RH RC RF RM RG RB RU RJ) and two per era for the ten eras Ancient (01) to Stellar
(10), ranks 0 and 1 in every era (DECISIONS_R11 11). Generator `_work\gen_ea.py` (the one table), checker
`_work\verify_ea.py`, fact check `_work\factcheck_EA.md`. This file is written by the generator from
`_work\notes_head_ea.md` + the generated table + `_work\notes_tail_ea.md`.

## Files

- `Modules\Horizons\Horizons_EA_CIV4EventTriggerInfos.xml` - 20 triggers
- `Modules\Horizons\Horizons_EA_CIV4EventInfos.xml` - 20 events (one choice per trigger)
- `XML\GameText\Modules\Horizons\Horizons_EA_CIV4GameText.xml` - 60 text keys (world news, popup, choice)
- `art_EA.tsv` - 20 `event` pictures, ids `hz_ea_<name>` (`Art/Event_Images/Horizons/hz_ea_<name>.dds`)
- `stories_EA.tsv` - `trigger era rank thread tech` for batch LG's pacer data file

## The 10 x 10 layout (thread x era; the cell gives the story's technology)

| thread | E01 Anc | E02 Cla | E03 Med | E04 Ren | E05 Ind | E06 Ato | E07 Inf | E08 Nan | E09 Tra | E10 Ste |
|---|---|---|---|---|---|---|---|---|---|---|
| RW Sword | | | Free Companies | | | | | Spacepower Doctrine | | |
| RP Powder | | | | Cannon Founding | | | | | | ACNP Propulsion (live) |
| RH Saddle | | | | | Ranching | | Livestock Genomics | | | |
| RC Crown | | Court Ceremonial | | | | Self-Determination | | | | |
| RF Forum | | | Thing Assemblies | | | | | | Intergenerational Representation | |
| RM Trek | Daughter Colonies | | | | | | | | Founder Populations | |
| RG Guild | | Collegia | | | | | | Telerobotics | | |
| RB Bazaar | | | | | | Consumer Protection | | | | Interstellar Laser Links (live) |
| RU Courier | | | | | Postal Reform | | Supply Chains | | | |
| RJ Jewel | Goldsmithing | | | Royal Manufactories | | | | | | |
| per era | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 |

Only the Stellar era lacks thread technologies (none of the ten threads has a Stellar `must` or `spare` row): the two
Stellar stories take fitting LIVE Stellar technologies (decision 11): `TECH_ACNP_PROPULSION` (core, antimatter-catalysed
nuclear pulse = the Powder's explosion-driven ship) and `TECH_HZ_INTERSTELLAR_LASER_LINKS` (round 8 DV, orders and
prices sent between stars = the Bazaar's interstellar trade). Both are far beyond column 24.

## Rules applied

- Shape PRIMER_R11 4.12 / model `staging\ZD` (round 8): `EVENTTRIGGER_HZ_EA_E<nn>_<NAME>` + `EVENT_HZ_EA_E<nn>_<NAME>_1`,
  `<nn>` = era of the technology (read from the plan, else the draft, else the names registry), not recurring (once per
  civilization), `bPickCity` 1, `iMinPopulation` by era (3 ... 14, as rounds 7/8), `iWeight` -1,
  `PythonCanDo hzGrandeurStoryTurn`, exactly one AND technology, `ObsoleteTechs` = the gateway two eras later (none in
  eras 9 and 10), `EventArt` per story.
- ONE choice per story, a city effect on the picked city with no cost of any kind. No `iCulture` (a culture gain can be
  refused in a city near the int32 culture ceiling; a one-choice `iWeight -1` popup would then re-fire every turn -
  memory c2c-event-authoring-gotchas), no tech, no tech percent, no food, no Properties, no BuildingExtra*, no
  pillage, no AdditionalEvents. Rewards: gold (`iGold` + `iRandomGold`, `bGameSpeedScale`), a permanent +1 happy or
  +1 health, 5 festival turns, or one free live specialist.
- Gold scale = round 8's ZD envelope per era (`GOLD_GAIN_MAX` in the generator, from `staging\ZD\_work\gen_zd.py`):
  Ancient 120, Classical 250, Medieval 350, Renaissance 1,000, Industrial 1,800, Atomic 2,500, Information 5,000,
  Nanotech 8,000, Transhuman / Stellar 12,000 (maximum of iGold + iRandomGold). The stories stay at 60-100 percent of
  it (one choice, no alternative).
- No thread building is named: a building-specific bonus needs the trigger to require exactly that building
  (memory c2c-event-authoring-gotchas), and the threads' buildings are other batches' Types; the effects are gold,
  happiness, health, festival or a specialist.
- Pacer: `hzGrandeurStoryTurn` does not exist yet (batch LG writes it). The validator did NOT object to the name (it
  printed no R11-P1 error for it).
- Freshness: every subject was searched in all Horizons GameText (installed and staged, encyclopedia texts included)
  before it was chosen. Twenty-four first candidates were dropped because a thread or an earlier round already tells
  them (Croesus at Delphi, the Kriegsspiel, Courtrai, Putney, Tartaglia, De'an, the Literary Digest poll, The Jungle,
  Gateshead, Blackett, the Ever Given, Lanuvium, the Nicomedia fire, the Watertown strike, Varna, the tomb robbers,
  Archimedes' crown, Blood's theft, Tavernier, the Peacock Throne, Verneuil, Orion, Daedalus, Starwisp). The future
  vignettes rest on the same proposals as their thread's technology text where the thread owns that era's technology
  (RW Spacepower, RG Telerobotics, RF Intergenerational Representation, RM Founder Populations) - a scene, not a retold
  episode; the RP vignette shares one sentence of basis with the round-9 Express Liner Berth.

## Table (generated)

| Era / rank | Thread | Technology (source; obsolete at) | Story | City | The one choice | People | Source |
|---|---|---|---|---|---|---|---|
| E01 Ancient / 0 | RM | TECH_HZ_DAUGHTER_COLONIES (plan r11; MEDIEVAL_LIFESTYLE) | Chosen by lot | pop >= 3 | Draw the lots, and let the ships sail. (+1 health) | Battus and the colonists of Thera | Herodotus 4.151-153 (Rawlinson, Wikisource: no rain on Thera for seven years; the brothers in every family drew lots, in each of the seven districts); Wikipedia Battus I of Cyrene (Platea two years, Aziris six, then Cyrene) and Cyrene, Libya (founded 631 BC under Battus at the prompting of the oracle of Delphi). Checked in factcheck_EA.md. |
| E01 Ancient / 1 | RJ | TECH_HZ_GOLDSMITHING (plan r11; MEDIEVAL_LIFESTYLE) | Gold as common as dust | pop >= 3 | Answer him politely, and keep the solid gold at home. (gold 80-120) | Tushratta of Mitanni and Akhenaten of Egypt | Wikipedia Tushratta, Amarna letter EA 26 (to Queen Tiye, c. 1355 BC: Tushratta had asked Amenhotep III for statues of solid cast gold, Akhenaten has sent plated ones of wood, with gold being the dirt of Egypt) and EA 27 (the missing gold statues again, to Akhenaten, c. 1352 BC). Checked in factcheck_EA.md. |
| E02 Classical / 0 | RC | TECH_HZ_COURT_CEREMONIAL (plan r11; RENAISSANCE_LIFESTYLE) | The poorer by a kiss | pop >= 4 | Let every guest greet the king in the custom of his own land. (5 festival turns) | Callisthenes of Olynthus at the court of Alexander | Plutarch, Alexander 54 (Perrin, LacusCurtius: the cup passed round, obeisance, the kiss; Callisthenes: Well, then, I'll go away the poorer by a kiss); Arrian, Anabasis 4.12 (Chinnock: I am going away only with the loss of a kiss); Wikipedia Callisthenes and Proskynesis (the banquet, 327 BC). The place (Bactra) is not stated in the checked texts, so the popup gives none. Checked in factcheck_EA.md. |
| E02 Classical / 1 | RG | TECH_HZ_COLLEGIA (plan r11; RENAISSANCE_LIFESTYLE) | The weavers' temple | pop >= 4 | Let the guild's silk go to market under the city's seal. (free Merchant) | the guild of silk weavers of Mandsaur | Wikipedia Kumaragupta I: the Mandsaur inscription describes a guild of silk weavers who had migrated from the Lata region, built a temple in c. 436 CE and repaired it in c. 473 CE. The deity of the temple (the Sun), the composer (Vatsabhatti) and the members' other callings are not confirmed by the checked page, so the popup leaves them out. Checked in factcheck_EA.md. |
| E03 Medieval / 0 | RW | TECH_HZ_PIKE_SQUARES (plan r11; INDUSTRIAL_LIFESTYLE) | Plunder only after victory | pop >= 5 | Share the spoils by the covenant, after the battle is won. (gold 200-300) | the Swiss Confederates who swore the Covenant of Sempach | Wikipedia Covenant of Sempach (read 2026-11-28 by the reviewer, text from the Historical Dictionary of Switzerland): concluded on 10 July 1393 between Zurich, Lucerne, Berne, Solothurn, Zug, Uri, Schwyz, Unterwalden and Glarus, in response to the war of Sempach of 1386; during joint expeditions peace was to reign among the participants; deserters and marauders were to be tried; plunder was permitted only after victory was assured, with churches, monasteries and women to be spared; the division of booty was managed by the captains. Searched in every GameText of the game and of staging: not told anywhere. |
| E03 Medieval / 1 | RF | TECH_HZ_THING_ASSEMBLIES (plan r11; INDUSTRIAL_LIFESTYLE) | Under the cloak | pop >= 5 | One law and one peace for the whole land. (+1 happy) | Thorgeir the lawspeaker at the Althing | Wikipedia Christianization of Iceland and Thorgeir Ljosvetningagodi (1000 CE, some say 999; Thorgeir, a pagan godi, lay under a fur cloak a day and a night; all became Christian, while infant exposure, eating horse flesh and private pagan worship were allowed for a time; source Ari's Islendingabok); Wikipedia Islendingabok: It will prove true that if we tear apart the laws we will also tear apart the peace. Checked in factcheck_EA.md. |
| E04 Renaissance / 0 | RP | TECH_HZ_CANNON_FOUNDING (plan r11; ATOMIC_LIFESTYLE) | A bombard for a queen | pop >= 6 | Let the founders measure every inch of it. (free Engineer) | Sultan Abdulaziz, Queen Victoria and the Dardanelles Gun | Wikipedia Dardanelles Gun: cast in 1464 by Munir Ali, about 17 tonnes, barrel 5.18 m, chamber and barrel joined by a screw; fired at British ships in 1807 (28 casualties); given by Sultan Abdulaziz to Queen Victoria in 1866; kept at the Tower of London, at Fort Nelson (Royal Armouries) since 1989. Cast for Mehmed II: the sultan of 1464. Checked in factcheck_EA.md. |
| E04 Renaissance / 1 | RJ | TECH_HZ_ROYAL_MANUFACTORIES (plan r11; ATOMIC_LIFESTYLE) | A necklace no queen would buy | pop >= 6 | Insure the next masterpiece, and sell it stone by stone. (gold 500-750) | the jewellers Boehmer and Bassenge, Cardinal de Rohan, Jeanne de la Motte | Wikipedia Affair of the Diamond Necklace: ordered in 1772 by Louis XV for Madame du Barry from the jewellers Boehmer and Bassenge, about 2,000,000 livres; unsold at the king's death (1774); Jeanne de la Motte, forged letters and the meeting in the gardens of Versailles in August 1784 with Nicole Le Guay d'Oliva posing as Marie Antoinette led Cardinal de Rohan to buy it; the stones were sold in Paris and London; Rohan arrested 15 August 1785, acquitted 31 May 1786. The number of stones is not on the page, so the popup gives none. Checked in factcheck_EA.md. |
| E05 Industrial / 0 | RH | TECH_HZ_RANCHING (plan r11; INFORMATION_LIFESTYLE) | A kitchen on wheels | pop >= 8 | Feed the drovers well, and the herd will arrive. (+1 health) | Charles Goodnight and Oliver Loving | Wikipedia Chuckwagon and Goodnight-Loving Trail: Goodnight introduced the chuck wagon in 1866, a Civil War army-surplus wagon with a chuck box whose hinged lid gave a flat working surface; in June 1866 he and Loving set out with 18 cowpunchers and 2,000 head of cattle for Fort Sumner, New Mexico. Checked in factcheck_EA.md. |
| E05 Industrial / 1 | RU | TECH_HZ_POSTAL_REFORM (plan r11; INFORMATION_LIFESTYLE) | The great diamond goes by post | pop >= 8 | Trust the post office, and tell nobody. (gold 900-1300) | the Transvaal government and the Cullinan diamond | Wikipedia Cullinan Diamond: found on 26 January 1905 at the Premier mine, 3,106 carats (621.2 g); detectives guarded a decoy parcel on the steamer Kenilworth Castle (the stone on that ship was fake) while the real one was sent in a plain box via registered post; bought by the Transvaal government on 17 October 1907 and presented to Edward VII on his birthday, 9 November 1907. Checked in factcheck_EA.md. |
| E06 Atomic / 0 | RC | TECH_HZ_SELF_DETERMINATION (plan r11; NANOTECH_LIFESTYLE) | A people chooses its king | pop >= 10 | Ring the bells for a king the people chose. (+1 happy) | the voters of Norway and Prince Carl of Denmark (Haakon VII) | Wikipedia 1905 Norwegian union dissolution referendum (Storting resolution 7 June; 13 August 1905: 368,208 yes, 184 no), 1905 Norwegian monarchy referendum (12-13 November 1905: 259,563 yes, 78.94 percent), Haakon VII (acceptance conditional on the holding of a referendum; elected 18 November; landed at Vippetangen, Christiania, on 25 November 1905 with his two-year-old son Alexander, renamed Olav). Checked in factcheck_EA.md. |
| E06 Atomic / 1 | RB | TECH_HZ_CONSUMER_PROTECTION (plan r11; NANOTECH_LIFESTYLE) | The poison squad | pop >= 10 | Publish the results, and print the contents on every tin. (+1 health) | Harvey W. Wiley and his volunteer diners | Wikipedia Harvey Washington Wiley (Poison squad redirects there): in 1902 Congress granted 5,000 dollars for the Hygienic Table Trials of the Department of Agriculture's chief chemist; 12 volunteers, 5 dollars a month and free food, borax first, salicylic acid in 1905; these poison squad studies; Pure Food and Drug Act, June 1906. Clerks, a motto and the place of the meals are not on the page, so the popup leaves them out. Checked in factcheck_EA.md. |
| E07 Information / 0 | RH | TECH_HZ_LIVESTOCK_GENOMICS (plan r11; TRANSHUMAN_LIFESTYLE) | A foal like her mother | pop >= 12 | Bank her cells, and those of every rare breed. (free Scientist) | the filly Prometea and the laboratory at Cremona | Wikipedia Prometea (redirects to Horse cloning): a Haflinger foal born on 28 May 2003 at the LTR-CIZ laboratory at Cremona, Italy, the first cloned horse, carried to term by her mother, whose genetic copy she is; announced on 6 August 2003 (Nature). Checked in factcheck_EA.md. |
| E07 Information / 1 | RU | TECH_HZ_SUPPLY_CHAINS (plan r11; TRANSHUMAN_LIFESTYLE) | A pack of chewing gum | pop >= 12 | Print the stripes on every crate we ship. (gold 2000-3000) | the supermarket at Troy, Ohio, and the Universal Product Code | Wikipedia Universal Product Code: at 8:01 a.m. on 26 June 1974 at a Marsh supermarket in Troy, Ohio, a 10-pack of chewing gum (67 cents) was the first product scanned with a UPC (the brand is left out). The page mentions only a facsimile at the Smithsonian, so the popup does not name a museum. Checked in factcheck_EA.md. |
| E08 Nanotech / 0 | RW | TECH_ORBITAL_FLIGHT (live (registry), live; GALACTIC_LIFESTYLE) | The war game in orbit | pop >= 14 | Teach the lesson: a clean orbit is a strong orbit. (gold 4000-6000) | staff officers of a space force (vignette; basis: the Schriever war games of the United States, since 1998) | Basis: Wikipedia Schriever Wargame (approximately biennial space war games of Air Force Space Command, then the Space Force, since 1998, set a decade or more ahead; re-read by the reviewer 2026-11-28); the danger of debris from the Fengyun-1C test of 2007 is told in the thread's Spacepower Doctrine text. The thread has no Nanotech technology in the plan: live TECH_ORBITAL_FLIGHT (decision 11). Future vignette. Checked in factcheck_EA.md. |
| E08 Nanotech / 1 | RG | TECH_HZ_TELEROBOTICS (plan r11; GALACTIC_LIFESTYLE) | A shift on the Moon | pop >= 14 | Train the operators in patience. (free Engineer) | operators of lunar machines (vignette; basis: Lunokhod 1, driven from Earth from November 1970) | Basis: Wikipedia Lunokhod 1 (landed in the Mare Imbrium on 17 November 1970, traversed 10.54 km, a rover controlled from Earth); light needs about 1.3 seconds each way over the 384,400 km to the Moon (arithmetic). The K10 / Space Station tests of 2013 could not be checked and are left out. Future vignette. Checked in factcheck_EA.md. |
| E09 Transhuman / 0 | RF | TECH_HZ_INTERGENERATIONAL_REPRESENTATION (plan r11; never) | Speaking for the unborn | pop >= 14 | Give the unborn their seats in every council. (+1 happy) | a city council with seats for future citizens (vignette; basis: the Well-being of Future Generations (Wales) Act 2015 and its Future Generations Commissioner) | Basis: Wikipedia Future Generations Commissioner for Wales (the Well-being of Future Generations Act 2015, in force from 30 September 2015); the thread's technology text names the same Act and the future design councils of Japanese towns (not re-checked here, so left out of the popup). Future vignette. Checked in factcheck_EA.md. |
| E09 Transhuman / 1 | RM | TECH_HZ_FOUNDER_POPULATIONS (plan r11; never) | A hundred for the centuries | pop >= 14 | Choose the founders by their differences. (+1 health) | the colony board choosing founders (vignette; basis: the 50/500 rule of conservation biology) | Basis (changed by the reviewer 2026-11-28, because the thread's Founder Populations text already gives the crew-size figures of Moore, Smith and Marin and Beluffi that the first version repeated): Wikipedia Minimum viable population - the so-called 50/500 rule, 50 individuals to prevent inbreeding depression and 500 to guard against genetic drift, an oft-used benchmark. Future vignette. |
| E10 Stellar / 0 | RP | TECH_ACNP_PROPULSION (live (registry), live; never) | A spark of antimatter | pop >= 14 | Fire the drive again, and again. (free Scientist) | engineers of a pulse drive (vignette; basis: ICAN-II and AIMStar, Pennsylvania State University, 1990s) | Basis: Wikipedia Antimatter-catalyzed nuclear pulse propulsion (invented at Pennsylvania State University before 1992) and AIMStar (studied at Penn State during the 1990s, on the order of 10,000 AU in 50 years); a small dose of antiprotons triggers fission and fusion in a pellet (also one sentence of the round-9 Express Liner Berth text, which is about liners between the planets). The thread has no Stellar technology: live TECH_ACNP_PROPULSION (decision 11). Future vignette. Checked in factcheck_EA.md. |
| E10 Stellar / 1 | RB | TECH_HZ_INTERSTELLAR_LASER_LINKS (plan r8, live; never) | Interest at nearly the speed of light | pop >= 14 | Keep the books by the clocks of the two worlds. (gold 6000-9000) | the merchant houses of a star-faring city (vignette; basis: Paul Krugman, The Theory of Interstellar Trade, 1978) | Basis: Wikipedia Space trade (The Theory of Interstellar Trade redirects there): written by Paul Krugman in 1978, as an oppressed assistant professor, to cheer himself up; Wikipedia Paul Krugman (read by the reviewer 2026-11-28): a tongue-in-cheek essay on computing interest rates on goods in transit near the speed of light. The wording of its First Fundamental Theorem could not be read on any page (the paper is a scanned PDF), so the reviewer took the theorem out of the popup: the answer by the clocks of the two worlds is now the merchants' own decision (the choice), not a claim about the essay. The thread has no Stellar technology: live TECH_HZ_INTERSTELLAR_LASER_LINKS (decision 11). Future vignette. Checked in factcheck_EA.md. |

## Checks (last run)

- `python tools\names_r11.py --batch EA`: 0 clashes.
- `python tools\validate_r11.py staging\EA`: ERRORS 0, WARNINGS 9 (R11-K1: nine story technologies are still only in
  the draft - Ranching, Postal Reform, Self-Determination, Consumer Protection, Supply Chains, Spacepower Doctrine,
  Telerobotics, Intergenerational Representation, Founder Populations; accepted by decision 9).
- `python staging\EA\_work\verify_ea.py`: VERIFY_EA OK (V1-V11: counts, one costless choice, forbidden tags, eras and
  ranks, two per thread, gateways, text keys, art rows).
- `python staging\EA\_work\gen_ea.py`: self-check OK (texts ASCII, placeholders, body 55-95 words, news 8-30 words,
  button <= 14 words, gold envelope).

## Doubts and open items

- **Eras move with the plan.** Nine story technologies are not yet placed. The generator reads every era from the plan
  at run time; if the architect moves one of them to another era, the trigger's Type (`E<nn>`) changes and the
  verifier reports the era count. Then the reviewer moves the story to a thread technology of the intended era (or
  swaps two stories) in `gen_ea.py` and re-runs; `stories_EA.tsv` follows.
- **Era feel.** Some stories are dated well before their technology's era (Norway 1905 and the Poison Squad 1902 at
  Atomic-era technologies, the Dardanelles Gun gift of 1866 at a Renaissance technology). The technology decides the
  era (decision 11); the episodes are what those technologies produced.
- **VERIFY** (one item): the wording of Krugman's First Fundamental Theorem (E10 Bazaar) - the paper's PDF is a scan
  the helper could not read; the content is well known and the popup paraphrases it loosely.
- Two facts rest on a page summary rather than the page text (helper's note): Herodotus' seven rainless years and the
  lot among brothers (Wikisource Rawlinson); Haakon's own words about the referendum (not used in the popup).
- Thorgeir lay under a fur cloak (Wikipedia says "fur blanket"; Islendingabok's word is a cloak): the popup says
  "cloak".
- Museum-label tone: the Necklace swindle names no punishment; Callisthenes' death is left out; the 1807 casualties
  of the Dardanelles Gun are left out.

## For other batches

- WM / WN: none.
- JB (projects): "Penny Post" is RU's own idea; a "Hygienic Table Trials" food-safety programme could be a small
  Consumer Protection project.
- EB / EC: the dropped candidates above are all told already - do not take them. Still free (searched): Samuel
  Johnson touched for the King's Evil by Queen Anne (1712, Court Society) and
  the Mass Emigration story of Annie Moore at Ellis Island (1 January 1892) - all fresh in the pack.
- LG (pacer): `stories_EA.tsv` holds the 20 rows; ranks 0 and 1 per era, eras 1-10.

## What the coordinator must decide

- Nothing blocking. If the plan moves a story technology out of its draft era, approve the reviewer's swap.

## Review (r11-rev-m2, 2026-11-28) - details in `_work\review_EA.md`

- On the FINAL plan: Spacepower Doctrine moved to the Transhuman era, so the war-game vignette keeps E08 on the live
  TECH_ORBITAL_FLIGHT. All other EA technologies are plan rows of their story's era.
- REPLACED: the Hawkwood fresco (batch ID's Condottieri civic already tells it) by the Covenant of Sempach (1393) on
  the thread's TECH_HZ_PIKE_SQUARES (`EVENTTRIGGER_HZ_EA_E03_COVENANT_OF_SEMPACH`).
- Krugman VERIFY: the theorem's wording could not be read, so the popup no longer states it. Founder Populations
  vignette: the figures that repeated the thread's own text were replaced by the 50/500 rule.
- Art briefs: no flags (Norway) and no inscription (Mandsaur).
