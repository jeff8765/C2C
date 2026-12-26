# Batch UM - fact check (r11-um, 2026-11-28)

Method: every date, place, name and number in the 32 pedia texts was checked against two sources fetched on
2026-11-28 (source A = the English Wikipedia article; source B = an independent page: another-language Wikipedia
article with its own references, livius.org, a primary text, a museum or park-service page). The web-search budget of
the session was exhausted after one search, so B pages were fetched directly (agent rule 12). Claims found in only one
source were DROPPED from the text (listed per unit as "dropped"). "plan" = the `why` column of UNITS_PLAN_R11.tsv,
written from memory by the planner; its errors are listed as "plan corrected".
URLs: en/de/fr/it/ca/ru/pl = https://<lang>.wikipedia.org/wiki/<title>.

## Still-serving test (DECISIONS 7.3) - result for every unit
None of the 32 formations exists today as the formation history knew it. Active units that carry a lineage, number or
nickname: 369th (42nd ID Sustainment Brigade), 332nd (332d Expeditionary Operations Group), 9th / 10th Cavalry
(regimental squadrons), Lafayette (French EC 2/4 La Fayette, tradition), Desert Rats (7th Light Mechanised Brigade,
jerboa), Scots Greys (Royal Scots Dragoon Guards, amalgamation), Old Guard (unrelated US 3rd Infantry "The Old Guard" -
name only). Kept under the planner's own reading (his examples Scots Greys / Desert Rats); coordinator may decide
otherwise - see notes_UM.md decision 2.

## Per unit

- `UNIT_HZ_SHERDEN_GUARD` - Ramesses II defeated Sherden raiders in his year 2; captives in his bodyguard; horned helmet
  with disc, round shield, long sword; Kadesh year 5, about 1274 BC; Sherden "of his majesty's capturing" made ready
  (A en Sherden + en Battle_of_Kadesh; B Fordham Sourcebook Kadesh inscriptions: "the Sherden of the captivity of his
  majesty"); outcome a stalemate (en Battle_of_Kadesh, "considered a stalemate"); Sea Peoples / Ramesses III (A).
  Plan corrected: "Abu Simbel" not used (the reliefs' sites are not needed); "bodyguard at Kadesh" softened to what
  Ramesses wrote. Dropped: the popular claim that Sherden cut hands from the dead (one illustrated source).
- `UNIT_HZ_TEN_THOUSAND` - 401 BC, Cyrus vs Artaxerxes II, about 10,400 at the start (Xenophon), Cunaxa, Cyrus
  killed, generals seized at a parley and executed, Xenophon elected, Thalatta from Mount Theches, Trapezus, service
  with Sparta under Thibron (A en Ten_Thousand; B de Zug_der_Zehntausend: Kunaxa September 401 BC).
- `UNIT_HZ_COMPANION_CAVALRY` - hetairoi, Philip II and Alexander, eight squadrons (ilai), royal squadron led by
  Alexander in a wedge, xyston, no shield (A); Gaugamela 331 BC, Companions on the right led by Alexander charging at
  Darius who fled, Parmenion's left holding (B livius.org gaugamela-331-bce). Dropped: Philotas' execution and
  Cleitus' death (only in A); the gap in the Persian line (B says the cause was unclear to the Macedonians).
- `UNIT_HZ_TENTH_LEGION` - with Caesar in Gaul 58 BC; Ariovistus parley, Tenth mounted on Gallic horses, the soldier's
  joke (B primary: Caesar, Gallic War 1.42; A); Equestris; Sabis/Nervii 57 BC (Gallic War 2.26; livius); Britain 55
  BC, Pharsalus 9 August 48 BC, Munda 17 March 45 BC, veterans at Narbo (livius legio-x-gemina; A). Plan corrected:
  "raised in Spain c. 61 BC" is only one hypothesis (A) - not stated. Dropped: the mutiny and Dyrrhachium (A only).
- `UNIT_HZ_VARANGIAN_GUARD` - 988, Basil II, 6,000 men from Vladimir of Kiev (A; B de Warägergarde "988 ... 6.000");
  Anna's marriage and Vladimir's conversion (A, and the search summary of 2026-11-28); Harald Hardrada served (A);
  Englishmen after 1066, majority under Alexios I (A); Anna Komnene's "axe-bearing barbarians from Thule" (A). End of
  the Guard: A says 14th century and even 1453, B says 1204 - the text says the end is not clearly recorded.
- `UNIT_HZ_CATALAN_COMPANY` - Caltabellotta 1302, almogavars, Roger de Flor, Andronikos II, Constantinople January
  1303, murder 30 April 1305 at Adrianople, Catalan Vengeance, Kephissos/Halmyros March 1311, Walter of Brienne,
  unpaid, Duchy of Athens until 1388 (A; B ca Companyia_Catalana_d'Orient: 1303, 1305, "Venjanca Catalana" for two
  years, Cefis 1311, Muntaner Mestre Racional 1303-1307). Battle day differs (A 15 March, B 13 March): text says
  "March 1311". Dropped: Roger de Flor as a former Templar (B only); the marsh (B only).
- `UNIT_HZ_WHITE_COMPANY` - Bretigny 1360 (B it Compagnia_Bianca), Italy 1361 under Albert Sterz, Hawkwood from 1363,
  condotte, chancellors / notaries / treasurers, dismounted men-at-arms, plunder, Caferro's judgement, Pisa against
  Florence, end in 1364 (A; B: 1361, Sterz, Pisa). Plan corrected: "named for its burnished armour" - A says no medieval
  source explains the name; not stated. Dropped: Hawkwood's death 1394 and the Uccello fresco (not in either page).
- `UNIT_HZ_KNIGHTS_TEMPLAR` - Hugues de Payens 1119 / Nablus 1120, Baldwin II, Temple Mount, Troyes 1129, Montgisard
  1177, Hattin 1187, Acre 1291, arrests 1307 and false confessions, Clement V 1312 (A; B de Templerorden: 1118-1312,
  founding 1119 or 1120, Troyes January 1129). Plan: "1119-1120" kept.
- `UNIT_HZ_STRELTSY` - decree 1550 (1 October), first combat Kazan 1552, Streletsky prikaz, lifelong and hereditary,
  risings 1682 and 1698, disbanding from 1699, completed by the 1720s (A; B ru Стрельцы: 1550, 1682, 1698, January
  1699). Dropped: "replaced by new European regiments" (not in either page as such).
- `UNIT_HZ_BLACK_BANDS` - Giovanni de' Medici, arquebusiers and early mounted arquebusiers, best Italian troops by 1521,
  black for Leo X, Bicocca 1522, French pay, Frundsberg's landsknechts, surrender 1528 after Naples and plague (A; B it
  Bande_Nere: black for Leo X; August 1528 surrender). Death: B it Giovanni_dalle_Bande_Nere - wounded by a falconet
  shot in November 1526, died at Mantua 30 November 1526, born 6 April 1498 (age 28). Plan corrected: A's "early in
  1526" is wrong; the text follows B.
- `UNIT_HZ_IRONSIDES` - regiment of the Eastern Association 1643, Marston Moor 2 July 1644 decisive, Rupert's nickname
  "Old Ironsides", split 1645 into the New Model Army's cavalry, harquebusier armour (A; B de Ironsides: Marston Moor 2
  July 1644, first great victory of Parliament). Dropped: "no military training", "largest battle".
- `UNIT_HZ_BOW_STREET_RUNNERS` - 1749, Henry Fielding, six men, government funds, thief-takers corrupt / mistaken
  arrests, John Fielding (half-brother, blind since youth), nickname disliked, first British police force, 1839 merge
  into the Metropolitan Police founded ten years earlier (A; B en John_Fielding, fr Coureurs_de_Bow_Street: nickname
  felt as belittling, dissolved 1839; de Henry_Fielding: magistrate in Middlesex from 1749). Plan corrected: "his brother
  John" -> half-brother.
- `UNIT_HZ_ROGERS_RANGERS` - New Hampshire company 1755, Lake George / Lake Champlain, whaleboats and snowshoes, 28
  Rules of Ranging, about a dozen companies, Saint-Francis raid October 1759 with Rogers' claim of 200 dead, food ran
  out, disbanded 1761 (A; B fr Rangers_de_Rogers: New Hampshire, a dozen companies up to 1,400 men, chief scouts).
  Plan corrected: active "1755-1763" -> disbanded 1761; "Rules (1757)" - year not confirmed, not stated.
- `UNIT_HZ_WILD_GEESE` - May 1690, five regiments exchanged for French infantry, Mountcashel, Flight of the Wild Geese
  after 1691, Dillon's, battles Steenkirk ... Malplaquet, Fontenoy 11 May 1745 decisive and costly, Falkirk and
  Culloden, nationalised 1791 (A; B fr Brigade_irlandaise: May 1690, Fontenoy 11 May 1745 "participation decisive ...
  avec un gros sacrifice"). Plan corrected: Cremona 1702 not stated (not in either page fetched).
- `UNIT_HZ_HAKKAPELIITTA` - name from hakkaa paalle, Hackapell, three Finnish cavalry regiments, Torsten Stalhandske,
  Finnhorse ancestors, buff coat, pot helmet, pistols then sword (A; B de Hakkapeliitta: battle cry, Stalhandske from
  1629); Breitenfeld 1631, the king leading the Hakkapeliitta in a flanking charge on the Imperial guns (B en
  Battle_of_Breitenfeld_(1631)); Lutzen 1632, Nordlingen 1634 (A list). Dropped: "cost Finland dearly".
- `UNIT_HZ_MYSORE_ROCKET_CORPS` - iron cases, range up to about 2 km, Hyder Ali's corps of about 1,200, Tipu's 200 per
  cushoon, Pollilur 1780 and Baillie's ammunition (thought to), Seringapatam 1792 and 1799 (A; B en Battle_of_Pollilur:
  iron-cased rockets at Pollilur; B en Congreve_rocket: up to 5,000 rocket men, rockets sent to Britain after 1799,
  Woolwich, used at Leipzig 1813). Plan corrected: "Mysore Rocket Corps" is a descriptive name, not a historical title.
- `UNIT_HZ_THE_THOUSAND` - 5 May 1860 from Quarto, 1,089 volunteers, old muskets, red shirts, Marsala 11 May,
  Calatafimi 15 May with about 500 insurgents against about 3,000, Palermo end of May, Teano 26 October, Kingdom of
  Italy 17 March 1861 (A; B it Spedizione_dei_Mille: 5 May from Genoa, 1,089, Marsala 11 May). Dropped: the
  "promises not kept" sentence (A gives only what different groups hoped for).
- `UNIT_HZ_ZOUAVES` - Algeria 1830, Zouaoua, decree 21 March 1831, European recruitment from 1842, first service
  outside Algeria in the Crimea, copied in the United States, dissolved 1962 (A; B fr Zouaves: 1830-1962, 1830
  formation, mixed from 1831, European from 1842, Crimea first campaign outside Algeria). Plan corrected: "the Alma and
  Malakoff" not stated (B mentions the Alma, A does not).
- `UNIT_HZ_SCOTS_GREYS` - 1678 three troops, regiment 1681, grey horses noted 1693, Waterloo with the Union Brigade,
  Ewart and the eagle of the 45e de Ligne, counter-charge of Milhaud's cuirassiers and Jacquinot's lancers, 104 dead,
  97 wounded, 228 of 416 horses, amalgamation 1971 with the 3rd Carabiniers (A; B de Royal_Scots_Greys: 1678, 1681,
  1971, Waterloo; nam.ac.uk Waterloo page).
- `UNIT_HZ_OLD_GUARD` - Consular Guard renamed 18 May 1804 (A en Imperial_Guard; B fr Garde_imperiale: 18 May 1804,
  Old Guard as the senior part from 1806); ten years' service, three campaigns, height, pay, grognards, "my children",
  Austerlitz to Dresden, re-formed 1815, Plancenoit, last attack at Waterloo failed, abolished August 1815 (A Old_Guard,
  A Imperial_Guard). Plan corrected: "(1804)" refers to the Imperial Guard, not to the Old Guard as such. Dropped: the
  Cambronne quotation (attribution disputed in A), Borodino, the first abdication.
- `UNIT_HZ_BERDANS_SHARPSHOOTERS` - Berdan champion marksman and inventor, June 1861 to Lincoln, Winfield Scott, 18
  companies from 8 states, 1st and 2nd regiments, ten shots in a 10-inch circle at 200 yards, green uniforms, Sharps
  rifles, officers and gun crews, Yorktown, Gettysburg, Spotsylvania, Petersburg, consolidated 31 December 1864 (A en
  1st_US_Sharpshooters + en Hiram_Berdan; B de Hiram_Berdan: 13 June 1861 Lincoln, Scott, November 1861, Sharps).
  Plan corrected: "Gettysburg (1863)" kept only in the list of battles; Pitzer's Woods dropped (not in either page).
- `UNIT_HZ_BUFFALO_SOLDIERS` - 1866 regiments, 10th at Fort Leavenworth under Grierson, name from Plains peoples,
  adopted with honour, Texas forts to Pine Ridge, 1951 end (A; B de Buffalo_Soldier: name from the Plains Indians, Texas,
  Indian wars, 10th Cavalry beside the Rough Riders in Cuba; nps.gov). Dropped: Medal of Honor counts (A gives 19 and
  23 in two places).
- `UNIT_HZ_ROUGH_RIDERS` - 1st US Volunteer Cavalry 1898, Wood and Roosevelt, mixed recruits, horses left in Florida,
  Las Guasimas, Kettle Hill 1 July 1898 with the 10th Cavalry, San Juan heights, disease, Montauk 14 August, disbanded
  (A; B de Rough_Riders: Wood's Weary Walkers, only Roosevelt mounted, Kettle Hill then San Juan Hill, with the 1st and
  10th Cavalry). Plan: "mustered out the same year" confirmed.
- `UNIT_HZ_HARLEM_HELLFIGHTERS` - 15th New York NG -> 369th, French 16th Division from May 1918, 191 days, about 1,500
  casualties, Henry Johnson (porter, Albany) and the Croix de Guerre, 170 men decorated plus a unit citation,
  nicknames, Fifth Avenue parade to the Harlem armory (A; B fr 369e: renamed from the 15th NY in March 1918, nicknames,
  93rd Division). Text says "one of the first Americans" for Johnson (A says "the first"; cautious wording).
- `UNIT_HZ_LAFAYETTE_ESCADRILLE` - N.124, April 1916, Escadrille Americaine renamed December 1916 after German
  protest, 38 pilots, Nieuports, Verdun, Whiskey and Soda, first victory May 1916 (Rockwell), Chapman killed June
  1916, Rockwell and Prince killed in autumn, Lufbery 16 victories, 18 February 1918 -> 103rd Aero Squadron (A; B fr
  Escadrille_La_Fayette: Verdun, Chapman, dissolved 18 February 1918, 103rd). A's "September 1917" transfer contradicts
  its own 18 February 1918; B decides for February 1918.
- `UNIT_HZ_INTERNATIONAL_BRIGADES` - Comintern recruitment 1936, about 32,000 in all, never more than 18,000 at once,
  British Battalion, Lincoln Brigade, Madrid November 1936, Jarama, Guadalajara, Brunete, Teruel, Ebro, dissolution 23
  September 1938 by Negrin, Barcelona farewell 28 October 1938 with "5,000 fallen" (A; B de Internationale_Brigaden:
  Madrid 8 November 1936, Thaelmann Battalion, Guadalajara, 1938 dissolution). Plan corrected: "over fifty countries"
  - no count confirmed; text says "many countries".
- `UNIT_HZ_CHINDITS` - Wingate, 1942, chinthe, Longcloth 8 February 1943 with 3,000 men of the 77th Brigade, 818 lost,
  2,182 returned, about 600 fit, Thursday from 5 March 1944 by glider, Wingate killed 24 March 1944, last Chindits
  out of Burma 27 August 1944 (A; B de Chindits: every one of these figures and dates). Plan corrected: "(Operations
  Longcloth 1943 and Thursday 1944)" confirmed.
- `UNIT_HZ_NIGHT_WITCHES` - Raskova, October 1941, three women's units, 588th under Bershanskaya, Po-2, front from June
  1942, idling and gliding, no parachutes until 1944, 46th Guards, over 23,000 sorties, 23 Heroes of the Soviet Union,
  32 dead, disbanded 15 October 1945 (A; B de Nachthexen: 588th, later 46th Guards, Raskova, October 1941).
- `UNIT_HZ_FLYING_TIGERS` - Chennault, 1st AVG, 100 P-40s, about 100 pilots and 200 ground crew, training in Burma,
  first combat 20 December 1941, shark's mouth, 296 credited for 14 pilots lost in combat, disbanded 4 July 1942,
  replaced by the 23rd Fighter Group (A; B de American_Volunteer_Group: to 4 July 1942, Chennault, Kunming, shark's
  mouth on P-40s, name from Chinese comment). Plan "(December 1941 - July 1942)" confirmed.
- `UNIT_HZ_DESERT_RATS` - Mobile Division (Egypt) 27 September 1938, Hobart, jerboa, Beda Fomm February 1941 and the
  Italian Tenth Army, both Alamein battles 1942, Tunisia, Italy, Normandy, Berlin parade July 1945, redesignated April
  1958 (A; B de 7th_Armoured_Division: 1938 founding, jerboa, Beda Fomm, Alamein 23 October). Plan "disbanded 1958"
  -> "redesignated" (A).
- `UNIT_HZ_NO_303_SQUADRON` - formed at Northolt 2 August 1940, Kosciuszko name and the 1919 squadron's badge,
  Hurricanes, operational 31 August, highest score of the Allied squadrons in the battle, Frantisek, disbanded December
  1946 (A; B pl Dywizjon_303: formed 2 August 1940 Northolt, operational 31 August, most effective Allied unit of the
  Battle of Britain, 111 Kosciuszko Escadrille badge, disbanded 11 December 1946).
- `UNIT_HZ_TUSKEGEE_AIRMEN` - first African-American military pilots, Tuskegee from 1941 under segregation, 99th to
  North Africa April 1943, 332nd activated (B: 13 October 1942), escorts from June 1944, Red Tails, jets shot down over
  Berlin, 992 pilots, 66 killed, inactivated 1949 with the Air Force's integration (A; B de Tuskegee_Airmen: 332nd, 992
  pilots, 66 killed). Plan corrected: no exact Berlin date stated (not in either page); A's "red tails on P-47s"
  wording reduced to "the tails of their fighters".
