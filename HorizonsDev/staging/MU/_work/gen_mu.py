# -*- coding: utf-8 -*-
"""Generator for batch MU of round 8 "Crescendo": eighteen culture units, one for each pack civilization that has a
matching live culture (ENGINE_FACTS_R8_UNITS section 7.2; Majapahit and Shawnee belong to batch WC).

ONE table (UNITS below) holds every name, number and text. Every unit is a deep copy of a live UnitInfo (comments
stripped) with the edits listed in its row, then the culture-unit convention of the live Cultures module is applied:
  * <BonusType> = the culture bonus (the same gate as the culture's live unit); the clone's own <BonusType> (an AND
    gate such as BONUS_IRON_WARES or BONUS_HORSE) moves into <TrainCondition> as GOM_BONUS, so no gate is lost;
  * <iInstanceCostModifier>15</iInstanceCostModifier> right after Type (all 404 live culture units carry it);
  * no <ObsoleteTech> and no <SupersedingUnits> (live culture units have neither);
  * every mesh group shows the new art define (a copy of a live define with a new Type and Button).
No live unit is edited; no merge entry is written.  Re-run after any edit:  python gen_mu.py
"""
import json, os, re, copy
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
MU = os.path.abspath(os.path.join(HERE, '..'))
S = os.path.abspath(os.path.join(MU, '..', '..'))          # HorizonsDev
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def load_live(kind):
    """Type -> element, first FULL definition wins (zDepend partial merge entries are skipped)."""
    out = {}
    for rel in R['kinds'][kind]['files']:
        if os.path.basename(rel).lower().startswith('zdepend'):
            continue
        root = etree.parse(os.path.join(MOD, rel), etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        for e in root.iter():
            if ln(e) == kind:
                t = [c for c in e if ln(c) == 'Type']
                if t and t[0].text and t[0].text.strip() not in out:
                    out[t[0].text.strip()] = e
    return out


UNITS_LIVE = load_live('UnitInfo')
ARTS = load_live('UnitArtInfo')


def strip_ns(el):
    for e in el.iter():
        if isinstance(e.tag, str) and '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    return el


def X(s):
    return etree.fromstring(s.strip())


def child(el, tag):
    for c in el:
        if ln(c) == tag:
            return c
    return None


def put(el, tag, value, after=None):
    """Set leaf <tag> text, or replace / insert a block when value is an element; a new tag goes after <after>."""
    old = child(el, tag)
    new = value if isinstance(value, etree._Element) else None
    if new is None:
        new = etree.Element(tag)
        new.text = str(value)
    if old is not None:
        el.replace(old, new)
        return
    if after is None:
        el.append(new)
        return
    a = child(el, after)
    if a is None:
        raise KeyError('anchor <%s> not found for <%s>' % (after, tag))
    a.addnext(new)


def drop_if(el, *tags):
    for tag in tags:
        c = child(el, tag)
        if c is not None:
            el.remove(c)


def first_anchor(el, *tags):
    for t in tags:
        if child(el, t) is not None:
            return t
    raise KeyError('none of %s present' % (tags,))


# ------------------------------------------------------------------------------------------------ the table
# Each row: key (Type is UNIT_HZ_<key>), civ, culture bonus, clone source, technology (live, enabled), its grid
# column, era, cost, strength, moves (None = keep), upgrades, art define source, free promotions added, UnitAIs added,
# extra edits [(tag, value)], display name, pedia, help, art brief.
UNITS = [
 dict(key='VIET_MINH_ARTILLERY', civ='Vietnam', bonus='BONUS_VIETNAMESE', src='UNIT_ARTILLERY',
      tech='TECH_LOGISTICS', x=82, era='Atomic', cost=1060, combat=42, moves=None,
      upg=['UNIT_MOBILE_ARTILLERY'], art='ART_DEF_UNIT_ARTILLERY',
      promos=['PROMOTION_WOODSMAN1', 'PROMOTION_GUERILLA1'], ais=[], extra=[],
      name='Viet Minh Artillery',
      pedia="On 20 November 1953 French troops began landing in the valley of Dien Bien Phu, among the hills of north-western Vietnam, to build a fortified airhead around an old airstrip and cut the Viet Minh supply lines into Laos. The Viet Minh artillery that General Vo Nguyen Giap brought against it far exceeded French expectations. With thousands of porters carrying food, ammunition and supplies, they moved their howitzers through difficult country up the rear slopes of the hills, dug tunnels and sited the guns in well-built, camouflaged casemates aimed at the French positions. When the battle opened on 13 March 1954 the French counter-battery fire could not silence them, and the French artillery commander, Charles Piroth, took his own life. The garrison surrendered on 7 May 1954. The Geneva Accords, signed ten weeks later, ended French rule in Indochina.",
      help="Vietnam's field artillery of the Atomic era: a little stronger than ordinary artillery and hard to dislodge from gun positions in forest, jungle and hills. Needs the Vietnamese culture resource, ammunition and an ammunition workshop or factory.",
      brief="A camouflaged field howitzer dug into a jungle hillside, its barrel poking out of a log-roofed casemate covered with branches, two gun crew in pith helmets and khaki beside it. Deep jungle greens and earth browns under a misty sky; the gun barrel and the casemate opening are the key shapes."),
 dict(key='VELAIKKARAR', civ='Chola', bonus='BONUS_CHOLA', src='UNIT_SWORDSMAN',
      tech='TECH_VASSALAGE', x=44, era='Medieval', cost=255, combat=11, moves=None,
      upg=['UNIT_HEAVY_SWORDSMAN'], art='ART_DEF_UNIT_HEAVY_SWORDSMAN_INDIA',
      promos=['PROMOTION_CITY_GARRISON1'], ais=['UNITAI_CITY_DEFENSE'], extra=[],
      name='Velaikkarar',
      pedia="Velaikkarar is the name of a body of soldiers that appears in Tamil inscriptions of the Chola empire in the eleventh century, where whole regiments are named after it. Historians still disagree about what the word meant and where these troops first came from. Velaikkara soldiers formed part of the expeditionary forces of Rajendra Chola I, and after the capture of the Sinhalese king Mahinda V in 1017 or 1018 they became a powerful force in northern Sri Lanka. They outlasted Chola rule there. A Tamil slab inscription at Polonnaruwa, erected by the Velaikkara community and dated by its editor to between 1137 and 1153, praises the gifts of King Vijayabahu I, among them the temple of the Tooth Relic, and sets out the soldiers' promise to guard that temple and its relics.",
      help="A Chola guard regiment: a sturdy swordsman of the Middle Ages that attacks cities and holds its own in a garrison. Needs the Chola culture resource and iron wares.",
      brief="A South Indian soldier of the eleventh century with a long straight sword and a round bossed shield, bare-chested with a white waist cloth and a gold armband, standing guard before a carved stone temple gateway. Warm stone ochre and temple red with gold accents; the shield and the gateway frame the figure."),
 dict(key='MAKURIAN_ARCHER', civ='Nubia', bonus='BONUS_NUBIAN', src='UNIT_LONGBOWMAN',
      tech='TECH_FEUDALISM', x=45, era='Medieval', cost=250, combat=8, moves=None,
      upg=['UNIT_ARQUEBUSIER'], art='ART_DEF_UNIT_LONGBOWMAN_NUBIA',
      promos=['PROMOTION_DRILL1', 'PROMOTION_CITY_GARRISON1'], ais=[], extra=[],
      name='Makurian Archer',
      pedia="Makuria was a Christian kingdom on the middle Nile with its capital at Dongola, in what is now northern Sudan. When an Arab army from newly conquered Egypt invaded Nubia in 642, and again when Abdallah ibn Sa'd besieged Dongola in 651 or 652, it met archers whose skill became proverbial. The ninth-century historian al-Baladhuri collected the memories of veterans: the Nubians, they said, would ask a man where he wanted the arrow and then not miss, and many soldiers came home with wounds to the eyes, which earned the Nubians the name of pupil smiters. Unable to take the city, Abdallah agreed a treaty with King Qalidurut, the baqt, which set the terms of trade between Egypt and Christian Nubia for some six centuries.",
      help="Nubia's archer of the Middle Ages: as strong as a longbowman a little earlier, with extra first strikes and skill in defending cities. Needs the Nubian culture resource.",
      brief="A Nubian archer of the seventh century on a mud-brick city wall above the Nile, drawing a long bow to the ear, a quiver at his hip and a small cross pendant on his chest. Sand gold, river blue and white linen; the drawn bow and the arrow aimed at the viewer are the focus."),
 dict(key='MTEPE', civ='Swahili', bonus='BONUS_SWAHILI', src='UNIT_COG',
      tech='TECH_RUDDER', x=45, era='Medieval', cost=270, combat=5, moves=4,
      upg=['UNIT_FLUYT'], art='ART_DEF_UNIT_COG',
      promos=[], ais=[], extra=[],
      name='Mtepe',
      pedia="The mtepe was the large traditional sailing boat of the Swahili coast of East Africa. Its planks were not nailed but sewn together with cord of coconut fibre and held with wooden pegs, which kept the hull flexible. Sewn boats are as old as the written record of this coast: a Greek sailing guide of the first century AD, the Periplus of the Erythraean Sea, names the market town of Rhapta after the sewn boats used there. Builders in the Lamu archipelago, above all at Faza, still made as many as twenty mtepe a year at the start of the twentieth century, but the type died out in the 1930s. Museum models in Mombasa and London, old photographs and a research replica built in Zanzibar in 2003 preserve what is known of it.",
      help="A Swahili coastal transport of the Middle Ages: faster than the cog and a little sturdier, it carries troops and settlers along the shore and across open water. Needs the Swahili culture resource and a shipwright.",
      brief="A long wooden sewn boat with a high pointed prow decorated with painted patterns, a single tall square sail of woven matting, running before the wind past a white coral-stone town with palm trees. Turquoise sea, honey-brown hull, pale matting sail; the stitched seams along the hull planks should be visible."),
 dict(key='KONGO_SHIELDBEARER', civ='Kongo', bonus='BONUS_KONGOLESE', src='UNIT_HEAVY_SWORDSMAN',
      tech='TECH_METALLURGY', x=55, era='Renaissance', cost=330, combat=14, moves=None,
      upg=['UNIT_MUSKETMAN'], art='ART_DEF_UNIT_SWORDSMAN_AFRICAN',
      promos=['PROMOTION_SHOCK'], ais=[], extra=[],
      name='Kongo Shieldbearer',
      pedia="The kingdom of Kongo, on the lower Congo River, raised its armies mainly by a mass levy of archers drawn from the whole male population. At their core, though, stood a smaller corps of heavy infantry: nobles who fought with sword and shield and wore no armour, whom Portuguese documents call fidalgos and adargueiros, shield-bearers. Most Kongo armies fielded about a thousand of them, and a large part of the army stayed in the capital, Mbanza Kongo, which the Portuguese called Sao Salvador. A description of 1583 says the soldiers of the province of Mbamba carried long swords like those of the Slavonians. From the late sixteenth century a corps of musketeers fought beside them; both were at the battle of Mbwila on 29 October 1665, where the Portuguese of Angola defeated and killed King Antonio I.",
      help="Kongo's noble swordsmen of the Renaissance: strong shock infantry for breaking enemy lines and taking cities before muskets take over. Needs the Kongolese culture resource and iron wares.",
      brief="A Central African nobleman of the sixteenth century charging with a long straight iron sword raised and a large oval shield of woven fibre on his arm, wearing a patterned raffia-cloth wrap and a feathered cap, no armour. Rich reds and earth browns with a bright sword blade; the big shield and sword are the silhouette."),
 dict(key='PHOENICIAN_ROUND_SHIP', civ='Phoenicia', bonus='BONUS_PHOENICIAN', src='UNIT_GALLEY',
      tech='TECH_SHIP_BUILDING', x=34, era='Classical', cost=185, combat=4, moves=None,
      upg=['UNIT_COG'], art='ART_DEF_UNIT_GALLEY_MEAST',
      promos=[], ais=[], extra=[('iCargo', 4)],
      name='Phoenician Round Ship',
      pedia="Greek writers called the merchant ships of the Phoenicians gauloi, a word they probably borrowed from the Phoenicians themselves. Unlike the long, narrow war galleys, a gaulos was round and deep in the hull, built to carry cargo under a large rectangular sail with oars as a help. Herodotus tells how Persian envoys went down to Sidon and there manned two triremes and, beside them, a large ship of burden filled with all manner of goods. In ships like these the cities of Tyre, Sidon and Byblos carried cedar wood and purple-dyed cloth across the Mediterranean and founded trading posts as far west as Carthage and Gadir, the modern Cadiz. No Phoenician merchant ship has been found whole; what is known of them comes from reliefs, texts and the remains of a few wrecks.",
      help="A Phoenician cargo ship of the Classical era: it carries one more unit than the galley and is a little sturdier. Needs the Phoenician culture resource and a shipwright.",
      brief="A broad round-hulled Phoenician merchant ship with a horse-head prow ornament, one large striped rectangular sail and a few oars, its deck stacked with amphorae and cedar logs, on a deep blue sea with a rocky coast behind. Purple and cream sail, warm wood, Mediterranean blue; the rounded hull distinguishes it from a war galley."),
 dict(key='FEDAYI', civ='Armenia', bonus='BONUS_ARMENIAN', src='UNIT_PARTISAN',
      tech='TECH_MILITARY_SCIENCE', x=67, era='Industrial', cost=570, combat=27, moves=None,
      upg=['UNIT_GUERRILLA'], art='ART_DEF_UNIT_PARTISAN_MEAST',
      promos=['PROMOTION_GUERILLA1', 'PROMOTION_GUERILLA2'], ais=[], extra=[],
      name='Fedayi',
      pedia="Fedayi, from an Arabic word for those who sacrifice themselves, was the name taken by Armenian armed volunteers in the Ottoman and Persian lands from the 1880s to the 1920s. They began as self-defence units and armed bands formed by civilians after massacres and pillaging under Sultan Abdul Hamid II, and many joined the parties that worked for Armenian autonomy or independence. Under leaders such as Arabo, Aghbiur Serob, Andranik and Kevork Chavush they fought in the mountains of Sasun, in the resistance of 1894 and the uprising of 1904, after which the movement declined. During the First World War fedayi helped the Armenians of the region resist the Ottoman army until April 1918.",
      help="Armenia's irregulars of the Industrial era: fast, hard-hitting raiders who are very hard to dislodge from hills and mountains. Needs the Armenian culture resource, firearms and ammunition.",
      brief="A group of three Armenian mountain irregulars of about 1900 with bandoliers across their chests, long rifles and fur caps, standing on a rocky ridge above a deep valley. Slate greys, dark wool browns and the brass of cartridges against snowy peaks; the crossed bandoliers make the silhouette."),
 dict(key='ARAGVIAN_HIGHLANDER', civ='Georgia', bonus='BONUS_GEORGIAN', src='UNIT_MUSKETMAN',
      tech='TECH_MILITARY_TRADITION', x=65, era='Renaissance', cost=400, combat=23, moves=None,
      upg=['UNIT_TRENCH_INFANTRY'], art='ART_DEF_UNIT_MUSKETMAN_MEAST',
      promos=['PROMOTION_GUERILLA1', 'PROMOTION_CITY_GARRISON1'], ais=['UNITAI_CITY_DEFENSE', 'UNITAI_COUNTER'], extra=[],
      name='Aragvian Highlander',
      pedia="In September 1795 the Qajar ruler Agha Muhammad Khan invaded the Georgian kingdom of Kartli-Kakheti with an army far larger than anything the aging King Heraclius II could raise. Among the defenders of Tbilisi was a detachment of highlanders from the valley of the Aragvi, north of the capital, who had pledged themselves to fight to the death. At the battle of Krtsanisi on 11 September 1795 the fighting spread from the fields outside the city into its streets. The Aragvians, fighting under Prince Vakhtang, made a last stand in which most of them fell, and so gave the king a way to retreat; Tbilisi was sacked. Georgians remember them as the Three Hundred Aragvians: a monument raised in 1959 and a metro station in Tbilisi bear their name, and the Georgian Orthodox Church canonised them in 2008.",
      help="Georgia's mountain musketeers of the late Renaissance: stubborn defenders of hills and cities, a little stronger than musketmen. Needs the Georgian culture resource, sulphur and firearms.",
      brief="A Georgian highlander of the eighteenth century in a dark chokha coat with cartridge tubes across the chest and a fur hat, a long musket in his hands and a curved dagger at the belt, standing in a narrow street with a burning city gate behind. Dark red, black and smoke grey; the cartridge tubes and the musket are the key shapes."),
 dict(key='BLACK_ARMY_HANDGUNNER', civ='Hungary', bonus='BONUS_HUNGARIAN', src='UNIT_ARQUEBUSIER',
      tech='TECH_GUNPOWDER', x=54, era='Renaissance', cost=330, combat=15, moves=None,
      upg=['UNIT_MUSKETMAN'], art='ART_DEF_UNIT_ARQUEBUSIER',
      promos=['PROMOTION_CITY_GARRISON1'], ais=['UNITAI_CITY_DEFENSE'], extra=[],
      name='Black Army Handgunner',
      pedia="Matthias Corvinus, king of Hungary from 1458 to 1490, paid for something few rulers of his time had: a standing army of professional mercenaries, remembered as the Black Army. Its infantry mixed heavy foot, shield-bearers with large painted shields called pavises, light troops and handgunners. About one soldier in four carried a firearm, an unusually high share for the period, and only the high price of gunpowder kept it from rising further. A description of 1481 places the handgunners behind the shield-bearers at the start of a battle, before the armies engage. The army won the battle of Breadfield against the Ottomans in 1479 and took Vienna in 1485, where a parade counted some 28,000 men. Without the king who paid it, it was dispersed in 1492.",
      help="Hungary's early firearm infantry: arquebusiers available a step earlier than elsewhere, good in a garrison behind walls. Needs the Hungarian culture resource, sulphur and firearms.",
      brief="A fifteenth-century Hungarian handgunner in a black padded jacket and kettle helmet firing a long matchlock gun that rests on the rim of a tall painted pavise shield, smoke rolling from the muzzle. Black, crimson and steel grey; the tall painted shield and the smoke make it readable."),
 dict(key='STRADIOT', civ='Venice', bonus='BONUS_VENETIAN', src='UNIT_LIGHT_CAVALRY',
      tech='TECH_LEADERSHIP', x=55, era='Renaissance', cost=350, combat=15, moves=3,
      upg=['UNIT_DRAGOON'], art='ART_DEF_UNIT_LIGHT_CAVALRY',
      promos=['PROMOTION_FLANKING1'], ais=[], extra=[('iWithdrawalProb', 40)],
      name='Stradiot',
      pedia="Stradiots, in Italian stradioti, were light horsemen from the Balkans who served Venice and other western powers from the fifteenth century. Most were Albanians, with Greek officers and some South Slavs, and many came from the Peloponnese. The name may come from the Greek for soldiers or from the Italian for road; the question is unsettled. Venice used them first against the Ottomans and, from about 1475, as frontier troops in Friuli, where they largely replaced its own light cavalry. They fought with javelins, swords, maces, bows and crossbows, and from the late fifteenth century with firearms. They rode for the League of Venice at Fornovo in 1495, and the English chronicler Edward Hall described their short stirrups, small spears, beaver hats and Turkish swords. Venice went on recruiting them until the eighteenth century.",
      help="Venice's Balkan light horse of the Renaissance: very fast raiders that often escape a lost fight; use them to scout, pillage and run down stragglers. Needs the Venetian culture resource, horses, copper or iron wares or obsidian, and a horse trainer.",
      brief="A Balkan light horseman of about 1500 at full gallop on a small fast horse, leaning forward with a short spear raised, a curved sword at his side, a fur-trimmed hat and a red cloak streaming behind. Dusty ochre landscape with a Venetian banner of the lion of Saint Mark in the distance; motion and the raised spear dominate."),
 dict(key='HUNNIC_SIEGE_TOWER', civ='Huns', bonus='BONUS_HUN', src='UNIT_SIEGE_TOWER',
      tech='TECH_SIEGE_WARFARE', x=39, era='Classical', cost=270, combat=9, moves=2,
      upg=['UNIT_BOMBARD'], art='ART_DEF_UNIT_SIEGE_TOWER',
      promos=[], ais=[], extra=[],
      name='Hunnic Siege Tower',
      pedia="The Huns are remembered as horse archers, but Attila's armies also took walled cities. In the early 440s they crossed the Danube into the Balkan provinces of the Eastern Roman Empire and brought battering rams and rolling siege towers against Ratiaria and Naissus, the modern Nis in Serbia, breaking through the defences of both. Naissus, the birthplace of Constantine the Great, was sacked. The Roman diplomat Priscus, who passed the city a few years later on an embassy to Attila, wrote that they found it deserted, as though it had been sacked, and that the ground along the river bank was full of the bones of men slain in war.",
      help="A Hunnic siege tower of the Classical era: it keeps up with a steppe army, moving two tiles a turn, and helps it storm walled cities. Needs the Hun culture resource, prime timber, iron wares and a siege workshop.",
      brief="A tall wheeled wooden siege tower covered in raw hides, pushed forward by warriors in fur caps and long coats while horse archers ride past it toward a Roman stone city wall. Smoky browns and greys, bright arrow streaks; the tower towering over the riders makes the image."),
 dict(key='MAPUCHE_LANCER', civ='Mapuche', bonus='BONUS_MAPUCHE', src='UNIT_LANCER',
      tech='TECH_CAVALRY_TACTICS', x=59, era='Renaissance', cost=420, combat=18, moves=None,
      upg=['UNIT_CAVALRY'], art='ART_DEF_UNIT_LANCER_SOUTH_AMERICA',
      promos=['PROMOTION_WOODSMAN1'], ais=[], extra=[], gate=dict(train=['BONUS_HORSE'], prereq_or=[]),
      name='Mapuche Lancer',
      pedia="The Mapuche of south-central Chile met the Spanish conquest in the 1540s and soon turned the invaders' strongest weapon against them. Lautaro, a young Mapuche who had served the conquistador Pedro de Valdivia as a page and so learned how the Spanish cavalry fought, went back to his people and created the first Mapuche cavalry corps. In 1553 Mapuche warriors led by Lautaro overwhelmed Valdivia's force at Tucapel, and Valdivia was killed. Horses taken or bred multiplied, and after 1600 the Mapuche mounted their infantry as well, the beginning of the fast raid they called the malon. By the 1620s it was usual for two thirds of a Mapuche army to fight on horseback as lancers on the wings, with foot soldiers in the centre. After the Mapuche victory at Curalaba in 1598 the Spanish advance in the south was stopped.",
      help="The Mapuche horsemen of the Renaissance: lancers that need no gunpowder, only horses, and are hard to dislodge from forests. Needs the Mapuche culture resource, horses and a horse trainer.",
      brief="A Mapuche horseman of the seventeenth century riding bareback-style on a sturdy horse with a very long thin lance lowered, wearing a woven poncho with stepped geometric patterns and a headband, forested Andean foothills behind. Deep indigo, red and cream poncho against green forest; the long lance crosses the whole picture."),
 dict(key='CACOS', civ='Haiti', bonus='BONUS_HAITIAN', src='UNIT_GUERRILLA',
      tech='TECH_GUERRILLA_WARFARE', x=80, era='Atomic', cost=950, combat=46, moves=None,
      upg=['UNIT_MSNIPER'], art='ART_DEF_UNIT_HAITIAN_REBEL',
      promos=['PROMOTION_WOODSMAN1'], ais=[], extra=[],
      name='Cacos',
      pedia="Cacos was the name of the armed peasant bands of the northern mountains of Haiti, who had held power there since the revolution of 1804. The name is said to come from a red-plumed native bird, the Hispaniolan trogon, because like it they hid under the leaves to fall on their enemies unexpectedly. When the United States occupied Haiti in July 1915, the Marines quickly took the cities, but the Cacos fought on in the north until their defeat that November. A second rising was led by Charlemagne Peralte, a former regional commander who escaped from prison in September 1918 and raided the occupiers with the Cacos. Marines disguised as Cacos killed him on 1 November 1919; the photograph of his body, meant as a warning, made him a national martyr. His successor Benoit Batraville was killed on 20 May 1920, and the occupation lasted until 1934.",
      help="Haiti's mountain guerrillas: cheaper and weaker than the guerrilla of the same technology, and hard to dislodge from forests and jungle. Needs the Haitian culture resource, firearms, ammunition and a rebel camp in the city.",
      brief="A Haitian peasant fighter of about 1918 crouching in dense green mountain forest with an old bolt-action rifle and a machete, straw hat and patched blue shirt, a red trogon bird on a branch above him. Lush greens, faded blue and a spot of red; the bird and the rifle frame the figure."),
 dict(key='BRITISH_LEGION', civ='Gran Colombia', bonus='BONUS_COLOMBIAN', src='UNIT_RIFLEMAN',
      tech='TECH_RIFLING', x=63, era='Renaissance', cost=430, combat=27, moves=None,
      upg=['UNIT_TRENCH_INFANTRY'], art='ART_DEF_UNIT_ENGLISH_REDCOAT',
      promos=['PROMOTION_COMBAT1'], ais=['UNITAI_ATTACK'], extra=[],
      name='British Legion',
      pedia="From May 1817 agents of Simon Bolivar recruited volunteers in London for the wars of independence against Spain. More than seven thousand men, most of them veterans of the Napoleonic Wars from Britain and Ireland, with some Germans, sailed to South America and fought in Venezuela, New Granada and Ecuador, with local recruits filling their ranks as they fell. They were known as the British Legions, in Venezuela often as the Albion Legion. At Boyaca on 7 August 1819 Sandes' Rifles Battalion made a bayonet charge on the royalist artillery that turned the battle, and Bolivar awarded the whole unit the Order of the Liberator. At Carabobo in 1821 legion troops held key hills against heavy odds, losing their commander Thomas Ferrier, and Bolivar called them the saviours of his country.",
      help="Gran Colombia's foreign volunteers: veteran riflemen that both attack and defend well. Needs the Colombian culture resource, ammunition and firearms.",
      brief="A volunteer rifleman of the 1810s in a dark green jacket and black shako charging uphill with a fixed bayonet on his rifle, tropical grassland and a smoking royalist cannon ahead. Rifle green, white crossbelts and gun smoke under a hard tropical sun; the bayonet charge is the action."),
 dict(key='SCYTHIAN_SCALE_RIDER', civ='Scythia', bonus='BONUS_SCYTHIAN', src='UNIT_HORSE_ARCHER',
      tech='TECH_ARISTOCRACY', x=34, era='Classical', cost=230, combat=9, moves=None,
      upg=['UNIT_CUIRASSIER'], art='ART_DEF_UNIT_SAKA_CATAPHRACT',
      promos=['PROMOTION_COMBAT1'], ais=[], extra=[],
      name='Scythian Scale Rider',
      pedia="The Scythians, horse nomads who established themselves on the steppes north of the Black Sea from the sixth to the third century BC, are best known as mounted archers. Their nobles rode to war in armour. During their wars and raids in West Asia in the seventh century BC the Scythians took up scale armour, small plates of bronze, iron or bone sewn in overlapping rows onto leather, and it became the equipment of their aristocracy and helped them dominate the Pontic steppe. The burial mounds of the Scythian elite in what is now Ukraine have yielded such armour: at the Solokha mound a man buried beside the royal chamber still wore his scale coat, perhaps the king's armour-bearer.",
      help="The Scythian nobility in scale armour: a horse archer in heavier armour, stronger in every fight. Needs the Scythian culture resource, horses and a horse trainer.",
      brief="A Scythian nobleman on horseback in a shining coat of bronze scales and a pointed felt cap, drawing a short curved bow, a gold-decorated bow case at his hip, galloping across the open steppe. Bronze gold against pale steppe grass and a wide sky; the glittering scales are the focus."),
 dict(key='TIBETAN_MAIL_LANCER', civ='Tibet', bonus='BONUS_TIBETAN', src='UNIT_HEAVY_PIKEMAN',
      tech='TECH_ARMOR_CRAFTING', x=49, era='Medieval', cost=280, combat=11, moves=None,
      upg=['UNIT_MUSKETMAN'], art='ART_DEF_UNIT_HEAVY_PIKEMAN_MONGOL',
      promos=['PROMOTION_HILLSMAN'], ais=[], extra=[],
      name='Tibetan Mail Lancer',
      pedia="Between the seventh and ninth centuries the Tibetan Empire was one of the great powers of Asia, and in late 763 its army reached the Tang capital Chang'an and held it for fifteen days. Chinese writers described its soldiers with respect. The encyclopedia Tongdian, compiled by the Tang scholar Du You, says that their men and horses all wear chain mail, which envelops them completely, leaving openings only for the two eyes; that their lances are longer and thinner than Chinese ones; and that when they fight they dismount and array themselves in ranks. The Zhol pillar in Lhasa, set up around 764, records the capture of Chang'an.",
      help="Tibet's armoured lancers of the Middle Ages: heavy spear infantry, strong against mounted troops and at home in hills. Needs the Tibetan culture resource and iron wares.",
      brief="A Tibetan warrior of the eighth century in a full coat of fine chain mail that covers him to the eyes, holding a very long thin lance upright beside his armoured horse, high snowy mountains and a fluttering banner behind. Steel grey mail, deep red and gold cloth, white peaks; the long lance and the mail-covered face are the key shapes."),
 dict(key='KOSYNIERZY', civ='Poland', bonus='BONUS_POLISH', src='UNIT_PIKEMAN',
      tech='TECH_NATIONALISM', x=64, era='Renaissance', cost=260, combat=15, moves=None,
      upg=['UNIT_TRENCH_INFANTRY'], art='ART_DEF_UNIT_PIKEMAN_RUSSIAN',
      promos=[], ais=['UNITAI_ATTACK'], extra=[('UnitCombatMods', 'SIEGE50')], gate=dict(train=[], prereq_or=[]),
      name='Kosynierzy',
      pedia="Kosynierzy, scythemen, were Polish peasants and townsmen who went to war with war scythes, farm scythes remounted as pole weapons. They first appeared in the Kosciuszko Uprising of 1794. At Raclawice on 4 April 1794 Lesser Poland sent some two thousand peasants armed with scythes and pikes, and when the Russians attacked, Tadeusz Kosciuszko led them against the enemy guns. The first to reach a cannon, Wojciech Bartosz Glowacki, smothered its fuse with his hat before it could fire; he was rewarded with his freedom, a grant of land, nobility and the rank of standard-bearer, and became a symbol of the Polish peasantry. Scythemen fought again in the uprisings of 1830 and 1863. The battle is the subject of the Raclawice Panorama, a painting about 114 metres long finished for its centenary in 1894 and now shown in Wroclaw.",
      help="Poland's peasant scythemen: cheap, numerous melee troops of the late Renaissance that need no metal wares and are deadly against artillery and siege engines. Needs the Polish culture resource.",
      brief="A Polish peasant soldier of 1794 in a white wool coat and a square-topped cap running forward with a straightened scythe blade mounted upright on a long pole, comrades behind him charging a smoking cannon on a hill. White, earth brown and red against a pale spring sky; the upright scythe blade is the silhouette."),
 dict(key='IYOBAS_GUARD', civ='Benin', bonus='BONUS_BENINESE', src='UNIT_MACEMAN',
      tech='TECH_DIVINE_RIGHT', x=56, era='Renaissance', cost=320, combat=13, moves=None,
      upg=['UNIT_MUSKETMAN'], art='ART_DEF_UNIT_MACEMAN_AFRICAN',
      promos=['PROMOTION_CITY_GARRISON1'], ais=['UNITAI_CITY_DEFENSE'], extra=[],
      name="Iyoba's Guard",
      pedia="In the kingdom of Benin the Oba, the king, commanded the army through two great war chiefs, the Iyase and the Ezomo, with a Metropolitan Regiment in the capital, a Royal Regiment of picked warriors who also served as his bodyguard, and village regiments raised when war came. The queen mother, the Iyoba, had a regiment of her own. Oba Esigie, who reigned from 1504 to 1550, created the title for his mother Idia, who had raised an army to fight for him against his brother Arhuaran in the struggle for the throne and who was credited with much of the victory in the war against the Igala of Idah in 1515 and 1516. An ivory mask of Queen Idia, now in the British Museum, became the emblem of the second World Black and African Festival of Art and Culture held in Nigeria in 1977.",
      help="The queen mother's regiment of Benin: a solid Renaissance foot guard for cities, strong against mounted and melee attackers. Needs the Beninese culture resource and bronze or iron wares.",
      brief="A Benin warrior of the sixteenth century in the style of the palace brass plaques: a high-collared coral-bead necklace, a leopard-skin waist cloth, a broad-bladed sword and a round shield, standing guard before a palace wall with a carved ivory mask motif above. Bronze brown, coral red and ivory; the bead collar and the shield make the figure."),
]

# ------------------------------------------------------------------------------------------------ build
SPECS = []   # (row, element, art type)


def bonus_has(b):
    return '<Has><GOMType>GOM_BONUS</GOMType><ID>%s</ID></Has>' % b


def build(row):
    t = 'UNIT_HZ_' + row['key']
    u = strip_ns(copy.deepcopy(UNITS_LIVE[row['src']]))
    put(u, 'Type', t)
    put(u, 'iInstanceCostModifier', 15, after='Type')
    put(u, 'Description', 'TXT_KEY_%s' % t)
    put(u, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % t)
    put(u, 'Help', 'TXT_KEY_%s_HELP' % t, after='Civilopedia')
    put(u, 'PrereqTech', row['tech'])
    # culture gate: the clone's AND bonus moves into the TrainCondition, the culture bonus takes its place
    old_b = child(u, 'BonusType')
    old_tc = child(u, 'TrainCondition')
    conds = []
    if old_b is not None and old_b.text and old_b.text.strip() not in ('', 'NONE'):
        conds.append(bonus_has(old_b.text.strip()))
    if old_tc is not None:
        inner = [c for c in old_tc if ln(c)]
        assert len(inner) == 1, t
        conds.append(etree.tostring(inner[0]).decode())
    put(u, 'BonusType', row['bonus'], after='PrereqTech')
    if conds:
        # always an <And> root, the form every live TrainCondition uses (a one-child And reads as its child, BoolExpr.cpp 112-124)
        expr = '<And>%s</And>' % ''.join(conds)
        put(u, 'TrainCondition', X('<TrainCondition>%s</TrainCondition>' % expr), after='BonusType' if child(u, 'PrereqBonuses') is None else 'PrereqBonuses')
    if row.get('gate'):
        # deliberate gate change (justified in notes_MU.md): replace the clone's resource gates
        drop_if(u, 'TrainCondition', 'PrereqBonuses')
        g = row['gate']
        if g['prereq_or']:
            put(u, 'PrereqBonuses', X('<PrereqBonuses>%s</PrereqBonuses>' % ''.join('<BonusType>%s</BonusType>' % b for b in g['prereq_or'])), after='BonusType')
        if g['train']:
            expr = '<And>%s</And>' % ''.join(bonus_has(b) for b in g['train'])
            put(u, 'TrainCondition', X('<TrainCondition>%s</TrainCondition>' % expr), after='BonusType')
    put(u, 'iCost', row['cost'])
    old_c = int(child(u, 'iCombat').text)
    put(u, 'iCombat', row['combat'])
    if child(u, 'iPower') is not None and old_c:
        put(u, 'iPower', max(1, int(round(int(child(u, 'iPower').text) * row['combat'] / float(old_c)))))
    if row['moves'] is not None:
        put(u, 'iMoves', row['moves'])
    put(u, 'UnitUpgrades', X('<UnitUpgrades>%s</UnitUpgrades>' % ''.join('<UnitType>%s</UnitType>' % x for x in row['upg'])),
        after=None if child(u, 'UnitUpgrades') is not None else first_anchor(u, 'bPillage', 'bMilitaryProduction', 'Advisor'))
    drop_if(u, 'ObsoleteTech', 'SupersedingUnits')
    for tag, val in row['extra']:
        if tag == 'UnitCombatMods' and val == 'SIEGE50':
            old = child(u, 'UnitCombatMods')
            if old is None:
                put(u, 'UnitCombatMods', X('<UnitCombatMods/>'), after=first_anchor(u, 'UnitDefenseMods', 'UnitAttackMods', 'FeatureAttacks', 'TerrainAttacks', 'iCollateralDamageMaxUnits', 'iEarlyWithdraw', 'iWithdrawalProb', 'iXPValueDefense'))
                old = child(u, 'UnitCombatMods')
            old.append(X('<UnitCombatMod><UnitCombatType>UNITCOMBAT_SIEGE</UnitCombatType><iUnitCombatMod>50</iUnitCombatMod></UnitCombatMod>'))
        else:
            put(u, tag, val, after=None if child(u, tag) is not None else first_anchor(u, 'iXPValueDefense', 'iCombat'))
    # UnitAIs added
    ais = child(u, 'UnitAIs')
    have = [child(a, 'UnitAIType').text for a in ais]
    for a in row['ais']:
        if a not in have:
            ais.append(X('<UnitAI><UnitAIType>%s</UnitAIType><bUnitAI>1</bUnitAI></UnitAI>' % a))
    # free promotions added (union with the clone's)
    if row['promos']:
        fp = child(u, 'FreePromotions')
        if fp is None:
            put(u, 'FreePromotions', X('<FreePromotions/>'), after='FormationType')
            fp = child(u, 'FreePromotions')
        have = [child(f, 'PromotionType').text for f in fp]
        for p in row['promos']:
            if p not in have:
                fp.append(X('<FreePromotion><PromotionType>%s</PromotionType><bFreePromotion>1</bFreePromotion></FreePromotion>' % p))
    # art: every mesh group shows the new define; middle / late defines are dropped
    art_t = 'ART_DEF_UNIT_HZ_' + row['key']
    for g in child(u, 'UnitMeshGroups'):
        if ln(g) == 'UnitMeshGroup':
            put(g, 'EarlyArtDefineTag', art_t)
            drop_if(g, 'MiddleArtDefineTag', 'LateArtDefineTag')
    SPECS.append((row, u, art_t))


for _row in UNITS:
    build(_row)


# ------------------------------------------------------------------------------------------------ writers
def ser(el, depth, out):
    ind = '\t' * depth
    kids_ = [c for c in el if ln(c)]
    if not kids_:
        out.append('%s<%s>%s</%s>' % (ind, ln(el), (el.text or '').strip(), ln(el)))
        return
    out.append('%s<%s>' % (ind, ln(el)))
    for c in kids_:
        ser(c, depth + 1, out)
    out.append('%s</%s>' % (ind, ln(el)))


def write_units():
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch MU (round 8): eighteen culture units, one for each pack civilization with a live culture; each is gated, like the live culture units, by its culture resource -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for row, u, art_t in SPECS:
        out.append('\t\t<!-- %s (%s): clone of %s -->' % (row['name'], row['civ'], row['src']))
        ser(u, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    open(os.path.join(MU, 'Modules', 'Horizons', 'Horizons_MU_CIV4UnitInfos.xml'), 'w', encoding='ascii', newline='\n').write('\n'.join(out))


def write_arts():
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, batch MU (round 8): unit art defines. Every model, animation and shadow is an existing one; only the buttons are new -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
           '\t<UnitArtInfos>']
    for row, u, art_t in SPECS:
        a = strip_ns(copy.deepcopy(ARTS[row['art']]))
        put(a, 'Type', art_t)
        put(a, 'Button', 'Art/Interface/Buttons/Horizons/hz_%s.dds' % row['key'].lower())
        out.append('\t\t<!-- %s: clone of %s (model %s), new Type and Button only -->' % (row['name'], row['art'], (child(a, 'NIF').text or '').strip()))
        ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    open(os.path.join(MU, 'Modules', 'Horizons', 'Horizons_MU_CIV4ArtDefines_Unit.xml'), 'w', encoding='ascii', newline='\n').write('\n'.join(out))


def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
    return s


def write_text():
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for row, u, art_t in SPECS:
        t = 'UNIT_HZ_' + row['key']
        for key, val in (('TXT_KEY_%s' % t, row['name']), ('TXT_KEY_%s_PEDIA' % t, row['pedia']), ('TXT_KEY_%s_HELP' % t, row['help'])):
            out += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % key, '\t\t<English>%s</English>' % esc(val), '\t</TEXT>']
    out += ['</Civ4GameText>', '']
    p = os.path.join(MU, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_MU_CIV4GameText.xml')
    open(p, 'w', encoding='ascii', newline='\n').write('\n'.join(out))


def write_art_requests():
    rows = ['id\tkind\tsubject\tbrief']
    for row, u, art_t in SPECS:
        rows.append('\t'.join(['hz_' + row['key'].lower(), 'icon', row['name'], esc(row['brief'])]))
    open(os.path.join(MU, 'art_MU.tsv'), 'w', encoding='ascii', newline='\n').write('\n'.join(rows) + '\n')


if __name__ == '__main__':
    write_units()
    write_arts()
    write_text()
    write_art_requests()
    for row, u, art_t in SPECS:
        print('%-34s %-24s %-11s x%-3d str %3d cost %4d  pedia %3d words' % (
            'UNIT_HZ_' + row['key'], row['name'], row['era'], row['x'], row['combat'], row['cost'], len(row['pedia'].split())))
    print('units:', len(SPECS), ' art defines:', len(SPECS))
