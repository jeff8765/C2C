# -*- coding: utf-8 -*-
"""gen_ea.py - single source of truth for Horizons batch EA (round 11 "Grandeur": stories of the threads RW the Sword,
RP the Powder, RH the Saddle, RC the Crown, RF the Forum, RM the Trek, RG the Guild, RB the Bazaar, RU the Courier,
RJ the Jewel).

Twenty true stories (random event triggers with ONE choice each), two per thread and two per era for the ten eras
Ancient (01) to Stellar (10) - DECISIONS_R11 11.  Each trigger is tied to one technology: a technology of the thread
in the story's era (content/r11/TECH_PLAN_R11.tsv, else the draft TECH_DRAFT_R11.tsv whose Types are final), or, where
the thread has none in that era, a fitting LIVE technology of the era at column 25 or later (era read from the plan's
round-7/8 rows or from names_existing_r11.tsv).  Writes, relative to the batch folder (the parent of this _work folder):
    Modules/Horizons/Horizons_EA_CIV4EventTriggerInfos.xml
    Modules/Horizons/Horizons_EA_CIV4EventInfos.xml
    XML/GameText/Modules/Horizons/Horizons_EA_CIV4GameText.xml
    art_EA.tsv, stories_EA.tsv, notes_EA.md (head + generated table + tail from _work/notes_*_ea.md)

Shape (PRIMER_R11 4.12, model staging/ZD/_work/gen_zd.py of round 8):
  * Type EVENTTRIGGER_HZ_EA_E<nn>_<NAME>, its one choice EVENT_HZ_EA_E<nn>_<NAME>_1, <nn> = era number of the
    technology (read from the plan / draft / registry, never typed by hand);
  * iWeight -1, PythonCanDo hzGrandeurStoryTurn (batch LG's stateless pacer: slot when game turn % 48 == 8 x rank,
    rank from stories_EA.tsv), not recurring (once per civilization), iPercentGamesActive 100;
  * AndPreReqs = exactly the one technology; ObsoleteTechs = the gateway two eras later (none for eras 9 and 10);
  * bPickCity 1 + iMinPopulation by era; no building, plot or terrain requirement;
  * ONE choice, a city event on the picked city with no cost of any kind (no gold cost, no culture - a culture gain can
    be refused near the int32 culture ceiling and a one-choice popup would then re-fire every turn): gold
    (iGold + iRandomGold, game-speed scaled), a permanent +1 happy or +1 health, festival turns, or one free LIVE
    specialist.  Never iTechPercent, iFood / iFoodPercent, Properties, BuildingExtra*, iMaxPillage, plot changes.
Everything is declared in the DATA table; do not hand-edit the XML.
Run:  python gen_ea.py [--table]
"""
import os, re, sys, csv, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
STAGING = os.path.dirname(OUT)
HZ = os.path.dirname(STAGING)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
REGISTRY = os.path.join(R11, 'names_existing_r11.tsv')
BATCH = 'EA'
THREADS = ['RW', 'RP', 'RH', 'RC', 'RF', 'RM', 'RG', 'RB', 'RU', 'RJ']
THREAD_NAMES = {'RW': 'the Sword', 'RP': 'the Powder', 'RH': 'the Saddle', 'RC': 'the Crown', 'RF': 'the Forum',
                'RM': 'the Trek', 'RG': 'the Guild', 'RB': 'the Bazaar', 'RU': 'the Courier', 'RJ': 'the Jewel'}
RANK_BASE = 0          # DECISIONS_R11 11: EA ranks 0 and 1, EB 2 and 3, EC 4 and 5
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'
WEIGHT = -1
HOOK = 'hzGrandeurStoryTurn'
ERAS = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION',
        'NANOTECH', 'TRANSHUMAN', 'STELLAR']
GATEWAYS = [None, 'TECH_SEDENTARY_LIFESTYLE', 'TECH_CLASSICAL_LIFESTYLE', 'TECH_MEDIEVAL_LIFESTYLE',
            'TECH_RENAISSANCE_LIFESTYLE', 'TECH_INDUSTRIAL_LIFESTYLE', 'TECH_ATOMIC_LIFESTYLE',
            'TECH_INFORMATION_LIFESTYLE', 'TECH_NANOTECH_LIFESTYLE', 'TECH_TRANSHUMAN_LIFESTYLE',
            'TECH_GALACTIC_LIFESTYLE']
# The picked city: drawn among the player's cities with at least this many citizens (by era number) - as rounds 7/8.
MIN_POP = {0: 2, 1: 3, 2: 4, 3: 5, 4: 6, 5: 8, 6: 10, 7: 12, 8: 14, 9: 14, 10: 14}
# Envelope per era number (round-4 QA envelope as used by round 7's ZA and round 8's ZD, staging/ZD/_work/gen_zd.py).
GOLD_GAIN_MAX = {0: 60, 1: 120, 2: 250, 3: 350, 4: 1000, 5: 1800, 6: 2500, 7: 5000, 8: 8000, 9: 12000, 10: 12000}
PRIEST, ARTIST, SCIENTIST, MERCHANT, ENGINEER = (
    'SPECIALIST_PRIEST', 'SPECIALIST_ARTIST', 'SPECIALIST_SCIENTIST', 'SPECIALIST_MERCHANT', 'SPECIALIST_ENGINEER')


def read_techs():
    """Technologies: the draft (Types / eras of round 11), overlaid by EVERY plan row (round 11 authoritative once
    placed; round 7/8 rows give the eras of the pack's live technologies).  Returns rows and the source per Type."""
    rows, src = {}, {}
    with open(DRAFT, encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            t = (r.get('type') or '').strip()
            if t:
                rows[t] = dict(r)
                src[t] = 'draft'
    if os.path.isfile(PLAN):
        with open(PLAN, encoding='utf-8-sig', newline='') as f:
            for r in csv.DictReader(f, delimiter='\t'):
                t = (r.get('type') or '').strip()
                if t:
                    keep = rows.get(t, {})
                    keep.update(r)
                    rows[t] = keep
                    src[t] = 'plan r%s' % (r.get('round') or '?').strip()
    return rows, src


def registry_era(tech):
    """Era of a live core technology from the round-11 names registry (kind tech; dead rows refused)."""
    with open(REGISTRY, encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r.get('kind') == 'tech' and r.get('type') == tech:
                if (r.get('dead') or '').strip() or (r.get('state') or '').strip() == 'disabled':
                    return None
                return (r.get('tech_era') or '').strip().upper()
    return None


PLANROWS, PLANSRC = read_techs()
STORIES = []


def tech_era(tech):
    p = PLANROWS.get(tech)
    if p and (p.get('era') or '').strip():
        return ERAS.index(p['era'].strip().upper()), PLANSRC[tech]
    e = registry_era(tech)
    if e:
        PLANSRC[tech] = 'live (registry)'
        return ERAS.index(e), 'live (registry)'
    raise SystemExit('unknown or dead technology %s' % tech)


def ev(desc, **fx):
    """The one choice.  Effects: gold, rgold (iGold / iRandomGold, game-speed scaled), happy, health (permanent +1,
    city), happyturns (festival), spec=(specialist, 1) (permanent free specialist in the city)."""
    d = dict(fx)
    d['desc'] = desc
    return d


def story(thread, tech, name, title, people, source, news, text, event, art, own=True):
    era, where = tech_era(tech)
    STORIES.append(dict(thread=thread, tech=tech, name=name, era=era, src=where, title=title, people=people,
                        source=source, news=news, text=text, events=[event], art=art, own=own))


# ====================================================================================== DATA (the one table)
# ------------------------------------------------------------------ E01 Ancient
story('RM', 'TECH_HZ_DAUGHTER_COLONIES', 'CHOSEN_BY_LOT', 'Chosen by lot',
      'Battus and the colonists of Thera',
      'Herodotus 4.151-153 (Rawlinson, Wikisource: no rain on Thera for seven years; the brothers in every family '
      'drew lots, in each of the seven districts); Wikipedia Battus I of Cyrene (Platea two years, Aziris six, then '
      'Cyrene) and Cyrene, Libya (founded 631 BC under Battus at the prompting of the oracle of Delphi). Checked in '
      'factcheck_EA.md.',
      'Brothers in every family of the %s1_civ_adjective city of %s2_city draw lots to decide who sails to found a '
      'colony.',
      'Seven years without rain have withered the fields of %s2_city, and the oracle gives the same answer every '
      'time: found a city across the sea. So the assembly decrees that in every district, wherever a family has '
      'brothers, they shall draw lots to decide who goes. Herodotus tells how the islanders of Thera sent out Battus '
      'and his settlers in this way; after two false starts on an island and on the coast, they founded Cyrene in '
      'Libya in 631 BC.',
      ev('Draw the lots, and let the ships sail.', health=1),
      'A small Greek island harbour of white rock under a hard blue sky: young men in short tunics stepping into two '
      'penteconters, an old man holding out a clay jar from which a hand draws a pebble, families watching from the '
      'quay. Dry yellow fields behind. Whitewashed stone, dark hulls, one red sail.')

story('RJ', 'TECH_HZ_GOLDSMITHING', 'GOLD_LIKE_DUST', 'Gold as common as dust',
      'Tushratta of Mitanni and Akhenaten of Egypt',
      'Wikipedia Tushratta, Amarna letter EA 26 (to Queen Tiye, c. 1355 BC: Tushratta had asked Amenhotep III for '
      'statues of solid cast gold, Akhenaten has sent plated ones of wood, with gold being the dirt of Egypt) and EA 27 '
      '(the missing gold statues again, to Akhenaten, c. 1352 BC). Checked in factcheck_EA.md.',
      'A distant king complains that the golden statues sent from the %s1_civ_adjective city of %s2_city are only '
      'plated wood.',
      'A king far away has written again to %s2_city. He asked our late ruler for statues of solid cast gold; now they '
      'have come from our new ruler, and they are wood plated with gold. In your land, he writes, gold is as common as '
      'dirt: why send me plated wood? In the Amarna letters, around 1350 BC, King Tushratta of Mitanni made just this '
      'complaint about the pharaoh Akhenaten, in one letter after another.',
      ev('Answer him politely, and keep the solid gold at home.', gold=80, rgold=40),
      'A Bronze Age palace hall in Egypt: two life-size standing statues, one split open at the base to show pale '
      'wood beneath thin gold, a scribe kneeling with a clay tablet in cuneiform, an envoy in a wrapped Mitannian '
      'cloak pointing at the crack. Gold, sand and lapis blue.')

# ------------------------------------------------------------------ E02 Classical
story('RC', 'TECH_HZ_COURT_CEREMONIAL', 'POORER_BY_A_KISS', 'The poorer by a kiss',
      'Callisthenes of Olynthus at the court of Alexander',
      'Plutarch, Alexander 54 (Perrin, LacusCurtius: the cup passed round, obeisance, the kiss; Callisthenes: Well, '
      'then, I\'ll go away the poorer by a kiss); Arrian, Anabasis 4.12 (Chinnock: I am going away only with the loss '
      'of a kiss); Wikipedia Callisthenes and Proskynesis (the banquet, 327 BC). The place (Bactra) is not stated in '
      'the checked texts, so the popup gives none. Checked in factcheck_EA.md.',
      'At a banquet in the %s1_civ_adjective city of %s2_city one guest refused to bow, and lost a kiss.',
      'At the king\'s banquet in %s2_city a cup goes round. Each guest drinks, bows low before the throne in the '
      'Persian manner, and receives a kiss from the king. One philosopher drinks and does not bow, and the king will not '
      'kiss him. Well then, he says, I will go away the poorer by a kiss. Plutarch and Arrian tell this of '
      'Callisthenes at the court of Alexander the Great, in 327 BC.',
      ev('Let every guest greet the king in the custom of his own land.', happyturns=5),
      'A torch-lit Macedonian banquet in a Bactrian palace: couches in a row, a young king reclining in purple, a '
      'golden cup passing from hand to hand, one guest bowing to the floor while a bearded man in a plain cloak '
      'stands upright with the cup. Bronze lamps, red and gold.')

story('RG', 'TECH_HZ_COLLEGIA', 'WEAVERS_TEMPLE', 'The weavers\' temple',
      'the guild of silk weavers of Mandsaur',
      'Wikipedia Kumaragupta I: the Mandsaur inscription describes a guild of silk weavers who had migrated from the '
      'Lata region, built a temple in c. 436 CE and repaired it in c. 473 CE. The deity of the temple (the Sun), the '
      'composer (Vatsabhatti) and the members\' other callings are not confirmed by the checked page, so the popup '
      'leaves them out. Checked in factcheck_EA.md.',
      'Silk weavers who settled in the %s1_civ_adjective city of %s2_city have built a temple from their guild\'s '
      'savings.',
      'A guild of silk weavers left its home on a distant coast and settled in %s2_city. They prospered at the loom, '
      'they stayed together as a guild, and now, from the guild\'s savings, they have raised a temple for their new '
      'home; their grandchildren will repair it a generation later. An inscription found at Mandsaur in central India '
      'records such a guild, which came from the Lata country, built its temple around 436 and repaired it around '
      '473.',
      ev('Let the guild\'s silk go to market under the city\'s seal.', spec=(MERCHANT, 1)),
      'A small Gupta-period sandstone temple on a river bank in central India, its doorway carved with lotus scrolls '
      'and river goddesses; weavers in white and saffron unrolling bright silk on the steps, a loom in the shade, a mason '
      'carving a lotus frieze on a stone slab. Warm sandstone, saffron and crimson silk.')

# ------------------------------------------------------------------ E03 Medieval
# Reviewer r11-rev-m2 (2026-11-28): the Hawkwood fresco story (MONUMENT_IN_PAINT) was REPLACED - batch ID's civic
# Condottieri already tells that Florence "had Paolo Uccello paint his memorial in the cathedral". New episode of the
# Sword in the Medieval era: the Covenant of Sempach (1393), a written code of conduct for confederate armies, on the
# thread's own Medieval technology Pike Squares (the Swiss pike).
story('RW', 'TECH_HZ_PIKE_SQUARES', 'COVENANT_OF_SEMPACH', 'Plunder only after victory',
      'the Swiss Confederates who swore the Covenant of Sempach',
      'Wikipedia Covenant of Sempach (read 2026-11-28 by the reviewer, text from the Historical Dictionary of '
      'Switzerland): concluded on 10 July 1393 between Zurich, Lucerne, Berne, Solothurn, Zug, Uri, Schwyz, '
      'Unterwalden and Glarus, in response to the war of Sempach of 1386; during joint expeditions peace was to reign '
      'among the participants; deserters and marauders were to be tried; plunder was permitted only after victory was '
      'assured, with churches, monasteries and women to be spared; the division of booty was managed by the captains. '
      'Searched in every GameText of the game and of staging: not told anywhere.',
      'The allies who march from the %s1_civ_adjective city of %s2_city have sworn one code of conduct for every '
      'campaign.',
      'The towns and valleys that send their pikemen out together from %s2_city have quarrelled once too often over '
      'spoils and stragglers. Now they swear one covenant for every campaign: no feuds among allies in the field, '
      'deserters and marauders brought to trial, no plunder until the victory is certain, churches, convents and '
      'women spared, and the booty shared out by the captains. The Swiss Confederates swore such a covenant on 10 July '
      '1393, seven years after their victory at Sempach.',
      ev('Share the spoils by the covenant, after the battle is won.', gold=200, rgold=100),
      'A green alpine meadow below snowy peaks: a ring of Swiss pikemen and halberdiers in padded jackets raising '
      'their right hands to swear, a clerk reading from a sealed parchment, a priest beside him, long pikes stacked '
      'upright like a forest. Steel grey, red and white cloth, bright mountain light.')

story('RF', 'TECH_HZ_THING_ASSEMBLIES', 'UNDER_THE_CLOAK', 'Under the cloak',
      'Thorgeir the lawspeaker at the Althing',
      'Wikipedia Christianization of Iceland and Thorgeir Ljosvetningagodi (1000 CE, some say 999; Thorgeir, a pagan '
      'godi, lay under a fur cloak a day and a night; all became Christian, while infant exposure, eating horse flesh '
      'and private pagan worship were allowed for a time; source Ari\'s Islendingabok); Wikipedia Islendingabok: It '
      'will prove true that if we tear apart the laws we will also tear apart the peace. Checked in factcheck_EA.md.',
      'The lawspeaker of the %s1_civ_adjective assembly at %s2_city lay a day and a night under his cloak, then gave one '
      'law to all.',
      'The assembly at %s2_city is split between the old gods and the new faith, and each side is ready to swear its '
      'own laws. Both agree to let the lawspeaker decide. He lies down under his cloak and is silent for a day and a '
      'night; then he rises and says that if we tear apart the law, we will tear apart the peace as well. So there '
      'shall be one law for all. Ari\'s Book of the Icelanders tells this of Thorgeir at the Althing around the year 1000.',
      ev('One law and one peace for the whole land.', happy=1),
      'An open-air assembly in a rocky rift valley beside a lake in Iceland: a crowd of Norse farmers and chieftains '
      'with spears and cloaks gathered below a cliff, a man lying wrapped in a fur cloak on the grass apart from them, '
      'tents and horses behind. Grey basalt, green turf, pale northern light.')

# ------------------------------------------------------------------ E04 Renaissance
story('RP', 'TECH_HZ_CANNON_FOUNDING', 'SULTANS_GIFT', 'A bombard for a queen',
      'Sultan Abdulaziz, Queen Victoria and the Dardanelles Gun',
      'Wikipedia Dardanelles Gun: cast in 1464 by Munir Ali, about 17 tonnes, barrel 5.18 m, chamber and barrel joined '
      'by a screw; fired at British ships in 1807 (28 casualties); given by Sultan Abdulaziz to Queen Victoria in '
      '1866; kept at the Tower of London, at Fort Nelson (Royal Armouries) since 1989. Cast for Mehmed II: the sultan '
      'of 1464. Checked in factcheck_EA.md.',
      'The %s1_civ_adjective gun founders of %s2_city have been given a giant bronze bombard, four centuries old.',
      'A foreign monarch has sent %s2_city an extraordinary present: a bronze bombard four hundred years old, so huge '
      'that it was cast in two pieces that screw together, and still guarding a strait not long ago. Our gun founders '
      'crowd round it to study the metal and the thread. In 1866 Sultan Abdulaziz gave the Dardanelles Gun, cast in '
      '1464 for Mehmed II, to Queen Victoria; it stands today at Fort Nelson near Portsmouth.',
      ev('Let the founders measure every inch of it.', spec=(ENGINEER, 1)),
      'A Victorian arsenal yard: an enormous green-bronze bombard in two sections lying on timber cradles, its muzzle '
      'decorated with Ottoman scrollwork and a stone ball beside it, men in frock coats and gunners in blue measuring '
      'it with calipers and a tape. Brick sheds, grey sky, bronze patina.')

story('RJ', 'TECH_HZ_ROYAL_MANUFACTORIES', 'THE_NECKLACE', 'A necklace no queen would buy',
      'the jewellers Boehmer and Bassenge, Cardinal de Rohan, Jeanne de la Motte',
      'Wikipedia Affair of the Diamond Necklace: ordered in 1772 by Louis XV for Madame du Barry from the jewellers '
      'Boehmer and Bassenge, about 2,000,000 livres; unsold at the king\'s death (1774); Jeanne de la Motte, forged '
      'letters and the meeting in the gardens of Versailles in August 1784 with Nicole Le Guay d\'Oliva posing as '
      'Marie Antoinette led Cardinal de Rohan to buy it; the stones were sold in Paris and London; Rohan arrested 15 '
      'August 1785, acquitted 31 May 1786. The number of stones is not on the page, so the popup gives none. Checked '
      'in factcheck_EA.md.',
      'The great diamond necklace made by the %s1_civ_adjective court jewellers of %s2_city has vanished in a swindle.',
      'The court jewellers of %s2_city made a necklace of great diamonds, worth a fortune, for the old king\'s '
      'favourite, but the king died and nobody would pay for it. Now it is gone: a cardinal, deceived by forged '
      'letters and a meeting at night with a woman posing as the queen, bought it for her, and the swindlers sold the '
      'stones abroad. So it went in Paris in 1784 and 1785, in the Affair of the Diamond Necklace.',
      ev('Insure the next masterpiece, and sell it stone by stone.', gold=500, rgold=250),
      'A dark formal garden of clipped hedges at night in 18th-century France: a cardinal in red kneeling before a '
      'veiled woman in white who holds out a rose, a lantern half shaded; on a table in the foreground an open case '
      'with a cascading diamond necklace of many rows. Moonlit greens, white silk, sparkling stones.')

# ------------------------------------------------------------------ E05 Industrial
story('RH', 'TECH_HZ_RANCHING', 'KITCHEN_ON_WHEELS', 'A kitchen on wheels',
      'Charles Goodnight and Oliver Loving',
      'Wikipedia Chuckwagon and Goodnight-Loving Trail: Goodnight introduced the chuck wagon in 1866, a Civil War '
      'army-surplus wagon with a chuck box whose hinged lid gave a flat working surface; in June 1866 he and Loving '
      'set out with 18 cowpunchers and 2,000 head of cattle for Fort Sumner, New Mexico. Checked in factcheck_EA.md.',
      'A cattleman of the %s1_civ_adjective city of %s2_city has built a kitchen on wheels for the long drive.',
      'Before driving two thousand longhorns west across the dry plains, a cattleman of %s2_city buys an old army '
      'wagon and fits a cupboard at the back, full of drawers and shelves, whose lid folds down on hinges into a work '
      'table. The cook drives it ahead of the herd, and supper is ready at every camp. Charles Goodnight built such a '
      'chuck wagon in Texas in 1866, for his cattle drive with Oliver Loving to New Mexico.',
      ev('Feed the drovers well, and the herd will arrive.', health=1),
      'Dusk on the open plains of Texas: a covered wagon with a wooden chuck box at the back, its lid let down as a '
      'table with tins and a coffee pot, a cook at a campfire, cowboys with wide hats, a herd of longhorn cattle on '
      'the horizon. Ochre grass, orange sky, canvas white.')

story('RU', 'TECH_HZ_POSTAL_REFORM', 'DIAMOND_BY_POST', 'The great diamond goes by post',
      'the Transvaal government and the Cullinan diamond',
      'Wikipedia Cullinan Diamond: found on 26 January 1905 at the Premier mine, 3,106 carats (621.2 g); detectives '
      'guarded a decoy parcel on the steamer Kenilworth Castle (the stone on that ship was fake) while the real one was '
      'sent in a plain box via registered post; bought by the Transvaal government on 17 October 1907 and presented to '
      'Edward VII on his birthday, 9 November 1907. Checked in factcheck_EA.md.',
      'The largest diamond ever found has left the %s1_civ_adjective city of %s2_city in a plain parcel by registered '
      'post.',
      'Miners near %s2_city have found a diamond as big as a fist, and the whole world knows it. Detectives guard a '
      'steamer whose captain locks a parcel in his safe for the voyage. But that stone is a decoy: the real one goes '
      'in a plain box by registered post, and arrives safely. So the Cullinan diamond, found in the Transvaal in '
      'January 1905, travelled to London, the largest gem diamond ever found.',
      ev('Trust the post office, and tell nobody.', gold=900, rgold=400),
      'A plain Edwardian post office counter: a clerk in a waistcoat stamping a small brown-paper parcel tied with '
      'string and sealed with red wax, scales and pigeonholes behind; through the window, policemen in helmets escort '
      'a locked strongbox to a steamer at the docks. Brown paper, brass, red wax.')

# ------------------------------------------------------------------ E06 Atomic
story('RC', 'TECH_HZ_SELF_DETERMINATION', 'TWO_VOTES_ONE_CROWN', 'A people chooses its king',
      'the voters of Norway and Prince Carl of Denmark (Haakon VII)',
      'Wikipedia 1905 Norwegian union dissolution referendum (Storting resolution 7 June; 13 August 1905: 368,208 yes, '
      '184 no), 1905 Norwegian monarchy referendum (12-13 November 1905: 259,563 yes, 78.94 percent), Haakon VII '
      '(acceptance conditional on the holding of a referendum; elected 18 November; landed at Vippetangen, Christiania, '
      'on 25 November 1905 with his two-year-old son Alexander, renamed Olav). Checked in factcheck_EA.md.',
      'The people of the %s1_civ_adjective city of %s2_city have voted for independence, and then for a king.',
      'Our people have left an old union without a shot fired: in the referendum fewer than two hundred voted '
      'against. Now the prince asked to be king will not take the crown unless the people vote on that too. They '
      'vote, four in five say yes, and he lands at %s2_city with his wife and his two-year-old son. Norway voted in '
      'August and in November 1905, and Prince Carl of Denmark became King Haakon VII.',
      ev('Ring the bells for a king the people chose.', happy=1),
      'A wintry harbour quay in Norway in late November: a tall man in a naval greatcoat stepping ashore with a '
      'small boy in a fur cap, a young woman beside him, a cheering crowd in dark winter coats along the quay, a '
      'warship behind in the grey fjord. White snow, dark coats, steel grey.')

story('RB', 'TECH_HZ_CONSUMER_PROTECTION', 'POISON_SQUAD', 'The poison squad',
      'Harvey W. Wiley and his volunteer diners',
      'Wikipedia Harvey Washington Wiley (Poison squad redirects there): in 1902 Congress granted 5,000 dollars for '
      'the Hygienic Table Trials of the Department of Agriculture\'s chief chemist; 12 volunteers, 5 dollars a month and '
      'free food, borax first, salicylic acid in 1905; these poison squad studies; Pure Food and Drug Act, June 1906. '
      'Clerks, a motto and the place of the meals are not on the page, so the popup leaves them out. Checked in '
      'factcheck_EA.md.',
      'Twelve volunteers of the %s1_civ_adjective city of %s2_city eat every meal with a measured dose of food '
      'preservative.',
      'The chief chemist of %s2_city wants to know whether the borax and other preservatives in the shops\' food are '
      'safe. Twelve young men volunteer to eat at his table for five dollars a month and free food, every dish with a '
      'measured dose, while he records how they fare. People call them the poison squad. From 1902 Harvey Wiley ran '
      'such trials in the United States, and they helped to pass the Pure Food and Drug Act of 1906.',
      ev('Publish the results, and print the contents on every tin.', health=1),
      'A plain government basement dining room around 1903: a long table with white cloth where twelve young men in '
      'high collars and waistcoats eat soup, a chemist with a white beard weighing a capsule at a side table, a '
      'scale and test tubes, a doctor with a stethoscope at the door. Sepia browns, white linen.')

# ------------------------------------------------------------------ E07 Information
story('RH', 'TECH_HZ_LIVESTOCK_GENOMICS', 'FOAL_LIKE_HER_MOTHER', 'A foal like her mother',
      'the filly Prometea and the laboratory at Cremona',
      'Wikipedia Prometea (redirects to Horse cloning): a Haflinger foal born on 28 May 2003 at the LTR-CIZ laboratory '
      'at Cremona, Italy, the first cloned horse, carried to term by her mother, whose genetic copy she is; announced '
      'on 6 August 2003 (Nature). Checked in factcheck_EA.md.',
      'A foal born in the %s1_civ_adjective city of %s2_city is the genetic twin of the mare that carried her.',
      'At the breeding laboratory of %s2_city a mare has given birth to a healthy filly made from one of her own '
      'skin cells: the foal is her mother\'s genetic twin, and the first horse ever cloned. Breeders dream of copying '
      'champions; keepers of rare breeds hope to save lines that are dying out. Prometea, a Haflinger filly, was born '
      'in this way at Cremona in Italy on 28 May 2003, carried by the mare whose cell she came from.',
      ev('Bank her cells, and those of every rare breed.', spec=(SCIENTIST, 1)),
      'A clean modern stable at dawn: a chestnut Haflinger mare with a flaxen mane nuzzling a tiny chestnut foal on '
      'straw, a vet in a green coat kneeling with a clipboard, a laboratory window behind with a microscope. Warm '
      'chestnut and flaxen tones, cool white light.')

story('RU', 'TECH_HZ_SUPPLY_CHAINS', 'FIRST_SCAN', 'A pack of chewing gum',
      'the supermarket at Troy, Ohio, and the Universal Product Code',
      'Wikipedia Universal Product Code: at 8:01 a.m. on 26 June 1974 at a Marsh supermarket in Troy, Ohio, a '
      '10-pack of chewing gum (67 cents) was the first product scanned with a UPC (the brand is left out). The page '
      'mentions only a facsimile at the Smithsonian, so the popup does not name a museum. Checked in factcheck_EA.md.',
      'A cashier in the %s1_civ_adjective city of %s2_city has sold the first article read by a beam of light.',
      'At one minute past eight in the morning a cashier at a supermarket in %s2_city passes a pack of chewing gum over '
      'a window of glass. A red beam reads the stripes printed on it; the till knows the price, and the warehouse will '
      'know the stock before the day is out. On 26 June 1974, in Troy, Ohio, a ten-pack of gum became the first '
      'product sold by scanning its Universal Product Code.',
      ev('Print the stripes on every crate we ship.', gold=2000, rgold=1000),
      'A 1970s supermarket check-out: a cashier in a patterned smock sliding a small pack of gum across a glass '
      'scanner window glowing red, a chunky till with a green display, shoppers queueing with trolleys, aisles of '
      'shelves behind. Orange and brown 1970s colours, red laser glow.')

# ------------------------------------------------------------------ E08 Nanotech (future: sober vignettes)
# Reviewer r11-rev-m2 (2026-11-28): the plan moved TECH_HZ_SPACEPOWER_DOCTRINE to the Transhuman era (column 162),
# which broke the two-per-era layout; the thread has no Nanotech technology, so the story moves to the fitting LIVE
# Nanotech technology TECH_ORBITAL_FLIGHT (new-grid column 148) and keeps its era and Type (decision 11, brief).
story('RW', 'TECH_ORBITAL_FLIGHT', 'WAR_GAME_IN_ORBIT', 'The war game in orbit',
      'staff officers of a space force (vignette; basis: the Schriever war games of the United States, since 1998)',
      'Basis: Wikipedia Schriever Wargame (approximately biennial space war games of Air Force Space Command, then the '
      'Space Force, since 1998, set a decade or more ahead; re-read by the reviewer 2026-11-28); the danger of debris '
      'from the Fengyun-1C test of 2007 is told in the thread\'s Spacepower Doctrine text. The thread has no Nanotech '
      'technology in the plan: live TECH_ORBITAL_FLIGHT (decision 11). Future vignette. Checked in factcheck_EA.md.',
      'Staff officers of the %s1_civ_adjective city of %s2_city have played their first war game in the orbits above '
      'the planet.',
      'The staff college of %s2_city will play its first war among the orbits. There will be no front line: the board '
      'is a shell of orbits, every move costs fuel, and one careless shot leaves a cloud of debris that threatens '
      'every side for decades. The umpires will find that the winners are the players who keep the orbits clean. The '
      'United States has played such Schriever war games, set a decade ahead of their day, since 1998.',
      ev('Teach the lesson: a clean orbit is a strong orbit.', gold=4000, rgold=2000),
      'A dim future command room: officers in plain uniforms around a round table whose top is a glowing blue globe '
      'with thin rings of orbits and tiny satellite markers, one marker exploding into a spray of red dots, an umpire '
      'with a tablet watching. Dark navy, cyan lines, red debris.',
      own=False)

story('RG', 'TECH_HZ_TELEROBOTICS', 'SHIFT_ON_THE_MOON', 'A shift on the Moon',
      'operators of lunar machines (vignette; basis: Lunokhod 1, driven from Earth from November 1970)',
      'Basis: Wikipedia Lunokhod 1 (landed in the Mare Imbrium on 17 November 1970, traversed 10.54 km, a rover '
      'controlled from Earth); light needs about 1.3 seconds each way over the 384,400 km to the Moon (arithmetic). The '
      'K10 / Space Station tests of 2013 could not be checked and are left out. Future vignette. Checked in '
      'factcheck_EA.md.',
      'Workers of the %s1_civ_adjective city of %s2_city will soon run machines on the Moon from their own desks.',
      'One day the operators of %s2_city will clock on in the morning and drive a digger on the Moon. Each command '
      'will take more than a second to arrive and its picture more than a second to come back, so they will set '
      'goals rather than steer: dig here, stack there, stop if the ground gives way. The Soviet rover Lunokhod 1 '
      'was driven from Earth in this way from 1970, and covered more than ten kilometres of the Sea of Rains.',
      ev('Train the operators in patience.', spec=(ENGINEER, 1)),
      'A calm future control room in a city: a worker in shirt sleeves at a desk with two large screens showing a '
      'grey lunar crater and a small robot digger with a scoop, a clock showing a delay, Earth visible in the corner '
      'of the lunar picture. Soft office light, grey regolith, blue Earth.')

# ------------------------------------------------------------------ E09 Transhuman (future: sober vignettes)
story('RF', 'TECH_HZ_INTERGENERATIONAL_REPRESENTATION', 'SPEAKERS_FOR_THE_UNBORN', 'Speaking for the unborn',
      'a city council with seats for future citizens (vignette; basis: the Well-being of Future Generations (Wales) Act '
      '2015 and its Future Generations Commissioner)',
      'Basis: Wikipedia Future Generations Commissioner for Wales (the Well-being of Future Generations Act 2015, in '
      'force from 30 September 2015); the thread\'s technology text names the same Act and the future design councils '
      'of Japanese towns (not re-checked here, so left out of the popup). Future vignette. Checked in factcheck_EA.md.',
      'In the %s1_civ_adjective city of %s2_city, citizens will sit in council for people who are not yet born.',
      'When the council of %s2_city debates the great new dam, half its members will speak not for themselves but '
      'for the citizens of a century hence, people not yet born. They will ask what the dam costs their '
      'grandchildren\'s grandchildren, and the plan will change. The idea is not new: since its Well-being of Future '
      'Generations Act of 2015, Wales has had a commissioner whose office is to speak for the generations to come.',
      ev('Give the unborn their seats in every council.', happy=1),
      'A bright round council chamber of a future city: two facing benches of citizens, one side in everyday clothes, '
      'the other wearing pale sashes marked with an hourglass, a model of a river dam on the table between them, '
      'children watching from a gallery. Light wood, white, pale gold.')

story('RM', 'TECH_HZ_FOUNDER_POPULATIONS', 'A_HUNDRED_FOR_CENTURIES', 'A hundred for the centuries',
      'the colony board choosing founders (vignette; basis: the 50/500 rule of conservation biology)',
      'Basis (changed by the reviewer 2026-11-28, because the thread\'s Founder Populations text already gives the '
      'crew-size figures of Moore, Smith and Marin and Beluffi that the first version repeated): Wikipedia Minimum '
      'viable population - the so-called 50/500 rule, 50 individuals to prevent inbreeding depression and 500 to '
      'guard against genetic drift, an oft-used benchmark. Future vignette.',
      'The %s1_civ_adjective city of %s2_city chooses the founders of a settlement that their grandchildren will '
      'never see arrive.',
      'The colony board of %s2_city will choose the founders of a settlement among the far stars. It will not take '
      'the strongest or the most famous, but people as unlike one another as it can find, and it will count them as '
      'a keeper counts a rare herd. Conservation biologists have long used a rough benchmark, the 50/500 rule: about '
      'fifty to prevent the harm of inbreeding, about five hundred to guard against the slow loss of variety by '
      'chance.',
      ev('Choose the founders by their differences.', health=1),
      'A future hall of records: a long table where a board of older men and women study portrait cards of a hundred '
      'varied faces laid out in a grid, a frosted cryogenic cabinet of small vials behind them, a window showing a '
      'dark sky with a bright star. Cool white, frost blue, warm skin tones.')

# ------------------------------------------------------------------ E10 Stellar (future: sober vignettes; live technologies)
story('RP', 'TECH_ACNP_PROPULSION', 'SPARK_OF_ANTIMATTER', 'A spark of antimatter',
      'engineers of a pulse drive (vignette; basis: ICAN-II and AIMStar, Pennsylvania State University, 1990s)',
      'Basis: Wikipedia Antimatter-catalyzed nuclear pulse propulsion (invented at Pennsylvania State University before '
      '1992) and AIMStar (studied at Penn State during the 1990s, on the order of 10,000 AU in 50 years); a small dose '
      'of antiprotons triggers fission and fusion in a pellet (also one sentence of the round-9 Express Liner Berth '
      'text, which is about liners between the planets). The thread has no Stellar technology: live '
      'TECH_ACNP_PROPULSION (decision 11). Future vignette. Checked in factcheck_EA.md.',
      'Engineers of the %s1_civ_adjective city of %s2_city will fire a drive that is set off by a whisper of '
      'antimatter.',
      'In the test stand of %s2_city a pellet smaller than a grain of rice will be squeezed, and a whisper of '
      'antiprotons will set its atoms splitting and fusing in a flash. A ship pushed by thousands of such small blasts '
      'could cross the dark beyond the planets within one lifetime. It is the oldest idea of the powder makers, a ship '
      'driven by explosions, made fine: physicists at Pennsylvania State University drew such engines in the 1990s.',
      ev('Fire the drive again, and again.', spec=(SCIENTIST, 1)),
      'A vast test stand in deep space beside a dark asteroid: a slender spacecraft with a dish-shaped pusher at its '
      'tail, a small brilliant violet-white flash behind the dish, engineers watching from a lit window of a nearby '
      'station. Black space, violet flash, silver hull.',
      own=False)

story('RB', 'TECH_HZ_INTERSTELLAR_LASER_LINKS', 'INTEREST_AT_LIGHT_SPEED', 'Interest at nearly the speed of light',
      'the merchant houses of a star-faring city (vignette; basis: Paul Krugman, The Theory of Interstellar Trade, '
      '1978)',
      'Basis: Wikipedia Space trade (The Theory of Interstellar Trade redirects there): written by Paul Krugman in '
      '1978, as an oppressed assistant professor, to cheer himself up; Wikipedia Paul Krugman (read by the reviewer '
      '2026-11-28): a tongue-in-cheek essay on computing interest rates on goods in transit near the speed of light. '
      'The wording of its First Fundamental Theorem could not be read on any page (the paper is a scanned PDF), so '
      'the reviewer took the theorem out of the popup: the answer by the clocks of the two worlds is now the '
      'merchants\' own decision (the choice), not a claim about the essay. The thread has no Stellar technology: live '
      'TECH_HZ_INTERSTELLAR_LASER_LINKS (decision 11). Future vignette. Checked in factcheck_EA.md.',
      'The merchants of the %s1_civ_adjective city of %s2_city will charge interest on a cargo that ages more slowly '
      'than the city.',
      'The merchant houses of %s2_city will send their first cargo to a colony at another star, ordered over a laser '
      'link. It will travel for decades at a large part of the speed of light, and the clocks aboard will run slow. '
      'So for how long is interest owed: by the clocks of the two worlds, or by the clock of the ship? An economist '
      'took up just this question in 1978, half in jest, in The Theory of Interstellar Trade, an essay on interest on '
      'goods in transit near the speed of light.',
      ev('Keep the books by the clocks of the two worlds.', gold=6000, rgold=3000),
      'A future counting house: merchants in simple robes at a long desk with glowing ledgers, two large clocks on the '
      'wall showing different times, and through a tall window a narrow laser beam rising into a starry sky. Warm '
      'amber lamps, deep blue night, a thin green beam.',
      own=False)


# ====================================================================================== ORDER
# File order = era first, then the thread order of DECISIONS_R11 11 (RW RP RH RC RF RM RG RB RU RJ); the rank within
# the era (0 or 1 for EA) is the position in this order.
STORIES.sort(key=lambda s: (s['era'], THREADS.index(s['thread'])))
_seen = collections.Counter()
for _s in STORIES:
    _s['rank'] = RANK_BASE + _seen[_s['era']]
    _seen[_s['era']] += 1


# ====================================================================================== EMITTERS
def tname(s):
    return 'E%02d_%s' % (s['era'], s['name'])


def ttype(s):
    return 'EVENTTRIGGER_HZ_%s_%s' % (BATCH, tname(s))


def etype(s, i):
    return 'EVENT_HZ_%s_%s_%d' % (BATCH, tname(s), i)


def art_id(s):
    return 'hz_%s_%s' % (BATCH.lower(), s['name'].lower())


def k_news(s):
    return 'TXT_KEY_EVENTTRIGGER_HZ_%s_%s' % (BATCH, tname(s))


def k_text(s):
    return 'TXT_KEY_EVENT_TRIGGER_HZ_%s_%s_1' % (BATCH, tname(s))


def k_desc(s, i):
    return 'TXT_KEY_EVENT_HZ_%s_%s_%d' % (BATCH, tname(s), i)


def obsolete(s):
    n = s['era'] + 2
    return [GATEWAYS[n]] if n < len(GATEWAYS) else []


def emit_trigger(s):
    L = []
    a = L.append
    a('\t\t<EventTriggerInfo>')
    a('\t\t\t<Type>%s</Type>' % ttype(s))
    a('\t\t\t<WorldNewsTexts>')
    a('\t\t\t\t<Text>%s</Text>' % k_news(s))
    a('\t\t\t</WorldNewsTexts>')
    a('\t\t\t<TriggerTexts>')
    a('\t\t\t\t<TriggerText>')
    a('\t\t\t\t\t<Text>%s</Text>' % k_text(s))
    a('\t\t\t\t\t<Era>NONE</Era>')
    a('\t\t\t\t</TriggerText>')
    a('\t\t\t</TriggerTexts>')
    a('\t\t\t<EventArt>Art/Event_Images/Horizons/%s.dds</EventArt>' % art_id(s))
    a('\t\t\t<iPercentGamesActive>100</iPercentGamesActive>')
    a('\t\t\t<iWeight>%d</iWeight>' % WEIGHT)
    a('\t\t\t<iMinPopulation>%d</iMinPopulation>' % MIN_POP[s['era']])
    a('\t\t\t<Events>')
    for i in range(1, len(s['events']) + 1):
        a('\t\t\t\t<Event>%s</Event>' % etype(s, i))
    a('\t\t\t</Events>')
    a('\t\t\t<AndPreReqs>')
    a('\t\t\t\t<PrereqTech>%s</PrereqTech>' % s['tech'])
    a('\t\t\t</AndPreReqs>')
    obs = obsolete(s)
    if obs:
        a('\t\t\t<ObsoleteTechs>')
        for x in obs:
            a('\t\t\t\t<ObsoleteTech>%s</ObsoleteTech>' % x)
        a('\t\t\t</ObsoleteTechs>')
    a('\t\t\t<bPickCity>1</bPickCity>')
    a('\t\t\t<bShowPlot>0</bShowPlot>')
    a('\t\t\t<PythonCanDo>%s</PythonCanDo>' % HOOK)
    a('\t\t</EventTriggerInfo>')
    return L


def emit_event(s, i, e):
    L = []
    a = L.append
    a('\t\t<EventInfo>')
    a('\t\t\t<Type>%s</Type>' % etype(s, i))
    a('\t\t\t<Description>%s</Description>' % k_desc(s, i))
    a('\t\t\t<bPickCity>1</bPickCity>')
    if e.get('gold'):
        a('\t\t\t<iGold>%d</iGold>' % e['gold'])
    if e.get('rgold'):
        a('\t\t\t<iRandomGold>%d</iRandomGold>' % e['rgold'])
    if e.get('gold') or e.get('rgold'):
        a('\t\t\t<bGameSpeedScale>1</bGameSpeedScale>')
    if e.get('happy'):
        a('\t\t\t<iHappy>%d</iHappy>' % e['happy'])
    if e.get('health'):
        a('\t\t\t<iHealth>%d</iHealth>' % e['health'])
    if e.get('happyturns'):
        a('\t\t\t<iHappyTurns>%d</iHappyTurns>' % e['happyturns'])
    if e.get('spec'):
        sp, n = e['spec']
        a('\t\t\t<FreeSpecialistCounts>')
        a('\t\t\t\t<FreeSpecialistCount>')
        a('\t\t\t\t\t<SpecialistType>%s</SpecialistType>' % sp)
        a('\t\t\t\t\t<iFreeSpecialistCount>%d</iFreeSpecialistCount>' % n)
        a('\t\t\t\t</FreeSpecialistCount>')
        a('\t\t\t</FreeSpecialistCounts>')
    a('\t\t\t<Button>%s</Button>' % BUTTON)
    a('\t\t\t<iAIValue>%d</iAIValue>' % e.get('aivalue', 1))
    a('\t\t</EventInfo>')
    return L


def texts():
    out = []
    for s in STORIES:
        out.append((k_news(s), s['news'], 'news', s))
        out.append((k_text(s), s['text'], 'body', s))
        for i, e in enumerate(s['events'], 1):
            out.append((k_desc(s, i), e['desc'], 'button', s))
    return out


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def build():
    gen = 'Generated by HorizonsDev/staging/EA/_work/gen_ea.py'
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch EA (round 11 Grandeur): stories of the threads RW RP RH RC RF RM RG RB RU RJ, '
            'one true episode (or, from the Nanotech era on, a sober vignette built on a real proposal) per trigger, '
            'two per era, one choice each. iWeight -1, paced by the PythonCanDo hook %s of batch LG (slot when game turn '
            'percent-mod 48 equals 8 x rank; ranks in stories_EA.tsv). %s -->' % (HOOK, gen),
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch EA (round 11 Grandeur): the one choice of each story (a city effect on the '
           'picked city, no cost of any kind). Pure XML. %s -->' % gen,
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
           '\t<EventInfos>']
    for s in STORIES:
        c = '\t\t<!-- %s %s: %s (%s, %s, rank %d) -->' % (s['thread'], THREAD_NAMES[s['thread']], s['title'],
                                                          s['tech'], ERAS[s['era']].title(), s['rank'])
        trig.append(c)
        evs.append(c)
        trig.extend(emit_trigger(s))
        for i, e in enumerate(s['events'], 1):
            evs.extend(emit_event(s, i, e))
    trig += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>']
    evs += ['\t</EventInfos>', '</Civ4EventInfos>']
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, eng, kind, s in texts():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % eng, '\t</TEXT>']
    txt.append('</Civ4GameText>')
    art = ['id\tkind\tsubject\tbrief']
    for s in STORIES:
        art.append('%s\tevent\t%s (story %s)\t%s' % (art_id(s), s['title'], ttype(s), s['art']))
    st = ['trigger\tera\trank\tthread\ttech']
    for s in STORIES:
        st.append('%s\t%d\t%d\t%s\t%s' % (ttype(s), s['era'], s['rank'], s['thread'], s['tech']))
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4EventTriggerInfos.xml' % BATCH), trig)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4EventInfos.xml' % BATCH), evs)
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % BATCH), txt)
    write(os.path.join(OUT, 'art_%s.tsv' % BATCH), art)
    write(os.path.join(OUT, 'stories_%s.tsv' % BATCH), st)


# ====================================================================================== SELF-CHECKS
PLACEHOLDER = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
ALLOWED = {'body': {'%s2_city'}, 'news': {'%s1_civ_adjective', '%s2_city'}, 'button': set()}
BODY_WORDS = (55, 95)
EFFECT_KEYS = ('gold', 'rgold', 'happy', 'health', 'happyturns', 'spec')
LIVE_SPECS = (PRIEST, ARTIST, SCIENTIST, MERCHANT, ENGINEER)


def words(x):
    return len(x.split())


def check():
    problems = []
    seen = set()
    for k, eng, kind, s in texts():
        if k in seen:
            problems.append('duplicate text key %s' % k)
        seen.add(k)
        try:
            eng.encode('ascii')
        except UnicodeEncodeError:
            problems.append('%s: non-ASCII' % k)
        for ch in '<>&"[]':
            if ch in eng:
                problems.append('%s: forbidden character %r' % (k, ch))
        ph = set(PLACEHOLDER.findall(eng))
        if ph - ALLOWED[kind]:
            problems.append('%s (%s): placeholder(s) not allowed here: %s' % (k, kind, sorted(ph - ALLOWED[kind])))
        if '%' in PLACEHOLDER.sub('', eng):
            problems.append('%s: bare percent sign' % k)
        if re.search(r"%s\d+_[a-z_]+'", eng):
            problems.append('%s: apostrophe directly after a placeholder' % k)
        if '  ' in eng or eng != eng.strip() or '--' in eng:
            problems.append('%s: stray whitespace or double hyphen' % k)
        n = words(eng)
        if kind == 'body' and not (BODY_WORDS[0] <= n <= BODY_WORDS[1]):
            problems.append('%s: popup body has %d words (want %d-%d)' % (k, n, BODY_WORDS[0], BODY_WORDS[1]))
        if kind == 'button' and (n > 14 or not eng.endswith('.')):
            problems.append('%s: button text has %d words or no full stop' % (k, n))
        if kind == 'body' and eng.count('%s2_city') != 1:
            problems.append('%s: body should name the city exactly once' % k)
        if kind == 'news' and ('%s2_city' not in eng or '%s1_civ_adjective' not in eng or not (8 <= n <= 30)):
            problems.append('%s: world news should name the civilization and the city in 8-30 words' % k)
    if WEIGHT != -1 or HOOK != 'hzGrandeurStoryTurn':
        problems.append('iWeight -1 and the pacer hzGrandeurStoryTurn are required')
    for fld in ('name', 'title'):
        vals = [s[fld].lower() for s in STORIES]
        if len(set(vals)) != len(vals):
            problems.append('duplicate story %s' % fld)
    per_thread = collections.Counter(s['thread'] for s in STORIES)
    per_era = collections.Counter(s['era'] for s in STORIES)
    for th in THREADS:
        if per_thread.get(th, 0) != 2:
            problems.append('thread %s has %d stories (want 2)' % (th, per_thread.get(th, 0)))
    for e in range(1, 11):
        if per_era.get(e, 0) != 2:
            problems.append('era %02d has %d stories (want 2)' % (e, per_era.get(e, 0)))
    for s in STORIES:
        nm = s['name']
        if not re.match(r'^[A-Z0-9]+(_[A-Z0-9]+)*$', nm):
            problems.append('%s: name is not upper-case ASCII with underscores' % nm)
        p = PLANROWS.get(s['tech'])
        thread_of = ((p or {}).get('batch') or (p or {}).get('thread') or '').strip()
        if s['own'] and thread_of != s['thread']:
            problems.append('%s: %s is not a technology of thread %s' % (nm, s['tech'], s['thread']))
        if not s['own']:
            others = [t for t, r in PLANROWS.items() if (r.get('batch') or '').strip() == s['thread']
                      and (r.get('priority') or '').strip() == 'must' and tech_era(t)[0] == s['era']]
            if others:
                problems.append('%s: thread %s has its own technology in this era (%s)' % (nm, s['thread'], others))
        if len(s['events']) != 1:
            problems.append('%s: %d choices (want exactly 1)' % (nm, len(s['events'])))
        era = s['era']
        for i, e in enumerate(s['events'], 1):
            if set(e) - set(EFFECT_KEYS) - {'desc', 'aivalue'}:
                problems.append('%s_%d: unknown effect %s' % (nm, i, sorted(set(e) - set(EFFECT_KEYS) - {'desc', 'aivalue'})))
            if any((e.get(k) or 0) < 0 for k in ('gold', 'rgold', 'happy', 'health', 'happyturns')):
                problems.append('%s_%d: a cost (negative value) in the one choice' % (nm, i))
            if not any(e.get(k) for k in EFFECT_KEYS):
                problems.append('%s_%d: the choice gives nothing' % (nm, i))
            if e.get('rgold') and not e.get('gold'):
                problems.append('%s_%d: iRandomGold without iGold' % (nm, i))
            gain = (e.get('gold') or 0) + (e.get('rgold') or 0)
            if gain > GOLD_GAIN_MAX[era]:
                problems.append('%s_%d: gold gain %d above the era envelope %d' % (nm, i, gain, GOLD_GAIN_MAX[era]))
            if (e.get('happy') or 0) > 1 or (e.get('health') or 0) > 1:
                problems.append('%s_%d: permanent happy / health above 1' % (nm, i))
            if e.get('spec') and (e['spec'][1] != 1 or e['spec'][0] not in LIVE_SPECS):
                problems.append('%s_%d: one free LIVE specialist only' % (nm, i))
            if (e.get('happyturns') or 0) > 10:
                problems.append('%s_%d: more than 10 festival turns' % (nm, i))
        for x in (s['title'], s['people'], s['source'], s['art']):
            if '\t' in x or '\n' in x or '|' in x:
                problems.append('%s: tab, newline or pipe in a table field' % nm)
        if not (20 <= words(s['art']) <= 90):
            problems.append('%s: art brief has %d words (want 20-90)' % (nm, words(s['art'])))
    return problems


def describe(e):
    parts = []
    if e.get('gold'):
        parts.append('gold %d-%d' % (e['gold'], e['gold'] + (e.get('rgold') or 0)))
    if e.get('happy'):
        parts.append('+1 happy')
    if e.get('health'):
        parts.append('+1 health')
    if e.get('happyturns'):
        parts.append('%d festival turns' % e['happyturns'])
    if e.get('spec'):
        parts.append('free %s' % e['spec'][0].replace('SPECIALIST_', '').title())
    return ', '.join(parts) or 'nothing'


def table():
    rows = ['| Era / rank | Thread | Technology (source; obsolete at) | Story | City | The one choice | People | Source |',
            '|---|---|---|---|---|---|---|---|']
    for s in STORIES:
        e = s['events'][0]
        rows.append('| E%02d %s / %d | %s | %s (%s; %s) | %s | pop >= %d | %s (%s) | %s | %s |' % (
            s['era'], ERAS[s['era']].title(), s['rank'], s['thread'], s['tech'], s['src'] + ('' if s['own'] else ', live'),
            ', '.join(t[5:] for t in obsolete(s)) or 'never', s['title'], MIN_POP[s['era']], e['desc'], describe(e),
            s['people'], s['source']))
    return '\n'.join(rows)


NOTES_PATH_HEAD = os.path.join(HERE, 'notes_head_ea.md')
NOTES_PATH_TAIL = os.path.join(HERE, 'notes_tail_ea.md')


def write_notes():
    head = open(NOTES_PATH_HEAD, encoding='ascii').read() if os.path.isfile(NOTES_PATH_HEAD) else '# Batch EA\n\n'
    tail = open(NOTES_PATH_TAIL, encoding='ascii').read() if os.path.isfile(NOTES_PATH_TAIL) else ''
    with open(os.path.join(OUT, 'notes_%s.md' % BATCH), 'w', encoding='ascii', newline='\n') as f:
        f.write(head.rstrip('\n') + '\n\n' + table() + '\n\n' + tail)


if __name__ == '__main__':
    probs = check()
    build()
    write_notes()
    print('technologies read from: %s' % ', '.join(
        '%s=%s' % (s['tech'][5:], s['src']) for s in STORIES))
    print('stories %d; events %d; text keys %d; art rows %d' % (
        len(STORIES), sum(len(s['events']) for s in STORIES), len(texts()), len(STORIES)))
    bw = [words(s['text']) for s in STORIES]
    print('popup body words: min %d max %d mean %.0f' % (min(bw), max(bw), sum(bw) / float(len(bw))))
    for s in STORIES:
        print('  %-44s rank %d  body %3d words, news %2d words' % (tname(s), s['rank'], words(s['text']), words(s['news'])))
    if '--table' in sys.argv:
        print(table())
    if probs:
        print('SELF-CHECK PROBLEMS: %d' % len(probs))
        for p in probs:
            print('  - ' + p)
        sys.exit(1)
    print('self-check OK')
