"""rows.py : writes scout/candidates_r8-scout-stellar.tsv from the ROWS below (one dict per candidate) and checks
from/also/to display names against tech_tree_r8.tsv (enabled techs), column order and (R8) references."""
import csv, re
R8 = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/content/r8"
HDR = ["domain", "type", "name", "era", "from", "also", "to", "note", "dup_check", "unlocks", "rank"]

# col = suggested column (not written to the table, used for the checks and the pages)
ROWS = [
# ---------------------------------------------------------------- swarm_late
dict(domain="swarm_late", name="Gossamer Structures", era="TRANSHUMAN", col=131,
 frm="Photonic Satellites", also="Beamed Propulsion", to="Statites; Atomic Scale Engineering",
 note="Membranes and inflatables far thinner than anything that could survive a launch: the Echo 1 balloon satellite of aluminized Mylar (12 August 1960), K. Eric Drexler's proposal to make solar sails of aluminium film about a tenth of a micrometre thick in space itself because they are too fragile to launch (AIAA paper and MIT thesis, 1979), NASA's Gossamer Spacecraft Initiative (late 1990s; C. Jenkins ed., Gossamer Spacecraft, AIAA 2001) and JAXA's IKAROS, the first solar sail flown between planets (launched 21 May 2010); the hovering sails of Statites and the thin, never-loaded structures of Atomic Scale Engineering are films of this kind, made by the square kilometre.",
 dup="Beamed Propulsion (r7: lasers push sails), Statites (r7: sails that hover), Photonic Satellites (laser links), Atomic Scale Engineering (Stellar x138: atom-precise thin structures, the next step), Megastructure Engineering (size, not thinness); buildings Lightsail Film Works and The Great Lightsail Regatta (both on Photonic Satellites) exist; searched gossamer, membrane, film, sail, inflat: no tech",
 unl="Lightsail Film Works (exists, could move); Vapour-Deposition Film Mill (building); Inflatable Truss Yard (building); Holmdel Horn Antenna (World Wonder, New Jersey, 1959, built for the Echo balloons)",
 rank="A"),
dict(domain="swarm_late", name="Reversible Computing", era="TRANSHUMAN", col=130,
 frm="Terra Computer", also="Quantum Computing", to="Stellar Computing",
 note="Computing that throws no information away and so need not pay the heat that erasing it costs: Rolf Landauer showed that erasing one bit dissipates at least kT ln 2 (IBM Journal, 1961), Charles Bennett that any computation can in principle be done reversibly (1973), Edward Fredkin and Tommaso Toffoli designed conservative logic gates (1982) and Antoine Berut and colleagues measured the Landauer limit in the laboratory (Nature, 2012); a computer wrapped round a star (Robert Bradbury's Matrioshka brain, late 1990s; Anders Sandberg, 1999) is limited by the heat it can shed, so Stellar Computing needs logic near this limit.",
 dup="Nanoelectronics (its pedia names reversible computing in one sentence as the ultimate limit; it is the device technology), Quantum Computing, DNA Computing, Optronics, Terra Computer (planetary supercomputer), Stellar Computing (the use, not the logic); searched reversib, landauer, adiabatic, thermodyn: no tech",
 unl="Adiabatic Logic Foundry (building); Landauer Institute (national wonder); Cold Compute Vault (building); Computronium Titan (exists, on Stellar Computing)",
 rank="B"),
dict(domain="swarm_late", name="Interplanetary Power Beaming", era="STELLAR", col=138,
 frm="Beamed Propulsion", also="Statites", to="Star Lifting",
 note="Sending energy instead of fuel between worlds: after Glaser's solar power satellite (Orbital Solar Power) came laser power to carry a lunar base through the two-week night (Geoffrey Landis, Journal of Propulsion and Power, 1992), the kilometre-wide phased laser arrays of Philip Lubin's group (DE-STAR 2013, the Breakthrough Starshot roadmap 2016), Caltech's MAPLE test in orbit (2023) and ESA's SOLARIS study (from 2022); a swarm is useless until its energy can be delivered, and star lifting as David Criswell described it (1985) drives matter off the Sun with the Sun's own energy collected and sent back as beams and currents.",
 dup="Orbital Solar Power (r7 Nanotech: Glaser's satellite beaming to the ground), Beamed Propulsion (r7: beams that push craft), Photonic Satellites (laser communication), Solar Ordnance (storing light), Directed-Energy Deflection (R8 state: lasers that push asteroids); buildings Energy Beam Network (Photonic Satellites), Power Beaming Relay (FB9), Statite Power Constellation (TD) exist; searched beam, power, laser, rectenna, grid: no tech",
 unl="Energy Beam Network and Statite Power Constellation (exist, could move); Rectenna Field (improvement for space cities); Mercury Beam Station (national wonder); Solar Grid Exchange (building)",
 rank="A"),
dict(domain="swarm_late", name="Solar Foundries", era="STELLAR", col=142,
 frm="Molecular Assembly", also="Statites; Mercury Disassembly (R8)", to="Astroengineering",
 note="Factories near the Sun that turn planetary rock into swarm collectors with sunlight alone, each new collector powering the next: Gerard O'Neill's solar furnaces for refining in space (The High Frontier, 1976), the great solar furnace at Odeillo in the Pyrenees as their earthly model (completed 1970), and Stuart Armstrong and Anders Sandberg's estimate that self-reinforcing industry on Mercury could finish a swarm within decades (Acta Astronautica, 2013); Astroengineering's swarm is built by such foundries, not launched from Earth.",
 dup="Molecular Assembly (the assembler, not the industry), Self-Replicating Machines (r7: the principle), Mercury Disassembly (R8 matter: mining the planet), Star Lifting, Astroengineering; buildings Swarm Fabrication Commons (OH, Molecular Assembly) and Mercurian Assembler Solar Fields (FB4) exist; searched foundr, furnace, swarm, collector: no tech",
 unl="Swarm Fabrication Commons and Mercurian Assembler Solar Fields (exist, could move); Collector Foundry (building); Odeillo Solar Furnace (World Wonder, Font-Romeu-Odeillo, France, 1970); Collector Mass Driver (building)",
 rank="B"),
dict(domain="swarm_late", name="Swarm Orchestration", era="STELLAR", col=140,
 frm="Statites", also="Astrogation Constellation", to="Astroengineering",
 note="Steering billions of free-flying collectors so that none strikes or shadows another: Freeman Dyson's 'loose collection or swarm of objects' round a star (Science, 1960) is a traffic problem before it is a power plant; JPL and Caltech designed 100-gram spacecraft to fly in swarms (Hadaegh and others, IEEE Systems Journal, 2016) and SpaceX's Starlink satellites already make tens of thousands of automatic avoidance manoeuvres a year (reported 2024); without autonomous coordination on this scale Astroengineering cannot assemble a swarm at all.",
 dup="Astrogation Constellation (navigating single craft), Smart Dust (sensor motes), Statites, Astroengineering; the swarm buildings Swarm Collector Station, Swarm Computation Relay and the victory's Dyson Swarm Coordinator exist; searched swarm, orchestr, coordinat, traffic, constellation: no tech",
 unl="Swarm Traffic Centre (building); Collision-Avoidance Mesh (building); Shadow Ledger Office (national wonder); Swarm Collector Station (exists, could move)",
 rank="A"),
dict(domain="swarm_late", name="Waste-Heat Engineering", era="STELLAR", col=143,
 frm="Thermal Negation", also="Reversible Computing (R8)", to="Stellar Computing",
 note="Every watt a civilization uses must leave it as infrared: Dyson pointed out (1960) that a swarm would glow warm and could be found that way, searches followed in IRAS data (Richard Carrigan, 2009), the G-HAT survey (Jason Wright, Roger Griffith and others, 2014-15) and Project Hephaistos (Matias Suazo and others, 2024, seven candidates), and the nested shells of Bradbury's Matrioshka brain each radiate the heat of the shell inside; Stellar Computing is a problem of radiators as much as of logic.",
 dup="Thermal Negation (cold and absolute zero), Frost Beams, Stellar Computing; buildings Cislunar Cooling System and Orbital Heat Sink exist; searched heat, radiat, thermal, infrared, cooling: no tech",
 unl="Radiator Wing Array (building); Infrared Survey Observatory (national wonder); Orbital Heat Sink (exists, could move); Cold Shell (building)",
 rank="C"),
dict(domain="swarm_late", name="Stellar Husbandry", era="STELLAR", col=145,
 frm="Star Lifting", also="", to="Stellar Engine; Kardashev Ascension",
 note="Managing the Sun itself for the long future: David Criswell coined 'stellar husbandry' for lifting mass off the Sun so that it burns more slowly and shines far longer (in Finney and Jones eds., Interstellar Migration and the Human Experience, 1985); Viorel Badescu and Richard Cathcart classified the stellar engines that would follow (JBIS, 2000) and Matthew Caplan's design drives a star with the very mass lifted from it (Acta Astronautica, 2019) - so Stellar Engine needs husbandry, and a civilization that lives on its star's whole output must first take that star into its keeping.",
 dup="Star Lifting (taking matter from the Sun; pedia 'solar mining'), Stellar Engine (moving the star), Artificial Stars, Kardashev Ascension; Solar Core Probe exists; searched husband, stellar, sun, lifetime: no tech",
 unl="Solar Steward's Office (national wonder); Coronal Mass Bank (building); Heliostat Throttle (World Wonder near the Sun); Solar Core Probe (exists, could move)",
 rank="A"),
# ---------------------------------------------------------------- voyage_late
dict(domain="voyage_late", name="Interstellar Precursors", era="TRANSHUMAN", col=130,
 frm="Kuiper Belt Exploration", also="Astrogation Constellation", to="Gravitational Lensing",
 note="Probes sent out of the Sun's bubble to sample the space between the stars: Voyager 1 crossed the heliopause on 25 August 2012 and Voyager 2 on 5 November 2018, JPL's TAU study (1987) planned a craft to 1,000 astronomical units, and the Johns Hopkins APL Interstellar Probe study for NASA (Ralph McNutt and others, 2019-22) a probe to the very local interstellar medium within fifty years; the Solar Gravitational Lens telescope at 550 AU (Slava Turyshev's NASA NIAC study, phase III 2020) is the first destination such precursors open.",
 dup="Kuiper Belt Exploration (the belt, not beyond), Asteroid Belt Probes, Pulsar Navigation (r7), Gravitational Lensing (r7: the telescope); buildings Interstellar Probe (Astrogation Constellation), Heliopause Beacon (FB10), Voyager Program (Information) exist; searched probe, precursor, heliopause, interstellar: no tech",
 unl="Interstellar Probe and Heliopause Beacon (exist, could move); Heliopause Sampling Station (building); Thousand-AU Probe (project)",
 rank="A"),
dict(domain="voyage_late", name="Induced Torpor", era="TRANSHUMAN", col=131,
 frm="Cryonics", also="Neuron Engineering", to="Generation Ships",
 note="A reversible, hibernation-like sleep for living people: SpaceWorks studied torpor habitats for Mars crews for NASA's NIAC programme (John Bradford; phase I 2013, phase II 2016), and in June 2020 two teams found the brain cells that switch torpor on and induced it in mice and even in rats, which never hibernate (Takahashi, Sakurai and others; Hrvatin, Greenberg and others; Nature); Goddard's ark of 1918 already carried a sleeping crew, and a worldship can carry more people than it can feed only if some of them sleep.",
 dup="Cryonics (Transhuman: freezing; pedia about cryogenics; carries the Lunar Ark), Generation Ships (r7), Closed Ecosystems; buildings Triton Cryostasis Vaults, Kuiper Cryovault exist; searched torpor, hibernat, stasis, sleep, suspend: no tech",
 unl="Torpor Ward (building); Sleeper Berth Deck (building for worldship yards); Triton Cryostasis Vaults (exists, could move); Hibernaculum (national wonder)",
 rank="B"),
dict(domain="voyage_late", name="Worldship Societies", era="STELLAR", col=137,
 frm="Closed Ecosystems", also="Social Calculus", to="Generation Ships",
 note="How a few thousand people can stay a healthy, skilled and peaceable society for centuries in one hull: Ben Finney, who had sailed on the Hokule'a to Tahiti (1976), and Eric Jones edited Interstellar Migration and the Human Experience (1985); Andreas Hein and colleagues revisited the world ship (JBIS, 2012), Cameron Smith put a founding population at 14,000 to 44,000 (Acta Astronautica, 2014), Frederic Marin and Camille Beluffi's simulations allowed as few as 98 under strict rules (JBIS, 2018), and the Initiative for Interstellar Studies' Project Hyperion studies the whole ship; Generation Ships needs this social design as much as engines.",
 dup="Generation Ships (r7: the ship; its pedia names the question in one sentence), Closed Ecosystems, Closed Economies (Stellar: a sealed economy), Social Calculus, Cultural Evolution; Worldship Yard and Worldship Provisioning Yard exist; searched worldship, generation, crew, population, society: no tech",
 unl="Shipboard Council (building); Founders' Registry (national wonder: gene and skill ledger); Hokule'a (World Wonder, Honolulu, 1976); Worldship Provisioning Yard (exists)",
 rank="A"),
dict(domain="voyage_late", name="Interstellar Deceleration", era="STELLAR", col=140,
 frm="Magnetic Sails", also="Generation Ships; Beamed Propulsion", to="Planet Scouting",
 note="Stopping at another star without carrying the fuel to brake: Robert Forward's staged light sail that turns the home laser's beam back on the ship (Journal of Spacecraft and Rockets, 1984), Robert Zubrin and Dana Andrews' magnetic sail that brakes against the interstellar medium (same journal, 1991), Nikolaos Perakis and Andreas Hein's paired magnetic and electric sails for Project Dragonfly (Acta Astronautica, 2016) and Rene Heller and Michael Hippke's braking by the light and gravity of Alpha Centauri (Astrophysical Journal Letters, 2017); Planet Scouting means settling, and a ship that cannot stop only flies past.",
 dup="Magnetic Sails (Nanotech: propulsion by the solar wind), Beamed Propulsion (r7: acceleration), Antimatter Rockets, ACNP Propulsion, Generation Ships; searched decelerat, brake, magsail, arrival: no tech",
 unl="Magsail Loom (building); Braking Sail Yard (building); Arrival Planning Office (national wonder); a braking stage for the six worldships",
 rank="A"),
dict(domain="voyage_late", name="Embryo Colonization", era="STELLAR", col=141,
 frm="Generation Ships", also="Cryonics", to="Ecosynthesis",
 note="Sending people, animals and plants as frozen embryos with machines to raise them: the first child born from a frozen embryo (Melbourne, March 1984), J. B. S. Haldane's word ectogenesis (Daedalus, 1924), premature lambs kept four weeks in an artificial womb (Emily Partridge and others, Nature Communications, 2017) and Adam Crowl, John Hunt and Andreas Hein's case that embryos remove the need for fast crewed ships (JBIS, 2012); seeding other worlds with life (Ecosynthesis) beyond microbes needs exactly such frozen arks. Its ethics are disputed.",
 dup="Cryonics, Generation Ships, Ecosynthesis (directed panspermia of microbes), Quadruple Helix; buildings Uterine Replicator (Nanotech), Kuiper Cryovault, Cislunar Germline Vault exist; round 3's seed-ship units exist; searched embryo, ectogen, womb, seed ship, ark: no tech",
 unl="Embryo Ark (unit, a worldship variant); Robotic Nursery (building); Cislunar Germline Vault (exists, could move); Frozen Ark Repository (national wonder, after the Frozen Ark project, Nottingham, 2004)",
 rank="B"),
dict(domain="voyage_late", name="Interstellar Laser Links", era="STELLAR", col=140,
 frm="Photonic Satellites", also="Interplanetary Internet", to="Planet Scouting",
 note="Talking across light-years: NASA's Deep Space Optical Communications experiment on the Psyche probe sent the first laser data from deep space (first light 14 November 2023, a video from 31 million km that December), Claudio Maccone showed that the Sun's gravitational lens could carry a link to a nearby star on little power (Deep Space Flight and Communications, 2009), and a laser link home is part of every Breakthrough Starshot design (from 2016); scouting another planetary system is worth nothing until its reports can come back.",
 dup="Photonic Satellites (laser links in Earth orbit), Interplanetary Internet (r7: delay-tolerant networking inside the Solar System), Gravitational Lensing (r7: the telescope), Pulsar Navigation; buildings Oort Relay Chain (AO), Deep Survey Relay Cluster (FB8) exist; searched laser, communic, link, relay, optical: no tech",
 unl="Oort Relay Chain (exists, could move); Kilometre Aperture Array (national wonder); Optical Ground Station (building, after Table Mountain, California, 2023); Starlight Mail (event chain)",
 rank="B"),
dict(domain="voyage_late", name="Self-Replicating Probes", era="STELLAR", col=139,
 frm="Self-Replicating Machines", also="Astrogation Constellation", to="Planet Cracking",
 note="Probes that build copies of themselves from the matter of each new star system: John von Neumann's universal constructor (lectures 1948-49), Ronald Bracewell's messenger probes (Nature, 1960), Robert Freitas's REPRO design for a self-reproducing interstellar probe (JBIS, 1980) and Frank Tipler's use of such probes in the argument over Fermi's paradox (1980); Planet Cracking, automated industry 'ready to deploy upon arrival in a star system', is this machine's work.",
 dup="Self-Replicating Machines (r7: the principle, inside the Solar System), Planet Cracking (exomining), ACNP Propulsion (carries the Bracewell Probes wonder, which is not self-replicating); Seed Factory and Pathfinder Probe Foundry exist; searched replicat, von neumann, probe: no tech",
 unl="Bracewell Probes (exists, could move); Probe Seed Foundry (building); REPRO Assembly Yard (national wonder); Pathfinder Probe Foundry (exists)",
 rank="B"),
# ---------------------------------------------------------------- garden_late
dict(domain="garden_late", name="Artificial Magnetospheres", era="TRANSHUMAN", col=132,
 frm="Hypermagnetics", also="Electromagnetic Field Shielding", to="Planetary Terraforming; Lunar Terraforming",
 note="Giving a world without a magnetic field a shield against the solar wind that strips its air: Mars lost its global field some four billion years ago and the MAVEN orbiter measured the loss (from 2014), Jim Green and colleagues proposed a magnetic dipole at the Mars-Sun L1 point that would let the atmosphere thicken (NASA Planetary Science Vision 2050 workshop, 2017), and Ruth Bamford and colleagues weighed a plasma ring along the orbit of Phobos (Acta Astronautica, 2022); an atmosphere made for Mars or the Moon will not stay without such a shield.",
 dup="Electromagnetic Field Shielding (Nanotech: shields craft and shelters), Hypermagnetics (strong fields), Shielding / Advanced Shielding (arcology domes), Planetary Terraforming; buildings Ganymedean Magnetic Haven, Magnetospheric Berth Array, Magnetospheric Tether Array exist; searched magnetosph, dipole, magnetic, shield: no tech",
 unl="L1 Dipole Shield (World Wonder, Mars-Sun L1); Phobos Plasma Torus (World Wonder); Ganymedean Magnetic Haven (exists); Aurora Watch Station (building)",
 rank="A"),
dict(domain="garden_late", name="Volatile Import", era="STELLAR", col=136,
 frm="Comet Harvesting", also="Nuclear Pulse Propulsion", to="Planetary Terraforming; Lunar Terraforming",
 note="Bringing water, nitrogen and hydrogen from the outer Solar System to the dry inner worlds: Robert Zubrin and Christopher McKay proposed steering ammonia-rich bodies from the outer system into Mars with nuclear rockets (AIAA 1993; JBIS 1997), Martyn Fogg surveyed such imports (Terraforming: Engineering Planetary Environments, 1995) and Paul Birch planned to turn Venus's carbon dioxide into water and graphite with imported hydrogen (JBIS, 1991); Mars and the Moon cannot be given air and seas from their own small stocks of volatiles.",
 dup="Comet Harvesting (r7: mining comets), Asteroid Extraction, Kuiper Belt Exploration, Planetary Terraforming; buildings Venus Hydrogen Bombardment, Terraforming Volatiles Exchange, Jovian Volatiles Importer, Cometary Volatile Refinery exist; searched volatil, import, comet, bombard, ice: no tech",
 unl="Venus Hydrogen Bombardment and Jovian Volatiles Importer (exist, could move); Comet Steering Station (building); Kuiper Ice Convoy (project); Ammonia Impactor Fleet (national wonder)",
 rank="A"),
dict(domain="garden_late", name="Atmospheric Oxygenation", era="STELLAR", col=138,
 frm="Planetary Terraforming", also="", to="Lunar Terraforming",
 note="Filling a warmed world's air with oxygen: Christopher McKay, Owen Toon and James Kasting reckoned that warming Mars might take a century but oxygenating it by photosynthesis some hundred thousand years (Nature, 1991), the MOXIE instrument on Perseverance made the first oxygen on Mars on 20 April 2021 (122 grams in all), and oxygen can be won by electrolysis of molten oxides (Donald Sadoway's group, MIT, 2000s); Geoffrey Landis's thin oxygen atmosphere for the Moon, quoted in Lunar Terraforming, is made this way.",
 dup="Planetary Terraforming (warming), Artificial Photosynthesis (fuels and carbon fixation), Ecopoiesis (R8 life: pioneer microbes), Lunar Terraforming; buildings Martian Ecopoiesis Bureau, Venus Biotic Atmosphere, Selenian Atmosphere Watch exist; searched oxyg, breath, atmosph, moxie: no tech",
 unl="Oxygen Works (building, after MOXIE); Regolith Electrolysis Plant (building); First Breath of Mars (world project); Selenian Atmosphere Watch (exists, could move)",
 rank="B"),
dict(domain="garden_late", name="Guided Succession", era="STELLAR", col=139,
 frm="Planetary Terraforming", also="Astroecology", to="Adaptive Radiation",
 note="Steering the order in which life takes over bare ground: Frederic Clements described plant succession (1916), ecologists have followed life back onto Krakatau since Melchior Treub's visit of 1886, onto Surtsey since it rose from the sea in 1963 (protected 1965, World Heritage 2008) and onto Mount St Helens since 18 May 1980, and James Graham described the terraforming of Mars as ecological succession on a planetary scale (Astrobiology, 2004); Adaptive Radiation, species evolving to fit a new world, starts from the communities that succession builds.",
 dup="Ecosynthesis (directed panspermia), Ecopoiesis (R8 life: the first pioneers), Assisted Migration (R8 life: moving species), Gaia Ecology, Adaptive Radiation; searched success, biome, colonis, ecolog: no tech",
 unl="Surtsey (World Wonder, Iceland, 1963); Succession Survey Station (building); Pioneer Moss Fields (improvement); Biome Nursery (building)",
 rank="B"),
dict(domain="garden_late", name="Earth Restoration", era="STELLAR", col=138,
 frm="Gaia Ecology", also="Planetary Megastructures", to="Cosmic Perspective",
 note="Healing the home world once its heavy industry has moved into space: Gerard O'Neill argued that space colonies and power satellites would relieve the Earth of heavy industry (Physics Today, September 1974; The High Frontier, 1976), E. O. Wilson asked that half the Earth be left to nature (Half-Earth, 2016), and the Kunming-Montreal framework set 30 percent protected by 2030 (December 2022); Cosmic Perspective's care for all life over millennia begins with the planet that bore it.",
 dup="Gaia Ecology (artificial upkeep of a living planet), Planetary Terraforming (other worlds), Weather Control; Half-Earth (Horizons wonder on Gaia Ecology), Rewilderness, Biosphere Restoration Agency, Antarctic World Park exist; the Exodus wonder (Cosmic Perspective) is people leaving; searched restor, rewild, heal, earth: no tech",
 unl="Half-Earth (exists, could move); Garden Earth Charter (national wonder); Restored Delta (improvement); Earth Reserve Authority (building)",
 rank="A"),
dict(domain="garden_late", name="Atmospheric Sequestration", era="STELLAR", col=142,
 frm="Planetary Sunshades", also="Molecular Assembly", to="Jovian Terraforming",
 note="Removing an atmosphere that is far too thick: Venus has about 90 bars of carbon dioxide, and Paul Birch proposed shading the planet until the gas snowed out, then sealing the frozen sea under insulation or binding it with imported hydrogen (JBIS, 1991), while other terraforming studies weighed locking it into carbonate rock with calcium and magnesium (surveyed by Martyn Fogg, 1995); Jovian Terraforming's first method, stripping away a giant's atmosphere to reach its core, is the same art on a greater scale.",
 dup="Planetary Sunshades (r7: the shade), Carbon Capture (r7 Nanotech: parts per million from Earth's air, not 90 bars), Paraterraforming, Jovian Terraforming; buildings Venus CO2 Removal, Cytherean Carbon Disassembly Works, Venus Magnesium and Calcium Mine, Deep Atmosphere Refinery Complex exist; searched sequest, co2, carbon, atmosph, strip: no tech",
 unl="Venus CO2 Removal (exists, could move); Dry-Ice Glacier Vault (building); Carbonate Reef Works (building); Venus Snowfall (world project)",
 rank="B"),
dict(domain="garden_late", name="Planetary Orbit Raising", era="STELLAR", col=144,
 frm="Asteroid Extraction", also="Gravity Control", to="Orbital Engineering",
 note="Keeping the Earth habitable as the Sun brightens, by about ten percent every billion years, by moving it outward: Don Korycansky, Gregory Laughlin and Fred Adams showed that a large asteroid or Kuiper belt object passing the Earth about once every 6,000 years could carry orbital energy from Jupiter to the Earth and raise its orbit step by step (Astrophysics and Space Science, 2001); Orbital Engineering, the manipulation of planetary orbits, begins with this long and gentle plan.",
 dup="Orbital Engineering (Stellar x145: one-line pedia; carries Captured Io and the Sol Imperium civic), Gravity Control, Stellar Engine (moves the Sun), Planetary Defenses; searched orbit, migrat, raise, shepherd: no tech",
 unl="Captured Io (exists, could move); Flyby Shepherd Station (building); Earth Orbit Ledger (national wonder); Jupiter Flyby Relay (project)",
 rank="B"),
# ---------------------------------------------------------------- concord_late
dict(domain="concord_late", name="Mediated Deliberation", era="TRANSHUMAN", col=130,
 frm="Social Calculus", also="Binary Semiotics", to="Colony Governance",
 note="Letting very many people reason together through mediators that find common ground: James Fishkin's deliberative polls (proposed 1988, first held 1994), Ireland's Citizens' Assembly (2016-18), Taiwan's vTaiwan process with the Polis software (from 2015) and the Habermas Machine, an AI mediator whose group statements won wider agreement than human mediators' (Michael Henry Tessler and others, Science, October 2024); governing scattered colonies by consent needs deliberation that scales.",
 dup="Social Calculus (modelling society), Binary Legislation, Cybersocial Integration, Colony Governance; buildings AI Legal System, Habitat Council Hall exist; searched deliberat, assembly, citizen, mediat, consensus: no tech",
 unl="Citizens' Assembly Hall (building); Common Ground Engine (national wonder); Habitat Council Hall (exists, could move); Pnyx (World Wonder, Athens, about 507 BC)",
 rank="B"),
dict(domain="concord_late", name="Weighted Representation", era="STELLAR", col=137,
 frm="Social Calculus", also="Planetary Trade", to="Colony Governance",
 note="Fair votes for members of very unequal size, Earth's billions beside habitats of thousands: the Connecticut Compromise gave the United States one house by population and one by state (1787), Lionel Penrose showed that a delegate's voting power should grow with the square root of the population represented (1946), Wojciech Slomczynski and Karol Zyczkowski turned this into the Jagiellonian compromise (2004), and the Lisbon Treaty fixed 'degressive proportionality' for the European Parliament (2007); an assembly of worlds - the Sol Assembly wonder sits on Colony Governance - cannot sit without such a rule.",
 dup="Colony Governance, Representative Democracy, Constitution, Parliaments; civics Sol Federation, Solar Compact (r7); searched represent, vote, weight, apportion, square root: no tech",
 unl="The Sol Assembly (exists, could move); Apportionment Board (building); Hall of Worlds (national wonder); a Concord vote resolution",
 rank="A"),
dict(domain="concord_late", name="Verification Regimes", era="STELLAR", col=140,
 frm="Planetary Defenses", also="Smart Dust", to="Orbital Engineering; Perpetual Peace (R8)",
 note="Mutual inspection that lets rivals trust each other's dangerous machines: the safeguards of the International Atomic Energy Agency (founded 1957), the Open Skies Treaty (signed 1992) and the worldwide monitoring network of the Comprehensive Test Ban Treaty (1996); Carl Sagan and Steven Ostro warned that any system able to deflect asteroids could also aim them (Nature, 1994), so every mass driver and orbit-changer in the Solar System must be open to all - which Orbital Engineering, moving whole moons, requires.",
 dup="Planetary Defenses, Planet Scanning (surveillance), Space Domain Awareness (R8 state, Information: tracking objects), Asteroid Deflection (R8 state); searched verif, inspect, monitor, arms control, treaty: no tech",
 unl="Deflection Registry (national wonder); Inspectorate Station (building); Open Skies Flotilla (unit); a Concord inspection resolution",
 rank="A"),
dict(domain="concord_late", name="Interplanetary Arbitration", era="STELLAR", col=141,
 frm="Colony Governance", also="Space Law", to="Perpetual Peace (R8)",
 note="Settling quarrels between worlds by neutral judgment instead of force: the Permanent Court of Arbitration was founded at the Hague Peace Conference of 1899 as an alternative to war, the Law of the Sea gave its tribunal a Seabed Disputes Chamber for quarrels over deep-sea mining (tribunal at work from 1996), and the PCA adopted Optional Rules for Arbitration of Disputes Relating to Outer Space Activities (6 December 2011); a lasting peace among the worlds rests on courts that all of them accept.",
 dup="Space Law (r7, Information: the treaties), Colony Governance, Interplanetary Federalism (R8 state: a union's inner order); buildings Orbital Arbitration Court (Information) and The Peace Palace (Industrial) exist; searched arbitrat, court, tribunal, dispute: no tech",
 unl="Orbital Arbitration Court (exists, could move); Tribunal of Worlds (national wonder); Arbitration Envoy (unit); a Concord ruling (vote)",
 rank="B"),
dict(domain="concord_late", name="Sentient Rights", era="STELLAR", col=142,
 frm="Species Uplifting", also="Synthetic Personhood", to="Posthumanism",
 note="Rights founded on the capacity to feel rather than on species or substrate: Peter Singer's Animal Liberation (1975), Ecuador's constitution giving rights to nature (2008), the Cambridge Declaration on Consciousness (7 July 2012), the UK's Animal Welfare (Sentience) Act (2022) and the New York Declaration on Animal Consciousness (April 2024); an assembly of the whole Solar System will seat humans, uplifted animals, uploads and built minds, and Posthumanism - leaving biological origins behind - is safe only once rights no longer depend on them.",
 dup="Synthetic Personhood (r7: built minds as legal persons), Species Uplifting, Human Rights (r7), Minority Rights, Binary Legislation (android law); searched sentien, rights, personhood, animal: no tech",
 unl="Charter of Sentient Rights (World Wonder); Sentience Tribunal (building); Uplift Advocacy Office (building); a Concord resolution",
 rank="B"),
dict(domain="concord_late", name="Stellar Commons", era="STELLAR", col=143,
 frm="Colony Governance", also="Statites", to="Astroengineering",
 note="Treating the Sun's light and substance as a common heritage shared by treaty: Arvid Pardo asked the UN to make the deep seabed 'the common heritage of mankind' (1 November 1967), the Law of the Sea enacted it with a Seabed Authority to share the benefits (1982; Authority 1994), the Moon Agreement's article 11 said the same of the Moon (1979), and the old law of light - England's Prescription Act (1832), California's Solar Shade Control Act (1978) - protects a neighbour from being shaded; a swarm round the Sun can darken every world, so Astroengineering needs the consent of all who live by that light.",
 dup="Commons Governance (R8 state, Nanotech: lunar and asteroid resources), Space Law (r7), Planetary Sunshades, Astroengineering; civics Solar Compact (r7), Sol Federation; searched commons, common heritage, solar access, light: no tech",
 unl="Solar Light Trust (national wonder); Shading Board (building); Sunlight Dividend (civic, after the Alaska Permanent Fund dividend, 1982); Seabed Authority Hall (World Wonder, Kingston, Jamaica, 1994)",
 rank="A"),
dict(domain="concord_late", name="Perpetual Peace", era="STELLAR", col=146,
 frm="Cosmic Perspective", also="Colony Governance", to="Stellar Engine",
 note="A peace among all the worlds meant to last: Immanuel Kant's Toward Perpetual Peace (1795) proposed a federation of free states under a law of nations, the Concert of Europe (1815), the League of Nations (1920) and the United Nations (1945) tried it on Earth, and the Montreal Protocol became the first treaty ratified by every member of the UN (16 September 2009); a Stellar Engine moves the Sun and every world with it, a step no single power may take - only a Solar System at peace and in agreement can start it.",
 dup="Cosmic Perspective (outlook), Colony Governance, Interplanetary Federalism (R8 state), Diplomacy; United Federation of Planets building (Singularity Stabilization), civics Sol Federation / Sol Imperium, The Peace Palace (Industrial) exist; searched peace, concord, treaty, league: no tech",
 unl="Hall of the Concord (World Wonder, the finale's seat); Concord Charter (project); Sol Federation civic (exists, could move); the diplomatic victory itself",
 rank="A"),
# ---------------------------------------------------------------- chronicle_late
dict(domain="chronicle_late", name="Deep-Time Semiotics", era="TRANSHUMAN", col=130,
 frm="Binary Semiotics", also="Universal Translator", to="Data Archival",
 note="Messages that strangers can read after every language we know is dead: Hans Freudenthal's Lincos for minds with nothing in common with us (1960), the Arecibo message (16 November 1974), the Voyager Golden Record (1977), Thomas Sebeok's report for the US nuclear-waste Human Interference Task Force (Communication Measures to Bridge Ten Millennia, 1984) and Sandia's marker study for the Waste Isolation Pilot Plant ('This place is not a place of honor', Trauth, Hora and Guzowski, 1993); an archive spread across worlds and ages (Data Archival) must first be legible to whoever finds it.",
 dup="Binary Semiotics (AI-human language), Universal Translator (living languages), Linguistics, Deep-Time Archives (R8 arts: durable media, not legibility), Data Archival; Arecibo Observatory and Voyager Program buildings exist; searched semiot, message, lincos, marker, record: no tech",
 unl="Marker Field (World Wonder, after the WIPP markers, Carlsbad, New Mexico); Semiotic Keystone (building); Atomic Priesthood (civic or specialist, after Sebeok); Voyager Program (exists, could move)",
 rank="A"),
dict(domain="chronicle_late", name="Big History", era="TRANSHUMAN", col=132,
 frm="Synergetics", also="Knowledge Mercantilism", to="Cosmic Perspective",
 note="One history from the Big Bang to the present told as a single story: Carl Sagan's Cosmic Calendar (The Dragons of Eden, 1977; Cosmos, 1980), David Christian's first big-history course at Macquarie University (1989) and his Maps of Time (2004), and the Big History Project for schools (2011); seeing human history as a moment of cosmic time is what Cosmic Perspective asks of a whole people.",
 dup="Cosmic Perspective (the outlook; one-line pedia), Synergetics (Fuller's systems science), Astroanthropology, Historiography (R8 arts, Classical); searched history, cosmic, chronicle: no tech",
 unl="Cosmic Calendar Hall (building); Big History Library (national wonder); Museum of Humanity (exists on Astroanthropology)",
 rank="C"),
dict(domain="chronicle_late", name="Living Heritage", era="STELLAR", col=137,
 frm="Galactic Lifestyle", also="Universal Translator", to="Cultural Evolution",
 note="Keeping a culture alive by practising it, not only by storing it: Japan's Living National Treasures (law of 1950), the revival of Hebrew as a spoken language (from the 1880s), the Maori language nests Te Kohanga Reo (1982) and the Hawaiian Punana Leo (1984), UNESCO's Convention for the Safeguarding of the Intangible Cultural Heritage (2003), and the canoe Hokule'a (1976), which revived Polynesian wayfinding - its co-founder Ben Finney went on to write about human migration to the stars (1985); Cultural Evolution's cohesion across scattered worlds depends on each world carrying its heritage alive.",
 dup="Heritage (Ancient tech), World Heritage (R8 arts: monuments), Folklore Studies (R8 arts), Cultural Evolution, Universal Translator; UNESCO Heritage Site, Earth Heritage Register exist; searched heritage, tradition, revival, intangible, language: no tech",
 unl="Hall of Living Treasures (national wonder); Language Nest (building); Festival of Worlds (event chain); Earth Heritage Register (exists)",
 rank="A"),
dict(domain="chronicle_late", name="Millennial Institutions", era="STELLAR", col=140,
 frm="Cultural Evolution", also="Utopia Destiny", to="Data Archival",
 note="Bodies built to keep a promise for a thousand years and to speak for those not yet born: the Ise shrines, rebuilt every twenty years since 690 (the 62nd time in 2013), the temple builders Kongo Gumi (578 to 2006), the Long Now Foundation (1996) and its clock, Hungary's ombudsman for future generations (2008) and Wales' Well-being of Future Generations Act (2015); an archive outlives its makers only while an institution keeps it, so Data Archival needs them.",
 dup="Data Archival, Cosmic Perspective, Gerontocracy (rule by the long-lived), Deep-Time Archives (R8 arts); 10,000 Year Clock wonder and The Ise-jingu building exist; searched institution, future generation, steward, millenn, long now: no tech",
 unl="10,000 Year Clock (exists, could move); Commissioner for Future Generations (building); Trust of Ages (civic); Archive Keepers' Guild (national wonder)",
 rank="A"),
dict(domain="chronicle_late", name="Astrolinguistics", era="STELLAR", col=142,
 frm="Data Archival", also="Binary Semiotics", to="Astroanthropology",
 note="A language any reasoning mind could learn from the message itself: after Freudenthal's Lincos (1960) came Alexander Ollongren's logic-based Lingua Cosmica (Astrolinguistics, Springer 2013) and Douglas Vakoch's work on composing interstellar messages at the SETI Institute (2000s); to leave humanity's record for posthuman descendants or other minds a million years on, Astroanthropology - the study of humanity throughout the cosmos - needs a language that explains itself.",
 dup="Deep-Time Semiotics (mine: markers for future humans; merge the two if only one is wanted), Binary Semiotics, Linguistics, Universal Translator; searched linguist, lincos, cosmic language: no tech",
 unl="Lingua Cosmica Institute (building); Message to the Ages (project); Encyclopedia Galactica (exists, Data Archival)",
 rank="C"),
dict(domain="chronicle_late", name="Ancestral Reconstruction", era="STELLAR", col=142,
 frm="Data Archival", also="Whole Brain Emulation", to="Astroanthropology",
 note="Rebuilding the lives of the dead as faithfully as the records allow - reconstruction, not resurrection: Nikolai Fyodorov dreamt of raising the ancestors (Philosophy of the Common Task, published 1906-13), Svante Paabo's team read the Neanderthal genome (2010; Nobel Prize 2022), and chatbots trained on a dead man's messages appeared in 2016; Astroanthropology, the study of humanity across the cosmos, needs the human past rebuilt from every trace.",
 dup="Whole Brain Emulation, Mind Uploading, Simulated Reality, Novo Paleontology (extinct animals), Ancestor Worship (Ancient religion); Historical Recreation (capstone building), Total History Archive, Consciousness Backup Vault exist; searched ancest, reconstruct, recreat, resurrect: no tech",
 unl="Hall of Ancestors (national wonder); Reconstruction Laboratory (building); Historical Recreation (exists, could move off the capstone); Total History Archive (exists)",
 rank="B"),
dict(domain="chronicle_late", name="Space Archaeology", era="STELLAR", col=141,
 frm="Cosmic Perspective", also="", to="Astroanthropology",
 note="The study of humanity's material traces beyond the Earth: Beth O'Leary's Lunar Legacy Project recorded Tranquility Base as an archaeological site (from 1999), Alice Gorman studied spacecraft and orbital debris as cultural heritage (Dr Space Junk vs the Universe, 2019), and Justin Walsh and Alice Gorman's International Space Station Archaeological Project surveyed daily life aboard by photographs (SQuARE, 2022); after thousands of years of spaceflight the record of humankind lies on every world, and Astroanthropology reads it there.",
 dup="Planetary Parks (R8 arts: protecting sites), Astroanthropology, Archaeology Lab (building, Renaissance; no archaeology tech exists); searched archaeo, relic, ruin, heritage: no tech",
 unl="Orbital Relic Museum (building); Spacecraft Graveyard Survey (project); Lunar Legacy Register (national wonder)",
 rank="C"),
# ---------------------------------------------------------------- filters_late
dict(domain="filters_late", name="Value Alignment", era="TRANSHUMAN", col=129,
 frm="Technological Singularity", also="Machine Ethics (R8)", to="Sentient Earth",
 note="Keeping minds greater than ours on our side: Norbert Wiener's warning that the purpose put into a machine must be the one we really desire (Science, 1960) was taken up for superintelligence by Nick Bostrom (2014) and Stuart Russell (Human Compatible, 2019), with work on confining such minds (Roman Yampolskiy, 2012; Armstrong, Sandberg and Bostrom, 2012), on corrigibility (Nate Soares and others, 2015) and on overseeing systems smarter than their overseers (Amodei and others, 2016; Irving, Christiano and Amodei, 2018); a planet that thinks (Sentient Earth) is the largest mind ever trusted with a world.",
 dup="Machine Ethics (R8 life, Nanotech: moral machines before personhood), Existential Risk Studies (R8 state), Technological Singularity, Cyberimmunology; AI Singleton wonder exists; civic Non-Alignment is foreign policy; searched align, safety, contain, corrig, oversight: no tech",
 unl="Alignment Observatory (national wonder); Oversight Board (building); AI Singleton (exists, could move); Corrigibility Charter (project)",
 rank="A"),
dict(domain="filters_late", name="Habitat Biosecurity", era="TRANSHUMAN", col=131,
 frm="Closed Ecosystems", also="Cyberimmunology", to="Colony Arcology",
 note="Keeping sealed worlds safe from their own microbes and from new disease: in Biosphere 2 soil microbes and fresh concrete drew the oxygen down from 21 to about 14.5 percent within sixteen months (Jeffrey Severinghaus and others, 1994), far-UVC light kills airborne microbes without harming people (David Brenner's group, 2018), sewage sequencing tracked COVID-19 (2020), and leading biologists warned against making mirror-image bacteria that no immune system could fight (Science, December 2024); a whole colony in one arcology can be lost to one outbreak.",
 dup="Closed Ecosystems (r7: the sealed loop), Cyberimmunology, Apocalyptic and Dystopia Pathogens (weapons), Quarantine (R8 state, Medieval), Extraterrestrial Agriculture; High-Orbit Quarantine Tier (FB12) exists; searched biosecur, biosafety, quarant, microb, pathogen: no defensive tech",
 unl="Far-UVC Lamps (building); Biosentinel Lab (building); High-Orbit Quarantine Tier (exists, could move); Habitat Health Directorate (national wonder)",
 rank="A"),
dict(domain="filters_late", name="Orbital Debris Remediation", era="TRANSHUMAN", col=130,
 frm="Orbital Megastructures", also="Smart Dust", to="Launch Loops",
 note="Clearing the fragments that threaten a runaway cascade of collisions: Donald Kessler and Burton Cour-Palais predicted the debris belt (1978), the Fengyun-1C anti-satellite test (11 January 2007) and the Iridium-Kosmos collision (10 February 2009) made it real, RemoveDEBRIS netted a target in orbit (2018), Astroscale's ELSA-d practised capture (2021) and Claude Phipps and colleagues proposed lasers that slow fragments until they burn up (Advances in Space Research, 2012); the orbital rings and space fountains of Launch Loops cut through near-Earth space and cannot stand in a debris field.",
 dup="Space Domain Awareness (R8 state, Information: tracking), Smart Dust, Orbital Megastructures; Orbital Debris Sentinel Net (FB8) and the Debris Cascade event exist; searched debris, kessler, junk, cleanup: no tech",
 unl="Orbital Debris Sentinel Net (exists, could move); Debris Sweeper (unit); Laser Broom Station (building); Clean Orbit Accord (project)",
 rank="B"),
dict(domain="filters_late", name="Replicator Safeguards", era="STELLAR", col=137,
 frm="Self-Replicating Machines", also="Nanotroids", to="Molecular Assembly",
 note="Rules and designs that keep self-copying machines from running wild: K. Eric Drexler named the 'gray goo' danger (Engines of Creation, 1986), the Foresight Institute's guidelines for molecular nanotechnology (1999-2000) asked that replicators be unable to work outside controlled settings, and Robert Freitas estimated how fast runaway replicators could consume the biosphere and found that vigilant monitoring could catch them early (Some Limits to Global Ecophagy, 2000); general-purpose assemblers (Molecular Assembly) can be handed out only once such safeguards hold.",
 dup="Self-Replicating Machines (r7), Nanotroids and Nano-Disassembly (nanite weapons), Molecular Assembly, Cyberimmunology; Nano Reclamation Yard and the Center for Nanotech Safety (Computational Sociology) exist; searched replicat, goo, ecophag, nanotech safety: no tech",
 unl="Replicator Licensing Office (building); Ecophagy Watch (national wonder); Center for Nanotech Safety (exists; Existential Risk Studies may take it); Replicator Recall (project)",
 rank="A"),
dict(domain="filters_late", name="Interplanetary Quarantine", era="STELLAR", col=139,
 frm="Astroecology", also="Apocalyptic Pathogens", to="Ecosynthesis",
 note="Keeping the living worlds apart until it is safe to mix them: the Apollo 11, 12 and 14 crews spent three weeks in quarantine at the Lunar Receiving Laboratory (from 1969), the Outer Space Treaty's article IX (1967) and COSPAR's planetary protection policy guard against contamination both ways, and Mars sample return plans a sealed receiving facility; the Columbian exchange after 1492 shows what an unguarded meeting of disease pools does, and the deliberate seeding of Ecosynthesis presumes rules for what may be sent where.",
 dup="Quarantine (R8 state, Medieval), Habitat Biosecurity (mine: inside one habitat), Astroethics (R8 state: names planetary protection), Ecosynthesis; searched quarant, contamination, planetary protection: no tech",
 unl="Lunar Receiving Laboratory (World Wonder, Houston, 1969); Sample Receiving Facility (building); Interworld Health Compact (project)",
 rank="B"),
dict(domain="filters_late", name="Superflare Hardening", era="STELLAR", col=143,
 frm="Advanced Shielding", also="Statites", to="Star Lifting",
 note="Surviving the Sun's worst storms close to the Sun: the Carrington event (1 September 1859), the Quebec blackout (13 March 1989), the great eruption of 23 July 2012 that crossed Earth's orbit where Earth had been about a week before, superflares on Sun-like stars found by Kepler (Hiroyuki Maehara and others, Nature, 2012) and Valeriy Vasilyev and colleagues' estimate that Sun-like stars produce a superflare about once a century (Science, December 2024); star lifting works in the corona itself and cannot be staked on machines one flare can kill.",
 dup="Space Weather Forecasting (R8 state, Information: prediction), Electromagnetic Field Shielding, Advanced Shielding (dome shields), Star Lifting; Superconducting Storm Shelter and The Solar Polar Sentinels exist; searched flare, storm, carrington, space weather, harden: no tech",
 unl="Superconducting Storm Shelter (exists, could move); Flare-Proof Collector (building); Coronal Watch Ring (national wonder)",
 rank="B"),
dict(domain="filters_late", name="Supervolcano Mitigation", era="STELLAR", col=138,
 frm="Geosculpting", also="Subterranean Exploration", to="Planet Cracking",
 note="Defusing an eruption that could end a civilization: Toba (about 74,000 years ago) and Yellowstone's last caldera eruption (about 630,000 years ago) dwarf anything in recorded history, and Brian Wilcox's team at JPL, judging the volcanic threat greater than the asteroid one, proposed drilling about ten kilometres into the hot rock beside Yellowstone's magma chamber and drawing its heat off as geothermal power, cooling it over thousands of years (2017); the deep drilling and heat handling that tame a magma chamber are the tools Planet Cracking turns on whole worlds.",
 dup="Geosculpting (shaping landscape), Subterranean Exploration (resource drilling), Planet Cracking (exomining), Weather Control; Enhanced Geothermal System and Geothermal Power Plant buildings exist; searched volcan, magma, caldera, geotherm: no tech",
 unl="Caldera Heat Mine (building); Yellowstone Cooling Project (world project); Magma Watch (national wonder)",
 rank="C"),
dict(domain="filters_late", name="Existential Security", era="STELLAR", col=148,
 frm="Cosmic Perspective", also="Planetary Defenses", to="Kardashev Ascension",
 note="Reaching a state in which no single catastrophe can end humankind: Robin Hanson asked whether the 'Great Filter' that keeps the galaxy silent lies behind us or ahead of us (1998), Carl Sagan called our age a technological adolescence (Pale Blue Dot, 1994), Nick Bostrom made reducing existential risk a global priority (2013) and Toby Ord named existential security humanity's first goal (The Precipice, 2020); a civilization that commands the whole output of its star must first have made itself safe from itself, so Kardashev Ascension waits on it.",
 dup="Existential Risk Studies (R8 state, Information: the field of study), Civilizational Refuges (R8 state), Planetary Defenses, Cosmic Perspective; The Lunar Ark exists; searched existential, security, filter, survival: no tech",
 unl="Great Filter Memorial (World Wonder); Office of Existential Security (national wonder); The Lunar Ark (exists); the resolution of the Great Filters finale",
 rank="A"),
]

def tname(n):
    return "TECH_HZ_" + re.sub(r"[^A-Z0-9]+", "_", n.upper()).strip("_")

tree = {}
for r in csv.DictReader(open(R8 + "/tech_tree_r8.tsv", encoding="utf-8-sig"), delimiter="\t"):
    if r["enabled"] == "yes":
        tree[r["name"]] = (int(r["iGridX"]), r["era"])
mine = {d["name"]: d["col"] for d in ROWS}
other = set()
import glob
for f in glob.glob(R8 + "/scout/candidates_*.tsv"):
    if "stellar" not in f:
        for r in csv.reader(open(f, encoding="utf-8"), delimiter="\t"):
            if len(r) > 3:
                other.add(r[2])
bad = 0
def col_of(n):
    if n.endswith(" (R8)"):
        b = n[:-5]
        if b in mine:
            return mine[b]
        if b in other:
            return None
        raise KeyError(n)
    return tree[n][0]
for d in ROWS:
    c = d["col"]
    f = col_of(d["frm"])
    msgs = []
    if f is None or not f < c:
        msgs.append("from %s col %s !< %d" % (d["frm"], f, c))
    for a in [x.strip() for x in d["also"].split(";") if x.strip()]:
        ac = col_of(a)
        if ac is not None and not ac < c:
            msgs.append("also %s col %s !< %d" % (a, ac, c))
    for t in [x.strip() for x in d["to"].split(";") if x.strip()]:
        tc = col_of(t)
        if not tc > c:
            msgs.append("to %s col %s !> %d" % (t, tc, c))
        if f is not None and tc - f < 2:
            msgs.append("no room from %d to %d" % (f, tc))
    era_ok = (d["era"] == "STELLAR") == (c >= 135)
    if not era_ok:
        msgs.append("era %s vs col %d" % (d["era"], c))
    if msgs:
        bad += 1
    print("%-14s %-30s c%3d  %s" % (d["domain"], d["name"], c, "; ".join(msgs) or "ok"))
out = open(R8 + "/scout/candidates_r8-scout-stellar.tsv", "w", encoding="utf-8", newline="")
w = csv.writer(out, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_NONE, escapechar="\\")
w.writerow(HDR)
for d in ROWS:
    w.writerow([d["domain"], tname(d["name"]), d["name"], d["era"], d["frm"], d["also"], d["to"], d["note"], d["dup"], d["unl"], d["rank"]])
out.close()
from collections import Counter
cnt = Counter(t.strip() for d in ROWS for t in d["to"].split(";") if t.strip())
print("to-targets:", dict(cnt))
print("rows", len(ROWS), "problems", bad)
