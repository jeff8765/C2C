# -*- coding: utf-8 -*-
"""Generator for batch UM of round 11 "Grandeur": 32 famous regiments and mercenary companies of real history.

Every unit is a deep copy of the plan's `clone` (a LIVE line unit of the same role and era, comments stripped) with a
short edit list: Type, texts, technology, iMaxGlobalInstances 1 (counts units EVER made: one in the world, a lost one
never returns), strength from the plan's strength_note, price from the technology's cost_col, no UnitUpgrades and no
ObsoleteTech (the convention of the live heroes such as UNIT_ITZCOATL), one thematic free promotion of a live line, the
art donor's mesh groups with an own art define in group 0 (the button).  No merge entries (no upgrade edges).

ONE table (UNITS below) holds every name, number and text; the XML is written from it.  Re-run after any edit:
    python gen_um.py
Writes: Modules/Horizons/Horizons_UM_CIV4UnitInfos.xml, Modules/Horizons/Horizons_UM_CIV4ArtDefines_Unit.xml,
XML/GameText/Modules/Horizons/Horizons_UM_CIV4GameText.xml, art_UM.tsv.

PRICE RULE (guide 4.2, brief notes "cost about 2 x the clone"): cost = 2 x the clone's iCost carried to the unit's own
technology column by the house cost curve, i.e. 2 x clone_cost x rule_REG(cost_col of the unit's tech) /
rule_REG(cost_col of the clone's tech), rounded to 10.  Read from the cost tables at every run.
STRENGTH: the plan's strength_note (about 1.3 x the clone); iPower scaled by the same factor."""
import copy, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C

LIVE, ARTS, ln, child, strip_ns = C.LIVE, C.ARTS, C.ln, C.child, C.strip_ns
PLAN = {r['type']: r for r in C.plan_rows('UM')}
COSTCOL = C.cost_cols()
RREG = C.rule_reg()

# promotion Type -> display name used in Help
PROMO_NAMES = {
    'PROMOTION_SHOCK': 'Shock I', 'PROMOTION_FORMATION': 'Formation I', 'PROMOTION_CHARGE': 'Charge I',
    'PROMOTION_COMBAT1': 'Combat I', 'PROMOTION_GUERILLA1': 'Guerilla I', 'PROMOTION_ARROW_BARRAGE1': 'Arrow Barrage I',
    'PROMOTION_CITY_GARRISON1': 'City Garrison I', 'PROMOTION_DRILL1': 'Drill I', 'PROMOTION_POLICING1': 'Policing I',
    'PROMOTION_WOODSMAN1': 'Woodsman I', 'PROMOTION_FLANKING1': 'Flanking I', 'PROMOTION_BARRAGE1': 'Barrage I',
    'PROMOTION_CITY_RAIDER1': 'City Raider I', 'PROMOTION_WARMTH1': 'Heat I', 'PROMOTION_COVER': 'Cover I',
    'PROMOTION_RUGGED1': 'Rugged Combat I', 'PROMOTION_INTERCEPTION1': 'Interception I', 'PROMOTION_ACCURACY': 'Accuracy I',
}

ONE = ("One in the world: the first civilization to train it raises the only one there will ever be, and if it is "
       "lost it never returns. It never upgrades.")

# ======================================================================================================== THE TABLE
# key = Type without UNIT_HZ_; clone / tech / strength / art donor come from UNITS_PLAN_R11.tsv (asserted below);
# promo = the one thematic free promotion; role = first sentence of the Help; brief = what the button shows.
UNITS = [
 dict(key='SHERDEN_GUARD', name='Sherden Guard', promo='PROMOTION_SHOCK',
      role="A Bronze Age bodyguard of swordsmen, stronger than the sickle swordsmen of its day and good against other foot soldiers.",
      pedia="The Sherden were seafaring warriors of the eastern Mediterranean whom Egyptian scribes knew first as raiders. Ramesses II defeated a Sherden attack on the coast of Egypt in the second year of his reign and took captives into his service. On temple reliefs they stand out by their horned helmets crowned with a disc, their round shields and their long swords. Before the battle of Kadesh in Syria, in the fifth year of Ramesses, about 1274 BC, the king's own account names the Sherden of his captures among the troops he made ready, and Ramesses wrote that he took some of them into his personal guard. The battle against the Hittites was hard fought and ended without a clear victor. Later pharaohs met the Sherden again among the raiding Sea Peoples, and where they came from is still debated.",
      brief="An Egyptian-era warrior in a bronze horned helmet topped by a small disc, round shield with metal bosses and a long straight bronze sword, standing guard beside a gilded chariot wheel. Desert light, temple pylon behind."),
 dict(key='TEN_THOUSAND', name='The Ten Thousand', promo='PROMOTION_FORMATION',
      role="Greek mercenary hoplites, a stronger spear line than the pikemen of their day and good against horsemen.",
      pedia="In 401 BC Cyrus the Younger, a Persian prince, marched inland from Sardis to take the throne from his brother Artaxerxes II. The core of his army was a body of Greek mercenaries, most of them heavy hoplites, who numbered about 10,400 at the start, according to Xenophon. At Cunaxa on the Euphrates the Greeks routed the enemy opposite them, but Cyrus was killed and his cause died with him. Soon afterwards their generals were seized at a parley and executed. The soldiers elected new leaders, among them the Athenian Xenophon, and fought their way north through hostile mountains and the Armenian winter. When they saw the sea from Mount Theches they shouted Thalatta, thalatta, the sea, the sea. They reached Trapezus on the Black Sea and later took service with Sparta. Xenophon told their story in the Anabasis.",
      brief="A tight block of Greek hoplites with bronze helmets, crested, round shields and long spears lowered, marching over a snowy mountain pass, a glimpse of blue sea far below. Cold bright light."),
 dict(key='COMPANION_CAVALRY', name='Companion Cavalry', promo='PROMOTION_CHARGE',
      role="The royal heavy cavalry of Macedon: faster and stronger than the light cavalry of its day, made for the decisive charge.",
      pedia="The Companions, hetairoi in Greek, were the heavy cavalry of the kings of Macedon: nobles and trusted men who rode with the king and were bound to him by personal loyalty. Under Philip II and Alexander they were organised in eight squadrons, with a royal squadron that Alexander led himself at the head of the charge, usually in a wedge. Their riders carried a long thrusting lance, the xyston, and wore a cuirass and helmet but no shield. At Gaugamela in 331 BC, while the left of the Macedonian line held on against far larger Persian forces, Alexander led the Companions on the right wing in a charge toward Darius III; the king fled and the Persian army broke. Riding at the front beside the king, the Companions took the greatest risks of his army and won it its greatest victories.",
      brief="Macedonian horsemen in bronze helmets and white-and-purple cloaks, long lances levelled, galloping in a wedge across a dusty plain, a royal rider at the point. Low golden evening light."),
 dict(key='TENTH_LEGION', name='Tenth Legion', promo='PROMOTION_COMBAT1',
      role="Caesar's favourite legion: Roman heavy infantry stronger than the light swordsmen of its day.",
      pedia="Legio X was already under Julius Caesar's command when he went to Gaul as governor in 58 BC, and it became the legion he trusted most. That year, before a parley with the German king Ariovistus that only horsemen could attend, Caesar put soldiers of the Tenth on the horses of his Gallic cavalry; one of them joked that Caesar was doing better than his promise and making them cavalry, and the legion later bore the name Equestris, mounted. At the river Sabis in 57 BC, when the Nervii fell on the army as it made camp, the Tenth was sent back across the field and struck them from behind. It landed with Caesar in Britain in 55 BC, and in the civil war it fought at Pharsalus in 48 BC and at Munda in 45 BC. After thirteen years of war its veterans were given land at Narbo in southern Gaul.",
      brief="Roman legionaries with red rectangular shields bearing a bull emblem, short swords and mail shirts, advancing in a line behind an eagle standard across a river ford. Green Gallic hills and grey sky."),
 dict(key='VARANGIAN_GUARD', name='Varangian Guard', promo='PROMOTION_SHOCK',
      role="The emperor's axe-bearing guard: heavy infantry stronger than the heavy axemen of its day.",
      pedia="In 988 the Byzantine emperor Basil II, fighting rebels for his throne, received 6,000 warriors from Vladimir, prince of Kiev, who was given the emperor's sister Anna in marriage and accepted Christianity in the bargain. Basil kept these Norsemen as his personal guard: as foreigners they owed loyalty to no faction at court, only to the emperor who paid them. Armed above all with the broad-bladed axe, the Varangians guarded the emperors for more than two centuries; Harald Hardrada, later king of Norway, served among them in his youth. After the Norman conquest of England in 1066, English exiles joined in growing numbers, and by the reign of Alexios I Komnenos many guardsmen were English. The princess Anna Komnene called them the axe-bearing barbarians from Thule. When and how the Guard finally came to an end is not clearly recorded.",
      brief="A tall Norse guardsman in a mail coat and conical helmet holding a long-handled broad axe on his shoulder, standing before a gilded Byzantine palace doorway with mosaics. Warm lamplight."),
 dict(key='CATALAN_COMPANY', name='Catalan Company', promo='PROMOTION_GUERILLA1',
      role="Almogavar mercenaries of Aragon: tough infantry stronger than the heavy swordsmen of their day, at home in rough hill country.",
      pedia="The Peace of Caltabellotta in 1302 left the almogavars, hardy light infantry of the Crown of Aragon, without work. Roger de Flor gathered them into a company of companies and took them east to fight the Turks for the Byzantine emperor Andronikos II, arriving at Constantinople in January 1303. They beat the Turks in Anatolia, but treated their employer's lands as roughly as the enemy's, and on 30 April 1305 the emperor's son had Roger de Flor and his escort murdered at a banquet in Adrianople. The Company took its revenge on Thrace for two years, the Catalan Vengeance. In March 1311, by the river Kephissos in Boeotia, it destroyed the knights of Walter of Brienne, Duke of Athens, who had refused to pay it, and then ruled the Duchy of Athens until 1388. The chronicler Ramon Muntaner served as its treasurer.",
      brief="Lean Catalan almogavar foot soldiers in leather caps and short tunics, each with a pair of javelins and a short heavy sword, running down a rocky Greek hillside past olive trees. Hard Mediterranean sun."),
 dict(key='WHITE_COMPANY', name='White Company', promo='PROMOTION_ARROW_BARRAGE1',
      role="An English free company of longbowmen and men-at-arms, stronger than the longbowmen of its day.",
      pedia="The Peace of Bretigny in 1360 paused the Hundred Years War and left many English and other soldiers without pay, and companies of them crossed the Alps to sell their swords to the Italian states. The White Company arrived in Italy in 1361 under the German Albert Sterz; from 1363 the Englishman John Hawkwood led it. It was run like a business, with written contracts, condotte, and with chancellors, notaries and treasurers of its own, and it brought to Italy the English way of fighting, with men-at-arms dismounted beside their longbowmen. It also lived by plunder, extortion and violence, and the historian William Caferro calls it a band of ravagers. Hired by Pisa in its war with Florence, it fell apart after defeats in 1364, but John Hawkwood went on to a long career as a mercenary captain in Italy.",
      brief="English longbowmen in white surcoats over polished mail drawing tall bows beside dismounted men-at-arms with lances, on a Tuscan hillside with cypresses and a walled town behind. Clear morning light."),
 dict(key='KNIGHTS_TEMPLAR', name='Knights Templar', promo='PROMOTION_CHARGE',
      role="Warrior monks of the crusades: heavy cavalry stronger than the knights of their day.",
      pedia="The Poor Fellow-Soldiers of Christ and of the Temple of Solomon began soon after the First Crusade, when the French knight Hugues de Payens and a few companions vowed to protect pilgrims on the roads of the kingdom of Jerusalem. King Baldwin II gave them quarters on the Temple Mount, from which they took their name, and the Council of Troyes approved their rule in 1129. Monks who fought, in white mantles with a red cross, they became one of the most feared forces of the crusades, as at Montgisard in 1177, and they shared in the disaster of Hattin in 1187. Most members were not knights but brothers who ran farms, castles and a network of houses that moved money across Christendom. After Acre fell in 1291 the order lost its purpose in the East. In 1307 Philip IV of France had its members arrested and tortured into false confessions, and Pope Clement V dissolved the order in 1312.",
      brief="A mounted knight in a white mantle with a red cross over mail, great helm and lance, on a white warhorse before the walls of a desert castle. Bright sun, long shadows."),
 dict(key='STRELTSY', name='Streltsy', promo='PROMOTION_CITY_GARRISON1',
      role="Muscovy's standing musketeers: arquebusiers stronger than those of their day, best as a city garrison.",
      pedia="The streltsy, shooters, were the first standing infantry of Muscovy. Ivan IV founded them by a decree of 1550 that settled a thousand men armed with arquebuses in and around Moscow, and they first fought at the siege of Kazan in 1552. Service in the streltsy became lifelong and hereditary, and the regiments lived with their families in quarters of their own under a special office, the Streletsky prikaz. Over time they grew into a political force in the capital: they rose in 1682 and again in 1698. Peter I crushed the revolt of 1698 with mass executions and in 1699 began to disband the corps; the last streltsy units were gone by the 1720s.",
      brief="Russian musketeers in long red kaftans and fur-trimmed caps, each with an arquebus and a crescent-bladed berdiche axe used as a gun rest, standing before the onion domes of a Moscow church. Snow on the ground."),
 dict(key='BLACK_BANDS', name='Black Bands', promo='PROMOTION_DRILL1',
      role="The finest Italian infantry of their time: arquebusiers stronger than those of their day.",
      pedia="Giovanni de' Medici, a young captain of a junior branch of the Medici family, built a company of Italian soldiers that was by 1521 thought the best Italian infantry to be had: most of them arquebusiers, with some of the first mounted arquebusiers in Europe. When his kinsman Pope Leo X died in 1521, Giovanni changed the colours of their banners to black in mourning, and they became the Black Bands, Bande Nere. They fought at Bicocca in 1522 and later passed into French pay. In November 1526, resisting the advance of Georg Frundsberg's German landsknechts into Lombardy, Giovanni was struck in the leg by a shot from a light gun and died at Mantua at the age of twenty-eight. The Bands fought on without him, until in 1528, worn down by fighting and plague at the siege of Naples, they surrendered to the Imperial army and soon disbanded.",
      brief="Italian Renaissance arquebusiers in black doublets with slashed sleeves and black feathered caps, firing from behind a low wall under a black banner, smoke drifting. Lombard plain at dusk."),
 dict(key='IRONSIDES', name='Ironsides', promo='PROMOTION_DRILL1',
      role="Cromwell's disciplined horse: cavalry stronger than the cuirassiers of their day.",
      pedia="Oliver Cromwell, a Member of Parliament, raised a troop of horse for Parliament in the English Civil War, and early in 1643 he expanded it into a full regiment of the army of the Eastern Association. He chose men of strong religious conviction and drilled them into a disciplined force. At Marston Moor on 2 July 1644 the discipline of Cromwell's wing of horse was decisive in Parliament's first great victory; afterwards the Royalist commander Prince Rupert is said to have called Cromwell Old Ironsides, and the name passed to his men. In 1645 his double regiment was split into two regiments that became the core of the cavalry of the New Model Army. Despite the name they were not heavily armoured: they wore a back- and breastplate and a pot helmet, like other harquebusier cavalry of their day.",
      brief="English Civil War cavalrymen in buff coats, steel breastplates and lobster-tailed pot helmets, swords drawn, riding knee to knee in close order across a moor. Grey stormy sky."),
 dict(key='BOW_STREET_RUNNERS', name='Bow Street Runners', promo='PROMOTION_POLICING1',
      role="London's first paid thief-catchers: law enforcement that fights crime in a city better than the marshals of its day.",
      pedia="In 1749 the novelist Henry Fielding, then magistrate at Bow Street in Westminster, formed a small body of six men, paid through his office with government money, to pursue and arrest offenders. London had no police force, and private thief-takers, who lived on rewards, were often corrupt or arrested the wrong people. After Henry's death his younger half-brother John Fielding, a magistrate blind since his youth, succeeded him at Bow Street and made the officers into an effective force. The public called them the Bow Street Runners, a name they themselves thought belittling. Their funding came only fitfully and they were never numerous, but they are counted as the first police force of Britain. They were disbanded in 1839, ten years after the founding of the Metropolitan Police, and their men merged into it.",
      brief="Two eighteenth-century London officers in dark greatcoats and tricorne hats, one holding a lantern and a short tipstaff, in a narrow cobbled street at night by a magistrate's door. Foggy lamplight."),
 dict(key='ROGERS_RANGERS', name="Rogers' Rangers", promo='PROMOTION_WOODSMAN1',
      role="Frontier rangers of the forests: skirmishers stronger than the sharpshooters of their day, at home in woodland.",
      pedia="Robert Rogers raised a company of rangers in the New Hampshire provincial forces in 1755, in the French and Indian War. Working out of the British forts on Lake George, his men scouted, raided and took prisoners in French territory around Lake Champlain, travelling on foot, in whaleboats and in winter on snowshoes. Rogers set his methods down as twenty-eight Rules of Ranging, and the corps grew to about a dozen companies, the chief scouts of the British army in the north. Their most famous operation was the raid on the Abenaki town of Saint-Francis in Quebec in October 1759: they destroyed the town, and Rogers claimed two hundred dead. On the long retreat through the wilderness the raiders ran out of food. The rangers were disbanded in 1761.",
      brief="Colonial rangers in green jackets, Scotch bonnets and leggings, muskets in hand, moving on snowshoes through a snowy pine forest beside a frozen lake. Pale winter light."),
 dict(key='WILD_GEESE', name='Wild Geese', promo='PROMOTION_COMBAT1',
      role="Irish exiles in French service: musketeers stronger than the musketmen of their day.",
      pedia="In May 1690 five Jacobite regiments sailed from Ireland to France, exchanged for French infantry sent to fight for James II in Ireland. Under Lord Mountcashel they became the Irish Brigade of the French army. After the war in Ireland ended in 1691, thousands more Irish soldiers followed into exile, the Flight of the Wild Geese, and for a century Irish regiments such as Dillon's served the kings of France. They fought in most of the great land battles of France in that age, from Steenkirk and Neerwinden to Blenheim and Malplaquet, and at Fontenoy on 11 May 1745 their attack helped decide the day at heavy cost. Detachments landed in Scotland in the Jacobite rising of 1745 and fought at Falkirk and Culloden. The regiments kept their special status as foreign units until 1791, when the Revolution ended it.",
      brief="Eighteenth-century infantry in red coats with French facings and tricorne hats, muskets with bayonets levelled, advancing under a green-and-red regimental flag through cannon smoke. Flemish field."),
 dict(key='HAKKAPELIITTA', name='Hakkapeliitta', promo='PROMOTION_FLANKING1',
      role="Finnish light horse of the Swedish crown: cavalry stronger than the dragoons of its day, quick to strike a flank.",
      pedia="Hakkapeliitta is the name Finns later gave to the Finnish light cavalry of Gustavus Adolphus of Sweden. It comes from their battle cry hakkaa paalle, cut them down, which Germans heard as Hackapell. Three cavalry regiments of the Swedish army were raised in Finland, and their best-known commander was Torsten Stalhandske. The horsemen rode small, strong horses, ancestors of the Finnhorse, wore a buff coat and pot helmet, often with a breastplate, and charged at full gallop, firing their pistols at close range before closing with the sword. At Breitenfeld in 1631 the king himself rode at the head of the Finnish horse in a flanking charge against the Imperial guns, and they fought at Lutzen in 1632, Nordlingen in 1634 and in most of the Swedish battles of the Thirty Years War.",
      brief="Finnish light horsemen in buff coats and steel pot helmets galloping out of a birch wood, pistols raised and swords at their wrists, a yellow-and-blue cornet flying. Autumn colours, misty plain."),
 dict(key='MYSORE_ROCKET_CORPS', name='Mysore Rocket Corps', promo='PROMOTION_BARRAGE1',
      role="Iron-cased war rockets of Mysore: siege artillery stronger than the mortars of its day.",
      pedia="The war rockets of Mysore were the first successful rockets with cases of hammered iron, which held far more pressure than paper ones and carried them up to about two kilometres. Hyder Ali kept a regular rocket corps of about 1,200 men, and his son Tipu Sultan enlarged it, with 200 rocket men in each brigade of infantry; by another account Tipu employed up to 5,000. They fought the British East India Company in the Anglo-Mysore wars. At Pollilur in 1780 a rocket is thought to have blown up the ammunition stores of Colonel William Baillie's column, contributing to a heavy British defeat, and rockets were fired again at Seringapatam in 1792 and 1799, when the city fell. Rockets taken there were sent to Britain, where William Congreve developed them at the Woolwich Arsenal into the Congreve rocket, used in the Napoleonic wars.",
      brief="Indian soldiers in white tunics and red turbans launching iron-tubed rockets on long bamboo sticks from a low earthwork, streaks of fire arcing over a palm-lined plain toward a distant column. Dusk."),
 dict(key='THE_THOUSAND', name='Expedition of the Thousand', promo='PROMOTION_CITY_RAIDER1',
      role="Garibaldi's red-shirted volunteers: riflemen stronger than those of their day, good at taking cities.",
      pedia="On the night of 5 May 1860 Giuseppe Garibaldi sailed from Quarto near Genoa with 1,089 volunteers, armed with old muskets and wearing red shirts, to overthrow the Bourbon Kingdom of the Two Sicilies. They landed at Marsala in western Sicily on 11 May, and on 15 May, joined by about 500 Sicilian insurgents, they beat a royal force of some 3,000 men at Calatafimi. At the end of May Garibaldi entered Palermo. Reinforced by thousands of new volunteers, his army crossed to the mainland and took Naples, and on 26 October 1860 Garibaldi met King Victor Emmanuel II at Teano and handed his conquests to him. Plebiscites joined the south to the northern kingdom, and on 17 March 1861 the Kingdom of Italy was proclaimed.",
      brief="Italian volunteers in red shirts and grey trousers charging up a terraced Sicilian hillside with bayoneted muskets, a bearded leader in a red shirt and grey poncho at their head. Hot blue sky."),
 dict(key='ZOUAVES', name='Zouaves', promo='PROMOTION_WARMTH1',
      role="French light infantry of the Army of Africa: riflemen stronger than those of their day, hardened to hot country.",
      pedia="The French army raised the first zouaves in Algeria in 1830, soon after it took Algiers. The name came from the Zouaoua, a Kabyle people who had furnished soldiers to the deys of Algiers, and a royal decree of March 1831 recognised the corps. Few local recruits stayed, and from 1842 the zouaves were enlisted from French and other European volunteers, dressed in the North African manner: a short open jacket, baggy trousers, a sash and a tasselled cap. Formed in the long and violent conquest of Algeria, they first served outside Africa in the Crimean War of 1854-1856, where their dash made them famous; armies as far away as the United States copied their uniform. Zouave regiments served France for more than a century. The last of them were dissolved in 1962, at the end of the Algerian War.",
      brief="French zouave infantrymen in short dark-blue jackets, baggy red trousers, white gaiters and red tasselled caps, rifles at the ready, scaling a rocky slope. Bright North African light."),
 dict(key='SCOTS_GREYS', name='Scots Greys', promo='PROMOTION_CHARGE',
      role="Heavy dragoons on grey horses: cavalry stronger than the dragoons of their day, made for the charge.",
      pedia="The regiment began in 1678 as three independent troops of Scots dragoons and became a regiment in 1681; by 1693 it rode grey horses, and the Grey Dragoons, later the Royal Scots Greys, was the name that stuck. Its most famous hour came at Waterloo on 18 June 1815. With the Union Brigade of English, Scottish and Irish dragoons it charged the French infantry columns attacking the Allied centre, and Sergeant Charles Ewart captured the eagle of the French 45th Regiment of the Line. Carried too far by success, the brigade rode on to the French guns and was struck by a counter-charge of cuirassiers and lancers. The Greys lost 104 men killed and 97 wounded, and 228 of their 416 horses. The regiment served on for another century and a half and in 1971 was amalgamated with the 3rd Carabiniers as the Royal Scots Dragoon Guards.",
      brief="Scottish heavy dragoons in red coats and tall black bearskin caps on grey horses charging with sabres raised through smoke, a captured French eagle standard held high. Waterloo mud and gunsmoke."),
 dict(key='OLD_GUARD', name='Old Guard', promo='PROMOTION_FORMATION',
      role="Napoleon's veteran guard: line infantry stronger than the riflemen of its day, steady against cavalry.",
      pedia="Napoleon renamed the Consular Guard the Imperial Guard on 18 May 1804. Its senior regiments, the grenadiers and chasseurs, formed the Old Guard: veterans with at least ten years of service and three campaigns, taller than the average soldier, better paid and free to complain, which earned the grenadiers the name grognards, grumblers. Napoleon called them his children and kept them as his last reserve. From Austerlitz to Dresden they made their reputation as the elite of the elite. In 1815, after his return from Elba, Napoleon raised it again. At Waterloo its grenadiers held the village of Plancenoit against the Prussians, and in the evening the Guard was thrown in to save the day; outnumbered and under terrible fire, it failed, and the army broke. Louis XVIII abolished the Guard in August 1815.",
      brief="French Imperial Guard grenadiers in blue coats with white facings and tall bearskin caps, formed in a square with bayonets outward amid cannon smoke, an eagle standard in the centre. Dim evening light."),
 dict(key='BERDANS_SHARPSHOOTERS', name="Berdan's Sharpshooters", promo='PROMOTION_COVER',
      role="Union marksmen in green: snipers stronger than those of their day.",
      pedia="Hiram Berdan, an inventor and a champion amateur rifle shot, went to President Lincoln in June 1861 with the idea of a corps of marksmen. With the backing of Lincoln and General Winfield Scott, eighteen companies from eight states were raised and formed into the 1st and 2nd United States Sharpshooters, with Berdan as colonel. Every recruit had to put ten shots into a ten-inch circle at two hundred yards. They wore distinctive green uniforms and, after a long struggle with the authorities, carried breech-loading Sharps rifles. Usually detached ahead of the army as skirmishers, they picked off officers and gun crews, and they were noted for their service at Yorktown, Gettysburg, Spotsylvania and Petersburg. Casualties and expiring enlistments wore them down, and the 1st Regiment was consolidated at the end of 1864.",
      brief="A Civil War marksman in a dark green uniform and forage cap, lying behind a fallen log with a long breech-loading rifle, a comrade spotting beside him. Summer woods and a smoky field beyond."),
 dict(key='BUFFALO_SOLDIERS', name='Buffalo Soldiers', promo='PROMOTION_RUGGED1',
      role="The African-American cavalry of the frontier: horsemen stronger than the cavalry of their day, at home in rough country.",
      pedia="In 1866 the United States Army formed regiments of Black regular soldiers, among them the 9th and 10th Cavalry; the 10th was organised at Fort Leavenworth, Kansas, under Colonel Benjamin Grierson. The peoples of the Plains called them buffalo soldiers, a name the troopers adopted with pride. For three decades they served on the western frontier, from the forts of Texas to the Pine Ridge Reservation, guarding roads and settlements, chasing raiders and fighting in the wars that drove Native nations from their lands, under white officers and often amid the hostility of the settlers they protected. In 1898 the 10th Cavalry fought beside the Rough Riders before Santiago in Cuba. The last of the segregated Buffalo Soldier units were disbanded in 1951, when the army was integrated.",
      brief="African-American cavalry troopers in blue shirts and broad campaign hats riding in a column through a red-rock desert canyon, carbines in saddle scabbards, a guidon fluttering. Hot afternoon light."),
 dict(key='ROUGH_RIDERS', name='Rough Riders', promo='PROMOTION_FLANKING1',
      role="Volunteer cavalry of 1898: mounted riflemen stronger than those of their day.",
      pedia="The 1st United States Volunteer Cavalry was raised for the war with Spain in 1898, under Colonel Leonard Wood, with the former Assistant Secretary of the Navy Theodore Roosevelt as his second in command. It drew cowboys, miners, hunters and Native Americans from the West and athletes from eastern universities, and the press named it the Rough Riders. Short of shipping, the army left most of their horses behind in Florida, and they fought in Cuba on foot. After the skirmish at Las Guasimas, on 1 July 1898 they charged up Kettle Hill under Roosevelt, beside regular units that included the African-American 10th Cavalry, and joined the attack on the San Juan heights before Santiago. Disease struck the regiment hard in Cuba. It landed at Montauk on Long Island in August and was disbanded soon afterwards.",
      brief="American volunteer cavalrymen in brown canvas uniforms, blue shirts and slouch hats charging on foot up a grassy Cuban hill with rifles, an officer in spectacles waving his hat. Tropical midday heat."),
 dict(key='HARLEM_HELLFIGHTERS', name='Harlem Hellfighters', promo='PROMOTION_COVER',
      role="The 369th Infantry of 1918: trench infantry stronger than that of its day.",
      pedia="The 15th New York Infantry, a National Guard regiment of African-American soldiers raised in Harlem, became the 369th Infantry when it was called into federal service in the First World War. The US Army kept Black and white soldiers apart, and in May 1918 it assigned the regiment to the French army, whose divisions had long included colonial troops. The 369th spent 191 days in the front-line trenches, more than any other American unit, and suffered some 1,500 casualties. Private Henry Johnson, a former railway porter from Albany, became one of the first Americans awarded the French Croix de Guerre, and France decorated 170 of its men and the regiment as a whole. Its men were called the Black Rattlers, the Men of Bronze and the Hellfighters. Back in New York, the regiment marched up Fifth Avenue to its armory in Harlem.",
      brief="American First World War infantrymen in khaki and steel helmets, rifles with bayonets, standing ready in a muddy trench with a rattlesnake emblem on a flag. Grey dawn over shell-torn ground."),
 # install r11d (decisions 31 / 32 a): the engine never gives aircraft a free INTERCEPTION promotion, so the three
 # fighter squadrons carry promo=None and icept=10 (+10 iInterceptionProbability on the clone's own value) instead.
 dict(key='LAFAYETTE_ESCADRILLE', name='Lafayette Escadrille', promo=None, icept=10,
      role="American volunteer pilots in French service: a fighter stronger than the early fighters of its day.",
      pedia="Before the United States entered the First World War, American volunteers were already flying for France. In April 1916 the French air service formed Escadrille N.124 from them, first called the Escadrille Americaine; after German protests that the name broke American neutrality, it became the Escadrille La Fayette in December 1916, named after the French hero of the American Revolution. Thirty-eight American pilots flew with it, in Nieuport fighters, over Verdun and later fronts, and its mascots were two lion cubs, Whiskey and Soda. Its first victory came in May 1916; in June Victor Chapman was shot down near Douaumont, its first loss, and Kiffin Rockwell and Norman Prince were killed that autumn. Raoul Lufbery, its best pilot, had sixteen confirmed victories. In February 1918 the escadrille was dissolved and its Americans passed into the US air service as the 103rd Aero Squadron.",
      brief="A silver-grey First World War Nieuport biplane with French roundels and a round squadron badge on its fuselage, climbing over the shell-cratered hills of Verdun. Cold blue sky."),
 dict(key='INTERNATIONAL_BRIGADES', name='International Brigades', promo='PROMOTION_CITY_GARRISON1',
      role="Foreign volunteers of the Spanish Republic: infantry stronger than that of its day, steadfast in defending a city.",
      pedia="When the rising of General Franco against the Spanish Republic became civil war in 1936, the Communist International organised volunteers from abroad to fight for the Republic. About 32,000 people from many countries served in the International Brigades over two years, though never more than about 18,000 at once: workers, students, intellectuals and exiles from the dictatorships of Europe, in units such as the German Thaelmann Battalion, the British Battalion and the Abraham Lincoln Brigade. Battalions that reached Madrid in November 1936 helped hold the capital. They fought again at Jarama, Guadalajara, Brunete, Teruel and the Ebro, and their losses were heavy. In September 1938 the Republic's prime minister Juan Negrin withdrew them, hoping in vain to win support from the democracies; at their farewell in Barcelona on 28 October 1938 he spoke of five thousand fallen.",
      brief="Volunteer soldiers in mixed civilian jackets, berets and overalls with old bolt-action rifles, manning a barricade of paving stones and sandbags in a Madrid street. Winter light, broken windows."),
 dict(key='CHINDITS', name='Chindits', promo='PROMOTION_WOODSMAN1',
      role="Long-range raiders behind the lines: guerrillas stronger than those of their day, at home in jungle and forest.",
      pedia="Orde Wingate formed the Chindits in India in 1942 to fight deep behind Japanese lines in Burma, supplied from the air; the name came from the chinthe, the lion that guards Burmese temples. On 8 February 1943, in Operation Longcloth, some 3,000 British, Gurkha and Burmese soldiers of the 77th Indian Brigade marched into Burma in columns with mules and cut the railway in many places. Of those who set out, 818 were killed, captured or lost to disease, and of the 2,182 who came back only about 600 were fit to fight again. From 5 March 1944, in Operation Thursday, a much larger force was flown in by glider and transport aircraft to clearings in the jungle. Wingate died in an air crash on 24 March. The brigades fought on through the monsoon until the last of them, worn out by battle and disease, left Burma in August 1944.",
      brief="Jungle soldiers in green bush shirts and slouch hats leading a laden mule along a narrow trail under tall teak trees, a glider wing visible in a clearing beyond. Steamy green light."),
 dict(key='NIGHT_WITCHES', name='Night Witches', promo='PROMOTION_ACCURACY',
      role="The women night bombers of the 588th: a light bomber stronger than those of its day.",
      pedia="In October 1941 the record-breaking aviator Marina Raskova won permission from Stalin to form three regiments of women aviators. One of them, the 588th Night Bomber Regiment under Major Yevdokiya Bershanskaya, flew wooden Polikarpov Po-2 biplanes, slow training aircraft that could carry only a few small bombs. From June 1942 until the end of the war its crews, most of them women in their late teens and early twenties, attacked German positions by night, often idling their engines to glide in to the target with only the wind to betray them; they became known as the Night Witches. Until 1944 they flew without parachutes. Renamed the 46th Guards Night Bomber Regiment, it flew more than 23,000 sorties; 23 of its members were made Heroes of the Soviet Union, and 32 died during the war. The regiment was disbanded in October 1945.",
      brief="A small dark-green wooden biplane with red stars gliding low over a moonlit front line, engine quiet, a young woman pilot in a leather helmet in the open cockpit. Night, moonlight and searchlights."),
 dict(key='FLYING_TIGERS', name='Flying Tigers', promo=None, icept=10,
      role="American volunteer pilots in China: a fighter stronger than the propeller fighters of its day.",
      pedia="Claire Chennault, a retired US Army Air Corps officer advising the Chinese government, recruited the 1st American Volunteer Group in 1941: about a hundred pilots and some two hundred ground crew from the US armed forces, serving China under private contracts and flying a hundred Curtiss P-40 fighters bought for China. They trained in Burma and first fought on 20 December 1941, twelve days after Pearl Harbor, over southern China and later Rangoon. Their aircraft carried a painted shark's mouth, and Chinese commentators named them the flying tigers. In seven months they received credit for 296 enemy aircraft for the loss of 14 pilots in combat. On 4 July 1942 the group was disbanded and replaced by the 23rd Fighter Group of the US Army Air Forces.",
      brief="A khaki-and-green P-40 fighter with a painted shark's mouth and teeth on its nose and Chinese roundels, banking over terraced hills and a river. Bright subtropical sky with cumulus."),
 dict(key='DESERT_RATS', name='Desert Rats', promo='PROMOTION_WARMTH1',
      role="The British 7th Armoured Division: tanks stronger than the medium tanks of their day, hardened to desert war.",
      pedia="The British 7th Armoured Division began in Egypt in September 1938 as the Mobile Division (Egypt), trained by Percy Hobart; its badge, a jerboa or desert rat, gave it its nickname. In February 1941 it crossed the desert south of the Jebel Akhdar to cut off the retreating Italian Tenth Army at Beda Fomm, where that army was destroyed. It fought in most of the battles of the Western Desert, including both battles of El Alamein in 1942, and then in Tunisia and Italy. Brought back to Britain, it landed in Normandy in 1944, where its record was more mixed than in the desert, and in July 1945 it took part in the victory parade in Berlin. In 1958 the division was redesignated; other formations of the British Army have carried its jerboa since.",
      brief="A sand-coloured British tank of the Second World War with a red jerboa emblem on its hull, crossing a rocky desert under a dust cloud, crew in berets in the turret. Blazing sun."),
 dict(key='NO_303_SQUADRON', name='No. 303 Squadron', promo=None, icept=10,
      role="The Polish fighter squadron of the Battle of Britain: a fighter stronger than the propeller fighters of its day.",
      pedia="No. 303 Squadron was formed from Polish airmen who had escaped to Britain after the fall of Poland and France. It was set up at RAF Northolt on 2 August 1940 and named after the Polish hero Tadeusz Kosciuszko, carrying on the badge and traditions of a Polish squadron of 1919. Flying Hawker Hurricanes, it became operational only on 31 August, two months into the Battle of Britain, yet ended the battle with more enemy aircraft credited than any other Allied squadron; the Czech pilot Josef Frantisek, flying with it, was among the top-scoring Allied pilots of the battle. The squadron fought on to the end of the war. Peace brought its men no free Poland to return to, morale sank, and the squadron was disbanded in December 1946.",
      brief="A Hawker Hurricane fighter with RAF roundels and a small red-and-white Polish chequer on its nose, diving through broken cloud above the green fields and hedges of southern England. Summer sky."),
 dict(key='TUSKEGEE_AIRMEN', name='Tuskegee Airmen', promo='PROMOTION_COMBAT1',
      role="The Red Tails of the 332nd Fighter Group: a fighter stronger than the propeller fighters of its day.",
      pedia="The Tuskegee Airmen were the first African-American military pilots of the United States, trained from 1941 at Tuskegee, Alabama, in an army that kept Black and white soldiers apart. The 99th Fighter Squadron went to North Africa in April 1943. The 332nd Fighter Group, activated in October 1942, flew from Italy, and from June 1944 it escorted the heavy bombers of the Fifteenth Air Force over Germany and central Europe; its pilots painted the tails of their fighters red and became the Red Tails. On an escort mission to Berlin in 1945, three of its pilots shot down German jet fighters. Of 992 pilots trained, 66 were killed in action. The group was inactivated in 1949, as the Air Force integrated its units.",
      brief="A silver P-51 Mustang fighter with an all-red tail and red nose, escorting a formation of heavy bombers high above the Alps, contrails behind. Deep blue high-altitude sky."),
]

# ======================================================================================================== HELPERS
def X(s):
    return etree.fromstring(s.strip())


def put(el, tag, value, after=None):
    old = child(el, tag)
    new = value if isinstance(value, etree._Element) else None
    if new is None:
        new = etree.Element(tag)
        new.text = str(value)
    if old is not None:
        el.replace(old, new)
        return
    if after is None:
        raise KeyError('<%s> not in clone and no anchor given' % tag)
    a = child(el, after)
    if a is None:
        raise KeyError('anchor <%s> not found for <%s>' % (after, tag))
    a.addnext(new)


def drop_if(el, *tags):
    for tag in tags:
        c = child(el, tag)
        if c is not None:
            el.remove(c)


def plan_strength(row):
    m = re.match(r's(\d+) c(\d+)', row['strength_note'])
    return int(m.group(1))


def clone_strength_tag(u):
    return 'iAirCombat' if child(u, 'iAirCombat') is not None and child(u, 'iCombat') is None else 'iCombat'


def tech_cost_col(t):
    if t not in COSTCOL:
        raise KeyError('no cost_col for %s' % t)
    return COSTCOL[t]


def price(row):
    clone = LIVE[row['clone']]
    ccost = int(child(clone, 'iCost').text)
    ctech = child(clone, 'PrereqTech').text.strip()
    f = RREG[tech_cost_col(row['tech'])] / float(RREG[tech_cost_col(ctech)])
    return int(round(2.0 * ccost * f / 10.0)) * 10, ccost, ctech, f


def art_type(r):
    return 'ART_DEF_UNIT_HZ_' + r['key']


def group0_define(unit_type):
    mg = child(LIVE[unit_type], 'UnitMeshGroups')
    g = [c for c in mg if ln(c) == 'UnitMeshGroup'][0]
    return child(g, 'EarlyArtDefineTag').text.strip()


def mesh_from_donor(r, donor):
    """The donor's mesh groups; group 0's early define becomes ours; middle / late tags dropped so the formation keeps its period look."""
    mg = strip_ns(copy.deepcopy(child(LIVE[donor], 'UnitMeshGroups')))
    groups = [c for c in mg if ln(c) == 'UnitMeshGroup']
    for g in groups:
        drop_if(g, 'MiddleArtDefineTag', 'LateArtDefineTag')
    child(groups[0], 'EarlyArtDefineTag').text = art_type(r)
    return mg


def add_promo(u, p):
    fp = child(u, 'FreePromotions')
    e = X('<FreePromotion><PromotionType>%s</PromotionType><bFreePromotion>1</bFreePromotion></FreePromotion>' % p)
    if fp is None:
        fp = etree.Element('FreePromotions')
        fp.append(e)
        put(u, 'FreePromotions', fp, after='FormationType')
    else:
        if any((x.text or '').strip() == p for x in fp.iter() if ln(x) == 'PromotionType'):
            raise ValueError('clone already has %s' % p)
        fp.append(e)


def build(r):
    row = PLAN['UNIT_HZ_' + r['key']]
    t = row['type']
    u = strip_ns(copy.deepcopy(LIVE[row['clone']]))
    put(u, 'Type', t)
    drop_if(u, 'iMaxGlobalInstances')
    mx = etree.Element('iMaxGlobalInstances'); mx.text = '1'
    child(u, 'Type').addnext(mx)
    put(u, 'Description', 'TXT_KEY_%s' % t)
    put(u, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % t)
    put(u, 'Help', 'TXT_KEY_%s_HELP' % t, after='Civilopedia')
    drop_if(u, 'Strategy')
    put(u, 'PrereqTech', row['tech'])
    cost = price(row)[0]
    put(u, 'iCost', cost)
    st = clone_strength_tag(u)
    old = int(child(u, st).text)
    new = plan_strength(row)
    put(u, st, new)
    pw = child(u, 'iPower')
    if pw is not None:
        pw.text = str(int(round(int(pw.text) * new / float(old))))
    drop_if(u, 'UnitUpgrades', 'ObsoleteTech')
    put(u, 'UnitMeshGroups', mesh_from_donor(r, row['art_donor']))
    if r['promo']:
        add_promo(u, r['promo'])
    else:   # install r11d: the stat in place of a free promotion the engine does not give aircraft
        ip = child(u, 'iInterceptionProbability')
        r['_icept_old'] = int(ip.text)
        ip.text = str(r['_icept_old'] + r['icept'])
    mc =[(e.text or '').strip() for e in child(u, 'MapCategoryTypes')]
    assert mc == [row['map_categories']], (t, mc)
    r['_cost'], r['_strength'], r['_strength_tag'] = cost, new, st
    return u


# ======================================================================================================== WRITERS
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


def wr(rel, lines):
    p = os.path.join(C.UM, *rel.split('/'))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='ascii', newline='\n').write('\n'.join(lines))


def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
    return s


def help_text(r):
    if not r['promo']:   # install r11d
        return '%s %s Its pilots intercept better: interception chance %d, ten points above the %d of the fighter it is built on.' % (
            r['role'], ONE, r['_icept_old'] + r['icept'], r['_icept_old'])
    return '%s %s Starts with %s.' % (r['role'], ONE, PROMO_NAMES[r['promo']])


def main():
    assert len(UNITS) == len(PLAN), (len(UNITS), len(PLAN))
    assert set('UNIT_HZ_' + r['key'] for r in UNITS) == set(PLAN), 'table and plan disagree'
    for r in UNITS:
        assert r['name'] == PLAN['UNIT_HZ_' + r['key']]['name'], r['key']
    built = [(r, build(r)) for r in UNITS]

    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 11 batch UM: 32 famous regiments and mercenary companies of real history. Each is one in the world (iMaxGlobalInstances 1), never upgrades, and is a clone of the live line unit of its role and era with a short list of edits; generated by HorizonsDev/staging/UM/_work/gen_um.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for r, u in built:
        row = PLAN['UNIT_HZ_' + r['key']]
        out.append('\t\t<!-- %s: clone of %s, art of %s -->' % (r['name'], row['clone'], row['art_donor']))
        ser(u, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    wr('Modules/Horizons/Horizons_UM_CIV4UnitInfos.xml', out)

    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, round 11 batch UM: unit art defines. Every model, animation and shadow is an existing one; only Type and Button are new -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
           '\t<UnitArtInfos>']
    for r, u in built:
        row = PLAN['UNIT_HZ_' + r['key']]
        src = group0_define(row['art_donor'])
        a = strip_ns(copy.deepcopy(ARTS[src]))
        put(a, 'Type', art_type(r))
        put(a, 'Button', 'Art/Interface/Buttons/Horizons/hz_%s.dds' % r['key'].lower())
        out.append('\t\t<!-- %s: clone of %s (model %s) -->' % (r['name'], src, (child(a, 'NIF').text or '').strip()))
        ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    wr('Modules/Horizons/Horizons_UM_CIV4ArtDefines_Unit.xml', out)

    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for r, u in built:
        t = 'UNIT_HZ_' + r['key']
        for key, val in (('TXT_KEY_%s' % t, r['name']), ('TXT_KEY_%s_PEDIA' % t, r['pedia']), ('TXT_KEY_%s_HELP' % t, help_text(r))):
            out += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % key, '\t\t<English>%s</English>' % esc(val), '\t</TEXT>']
    out += ['</Civ4GameText>', '']
    wr('XML/GameText/Modules/Horizons/Horizons_UM_CIV4GameText.xml', out)

    rows = ['id\tkind\tsubject\tbrief']
    for r, u in built:
        rows.append('\t'.join(['hz_' + r['key'].lower(), 'icon', r['name'], esc(r['brief'] + ' Unit button, readable at 64 pixels; no text, flags with symbols kept simple.')]))
    wr('art_UM.tsv', rows + [''])

    for r, u in built:
        row = PLAN['UNIT_HZ_' + r['key']]
        c, cc, ct, f = price(row)
        print('%-34s %-28s %-26s cost %5d (clone %4d x %.2f x2)  %s %3d  pedia %3d words' % (
            row['type'], r['name'], row['tech'], c, cc, f, r['_strength_tag'], r['_strength'], len(r['pedia'].split())))
    print('units: %d' % len(built))


if __name__ == '__main__':
    main()
