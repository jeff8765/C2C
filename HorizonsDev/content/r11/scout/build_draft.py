"""Coordinator's picks -> content\\r11\\TECH_DRAFT_R11.tsv  (thread, priority, and the scout's weave row).

priority: must  = the thread's line; the architect places it unless the grid truly has no legal cell
          spare = placed only where a must had to be dropped or a new column needs filling (MIN_PER_NEW_COLUMN)
A name may carry "@domain" when the row comes from another domain's scout rows.
"""
import csv, glob, os, collections

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(D), "TECH_DRAFT_R11.tsv")

PICKS = [
    # code, thread, domain, must, spare
    ("RW", "the Sword", "sword", "Military Treatises; Free Companies; Pike Squares; Military Drill; General Staff; Operational Art; Network-Centric Warfare; Spacepower Doctrine", "Air Power Doctrine; Nuclear Strategy; Human-Machine Teaming"),
    ("RP", "the Powder", "powder", "Fire Lances; Cannon Founding; Gunnery; War Rockets; Percussion Ignition; Solid Propellants; Explosive Excavation", "Powder Mills; Smokeless Powder; Bomb Disposal"),
    ("RH", "the Saddle", "saddle", "Pastoral Nomadism; Camel Saddles; Riding Academies; Veterinary Schools; Ranching; Livestock Genomics; Legged Robots", "Furusiyya; Farm Tractors"),
    ("RC", "the Crown", "crown", "Court Ceremonial; Coronation Rites; Orders of Knighthood; Court Society; National Symbols; Self-Determination; Digital Statehood", "Laws of Succession; Symbolic Monarchy; Planned Capitals"),
    ("RF", "the Forum", "forum", "Mixed Constitution; Thing Assemblies; Pamphleteering; Political Parties; Mass Petitions; Opinion Polling; Citizens' Assemblies; Intergenerational Representation", "Secret Ballot; Digital Deliberation"),
    ("RM", "the Trek", "trek", "Daughter Colonies; Frontier Settlement; Diasporas; Mass Emigration; Refugee Protection; Founder Populations", "Settler Covenants; Guest Work"),
    ("RG", "the Guild", "guild", "Collegia; Arsenal Production; Putting-Out System; Factory System; Scientific Management; Occupational Safety; Telerobotics", "Factory Acts; Basic Income"),
    ("RB", "the Bazaar", "bazaar", "Market Wardens; Trade Fairs; Department Stores; Mail Order; Consumer Protection; Electronic Commerce; Personal Fabrication", "Chain Stores; Shopping Arcades"),
    ("RU", "the Courier", "courier", "Merchant Couriers; Public Post; Postal Reform; Materials Handling; Operations Research; Supply Chains; Orbital Refueling", "Automatic Identification; Drone Delivery"),
    ("RJ", "the Jewel", "jewel", "Goldsmithing; Enamelling; Gem Cutting; Royal Manufactories; Synthetic Gems; Diamond Synthesis; Microgravity Crystal Growth", "Pearl Culture"),
    ("RK", "the Kiln", "kiln", "Porcelain Making; Plate Glass; Optical Glass; Glass Fiber; Technical Ceramics; Thermal Protection Systems; Regolith Glass", "Sanitary Ceramics"),
    ("RO", "the Harbor", "harbor", "Artificial Harbors; Free Ports; Enclosed Docks; Steam Dredging; Coastal Engineering; Ocean Launch Platforms; Lunar Landing Fields", "Pilotage"),
    ("RD", "the Cradle", "cradle", "Midwifery; Foundling Hospitals; Obstetrics; Child Protection; Family Planning; Gerontology; Spaceborn Childhood", "Filial Piety; Paediatrics; Artificial Wombs"),
    ("RA", "the Alms", "alms", "Almsgiving; Pious Endowments; Poor Relief; Mutual Aid; Philanthropy; Welfare State; Life-Support Rights", "Development Aid; Cash Transfers"),
    ("RT", "the Tomb", "tomb", "Catacomb Burial; Mausolea; Parish Registers; Garden Cemeteries; Remembrance; Ancient DNA; Digital Afterlife", "Palliative Care"),
    ("RE", "the Feast", "feast", "New Year Festivals; Civic Festivals; Carnival Season; Pleasure Gardens; World Exhibitions; Mega-Events; Station Festivals", "Public Holidays; Crowd Dynamics"),
    ("RL", "the Tongue", "tongue", "Lexicography; Standard Languages; Sign Languages; Decipherment; Constructed Languages; Machine Translation; Interspecies Communication; Colony Dialects", "Phonetics; Speech Recognition"),
    ("RY", "the Street", "street", "Planned Towns; Boulevard Planning; Garden Cities; New Towns; Slum Upgrading; Arcology Theory; Space Settlement Design", "Municipal Wards; Ideal Cities; Zoning"),
    ("RN", "the Net", "net", "Fish Salting; Herring Fishery; Salt Cod Trade; Fish Hatcheries; Fisheries Science; Fisheries Management; Habitat Aquaculture", "Steam Trawling; Ocean Afforestation"),
    ("RZ", "the Dome", "dome", "Star Catalogues; Naked-Eye Observatories; Celestial Mechanics; Astrophotography; Heliophysics; Space Telescopes; Multi-Messenger Astronomy; Hypertelescopes", "Astronomical Tables; Stellar Astrophysics; Sky Surveys"),
    ("RX", "the Helix", "helix", "Cell Theory; Natural Selection; Mendelian Inheritance; DNA Sequencing; Genome Editing; Gene Drives; Extremophile Engineering", "Plant Hybridization; Virology; Population Genetics"),
    ("RR", "the Gear", "gear", "Automata; Ingenious Devices; Programmable Automata; Feedback Control; Numerical Control; Microelectromechanical Systems; Swarm Robotics; Self-Repairing Machines", "Hydraulic Machinery; Soft Robotics"),
    ("RV", "the Screen", "screen", "Camera Obscura; Magic Lantern; Documentary Film; Videotape; Overview Imagery; Digital Imaging; Volumetric Capture", "Stereoscopy; Synthetic Media"),
    ("RQ", "the Quest", "quest", "Pressure Physiology; Polar Exploration; Stratospheric Ballooning; Bathyscaphes; Analog Missions; Crewed Outer-Planet Expeditions", "Speleology; Antarctic Science"),
    ("LB", "the Beacon", "beacon", "Street Lighting; Lighthouse Optics; Arc Lighting; Gas-Discharge Lamps; Laser Machining; Solid-State Lighting; Orbital Reflectors", "Argand Lamp; Laser Ranging; Circadian Lighting"),
    ("LF", "the Frost", "frost", "Artificial Cold; Ice Trade; Gas Liquefaction; Cryopreservation; Laser Cooling; Cryogenic Depots; Induced Torpor", "Ice Houses; Superfluidity"),
    ("LQ", "the Quantum", "quantum", "Air Pressure; Statistical Mechanics; Field Theory; Solid-State Physics; Particle Physics; Quantum Entanglement; Dark Matter Searches", "Impetus Theory; Electrostatics; Quantum Gravity Tests"),
    ("LE", "the Ledger", "ledger", "Price Theory; Political Arithmetic; Marginalism; National Accounts; Game Theory; Mechanism Design; Natural Capital Accounts", "Agent-Based Economics"),
    ("LM", "the Mirror", "mirror", "Gymnasia; Barbering; Dentistry; Physical Culture; Plastic Surgery; Microgravity Fitness", "Wash-Houses; Aerobic Fitness"),
    ("LA", "the Fathom", "fathom", "Diving Bell; Helmet Diving; Submarine Cables; Saturation Diving; Offshore Engineering; Underwater Habitats@quest; Extraterrestrial Submersibles", "Hydrothermal Vents; Liquid Breathing"),
]

rows = {}
for f in sorted(glob.glob(os.path.join(D, "candidates_r11-scout-*.tsv"))):
    with open(f, encoding="utf-8", errors="replace", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            rows[(r["domain"].strip().lower(), r["name"].strip().lower())] = r

out = []
seen_type = {}
problems = []
for code, thread, dom, must, spare in PICKS:
    for prio, lst in (("must", must), ("spare", spare)):
        for nm in [x.strip() for x in lst.split(";") if x.strip()]:
            d = dom
            if "@" in nm:
                nm, d = nm.split("@")
            r = rows.get((d, nm.lower()))
            if r is None:
                problems.append("NOT FOUND %s / %s" % (d, nm)); continue
            t = r["type"].strip()
            if t in seen_type:
                problems.append("TYPE TWICE %s (%s and %s)" % (t, seen_type[t], code)); continue
            seen_type[t] = code
            out.append([code, thread, prio, t, r["name"].strip(), r["era"].strip().upper(), r["from"].strip(), r["also"].strip(), r["to"].strip(), r["note"].strip(), r["unlocks"].strip(), r["rank"].strip(), d])

with open(OUT, "w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh, delimiter="\t", lineterminator="\n")
    w.writerow(["batch", "thread", "priority", "type", "name", "era", "from", "also", "to", "note", "unlocks", "scout_rank", "scout_domain"])
    w.writerows(out)

ERA = ["ANCIENT", "CLASSICAL", "MEDIEVAL", "RENAISSANCE", "INDUSTRIAL", "ATOMIC", "INFORMATION", "NANOTECH", "TRANSHUMAN", "STELLAR"]
for prio in ("must", "spare"):
    c = collections.Counter(r[5] for r in out if r[2] == prio)
    print(prio, sum(c.values()), " ".join("%s=%d" % (e[:3], c[e]) for e in ERA), {k: v for k, v in c.items() if k not in ERA})
print("threads", len(PICKS), "problems", problems)
