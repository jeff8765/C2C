# -*- coding: utf-8 -*-
"""Source of scout\\candidates_r8-scout-state.tsv. Run: python rows.py  (writes the TSV, then checks every row)."""
import csv, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "scout", "candidates_r8-scout-state.tsv")

R = []
def row(domain, name, era, frm, also, to, note, dup, unlocks, rank):
    t = "TECH_HZ_" + re.sub(r"[^A-Z0-9]+", "_", name.upper()).strip("_")
    R.append([domain, t, name, era, frm, also, to, note, dup, unlocks, rank])

# ---------------------------------------------------------------- SEAL
row("seal", "Census", "ANCIENT", "Writing", "", "Monarchy; Military Training",
    "Counting people, herds and land for tax and levy: Egypt's royal biennial 'count' dated reign years from the early dynasties (recorded on the Palermo Stone, c. 2400 BC), Shang Yang registered every Qin household (c. 350 BC), Rome's census sorted citizens into the Servian property classes that formed the legion; kings tax and draft what they have counted.",
    "searched census, count, register, registry, survey, household: no tech; National Census is a national wonder on Statistics (Industrial), round 7's Citizen Registry building sits on Citizenship; Statistics is the mathematical discipline, Tokens and Seals the accounting tokens",
    "Census Office (building); Khipu House (building, Inca record keepers); Palermo Stone (World Wonder, Egypt, c. 2400 BC); Census Taker (unit)", "A")
row("seal", "Provincial Administration", "CLASSICAL", "Monarchy", "", "Mail; Road Building",
    "Ruling conquered land through appointed governors instead of client kings: Tiglath-Pileser III's Assyrian provinces (745-727 BC), Darius I's satrapies (c. 520 BC), the Qin commanderies (221 BC), the Roman provinces (Sicily 241 BC); the Persian royal post and the Royal Road from Sardis to Susa existed to carry the king's orders to the satraps.",
    "searched province, satrap, governor, commandery, prefecture: no tech; round 7's civic Satrapies (on Geography) and the pack building The Royal Road (on Mail) are content; Monarchy is kingship, Civil Service (Medieval) the career bureaucracy, Vassalage feudal tenure",
    "Governor's Palace (building); Apadana of Persepolis (World Wonder, Persia, c. 515 BC); the civic Satrapies could move here; Provincial Treasury (building)", "A")
row("seal", "Chancery", "MEDIEVAL", "Civil Service", "", "Charters; Warrants and Decrees",
    "The ruler's writing office that drafted, sealed and enrolled every act of government - the papal chancery, the Tang Secretariat, the English Chancery that copied every royal charter onto the Charter Rolls from 1199; charters and writs are its products.",
    "searched chancery, chancellor, archive, rolls, writ, secretariat: no tech; National Archives (national wonder on Literature) and round 7's Tablet Archive, Treaty Archive and Domesday Book (on Surveying) are content; Civil Service is the officials, Charters the grants themselves",
    "Chancery (building); Record Office (building); Archive of the Crown of Aragon (World Wonder, Barcelona, 1318); Tresor des Chartes (World Wonder, Paris, 13th century)", "A")
row("seal", "Resident Embassies", "RENAISSANCE", "Political Philosophy", "", "Law of Nations",
    "Permanent ambassadors living at foreign courts, first among the Italian states (Milan kept a resident agent in Florence from the 1440s, Venice's ambassadors sent home their relazioni) and usual all over Europe by 1600; the law of nations grew out of the law of embassies (Gentili, De legationibus, 1585; Grotius, 1625).",
    "searched embassy, ambassador, envoy, diplomat, consul: Diplomacy (Classical) is envoys and treaties in general, Treaties and Law of Nations (round 7) are law; Marco Polo's Embassy, Digital Embassy and UN Mission are buildings; no tech for the standing diplomatic service",
    "Embassy (building); Palazzo Venezia (World Wonder, Rome, 1455, the Venetian embassy from 1564); Resident Ambassador (unit); Foreign Office (national wonder)", "B")
row("seal", "Cabinet Government", "RENAISSANCE", "Constitution", "", "Representative Democracy",
    "A council of ministers under a first minister who must keep the confidence of the elected house (Walpole 1721-42; collective cabinet responsibility by the 1780s; responsible government in the colonies from 1848); it is how a representative democracy is actually run day to day.",
    "searched cabinet, minister, premier, executive: no tech; Parliaments is the assembly, Constitution the written frame, civics Separation of Power and Constitutional Monarchy exist; the executive answerable to parliament is missing",
    "Cabinet Office (building); 10 Downing Street (World Wonder, London, 1735); Privy Council Chamber (building)", "B")
row("seal", "Civil Registration", "INDUSTRIAL", "Statistics", "", "Modern Sanitation",
    "The state recording every birth, marriage and death (parish registers ordered in England 1538 and by the Council of Trent 1563 were the forerunners; France's civil registry 1792; the General Register Office of England and Wales 1837); William Farr's registration statistics and Chadwick's sanitary report (1842) built the case for the sanitary movement - replaces the Statistics icon on Modern Sanitation.",
    "searched registry, registration, birth, vital, passport, identity: round 7's Citizen Registry (Citizenship) is the ancient citizen roll, National Census (Statistics) a head count; no tech for continuous vital registration or identity papers",
    "Register Office (building); Passport Office (building; the League of Nations passport conference, 1920); General Register Office at Somerset House (World Wonder, London, 1837); Identity Cards (civic)", "B")
row("seal", "International Organizations", "INDUSTRIAL", "Telegraph", "", "Foreign Policy; Standard Time",
    "Standing bodies of many states: the International Telegraph Union (Paris 1865), the General Postal Union (Bern 1874), the Metre Convention's bureau (1875), the Permanent Court of Arbitration (1899); great-power diplomacy and world standard time (International Meridian Conference, Washington 1884) were settled through such bodies and conferences.",
    "searched international, union, league, united nations, organization, conference: Diplomacy, Foreign Policy and Globalization are techs about policy and trade; United Nations (wonder on Globalization), UN Mission, Red Cross are content; no tech for the treaty organisation itself",
    "International Bureau (building); Peace Palace (World Wonder, The Hague, 1913); Palais des Nations (World Wonder, Geneva, 1929-1936); League Secretariat (national wonder)", "A")
row("seal", "Continuity of Government", "ATOMIC", "Fission", "", "Packet Switching",
    "Plans, hardened sites and airborne posts to keep a state governing through a nuclear attack (Raven Rock 1953, Mount Weather 1959, the British 'Burlington' bunker at Corsham 1961, the airborne command post 'Looking Glass' 1961-1990); Paul Baran designed distributed packet-switched networks at RAND (1960-64) so that command could survive such an attack.",
    "searched bunker, shelter, command, survival, continuity: Bunker and Command Bunker (Electricity) and Bomb Shelters (Fission) are buildings; no tech for keeping the state alive in a nuclear war; the Wall (air defence) and Bell (civil defence) candidates are the military and civilian sides, this is statecraft",
    "Government Bunker (national wonder); Raven Rock Mountain Complex (World Wonder, Pennsylvania, 1953); Emergency Broadcast Station (building); Airborne Command Post (unit)", "B")
row("seal", "E-Government", "INFORMATION", "Communication Networks", "", "Digitization",
    "Running the state's registers and services online on a national digital identity: Estonia's X-Road data exchange (2001), ID card (2002) and national internet voting (2005), India's Aadhaar (2009, over a billion enrolled); governments were among the largest digitizers of records.",
    "searched e-government, digital, online, identity, citizen: Digitization, Cloud Computing, Online Community and round 7's Digital Rights are general techs; civic Virtual Citizenship (Cybersocial Integration) exists; no tech for digital public administration",
    "Digital Services Agency (building); X-Road (World Wonder, Estonia, 2001); Aadhaar Registry (World Wonder, India, 2009); e-Residency (civic)", "A")
row("seal", "Commons Governance", "NANOTECH", "Environmental Economics", "", "Lunar Trade",
    "Rules by which the users of a shared resource govern it themselves (Hardin 1968; Elinor Ostrom, Governing the Commons 1990, Nobel 2009), now proposed for the Moon and asteroids (the Hague Space Resources Governance Working Group's building blocks, 2019; the Artemis Accords, 2020); trade in lunar resources needs agreed rules on who may take what.",
    "searched commons, stewardship, governance, space law, resource regime: round 7's Space Law (Information) is the treaty law of 1967 onward, Environmental Economics prices pollution, Colony Governance (Stellar) is optional and has a one-line pedia; no tech for polycentric resource regimes",
    "Resource Registry (building); Lunar Commons Council (national wonder); Commons Trust (civic)", "A")
row("seal", "Interplanetary Federalism", "STELLAR", "Fusion Spacecraft", "", "Cultural Evolution; Cosmic Perspective",
    "A federal union of self-governing worlds: with minutes to hours of light-lag no capital can rule Mars or Titan directly, so work on governing space settlements (Cockell ed., Human Governance Beyond Earth, 2015; The Institutions of Extraterrestrial Liberty, 2022) turns to federal and polycentric designs; fast fusion transit makes one Solar polity possible, and Cultural Evolution's cohesion across worlds rests on it.",
    "searched federation, federal, assembly, union, solar: civic Federalism (Rifling), the endgame civics Sol Federation (Artificial Planets) and Sol Imperium, round 7's civic Solar Compact (Space Law); Colony Governance is an optional Stellar tech; no mandatory tech for a Solar System polity",
    "Solar Assembly Hall (the Concord's seat, national or world wonder); the civic Sol Federation could move here; Interplanetary Senate (building); Colony Governance's content", "A")

# ---------------------------------------------------------------- SHADOW
row("shadow", "Spycraft", "CLASSICAL", "Monarchy", "", "Law Enforcement; Diplomacy",
    "Organized spying for a ruler: Hittite agents misled Ramesses II before Kadesh (1274 BC), Sun Tzu's Art of War gives a chapter to the use of spies (5th century BC), the Arthashastra describes a state network of secret agents watching officials and markets; envoys doubled as spies, and the king's informers were the first police.",
    "searched espionage, spy, intelligence, informer, agent, scout: C2C has NO espionage tech (the Spy unit is on Writing, Spy Hideout on Monarchy, Assassin's Den on Code of Laws); Deception (Prehistoric) is personal trickery, Cryptography writing in cipher; 'Espionage' itself is taken (engine commerce type)",
    "Spy Hideout could move here; Informers' Office (building); Spymaster (unit); The Art of War (World Wonder as a book, China, 5th century BC)", "A")
row("shadow", "Watch and Ward", "MEDIEVAL", "Feudalism", "", "Warrants and Decrees",
    "Town watches and parish constables: the royal watch of Paris (1254), England's Statute of Winchester (1285) with its watch and ward and hue and cry; the constable who kept the peace was the officer who served the king's warrants.",
    "searched watch, constable, patrol, guard, night: Law Enforcement (Classical) is a state force in general, Warrants and Decrees carries the Guard unit; Town Watchmen unit (Dualism) and Town Patrol building exist; the weakest candidate of the domain for distinctness",
    "Watch House (building); Town Watchmen could move here; Belfry Watch (building); Hue and Cry (civic)", "C")
row("shadow", "Cryptanalysis", "MEDIEVAL", "Algebra", "Cryptography", "Political Philosophy",
    "Breaking ciphers by counting letter frequencies, first described by al-Kindi in 9th-century Baghdad and developed by Ibn ad-Durayhim (14th century), then reinvented by the cipher secretaries of Milan (Cicco Simonetta's rules, 1474) and Venice (Giovanni Soro, from 1506); Renaissance statecraft lived on reading other princes' letters.",
    "searched cipher, code, decipher, crypt, frequency: Cryptography (Classical) is making ciphers, Encryption and Decryption Machines are Atomic machinery, round 7's Public-Key Cryptography is Atomic; nothing covers code-breaking before machines",
    "Black Chamber (building); Cipher Office could move here; Cipher Secretary (specialist)", "A")
row("shadow", "Modern Policing", "INDUSTRIAL", "Industrial Lifestyle", "", "Criminology",
    "Salaried, uniformed, preventive police: the Paris lieutenancy of police (1667), the Thames River Police (1798), Glasgow (1800), London's Metropolitan Police (1829), New York (1845); criminology was built on police records and police laboratories (Bertillon's identification bureau at the Paris Prefecture of Police, 1882).",
    "searched police, constabulary, detective, sheriff, patrol: Law Enforcement (Classical), Deputization (frontier sheriffs) and Criminology (the science) exist; Police Station and Scotland Yard sit on Criminology; the founding of professional police forces has no tech",
    "Police Station and Scotland Yard could move here; Constabulary (building); Constable (unit); Detective Branch (building)", "A")
row("shadow", "Secret Services", "INDUSTRIAL", "Foreign Policy", "", "Guerrilla Warfare",
    "Permanent state intelligence agencies: Austria's Evidenzbureau (1850), the French Deuxieme Bureau (1871), the Russian Okhrana (1881), Britain's Secret Service Bureau (1909, later MI5 and MI6); in the Second World War SOE (1940) and OSS (1942) armed and trained resistance movements.",
    "searched secret, agency, intelligence, bureau: Intelligence Agency (Encryption Machines), Security Bureau (Psychology) and Homeland Security Agency (Fascism) are buildings; there is no espionage tech",
    "Intelligence Agency could move here; Foreign Intelligence Service (national wonder); Special Operations Agent (unit)", "B")
row("shadow", "Signals Intelligence", "ATOMIC", "Radio", "", "Decryption Machines",
    "Intercepting and reading enemy radio traffic: the Admiralty's Room 40 (1914) and the Zimmermann telegram (1917), the Polish Cipher Bureau's break of Enigma (1932); the mass of intercepted traffic is why code-breaking was mechanised (Polish bomba 1938, Bletchley bombe 1940).",
    "searched signal, intercept, sigint, listening, direction finding: Signals Intelligence Receivers building (War Simulations + Cyberwarfare) and Bletchley Park (Early Computing) are content; Decryption Machines is the machinery, not the intercept service",
    "Listening Station (building); Room 40 (World Wonder, London, 1914); Direction-Finding Station (building); Signals Intelligence Receivers could move here", "A")
row("shadow", "Strategic Reconnaissance", "ATOMIC", "Advanced Aviation", "", "Satellites",
    "Photographing an adversary's territory from high above: the U-2 overflights of the Soviet Union (from July 1956), the SR-71 (1966); the reconnaissance programme WS-117L (1956) and CORONA, which returned the first film from orbit in August 1960, drove the early American satellite effort.",
    "searched reconnaissance, spy plane, imagery, aerial photograph: Stealth (Information) hides aircraft, Satellites is the general tech, Radar detects; no tech for imagery intelligence",
    "Photographic Interpretation Center (building); High-Altitude Reconnaissance Aircraft (unit); CORONA (national project)", "B")
row("shadow", "Space Domain Awareness", "INFORMATION", "Satellite Navigation", "", "Commercial Spaceflight",
    "Tracking every object in orbit to warn of collisions and hostile acts: Project Space Track (1957), the US Space Surveillance Network, the Iridium-Kosmos collision (2009), ESA's Space Situational Awareness programme (2009); commercial launch and constellations need conjunction warnings, and a debris cascade (Kessler and Cour-Palais, 1978) is a filter for any spacefaring civilisation.",
    "searched surveillance, tracking, debris, orbit, space traffic: Mass Surveillance watches people, Satellite Navigation is positioning; Neutrino Surveillance and Deep Space Security System are late buildings; no tech for orbital traffic watch",
    "Space Surveillance Radar (building); Conjunction Assessment Center (building); Debris Tracking Network (national wonder)", "A")
row("shadow", "Privacy-Preserving Computation", "INFORMATION", "Cloud Computing", "", "Computational Sociology",
    "Computing on data without exposing it: secure multi-party computation (Yao, 1982), zero-knowledge proofs (1985), differential privacy (Dwork and others, 2006; used for the 2020 US census), fully homomorphic encryption (Gentry, 2009); social science on whole-population data needs it.",
    "searched privacy, anonymity, encryption, secure computation: round 7's Public-Key Cryptography and Digital Rights, Cyberwarfare and the Encrypted Firewall cover secrecy and law, not computation on hidden data",
    "Data Trust (building); Secure Enclave Center (building); Statistical Disclosure Office (building)", "B")
row("shadow", "Post-Quantum Cryptography", "NANOTECH", "Advanced Computers", "Public-Key Cryptography", "Quantum Computing",
    "Ciphers that resist quantum attack (Shor's algorithm, 1994, breaks today's public keys; NIST published the first standards, FIPS 203-205, in August 2024); no state can let large quantum computers exist before its secrets have moved to quantum-safe cryptography.",
    "searched quantum, cryptography, cipher, lattice: Quantum Computing and Quantum Teleportation exist, round 7's Public-Key Cryptography is the classical scheme; the real date is 2024, the era follows the tree position just before Quantum Computing",
    "Cryptographic Migration Office (building); Quantum-Safe Vault (national wonder)", "B")

# ---------------------------------------------------------------- WALL
row("wall", "Fortification", "ANCIENT", "Masonry", "", "The Arch",
    "Walled towns: Jericho's wall and tower (c. 8000 BC), the 9 km wall of Uruk (c. 2900 BC), the rammed-earth and stone walled towns of Longshan China (3rd millennium BC); the oldest true arches of the Levant are city gates (Ashkelon, c. 1850 BC; Tel Dan, c. 1750 BC).",
    "searched fort, fortif, wall, rampart, citadel, defence: C2C has NO fortification tech; Walls and Palace Walls hang on Masonry, Palisade on Carpentry, Earth Wall on Megalith Construction, High Walls on Siege Warfare, the pack's Tower of Jericho on Sedentary Lifestyle",
    "Walls could move here; Walls of Uruk (World Wonder, c. 2900 BC); Canaanite Gate of Ashkelon (World Wonder, c. 1850 BC); Gatehouse (building)", "A")
row("wall", "Fortified Camps", "CLASSICAL", "Military Training", "", "City Planning",
    "The army's standard fortified camp, dug at every halt by Roman legions (Polybius, 2nd century BC) and made permanent as legionary fortresses; many grid-planned towns grew out of them (Chester, York, Vienna, Regensburg's Castra Regina of 179).",
    "searched camp, castra, fort, garrison, legion: the Fort improvement (Mathematics), Garrison building (Leadership) and Fortified Outpost (Masonry) exist; City Planning is civil planning; no tech for military camp engineering",
    "Legionary Fortress (building); Porta Praetoria of Castra Regina (World Wonder, Regensburg, 179); the Fort improvement could move here", "B")
row("wall", "Castle Building", "MEDIEVAL", "Vassalage", "", "Feudalism",
    "Private lordly strongholds - earth-and-timber motte-and-bailey castles and early stone keeps (Doue-la-Fontaine c. 950, Langeais c. 994, the castles of Normandy and Anjou, the hilltop villages of Italian incastellamento) - were the seats from which lords held their fiefs; subdivides Vassalage -> Feudalism.",
    "searched castle, keep, motte, stronghold, donjon: Castle, Castle Keep, Citadel and Moat are buildings on Engineering or Feudalism, Krak des Chevaliers and Himeji are wonders; no tech for castle building itself",
    "Motte and Bailey (building); Castle and Castle Keep could move here; White Tower (World Wonder, London, 1078)", "A")
row("wall", "Bastion Fortification", "RENAISSANCE", "Gunpowder", "", "Colonialism",
    "The angled-bastion 'trace italienne' that defeated cannon (Sangallo's Fortezza da Basso, Florence 1534; Palmanova 1593; Vauban's works 1667-1707); small bastioned forts let Europeans hold coastal footholds overseas (Mazagan 1541, Fort Jesus at Mombasa 1593), the base of the colonial empires.",
    "searched bastion, star fort, trace italienne, Vauban: Star Fort building (Metallurgy) and Vauban as a great person exist; Gunpowder and Metallurgy are weapons techs",
    "Star Fort could move here; Palmanova (World Wonder, Venetian Republic, 1593); Fort Jesus (World Wonder, Mombasa, 1593); Military Engineer (unit)", "A")
row("wall", "Field Fortification", "INDUSTRIAL", "Barbed Wire", "", "Trench Warfare",
    "Entrenchments, redoubts and wired blockhouse lines thrown up by armies in the field: Petersburg (1864-65), Plevna (1877), the British blockhouse lines of the Boer War (1901-02), Port Arthur and Mukden (1904-05) - the school of the trenches; replaces the Barbed Wire icon on Trench Warfare.",
    "searched entrench, redoubt, blockhouse, earthwork, field works: Trench Warfare (Atomic) is the 1914-18 deadlock, Mine Warfare is mines; the Modern Earthworks building is unrelated",
    "Blockhouse (building); Redoubt (improvement); Sapper (unit)", "B")
row("wall", "Integrated Air Defense", "ATOMIC", "Aviation", "", "Radar",
    "Defending cities against aircraft with guns, fighters and a reporting network (London Air Defence Area 1917; Britain's Dowding system 1936-40); radar was invented for air defence (Watson-Watt's memorandum for the Tizard committee, February 1935, which led to Chain Home).",
    "searched air defence, anti-aircraft, flak, interceptor: Air Defense I-III are PROMOTIONS (hence the longer name), Flak Tower national wonder (Automatic Weapons + Flight), AA Missile Defenses project (Guided Weapons), the pack's Chain Home (Radar); no tech",
    "Flak Tower could move here; Fighter Control Room (building); Bentley Priory (World Wonder, Stanmore, 1936); Anti-Aircraft Battery (unit)", "A")
row("wall", "Meteoroid Shielding", "ATOMIC", "Astronautics", "", "Space Stations",
    "Bumper shields that shatter micrometeoroids and debris before they hit a hull (proposed by Fred Whipple in 1947; flown on the Giotto probe in 1985 and on the International Space Station); a crewed station cannot stay up for years without them - the first defence of a habitat against impacts.",
    "searched shield, meteor, debris, bumper: Shielding and Advanced Shielding (Transhuman) are force fields, Electromagnetic Field Shielding is radiation; Asteroid Water Shield and Cislunar Shielding buildings are late content",
    "Whipple Shield Works (building); Debris Shield (building); Asteroid Water Shield could move earlier", "B")
row("wall", "Missile Defense", "INFORMATION", "Guided Weapons", "War Simulations", "Railgun; Weaponized Lasers",
    "Intercepting ballistic and cruise missiles in flight: Nike Zeus (test intercept 1962), Moscow's A-35 (1971), Safeguard (1975), the Strategic Defense Initiative (1983), Patriot (1991), Iron Dome (2011); SDI paid for electromagnetic-launcher research, and the Airborne Laser destroyed a boosting missile in 2010.",
    "searched missile defence, anti-missile, interceptor, ABM: Missile Battery (Advanced Rocketry), AA Missile Defenses (Guided Weapons) and Anti-Missile Railgun (Railgun) are buildings or projects; no tech for missile defence",
    "Anti-Missile Railgun and Missile Battery could move here; Safeguard Complex (World Wonder, North Dakota, 1975); Interceptor Battery (building)", "A")
row("wall", "Asteroid Deflection", "INFORMATION", "Asteroid Belt Probes", "", "Asteroid Mining",
    "Changing an asteroid's orbit on purpose: NASA's DART struck Dimorphos on 26 September 2022 and shortened its orbit by about 32 minutes, ESA's Hera followed (launched 2024); learning to move a small body is the first step to mining one - subdivides Asteroid Belt Probes -> Asteroid Mining.",
    "searched deflect, asteroid, comet, NEO, spaceguard, impact: Planetary Defenses (Transhuman; shields and SDI) and the Spaceguard Survey project exist; the building Asteroid Deflection System sits on Asteroid Belt Probes; the pack wonder Spaceguard sits on Weaponized Gravity Fields, an OPTIONAL tech",
    "Asteroid Deflection System could move here; the pack wonder Spaceguard should move here from the optional Weaponized Gravity Fields; Kinetic Impactor (project); Planetary Defense Office (building)", "A")
row("wall", "Directed-Energy Deflection", "TRANSHUMAN", "Photonic Satellites", "", "Planetary Defenses",
    "Orbital phased laser arrays that ablate an asteroid's or comet's surface to push it aside (DE-STAR, Lubin and Hughes, 2013; NASA NIAC studies from 2015); a standing laser guard against late-warning comets is the last step of planetary defence.",
    "searched laser, directed energy, deflect, ablation: Weaponized Lasers and Laser Battery are weapons, Photonic Satellites are laser communications, round 7's Beamed Propulsion uses the same arrays to push sails; Planetary Defenses is the target",
    "Laser Ablation Array (national wonder); Comet Watch Station (building); the planetary-defence step of the Great Filters", "B")

# ---------------------------------------------------------------- BELL
row("bell", "Famine Relief", "CLASSICAL", "Currency", "", "Insurance",
    "Public grain reserves bought cheap in good years and sold or handed out in famine: Li Kui's equalized purchase in the state of Wei (c. 400 BC), the Han ever-normal granaries (54 BC), Rome's grain law of Gaius Gracchus (123 BC) and Augustus' prefect of the grain supply; the common store is the first insurance against disaster.",
    "searched famine, granary, grain, relief, reserve: Granary (Pottery) and Modern Granary are storage buildings, round 7's civic Grain Dole (Citizenship) is welfare; Insurance (Classical) is commercial risk transfer; no tech for state disaster reserves",
    "Ever-Normal Granary (building); Horrea Galbana (World Wonder, Rome, late 2nd century BC); Relief Commissioner (specialist)", "B")
row("bell", "Quarantine", "MEDIEVAL", "Plague Medicine", "", "Mercantilism",
    "Isolating ships, goods and travellers from plague ports: Ragusa's thirty-day rule (1377), Venice's lazaretto (1423), permanent health boards and bills of health; the long-distance trading states kept their ports open only by quarantine, and the bill of health became a paper of commerce.",
    "searched quarantine, lazaretto, isolation, health board: Plague Medicine is the plague doctor, round 7's Germ Theory carries the Isolation Hospital, the late High-Orbit Quarantine Tier exists; no tech for quarantine",
    "Lazaretto (building); Lazzaretto Vecchio (World Wonder, Venice, 1423); Health Office (building)", "A")
row("bell", "Building Codes", "INDUSTRIAL", "Firefighting", "", "Civil Engineering",
    "Enforced rules for building against fire and collapse: Hammurabi's builder laws (c. 1754 BC) are the first, London's Rebuilding Act after the Great Fire (1667) the first modern code, then Chicago after 1871 and the New York tenement laws (1867, 1901); engineered tall buildings were built to such codes.",
    "searched code, ordinance, fireproof, regulation: the building Ordinance - Fire Code sits on Civil Engineering, Fireproof Building Materials on Novus Chemistry; Fire Brigades and Firefighting fight fires, round 7's Earthquake Engineering builds against quakes; no tech for building regulation",
    "Building Inspectorate (building); Ordinance - Fire Code could move here; Fire Escapes (building)", "B")
row("bell", "Sea Rescue", "ATOMIC", "Radio", "", "Coast Guard",
    "Lifeboat services (Greathead's lifeboat 1790, the RNLI 1824, the US Life-Saving Service 1871) joined by wireless distress calls (SOS 1906, the Titanic 1912, the first Safety of Life at Sea convention 1914); the US Coast Guard was formed in 1915 by merging the Life-Saving Service with the Revenue Cutter Service.",
    "searched rescue, lifeboat, lifesaving, distress: Coast Guard (Atomic) and the Coast Guard Station exist, the Coast Guard pedia describes the national force; no tech for organized life-saving at sea",
    "Lifeboat Station (building); Lifeboat (unit); SOLAS Convention (project); the Coast Guard Station fits", "A")
row("bell", "Civil Defense", "ATOMIC", "Aviation", "", "Highway Systems",
    "Protecting civilians from air and nuclear attack: Britain's Air Raid Precautions (committee 1924, Act 1937) with shelters, sirens and blackout, the US Federal Civil Defense Administration (1950); the US Interstate network was enacted in 1956 as the National System of Interstate and Defense Highways, with the evacuation of cities among its reasons.",
    "searched civil defence, air raid, shelter, siren, evacuation: Bomb Shelters (Fission) and Bunker (Electricity) are buildings; no tech for organized civilian protection",
    "Bomb Shelters could move here; Air Raid Siren Network (building); Civil Defence Corps (unit)", "A")
row("bell", "Catastrophe Modeling", "INFORMATION", "Chaos Theory", "", "Derivatives",
    "Computer models of hurricane, earthquake and flood losses (AIR 1987, RMS 1988), proven by Hurricane Andrew (1992); they let insurers sell catastrophe risk to markets - catastrophe futures at the Chicago Board of Trade (1992), catastrophe bonds from the mid-1990s.",
    "searched catastrophe, risk, reinsurance: Insurance (Classical) and the Financial Risk Monitor building (Chaos Theory) exist; Derivatives is general finance",
    "Catastrophe Reinsurance Office (building); Risk Exchange (building)", "C")
row("bell", "Urban Search and Rescue", "INFORMATION", "Megacities", "", "Disaster Robots",
    "Specialist teams that find and free people in collapsed buildings (the US national system of 1989, after Mexico City 1985 and Armenia 1988; the UN INSARAG network, 1991); rescue robotics was born in that work (robots searched the World Trade Center rubble, 2001) - subdivides Megacities -> Disaster Robots.",
    "searched rescue, search, collapse, emergency: Disaster Robots (Information) is the machines and its pedia is military; Fire Safety and Ambulance Drone centres exist; no tech for the rescue service",
    "Rescue Training Tower (building); Search-and-Rescue Task Force (unit); Rescue Dog Kennel (building)", "B")
row("bell", "Existential Risk Studies", "INFORMATION", "Computational Sociology", "", "Synthetic Sentience",
    "The study of risks that could end or permanently cripple civilisation (Bostrom, 2002; the Future of Humanity Institute 2005, the Centre for the Study of Existential Risk 2012, the Future of Life Institute 2014; Ord, The Precipice, 2020); its chief worry is machine intelligence, so alignment research comes before artificial minds.",
    "searched existential, catastrophe, safety, risk, doom: the buildings Center for AI Safety, Center for Biotech Safety and Center for Nanotech Safety sit on Computational Sociology; no tech for the field",
    "Center for AI / Biotech / Nanotech Safety could move here; Institute for the Long-Term Future (building); Doomsday Clock (World Wonder, Chicago, 1947)", "A")
row("bell", "Space Weather Forecasting", "INFORMATION", "Lunar Bases", "", "Electromagnetic Field Shielding",
    "Predicting the solar storms that wreck power grids and endanger crews (the Carrington event 1859, the Quebec blackout 1989, the storm between Apollo 16 and 17 in August 1972; DSCOVR at L1 2015, ESA's Vigil planned for L5); crews and colonies shelter from storms they can see coming.",
    "searched space weather, solar storm, flare, geomagnetic: Electromagnetic Field Shielding carries the Radiation Storm Shelter; Long-Range Forecasting and Climate Models are terrestrial weather",
    "Space Weather Prediction Center (building); Solar Sentinel at L5 (national wonder); Radiation Storm Shelter could move here", "B")
row("bell", "Civilizational Refuges", "NANOTECH", "Lunar Colonization", "", "Planetary Colonization",
    "Sealed, self-sufficient shelters that could restart civilisation after a global catastrophe (the Svalbard Global Seed Vault 2008; refuge studies by Beckstead 2015 and Jebari 2015; the 'lunar ark' proposal of 2021); this backup argument is the most often stated reason for settling other worlds - subdivides Lunar Colonization -> Planetary Colonization.",
    "searched refuge, ark, vault, survival, backup: Svalbard Global Seed Vault (wonder), The Lunar Ark (Cryonics) and Solar Nova Survival Plan are content; no tech for refuges",
    "Civilizational Refuge (national wonder); The Lunar Ark could move here; Seed and Gene Vault (building)", "A")

# ---------------------------------------------------------------- ALTAR
row("altar", "Asceticism", "ANCIENT", "Karma", "", "Meditation",
    "Renouncing household life for austerity and discipline: the shramana movements of the Ganges plain (Mahavira, the Buddha, the Ajivikas, 6th-5th century BC), later the Christian desert hermits (Antony, c. 270); meditation as a discipline was the ascetics' practice.",
    "searched ascetic, hermit, renunciation, shramana, austerity: Meditation (Classical), round 7's Monasticism (Medieval) and civic Monastic Orders exist; Hermitage is a museum building; no tech for the renunciant life",
    "Ascetic's Cave (building); Barabar Caves (World Wonder, Bihar, c. 250 BC, cut for Ajivika ascetics); Wandering Ascetic (unit)", "B")
row("altar", "Formal Logic", "CLASSICAL", "Philosophy", "", "Theology",
    "Rules of valid inference: Aristotle's syllogistic (c. 350 BC), Stoic propositional logic (Chrysippus, 3rd century BC), the Mohist canons in China, the Nyaya school in India; medieval theology in all three Abrahamic faiths argued in its forms (Boethius' translations c. 510, kalam, scholastic disputation).",
    "searched logic, syllogism, dialectic, reason, inference: no tech named logic; the Philosophy pedia mentions logic in passing, Critical Thought (Renaissance) is the Socratic habit of doubt, Geometry the axiomatic mathematics; the closest duplicate risk is Philosophy",
    "School of Dialectic (building); the Lyceum fits; Organon (World Wonder as a book, Athens, 4th century BC)", "A")
row("altar", "Scholasticism", "MEDIEVAL", "Theology", "", "Education",
    "Systematic reasoning about faith by question and disputation: Anselm, Abelard's Sic et Non (c. 1120), Aquinas' Summa (1265-74), the Nizamiyya madrasas (from 1067), Zhu Xi's Neo-Confucian synthesis (12th century); the first universities (Bologna 1088, Paris and Oxford in the 12th century) were built to teach it.",
    "searched scholastic, disputation, madrasa, university, schoolmen: Theology, round 7's Monasticism and Education exist; Madrassa (Literature) and University (Education) are buildings; no tech for the scholastic method",
    "Disputation Hall (building); Nizamiyya of Baghdad (World Wonder, 1067); Schoolman (specialist)", "A")
row("altar", "Toleration", "RENAISSANCE", "Reformation", "", "Liberalism",
    "Living with religious difference under law: Ashoka's edicts (3rd century BC) are an early voice, then the Warsaw Confederation (1573), Akbar's house of debate (1575), the Edict of Nantes (1598) and Locke's Letter Concerning Toleration (1689), a founding text of liberalism.",
    "searched toleration, tolerance, freedom of religion, conscience: round 7's CIVIC 'Religious Toleration' (on Reformation) and the civic Secularism (Humanism) exist - this tech is their natural home, hence the shorter name; no tech",
    "the civic Religious Toleration could move here; Ibadat Khana (World Wonder, Fatehpur Sikri, 1575); Hall of Many Faiths (building)", "A")
row("altar", "Secular State", "INDUSTRIAL", "Representative Democracy", "", "Compulsory Education",
    "Separating church and state: the Virginia Statute for Religious Freedom (1786) and the First Amendment (1791), Mexico's Reform Laws (1859), France's Jules Ferry laws making state schools free, compulsory and secular (1881-82) and the 1905 law; universal schooling became compulsory where the state, not the church, ran the schools.",
    "searched secular, laicite, church and state, disestablishment: civics Secularism (Humanism) and Antireligion (Compulsory Education) exist; Humanism and Liberalism are ideas, not the institution",
    "Secular Lycee (building); Antireligion / Secularism civics fit; Laicite Charter (national wonder)", "B")
row("altar", "Comparative Religion", "INDUSTRIAL", "Research Universities", "", "Psychology",
    "The scholarly comparison of the world's religions: Max Mueller's Introduction to the Science of Religion (1873) and Sacred Books of the East (1879-1910), professorships in Geneva (1873) and the College de France (1879), the World's Parliament of Religions (Chicago, 1893); the psychology of religion (Frazer's Golden Bough 1890, William James' Varieties 1902) grew out of it.",
    "searched comparative, religious studies, history of religions, anthropology: no tech (there is no Anthropology tech either); Archeology and Psychology exist",
    "Faculty of Religious Studies (building); World's Parliament of Religions (World Wonder, Chicago, 1893); Sacred Books Library (building)", "B")
row("altar", "Cosmism", "INDUSTRIAL", "Romanticism", "", "Rocketry",
    "The Russian philosophy of humanity's cosmic task (Nikolai Fyodorov's 'Common Task', 1870s-1903; Vernadsky's noosphere), whose librarian-founder guided the young Konstantin Tsiolkovsky in Moscow; Tsiolkovsky's 1903 paper on reaction devices founded astronautics, and cosmist enthusiasm carried into the Soviet rocket pioneers (GIRD, 1931).",
    "searched cosmism, cosmic, space philosophy: Cosmic Perspective (Stellar) is the endgame outlook, Transhumanism and Utopia Destiny late ideas; Tsiolkovsky is a great person; no tech for the early space philosophy",
    "Interplanetary Society (building; Moscow, 1924); Tsiolkovsky House (World Wonder, Kaluga); Great Person Tsiolkovsky fits", "A")
row("altar", "Interfaith Movement", "ATOMIC", "Human Rights", "", "Minority Rights",
    "Organized dialogue among religions: the World Congress of Faiths (1936), the World Council of Churches (1948), the Second Vatican Council's Nostra Aetate (1965), the Assisi day of prayer (1986); clergy of many faiths marched together in the civil-rights movement (Heschel with King at Selma, 1965).",
    "searched interfaith, ecumenical, dialogue, syncretism: civic Neo-Syncretism (Synergetics) and Counterculture exist; no tech; weakest link of the domain",
    "Interfaith Center (building); Parliament of the World's Religions (World Wonder, Chicago, 1893 and 1993)", "C")
row("altar", "Bioethics", "ATOMIC", "Genetics", "", "Gene Manipulation",
    "The ethics of medicine and the life sciences as institutions: the Nuremberg Code (1947), the Declaration of Helsinki (1964), the Harvard brain-death criteria (1968), the Hastings Center (1969), the Belmont Report (1979); the Asilomar conference (1975) set the rules under which genetic engineering went ahead.",
    "searched ethics, bioethics, consent, review board: Gene Jurisprudence (Nanotech) is law on gene editing, round 7's Human Rights is law; borders the Remedy thread - the coordinator decides",
    "Ethics Committee (building); Hastings Center (building); Asilomar Conference (event)", "B")
row("altar", "Astroethics", "STELLAR", "Astroecology", "", "Planetary Terraforming; Cultural Evolution",
    "The ethics of other worlds: whether Mars has rights against terraforming (McKay, 1990), who may own the Moon (Milligan, 2015), planetary protection (Outer Space Treaty article IX, 1967; COSPAR policy); remaking a world needs an ethic shared by all its settlers.",
    "searched ethics, planetary protection, cosmic, stewardship: Cosmic Perspective (Stellar) is a general outlook, Astroecology the science, Gaia Ecology; civic Phronesis (Cultural Evolution) exists; no tech for space ethics",
    "Planetary Protection Office (building); Council of Worlds' Ethics (national wonder); a Concord resolution", "A")

HEAD = ["domain", "type", "name", "era", "from", "also", "to", "note", "dup_check", "unlocks", "rank"]
with open(OUT, "w", encoding="utf-8", newline="") as f:
    f.write("\t".join(HEAD) + "\n")
    for r in R:
        assert not any("\t" in c or "\n" in c for c in r), r
        f.write("\t".join(r) + "\n")
print(len(R), "rows ->", os.path.abspath(OUT))

# ---- checks against the live tree
rows = list(csv.reader(open(os.path.join(HERE, "techs_live.tsv"), encoding="utf-8"), delimiter="\t"))[1:]
byname = {}
for t in rows:
    if t[5] == "0":
        byname[t[1].split(" [r7")[0]] = t
opt = set("Shamanism;Druidic Traditions;Tengriism;Megafauna Domestication;Mesopotamism;Kemetism;Yoruba;Shinto;Ngaiism;Andeanism;Zoroastrianism;Canaanism;Hinduism;Judaism;Rodnovera;Asatru;Buddhism;Hellenism;Naghualism;Waterproof Concrete;Confucianism;Taoism;Jainism;Christianity;Islam;Voodoo;Clockpunk;Sikhism;Lead Glass;Baha'i;Steampunk;Mormon;Cao Dai;Dieselpunk;Scientology;Atompunk;Nanopunk;Biopunk;Cyberpunk;Crystalpunk;Spacepunk;Colony Governance;Weaponized Gravity Fields;Astroanthropology;Singularity Stabilization;Megastrong Alloys;Phasing".split(";"))
ok = True
for r in R:
    fx = None
    for col, names in (("from", [r[4]]), ("also", [x.strip() for x in r[5].split(";") if x.strip()]), ("to", [x.strip() for x in r[6].split(";") if x.strip()])):
        for n in names:
            if n not in byname:
                print("!! %s: %s '%s' not an enabled tech" % (r[2], col, n)); ok = False; continue
            x = int(byname[n][3])
            if n in opt and col != "to":
                print("!! %s: %s '%s' is OPTIONAL" % (r[2], col, n)); ok = False
            if col == "from":
                fx = x
            if col == "to" and fx is not None and x <= fx:
                print("!! %s: to '%s' x%d not right of from x%d" % (r[2], n, x, fx)); ok = False
    tos = ["%s x%s" % (n.strip(), byname[n.strip()][3]) for n in r[6].split(";") if n.strip() in byname]
    print("%-7s %-31s %-11s from %s x%s -> %s" % (r[0], r[2], r[3], r[4], byname.get(r[4], ["", "", "", "?"])[3], "; ".join(tos)))
print("CHECK", "OK" if ok else "FAILED")
