# -*- coding: utf-8 -*-
"""Candidate rows of scout r8-scout-matter. Run: python cands.py  -> validates and writes ../../scout/candidates_r8-scout-matter.tsv"""
import os, csv, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
R8 = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(R8, 'scout', 'candidates_r8-scout-matter.tsv')

# domain, TYPE suffix, name, era, from, also, to, note, dup_check, unlocks, rank
C = []
def c(*a):
    C.append(a)

# ---------------------------------------------------------------- LENS
c('lens', 'MIRRORS', 'Mirrors', 'ANCIENT', 'Copper Working', 'Obsidian Weapons', 'Ornamentation; Shinto',
  'Polished obsidian mirrors at Catalhoyuk (Anatolia, c. 6000 BCE), copper mirrors in Egypt and Mesopotamia (4th-3rd millennium BCE) and bronze mirrors in China (from c. 2000 BCE) are the first optical instruments; they became prized ornaments and sacred objects, the mirror Yata no Kagami being one of the three regalia of Shinto.',
  'Ornamentation, Personal Adornments and Glass Blowing are crafts of decoration and vessels; no tech covers reflection or the mirror itself.',
  'Obsidian Mirror Workshop; Bronze Mirror Caster; Yata no Kagami (WW, Ise, Japan); Olmec Pyrite Mirrors (WW, Gulf Coast, c. 1000 BCE)', 'C')
c('lens', 'CATOPTRICS', 'Catoptrics', 'CLASSICAL', 'Geometry', 'Glass Blowing', 'Optics',
  'The Greek geometry of light - Euclid\'s Optics (c. 300 BCE), Diocles\' On Burning Mirrors (c. 190 BCE, the focus of the parabola), Hero\'s Catoptrica (1st c. CE) and Ptolemy\'s Optics (c. 160 CE, the first measured refraction tables) - is the work Ibn al-Haytham corrected and built on in his Book of Optics (1011-1021), so Optics should require it.',
  'Optics (Medieval, Alhazen + spectacles + telescope per its pedia) is the next step; Geometry, Mathematics, Astronomy are not about light. Burning glasses (Aristophanes, Clouds, 423 BCE) and Seneca\'s water globe belong here.',
  'Burning Mirror Battery; House of Mirrors; Euclid\'s Optica (WW, Alexandria, c. 300 BCE); Ptolemy\'s Refraction Tables (WW, Alexandria, c. 160 CE)', 'B')
c('lens', 'CAMERA_OBSCURA', 'Camera Obscura', 'RENAISSANCE', 'Perspective', '', 'Photography',
  'The darkened room with a pinhole or lens (described by Mozi c. 400 BCE and Ibn al-Haytham c. 1020; fitted with a lens by Cardano 1550 and popularised by della Porta\'s Magia Naturalis 1558) became the draughtsman\'s portable box of the 17th-18th c., and it was the camera in which Niepce fixed the first photograph (c. 1826).',
  'Photography\'s pedia names the camera obscura only as a forerunner; Perspective is the painters\' geometry (Sistine Chapel). No tech holds the instrument.',
  'Camera Obscura Tower (REG); Draughtsman\'s Studio; Camera Obscura of Edinburgh (WW, 1853)', 'C')
c('lens', 'ACHROMATIC_LENSES', 'Achromatic Lenses', 'RENAISSANCE', 'Lead Glass', 'Optics', 'Geodesy; Germ Theory',
  'Pairing a crown-glass lens with a lead (flint) glass lens cancels colour fringes (Chester Moor Hall c. 1733, John Dollond patent 1758); achromatic telescopes put the precise sights on Ramsden\'s great theodolite of 1787 for the national surveys, and achromatic microscopes (J. J. Lister 1830, Abbe and Zeiss at Jena 1870s) let Koch see the bacteria of germ theory.',
  'Optics (Medieval) is the first lens; Lead Glass (Ravenscroft 1674 crystal glass) is the material and today has NO successor in the tree - this gives it one. Microbiology/Leeuwenhoek used single-lens microscopes.',
  'Dollond and Co. Optical Works; Fraunhofer Glassworks (WW, Benediktbeuern, c. 1807); Carl Zeiss Works (WW, Jena, 1846); Ramsden\'s Great Theodolite (WW, London, 1787)', 'A')
c('lens', 'SPECTROSCOPY', 'Spectroscopy', 'INDUSTRIAL', 'Chemistry', 'Gas Lighting', 'Quantum Physics; Cosmology',
  'Fraunhofer mapped the dark lines of the solar spectrum (1814) and Kirchhoff and Bunsen at Heidelberg read them as the fingerprints of elements with a gas flame (1859-60, caesium and rubidium found, helium in the Sun 1868); explaining the lines needed the quantum atom (Bohr 1913), and the redshifts of galaxies measured by Slipher and Hubble (1912-1929) founded modern cosmology.',
  'No spectro- tech exists. Chemistry is generic (alchemy to the 17th c.), Photography is imaging, Radio Astronomy is 1930s radio. Cosmology (Mount Wilson) and Quantum Physics are the consumers.',
  'Spectroscopy Laboratory (REG); Bunsen Burner Works; Heidelberg Spectroscope (WW, Heidelberg, 1859); Harvard College Observatory Plate Stacks (WW, 1880s-1920s)', 'A')
c('lens', 'INTERFEROMETRY', 'Interferometry', 'INDUSTRIAL', 'Electromagnetism', 'Physics', 'Theory of Relativity',
  'Albert Michelson\'s interferometer (Potsdam 1881) split and recombined light to measure lengths to a fraction of a wavelength; the null result of the Michelson-Morley experiment (Cleveland 1887) found no ether and became the classic precursor of special relativity (1905), and interferometers later measured stars (Betelgeuse 1920) and, as LIGO, gravitational waves.',
  'No tech covers interference of light; Theory of Relativity and Imaginary Physics (LIGO wonder) are consumers; Planet Scanning holds a "Cislunar Interferometry Baseline" building only.',
  'Interferometry Lab (REG); Michelson-Morley Basement (WW, Cleveland, 1887); Very Large Array (WW, New Mexico, 1980); Event Horizon Telescope (WW, worldwide, 2019)', 'A')
c('lens', 'ELECTRON_MICROSCOPY', 'Electron Microscopy', 'ATOMIC', 'Electronics', 'Quantum Physics', 'Molecular Biology; Nanotechnology',
  'Ernst Ruska and Max Knoll built the electron microscope in Berlin (1931-33; Siemens sold it from 1939), seeing viruses (1939) and the ribosome (Palade 1955), and Binnig and Rohrer\'s scanning tunnelling microscope (IBM Zurich 1981; Nobel 1986 with Ruska) imaged and then moved single atoms - the eyes molecular biology and nanotechnology were built with.',
  'Optics and Microbiology are light microscopes (Leeuwenhoek); Medical Imaging is X-ray/MRI of the body; Nanotechnology has no instrument of its own.',
  'Electron Microscopy Center (REG); Cryo-EM Facility; Siemens Electron Microscope (WW, Berlin, 1939); IBM in 35 Atoms (WW, San Jose, 1989)', 'A')
c('lens', 'PHOTOLITHOGRAPHY', 'Photolithography', 'ATOMIC', 'Semiconductors', 'Photography', 'Microprocessor; Nanoelectronics',
  'Printing circuits with light through a mask (Lathrop and Nall, US Army fuze laboratory 1957; Fairchild planar process 1959) made the integrated circuit and the microprocessor (Intel 4004, 1971) possible; deep- and extreme-ultraviolet lithography (ASML EUV in volume from 2019) still sets how small Nanoelectronics can be.',
  'Semiconductors is the transistor; Microprocessor and Nanoelectronics consume chips; no tech covers how chips are patterned. Optics/Laser are not lithography.',
  'Wafer Fab (REG); Mask Shop; Clean Room; ASML EUV Line (WW, Veldhoven, 2019)', 'A')
c('lens', 'ADAPTIVE_OPTICS', 'Adaptive Optics', 'INFORMATION', 'Laser', 'Early Computing', 'Exoplanet Discovery',
  'Proposed by Horace Babcock (1953), developed for military satellite imaging and released to astronomy in the early 1990s (ESO COME-ON 1989-90), deformable mirrors steered by fast computers and laser guide stars undo the twinkle of the air; the first direct images of exoplanets (HR 8799 at Keck and Gemini, 2008, named in the Exoplanet Discovery pedia) were adaptive-optics images.',
  'Exoplanet Discovery holds the big telescopes (E-ELT, JWST, Kepler) but no technique; Laser and Fiber Optics are not imaging. Also used in eye surgery - Laser Eye Surgery Clinic exists under Laser.',
  'Laser Guide Star (REG); Adaptive Optics Bench; Keck Observatory (WW, Mauna Kea, 1993); Very Large Telescope (WW, Paranal, 1998)', 'A')
c('lens', 'EXO_EARTH_IMAGING', 'Exo-Earth Imaging', 'NANOTECH', 'Exoplanet Discovery', 'Orbital Flight', 'Generation Ships; Gravitational Lensing',
  'NASA\'s Habitable Worlds Observatory (recommended by the 2020 Astronomy decadal survey, launch aimed at the 2040s) and the European LIFE space-interferometer initiative would block starlight to image Earth-sized planets around nearby suns and read oxygen and water in their air - the survey that chooses a destination before a worldship is built, and the step before the solar gravitational lens mission.',
  'Exoplanet Discovery is detection (transits, first images); Gravitational Lensing (round 7) is the 550 AU solar-lens telescope; Planet Scouting/Scanning are interstellar settlement and surveillance. The Starshade Flotilla building (Optronics) can move here.',
  'Starshade Flotilla (existing building, move); Habitable Worlds Observatory (WW); Biosignature Archive (REG); Target Star Catalogue (NW)', 'A')

# ---------------------------------------------------------------- FLASK
c('flask', 'PERFUMERY', 'Perfumery', 'ANCIENT', 'Oil Pressing', '', 'Distillation',
  'A Middle Assyrian tablet (c. 1200 BCE) names Tapputi-Belatekallim, a palace perfumer, the first chemist known by name, who extracted scents with oils, water and filtration; the craft of extracting, steeping and blending aromatics led to the steam distillation of rose oil by Ibn Sina (11th c.), the attar stills of the Distillation tech.',
  'Oil Pressing (round 7) presses oil; Soap Making is saponification; Distillation holds the Attar Distillery but starts with the still. No tech holds extraction and blending of scents.',
  'Perfumer\'s Workshop (REG); Incense Burner; Kyphi Temple Kitchen; Pyrgos Perfume Workshop (WW, Cyprus, c. 2000 BCE - dating claimed by the excavators)', 'C')
c('flask', 'MINERAL_ACIDS', 'Mineral Acids', 'MEDIEVAL', 'Alchemy', 'Distillation', 'Metallurgy; Chemistry',
  'Latin alchemical texts of the pseudo-Geber (c. 1300) give the first clear recipes for nitric acid and aqua regia, and oil of vitriol (sulphuric acid) was distilled in the same period; aqua fortis "parted" gold from silver in assay offices and mints (Biringuccio 1540, Ercker 1574), and the strong acids were the reagents of the new chemistry.',
  'Alchemy is the pursuit; Distillation (round 7) is the still and spirits; Gunpowder and Explosives are saltpetre. No tech holds the strong acids.',
  'Aqua Fortis Works (REG); Parting House; Vitriol Works; Assay Office of the Mint', 'B')
c('flask', 'PNEUMATIC_CHEMISTRY', 'Pneumatic Chemistry', 'RENAISSANCE', 'Chemistry', 'Physics', 'Hot Air Balloon; Gas Lighting; Anesthesia',
  'Collecting gases over water (Hales 1727) let Black find "fixed air" (1754), Cavendish hydrogen (1766), Priestley and Scheele oxygen and nitrous oxide (1771-74) and Lavoisier explain combustion (1777-89); Charles flew Cavendish\'s hydrogen in 1783, Murdoch lit a house with coal gas in 1792, and Davy\'s nitrous oxide (1799) began the road to anaesthesia.',
  'Chemistry (its pedia ends with alchemy dying out in the 17th c.), Physics (Boyle, Newton) and Gas Lighting (the industry) are near but none is the chemistry of gases.',
  'Pneumatic Trough Laboratory (REG); Pneumatic Institution (WW, Bristol, 1799); Lavoisier\'s Laboratory (WW, Paris Arsenal, 1775); Hydrogen Generator', 'A')
c('flask', 'HEAVY_CHEMICALS', 'Heavy Chemicals', 'INDUSTRIAL', 'Chemistry', '', 'Mineral Fertilizers; Nitroglycerin',
  'Bulk acids and alkalis made the first chemical industry: Roebuck\'s lead-chamber sulphuric acid (Birmingham 1746), the Leblanc soda process (France 1791), Tennant\'s bleaching powder (St Rollox, Glasgow 1799) and the Solvay process (Belgium 1861-65); superphosphate fertiliser (Lawes 1842) and nitroglycerin (Sobrero 1847) are both made with sulphuric acid.',
  'Chemistry is the science; Salt Processing and Soap Making are crafts; Organic Chemistry and Synthetic Dyes are coal-tar chemistry. The "Chemicals" bonus (Chemistry) and Chemical Plant (Polymerization) are products, not the alkali industry. The UK Alkali Act 1863 was the first pollution law.',
  'Alkali Works (REG); Lead Chamber Plant; St Rollox Chemical Works (WW, Glasgow, 1799); Solvay Works (WW, Couillet, 1865); Alkali Inspectorate (NW)', 'A')
c('flask', 'PERIODIC_LAW', 'Periodic Law', 'INDUSTRIAL', 'Research Universities', 'Chemistry', 'Quantum Physics; Fission',
  'Dmitri Mendeleev in St Petersburg (1869) and Lothar Meyer (1870) ordered the elements by atomic weight and recurring properties, and Mendeleev\'s predicted gallium (1875), scandium (1879) and germanium (1886) were found; explaining the table\'s periods was a main task of the quantum atom (Moseley 1913, Bohr 1922), and placing elements by it let Hahn and Strassmann recognise barium from split uranium (1938).',
  'The Periodic Table of Elements wonder already sits under Chemistry (Renaissance) - it should move here; Physical Chemistry (fibreglass) and Quantum Physics are later. No tech holds the periodic system.',
  'Periodic Table of Elements (existing WW, move); Mendeleev\'s Chamber of Weights and Measures (NW, St Petersburg, 1893); Element Hunters\' Laboratory (REG)', 'A')
c('flask', 'CATALYSIS', 'Catalysis', 'INDUSTRIAL', 'Organic Chemistry', 'Thermodynamics', 'Nitrogen Fixation',
  'Berzelius named catalysis in 1835; the platinum contact process for sulphuric acid (industrial from 1875), Sabatier\'s nickel hydrogenation (1897, hardened fats 1902) and Ostwald\'s nitric acid process (1902; Nobel 1909) followed, and the Haber-Bosch ammonia plant ran on the iron catalyst Mittasch chose from thousands of trials (1909-12).',
  'Physical Chemistry\'s pedia is about catalysed polymerisation (a later, narrower step); Nitrogen Fixation (round 7) is Haber-Bosch itself. No tech holds catalysis as a principle.',
  'Catalyst Works (REG); Contact Acid Plant; Hydrogenation Plant (fat hardening); BASF Ammonia Laboratory (WW, Ludwigshafen, 1910)', 'B')
c('flask', 'CHEMOTHERAPY', 'Chemotherapy', 'INDUSTRIAL', 'Synthetic Dyes', 'Germ Theory', 'Antibiotics',
  'Paul Ehrlich, starting from aniline dyes that stained germs, sought a "magic bullet" and with Hata found Salvarsan against syphilis (1909); Domagk\'s Prontosil (Bayer, 1932-35), a red azo dye, was the first sulfa drug - the dye-to-drug line the tree already draws from Synthetic Dyes to Antibiotics, and the root of cancer chemotherapy (nitrogen mustard, Yale 1942).',
  'Medicine (Pharmaceuticals bonus, hospitals) is general; Antibiotics is penicillin; Elixirs and Tonics is patent medicine. No tech holds synthetic drugs designed against a target.',
  'Institute for Experimental Therapy (WW, Frankfurt, 1899); Drug Synthesis Laboratory (REG); Sulfa Works; Oncology Ward', 'B')
c('flask', 'PETROCHEMICALS', 'Petrochemicals', 'ATOMIC', 'Refining', 'Organic Chemistry', 'Plastics; Synthetic Fibers',
  'Burton\'s thermal cracking (Standard Oil, 1913), the first petrochemical, isopropanol (Bayway, New Jersey, 1920), ethylene from Union Carbide in West Virginia (1920s) and Houdry\'s catalytic cracking (1937) turned oil into the feedstock of polyethylene (ICI 1933), synthetic rubber and nylon - the base of the plastics and synthetic-fibre age.',
  'Refining makes fuels (kerosene, gasoline); Polymerization and Plastics are polymers; Biomaterials are bio-based. No tech holds oil as chemical feedstock.',
  'Steam Cracker (REG); Petrochemical Complex; Houdry Cracking Unit (WW, Marcus Hook, 1937); Jurong Island (WW, Singapore, 2000)', 'A')
c('flask', 'DRUG_DESIGN', 'Drug Design', 'INFORMATION', 'Molecular Biology', 'Computer Science', 'Molecular Medicine; Smart Drugs',
  'Instead of screening at random, chemists began to shape molecules to fit a known target: Elion and Hitchings\' purine drugs (1950s), James Black\'s propranolol (1964) and cimetidine (1976), captopril (1975) and the structure-based HIV protease inhibitors (1995-96); computed protein structures (AlphaFold, Nobel 2024) carry the method on.',
  'Molecular Medicine is gene-level medicine; Smart Drugs are nootropics; Bioinformatics is data. No tech holds rational drug design.',
  'Medicinal Chemistry Institute (REG); Protein Structure Lab; Structural Genomics Consortium (NW); Wellcome Laboratories (WW)', 'B')
c('flask', 'GREEN_CHEMISTRY', 'Green Chemistry', 'INFORMATION', 'Recycling', 'Physical Chemistry', 'Industrial Ecology; Carbon Capture',
  'After the US Pollution Prevention Act (1990) the EPA founded a green chemistry programme (1991), Anastas and Warner set out its twelve principles (1998) - prevent waste, use catalysts and safer solvents, design for degradation - and metathesis catalysis won the 2005 Nobel Prize partly as "green"; it is the chemical side of industrial ecology and of carbon capture.',
  'Recycling recovers materials; Industrial Ecology (Kalundborg) is plant symbiosis; Carbon Capture (round 7) is CO2 removal; Environmental Economics is policy. No tech holds clean chemical design.',
  'Green Chemistry Institute (NW); Solvent Recovery Plant (REG); Bio-Based Chemicals Refinery (REG)', 'B')
c('flask', 'AUTONOMOUS_LABORATORIES', 'Autonomous Laboratories', 'INFORMATION', 'Machine Learning', '', 'Metamaterials; Novus Chemistry',
  'Robots that plan, run and judge their own experiments: a mobile robot chemist at Liverpool ran 688 experiments in eight days (Nature, 2020) and the A-Lab at Berkeley made new inorganic compounds unattended (Nature, 2023, some claims since contested) - the proposed way to search the vast space of new materials.',
  'Machine Learning is software; 3D Printing/Rapid Prototyping make parts; Novus Chemistry is speculative future chemistry. Narrow and young - spare.',
  'Self-Driving Lab (REG); Materials Acceleration Platform (NW); Robot Chemist (unit)', 'C')
c('flask', 'MOLECULAR_MACHINES', 'Molecular Machines', 'NANOTECH', 'Nanotechnology', 'Genetic Biochemistry', 'Nanoelectronics; Nanorobotics',
  'Feynman (1959) and Drexler (Engines of Creation 1986, Nanosystems 1992) proposed manufacturing with molecular machinery; Sauvage\'s catenanes (1983), Stoddart\'s rotaxane shuttle (1991) and Feringa\'s light-driven motor (1999) shared the 2016 Nobel Prize - working molecular switches, shuttles and motors are the parts nanorobots and molecular manufacturing are to be built from.',
  'Nanotechnology (Information) is the field and size scale; Nanorobotics (bots), Molecular Assembly (Stellar replicators) and Atomic Scale Engineering come after. No tech holds the molecular parts themselves.',
  'Molecular Motor Foundry (REG); Nanocar Race Track (WW, Toulouse, 2017); Rotaxane Works', 'A')

# ---------------------------------------------------------------- MINE
c('mine', 'OCHRE_MINING', 'Ochre Mining', 'PREHISTORIC', 'Natural Pigments', '', 'Ceremonial Burial',
  'Lion Cavern at Ngwenya (Eswatini) was dug for red haematite and specularite tens of thousands of years ago (dates of c. 40,000 years are published but debated), and red ochre was quarried across the Old World for body paint and burials such as Sungir and Paviland; the oldest mining known.',
  'Mining (Ancient) names the ochre mine of Swaziland in its pedia but carries metal ores; Natural Pigments is gathering pigments. Weak as a separate step - spare.',
  'Lion Cavern (WW, Ngwenya, Eswatini); Ochre Pit (REG); Red Ochre Burial Rite', 'C')
c('mine', 'FLINT_MINES', 'Flint Mines', 'ANCIENT', 'Flint Knapping', 'Sedentary Lifestyle', 'Mining',
  'Neolithic farmers sank shafts up to 15 m deep with antler picks and drove galleries along the best flint seams at Spiennes (Belgium, from c. 4400 BCE), Krzemionki (Poland, c. 3900-1600 BCE) and Grimes Graves (Norfolk, c. 2600 BCE); shaft-and-gallery working is the origin of underground mining for ore.',
  'Mining\'s pedia mentions Neolithic flint shafts in one line, but the tech carries ore bonuses and metal; Flint Knapping is toolmaking. Both Spiennes (2000) and Krzemionki (2019) are UNESCO sites the game lacks.',
  'Grimes Graves (WW, Norfolk); Spiennes Flint Mines (WW, Belgium); Krzemionki Striped Flint Mines (WW, Poland); Flint Mine (REG)', 'B')
c('mine', 'FIRE_SETTING', 'Fire-Setting', 'ANCIENT', 'Mining', 'Charcoal Burning', 'Bronze Working',
  'Heating a rock face with a fire and then quenching or prising it shattered hard rock long before explosives: Bronze Age copper miners at Mitterberg (Austria) worked this way, Agricola described it (1556), and at Rammelsberg (Goslar) it stayed in use into the 19th century; hard-rock copper and tin ore in bulk is what bronze needed.',
  'Mining is surface and shallow digging; Hydraulic Mining is Roman water sluicing (Las Medulas); Explosives brought blasting much later.',
  'Fire-Setting Gallery (REG); Mitterberg Copper Mines (WW, Austria, c. 1700 BCE); Rammelsberg (WW, Goslar)', 'B')
c('mine', 'MINE_DRAINAGE', 'Mine Drainage', 'MEDIEVAL', 'Waterwheels', '', 'Coal Mining; Atmospheric Engine',
  'Every deep mine floods: the Romans lifted water from Rio Tinto with series of treadwheels (1st-2nd c. CE), medieval miners used drainage adits and rag-and-chain pumps, Agricola drew water-powered pump sets (1556), and the Upper Harz water system (16th-19th c.) drove them; the Newcomen engine was built to drain a coal mine (Dudley Castle, 1712).',
  'Waterwheels is milling power; Coal Mining is bell pits and room-and-pillar; Atmospheric Engine (round 7) is the engine itself. No tech holds pumping and adits.',
  'Drainage Adit (REG); Rag-and-Chain Pump House; Upper Harz Water Management System (WW, 1536-1866); Great Laxey Wheel (WW, Isle of Man, 1854)', 'A')
c('mine', 'ASSAYING', 'Assaying', 'MEDIEVAL', 'Alchemy', 'Currency', 'Metallurgy',
  'Testing ore and coin by touchstone, cupellation and fire assay told miners what a vein was worth and mints whether coin was true; England\'s Trial of the Pyx is recorded from the late 13th c., and Biringuccio (1540), Agricola (1556) and Lazarus Ercker (1574) wrote the assayer\'s manuals.',
  'Alchemy is transmutation; Currency is coinage; Metallurgy is smelting and alloys. Overlaps Mineral Acids (parting) in the flask domain - pick one.',
  'Assay Office (REG); Trial of the Pyx (NW, London); Kutna Hora Italian Court Mint (WW, Bohemia, c. 1300)', 'C')
c('mine', 'SILVER_AMALGAMATION', 'Silver Amalgamation', 'RENAISSANCE', 'Metallurgy', 'Colonialism', 'Mercantilism',
  'Bartolome de Medina\'s patio process (Pachuca, New Spain, 1554) freed silver from poor ore with mercury; brought to Potosi in 1572 with mercury from Huancavelica (found 1563) and forced mita labour, it made Spanish-American silver the money of world trade - the Manila galleons from 1565, the price revolution and the bullion thinking of mercantilism.',
  'Metallurgy holds the Mint of Potosi wonder (could move here); Colonialism and Mercantilism are policy; Bills of Exchange and Banking are paper money.',
  'Mint of Potosi (existing WW, move); Cerro Rico (WW, Potosi, 1545); Huancavelica Mercury Mine (WW, Peru, 1563); Patio Yard (REG)', 'A')
c('mine', 'OIL_DRILLING', 'Oil Drilling', 'INDUSTRIAL', 'Steam Power', 'Geology', 'Refining',
  'Chinese percussion drillers already reached 1,000 m for brine at Zigong (Shenhai well, 1835); wells drilled for petroleum followed near Baku (1840s), Lukasiewicz\'s oil mine at Bobrka (Galicia, 1854) and Drake\'s steam-driven well at Titusville (1859), and Spindletop\'s rotary drilling (1901) - the crude oil that refineries need.',
  'Refining (its pedia: breaking crude into kerosene and gasoline) holds the Oil Derrick and Hydrocarbon Well, which could move here; Geology is the science; no tech holds drilling.',
  'Oil Derrick (existing building, move); Drake Well (WW, Titusville, 1859); Shenhai Well (WW, Zigong, 1835); Spindletop (WW, Texas, 1901)', 'A')
c('mine', 'OPEN_PIT_MINING', 'Open-Pit Mining', 'INDUSTRIAL', 'Civil Engineering', 'Steel', 'Advanced Metallurgy',
  "Daniel Jackling's Utah Copper began mining Bingham Canyon (1906) with railway steam shovels of the kind then digging the Panama Canal, taking copper ore of about 2 percent in bulk; with froth flotation (Broken Hill, 1905) low-grade porphyry copper, Mesabi iron and Climax molybdenum (1918) fed the electrical age and the alloy steels of advanced metallurgy.",
  'Modern Seismology carries the "Modern Mine" improvement and Steel the bridges; Advanced Metallurgy is the alloys; no tech holds bulk surface mining or flotation.',
  'Open-Pit Mine (REG); Flotation Mill; Bingham Canyon Mine (WW, Utah, 1906); Chuquicamata (WW, Chile, 1915)', 'A')
c('mine', 'OCEAN_FLOOR_MINING', 'Ocean-Floor Mining', 'INFORMATION', 'Unmanned Naval Vehicles', 'Deep Sea Exploration', 'Grid Storage; Abyss Colonization',
  'Manganese nodules dredged by HMS Challenger (1873) became a resource with John Mero\'s book (1965); test collectors lifted nodules from the Pacific in the late 1970s, the International Seabed Authority (1994) licenses the Clarion-Clipperton zone, and pilot mining for nickel, cobalt and manganese - battery metals - resumed in 2022 amid strong environmental objection.',
  'Deep Sea Exploration is science and submersibles (Challenger Deep); Abyss Colonization is ocean settlement; Offshore Platform (Plastics) is oil. No tech holds seabed mining.',
  'Nodule Collector (REG); Seabed Mining Vessel (unit); International Seabed Authority (NW, Kingston, 1994)', 'B')
c('mine', 'ROBOTIC_MINING', 'Robotic Mining', 'INFORMATION', 'Autonomous Vehicles', '', 'Asteroid Mining; Planetary Extraction',
  'Driverless haul trucks (Komatsu at Codelco\'s Gaby mine, Chile, 2008), Rio Tinto\'s remotely run Pilbara mines and its driverless AutoHaul ore trains (2018) took people out of the pit; NASA\'s regolith excavator RASSOR is the same idea for the Moon, and mining asteroids and Mars without crews depends on it.',
  'Autonomous Vehicles already holds an "Autonomous Mine" building (it could move here); Asteroid Mining and Planetary Extraction are the off-world places. Risk of near-duplication with Autonomous Vehicles.',
  'Autonomous Mine (existing building, move); Remote Operations Centre (REG); AutoHaul (WW, Pilbara, 2018); Regolith Excavator (unit)', 'B')
c('mine', 'BIOMINING', 'Biomining', 'INFORMATION', 'Bacterium Engineering', '', 'Planetary Extraction; Nanomining',
  'Bacteria that oxidise iron and sulphur leach copper from heaps and dumps (Kennecott, 1950s; a sizeable share of world copper today); the BioRock experiment on the ISS (2019) showed microbes leaching rare earths from basalt in microgravity - proposed for mining the Moon, Mars and asteroids.',
  'Bacterium Engineering is generic synthetic biology; Nanomining is nanobots. Spare.',
  'Bioleaching Heap (REG); BioRock Bioreactor (REG); Microbial Ore Plant', 'C')
c('mine', 'MERCURY_DISASSEMBLY', 'Mercury Disassembly', 'TRANSHUMAN', 'Self-Replicating Machines', 'Asteroid Extraction', 'Planet Cracking',
  'The classic feedstock for a Dyson swarm: solar-powered, self-copying mining machines strip the planet Mercury and throw its mass into orbit with mass drivers (worked through by Armstrong and Sandberg, "Eternity in six hours", Acta Astronautica 2013, after Bradbury 1997); taking apart one small planet is the first rehearsal of planet cracking.',
  'Planet Cracking (Stellar, "exomining" on arrival in a star system) and Asteroid Extraction are near; Mercury is otherwise only a colony and solar arrays. The Swarm finale is the consumer.',
  'Mercurian Mass Driver (REG); Caloris Strip Mine (WW); Swarm Feedstock Yard (REG); Hermean Seed Factory', 'A')

# ---------------------------------------------------------------- WHEEL
c('wheel', 'SLEDGES', 'Sledges', 'PREHISTORIC', 'Woodworking', '', 'Megalith Construction',
  'Sledges and sleds are older than the wheel: dog sledging on Zhokhov Island (Siberia) is dated about 9,000 years ago, and stone for monuments was hauled on wooden sledges over rollers or wetted tracks - as the Egyptian tomb of Djehutihotep shows a colossus moved (c. 1900 BCE) and as is proposed for the sarsens of Stonehenge.',
  'Trails is footpaths; The Wheel comes later (Ancient); Canine Domestication holds Sled Dog Trainer and Dene Sled Dogs (units/buildings, not a technique).',
  'Sledge Track (REG); Megalith Haul Road; Zhokhov Sled Camp (WW, Siberia, c. 7000 BCE); Dog Sled (unit)', 'A')
c('wheel', 'PACK_ANIMALS', 'Pack Animals', 'ANCIENT', 'Equine Domestication', '', 'Caravan Trade',
  'The donkey, domesticated in north-east Africa around 5000 BCE, and later the llama in the Andes carried loads where no cart could go; Old Assyrian merchants ran donkey caravans from Assur to Kanesh in Anatolia (c. 1950-1750 BCE), the first long-distance trade network known in detail, before camel caravans took over the deserts.',
  'Equine/Camelid Domestication are breeding; Caravan Trade (round 7) is caravanserais and trade organisation; Animal Riding is riding. No tech holds the pack saddle and pack train.',
  'Pack Station (REG); Karum of Kanesh (WW, Kultepe, c. 1900 BCE); Llama Train (unit); Pack Saddle Maker', 'B')
c('wheel', 'BREAST_STRAP_HARNESS', 'Breast-Strap Harness', 'CLASSICAL', 'Horse Breeding', 'Chariotry', 'Horse Collar',
  'Chinese carters of the Warring States period (c. 4th c. BCE) replaced the throat-and-girth harness, which choked a pulling horse, with a strap across the chest; the padded collar harness grew from it in China by the 5th c. CE and reached Europe as the horse collar.',
  'Horse Collar (round 7, Medieval) is the next step; Chariotry and Stirrup are war. Narrow - spare.',
  'Harness Maker (REG); Han Carter Yard; Breast-Strap Cart (unit)', 'C')
c('wheel', 'TURNPIKE_ROADS', 'Turnpike Roads', 'RENAISSANCE', 'Paved Roads', 'Parliaments', 'Civil Engineering',
  'England\'s first turnpike act (1663) and the turnpike trusts from 1706 charged tolls to repair roads, letting stagecoaches and Palmer\'s mail coaches (1784) run to timetables; Tresaguet in France (1775), Telford and McAdam (macadam, c. 1816-20) built them on engineered foundations, and Telford became the first president of the Institution of Civil Engineers (1820).',
  'Paved Roads is Roman paving (Via Appia); Road Building is earlier; Civil Engineering is 19th-c. works (tunnels, highrises). No tech holds the toll road and coaching era.',
  'Toll House (REG); Coaching Inn (REG); Holyhead Road (WW, Telford, 1815-26); Mail Coach (unit)', 'B')
c('wheel', 'STREETCARS', 'Streetcars', 'INDUSTRIAL', 'Electricity', 'Railroad', 'Mass Transit',
  'Horse trams on rails (New York and Harlem, 1832) gave way to Siemens\' electric tram at Lichterfelde, Berlin (1881) and Frank Sprague\'s overhead-wire system in Richmond, Virginia (1888), which spread to hundreds of cities within a decade; electric traction is what the first deep-level tube (City and South London, 1890) and modern transit run on.',
  'Mass Transit (buses, subway, London Underground) is the network; Railroad is steam; Motorized Transportation holds Cable Cars. No tech holds electric street railways.',
  'Tram Depot (REG); Streetcar Suburb; Richmond Union Passenger Railway (WW, 1888); Electric Tram (unit)', 'A')
c('wheel', 'TRAFFIC_CONTROL', 'Traffic Control', 'ATOMIC', 'Motorized Transportation', 'Electricity', 'Highway Systems; Automated Traffic',
  'A gas-lit semaphore signal stood outside Parliament in London (1868), the electric traffic light came to Cleveland (1914) and three colours to Detroit (1920), with painted centre lines (Michigan, 1911), stop signs and traffic engineering; controlled flow is what the motorway and, later, computer-run traffic are built on.',
  'Highway Systems is the motorway; Automated Traffic (Nanotech) is computer-driven vehicles; the "Docking Traffic Control" building is space. No tech holds signals and traffic rules.',
  'Traffic Signals (REG); Traffic Police Post; Traffic Management Centre (REG); Detroit Signal Tower (WW, 1920)', 'A')
c('wheel', 'HIGH_SPEED_RAIL', 'High-Speed Rail', 'ATOMIC', 'Electronics', 'Railroad', 'Magnetic Levitation; Megacities',
  'Japan\'s Tokaido Shinkansen (opened 1 October 1964) ran electric trains at 210 km/h on dedicated track with automatic train control; France\'s TGV (1981), Germany\'s ICE (1991) and China\'s network from 2008 followed, and the maglev lines are its successor (the Chuo Shinkansen wonder already sits under Megacities).',
  'Railroad is steam; Mass Transit is urban; Magnetic Levitation (Shanghai Maglev) and Supersonic Rails (vactrain) are later. No tech holds high-speed wheel-on-rail.',
  'Shinkansen Station (REG); Tokaido Shinkansen (WW, 1964); TGV Sud-Est (WW, 1981); High-Speed Train (unit)', 'A')
c('wheel', 'ELECTRIC_VEHICLES', 'Electric Vehicles', 'INFORMATION', 'Lithium-Ion Batteries', '', 'Autonomous Vehicles; Grid Storage',
  'Battery cars lost to petrol around 1910, returned with the GM EV1 (1996), the lithium-ion Tesla Roadster (2008) and Nissan Leaf (2010), and by the 2020s were most new cars sold in Norway and a large share in China; the self-driving fleets are electric, and car batteries are a growing part of grid storage.',
  'Lithium-Ion Batteries (round 7) is the cell; Motorized Transportation is the petrol car; Autonomous Vehicles is driverless.',
  'Charging Station (REG); Battery Swap Station; Gigafactory (WW, Nevada, 2016); Electric Bus (unit)', 'B')
c('wheel', 'PRESSURIZED_ROVERS', 'Pressurized Rovers', 'NANOTECH', 'Lunar Bases', '', 'Lunar Colonization; Planetary Colonization',
  'After Lunokhod 1 (1970) and the Apollo Lunar Roving Vehicle (1971), settlement needs shirt-sleeve vehicles that range hundreds of kilometres: NASA\'s Space Exploration Vehicle concept (c. 2008) and the Toyota-JAXA pressurized rover agreed in 2024 for a later Artemis mission are the real designs for crews living away from one base.',
  'Lunar Exploration holds the Lunar Rover unit (Apollo); Lunar Colonization holds Lunar Path routes; Planetary Colonization is Mars bases. No tech holds long-range crewed surface transport.',
  'Rover Garage (REG); Lunar Cruiser (unit); Mars Traverse Depot (REG); Long-Range Rover (unit)', 'A')
c('wheel', 'LUNAR_RAILWAYS', 'Lunar Railways', 'NANOTECH', 'Lunar Colonization', 'Magnetic Levitation', 'Lunar Trade',
  'DARPA\'s LunA-10 study (2023-24) asked industry for a lunar railroad to haul regolith, ice and cargo between polar bases, and NASA\'s NIAC FLOAT project (JPL, 2024) studied magnetic robots gliding on a printed track - freight rail for the lunar economy.',
  'Lunar Colonization has Lunar Path routes; Supersonic Rails holds Planetary Maglev routes; Lunar Trade is the economy. Early proposals only - spare.',
  'Lunar Rail Depot (REG); Polar Ice Railway (WW); Regolith Freight Car (unit)', 'C')

# ---------------------------------------------------------------- WING
c('wing', 'KITES', 'Kites', 'MEDIEVAL', 'Paper', 'Sericulture', 'Weather Forecasting',
  'Kites of silk and bamboo were flown in China by tradition from Mozi and Lu Ban (5th c. BCE) and are recorded at the siege of Taicheng (549 CE); paper kites spread through Asia and the Pacific and reached Europe late, where Wilson and Melville lifted thermometers by kite (Glasgow, 1749) and Franklin drew electricity from a storm (1752).',
  'Hot Air Balloon is 1783; Weather Lore/Forecasting are not flight; the round-5 saga "Flight" already has kite events (EVENTTRIGGER_HZ_SA_FLIGHT_*). No tech holds the kite.',
  'Kite Festival Ground (REG); Weifang Kite Workshop; Uttarayan (WW, Gujarat); Man-Lifting Kite (unit)', 'B')
c('wing', 'PARACHUTES', 'Parachutes', 'INDUSTRIAL', 'Hot Air Balloon', '', 'Advanced Aviation',
  'Sketched by Leonardo and Vrancic (Homo Volans, c. 1615), first jumped by Lenormand (1783) and from a balloon by Garnerin over Paris (1797), the parachute saved balloon observers in the First World War and carried the first airborne troops (Soviet exercise, 1930) whose Paratrooper unit the tree already has.',
  'Advanced Aviation holds the Paratrooper unit; Balloon is military ballooning. Narrow - spare.',
  'Parachute Factory (REG); Parachute Training Tower; Garnerin\'s Jump (WW, Paris, 1797)', 'C')
c('wing', 'AERODYNAMICS', 'Aerodynamics', 'INDUSTRIAL', 'Balloon', 'Physics', 'Flight',
  'George Cayley separated lift, drag and thrust and drew the fixed-wing aeroplane (1799, On Aerial Navigation 1809-10); Wenham\'s wind tunnel (1871), Otto Lilienthal\'s some 2,000 glider flights (1891-96) and the Wrights\' own wind tunnel (1901) supplied the data without which the 1903 Flyer could not have flown.',
  'Flight (Kitty Hawk) is powered flight; Balloon is lighter-than-air; Physics is general mechanics. No tech holds gliding and wing science.',
  'Wind Tunnel (REG); Gliding Club (REG); Lilienthal\'s Fliegeberg (WW, Berlin-Lichterfelde, 1894); Glider (unit)', 'A')
c('wing', 'AIRLINES', 'Airlines', 'ATOMIC', 'Flight', 'Mail', 'Advanced Aviation; Tourism',
  'The first official airmail flew at Allahabad (18 February 1911), DELAG carried passengers by Zeppelin from 1910, KLM (1919) and the London-Paris services began scheduled flying, and US airmail contracts (Kelly Act, 1925) built the airlines that commercial airports and air tourism grew from.',
  'Flight holds the first Airport; Advanced Aviation the Commercial Airport; Mail is classical post. No tech holds scheduled air transport.',
  'Airline Office (REG); Airmail Field (REG); KLM (WW, The Hague, 1919); Airliner (unit)', 'B')
c('wing', 'AIR_TRAFFIC_CONTROL', 'Air Traffic Control', 'ATOMIC', 'Radar', '', 'Unmanned Air Vehicles; Automated Traffic',
  'From Archie League\'s flags at St. Louis (1929) to the first radio tower (Cleveland 1930), the first airway control centre (Newark 1935), radar control after the war and the FAA created after the 1956 Grand Canyon collision (1958), controlled airspace made dense flying safe; fitting drones into it and computer-run traffic are its heirs.',
  'Radar is detection; Automated Traffic (Nanotech) is computer-driven vehicles; Unmanned Air Vehicles are drones. No tech holds airspace control.',
  'Control Tower (REG); Area Control Centre (REG); ICAO (NW, Montreal, 1947)', 'A')
c('wing', 'JET_AIRLINERS', 'Jet Airliners', 'ATOMIC', 'Jet Propulsion', '', 'Space Tourism; Megacities',
  'The de Havilland Comet opened jet passenger service (BOAC, 2 May 1952), the Boeing 707 (Pan Am, 1958) and the wide-body 747 (1970) made long-haul flying cheap, creating mass air travel, hub airports and the aerotropolis.',
  'Jet Propulsion holds jet engines and the Air Freighter; Supersonic Flight is Concorde-era speed; Megacities holds Aerotropolis. Weak to-links.',
  'Jet Airport Terminal (REG); Jumbo Jet Hangar; Boeing Everett Factory (WW, 1967); Jet Airliner (unit)', 'B')
c('wing', 'URBAN_AIR_MOBILITY', 'Urban Air Mobility', 'INFORMATION', 'Unmanned Air Vehicles', 'Lithium-Ion Batteries', 'Skyroads; Automated Traffic',
  'Battery-electric vertical-takeoff air taxis: EHang\'s pilotless EH216-S received a type certificate in China (October 2023), and Joby, Archer and others are certifying piloted ones; the "flying cars" and rooftop ports of the Skyroads tech start here.',
  'Unmanned Air Vehicles are military drones; Vertical Flight is helicopters; Skyroads (Nanotech) holds Rooftop Flying Car Port.',
  'Vertiport (REG); Air Taxi Service (REG); Delivery Drone Hub; Air Taxi (unit)', 'A')
c('wing', 'REUSABLE_LAUNCHERS', 'Reusable Launchers', 'INFORMATION', 'Commercial Spaceflight', '', 'Lunar Colonization; Asteroid Mining',
  'The Space Shuttle (1981) reused its orbiter at great cost; Blue Origin\'s New Shepard (November 2015) and SpaceX\'s Falcon 9 (21 December 2015; first reflight 2017) landed their boosters, cutting launch prices and leading to fully reusable heavy launchers on which lunar and asteroid industry are planned.',
  'Commercial Spaceflight (its pedia: NASA COTS 2006, private launch) holds the Heavy Rocket; Space Stations holds the Space Shuttle unit. No tech holds reusability.',
  'Booster Landing Zone (REG); Launch Tower; Starbase (WW, Texas, 2019); Reusable Booster (unit)', 'A')
c('wing', 'SPACEPLANES', 'Spaceplanes', 'NANOTECH', 'Hypersonic Flight', '', 'Orbital Flight',
  'Winged craft that fly to space: the X-15 (1959-68), the Space Shuttle and Buran, the unmanned X-37B (2010) and the Dream Chaser; single-stage designs with air-breathing rocket engines such as Skylon (SABRE, Reaction Engines; company in administration 2024) remain the proposal for runway-to-orbit flight.',
  'Hypersonic Flight is Mach 5 in the air; Orbital Flight is generic orbit; Weightless Flight is speculative propulsion. No tech holds the winged launcher.',
  'Spaceplane Runway (REG); Skylon (WW); Spaceplane (unit)', 'B')
c('wing', 'IN_SPACE_ASSEMBLY', 'In-Space Assembly', 'NANOTECH', 'Automated Robotics', 'Orbital Flight', 'Orbital Megastructures; Generation Ships',
  'The International Space Station was assembled in orbit from 1998 to 2011 by astronauts and the Canadarm2 robot; NASA\'s robotic assembly projects (OSAM-1, Archinaut) and studies of telescopes too big for any rocket point to structures built only in orbit - the way every worldship design (BIS, Project Hyperion) is meant to be built.',
  'Space Stations is the station; Orbital Megastructures (O\'Neill cylinders) and Generation Ships are what gets built; Space Tethers is momentum transfer. No tech holds orbital construction.',
  'Orbital Assembly Yard (REG); Robotic Assembly Arm; Worldship Dock (NW); Truss Factory', 'B')
c('wing', 'CYCLER_ORBITS', 'Cycler Orbits', 'TRANSHUMAN', 'Orbital Flight', '', 'Planetary Trade',
  'Buzz Aldrin (1985) and later Purdue studies proposed large ships parked on orbits that swing between Earth and Mars forever, with small taxis meeting them - interplanetary liners that never stop, the backbone of regular passenger traffic between the worlds.',
  'Content already exists without a tech: The Aldrin Cyclers (Planetary Economics), Mars Cycler NW (Planetary Trade), Cycler Berth (Fusion Spacecraft) - could gather here. Planetary Trade is the economy.',
  'The Aldrin Cyclers (existing, move); Mars Cycler (existing NW, move); Cycler Taxi Port (REG)', 'B')

# --------------------------------------------------------------------------------- validate
rows = list(csv.DictReader(open(os.path.join(R8, 'tech_tree_r8.tsv'), encoding='utf-8'), delimiter='\t'))
byname = {}
for r in rows:
    if r['enabled'] == 'yes':
        byname[r['name'].lower()] = r
types = set(r['type'] for r in rows)
exist_names = set()
for line in open(os.path.join(R8, 'names_existing_r8.tsv'), encoding='utf-8'):
    f = line.rstrip('\n').split('\t')
    if len(f) > 2:
        exist_names.add(f[2].lower())
ERAS = 'PREHISTORIC ANCIENT CLASSICAL MEDIEVAL RENAISSANCE INDUSTRIAL ATOMIC INFORMATION NANOTECH TRANSHUMAN STELLAR'.split()
bad = 0
out = []
seen = set()
for d, t, name, era, frm, also, to, note, dup, unl, rank in C:
    T = 'TECH_HZ_' + t
    errs = []
    if T in types: errs.append('type exists')
    if name.lower() in exist_names: errs.append('name exists')
    if name.lower() in seen: errs.append('dup name in list')
    seen.add(name.lower())
    if era not in ERAS: errs.append('bad era')
    def g(n):
        r = byname.get(n.strip().lower())
        if not r: errs.append('unknown/disabled tech ' + n)
        return r
    f = g(frm)
    al = [g(x) for x in also.split(';') if x.strip()]
    tl = [g(x) for x in to.split(';') if x.strip()]
    if not (1 <= len(tl) <= 3): errs.append('to count')
    if len(al) > 2: errs.append('also count')
    if f and all(tl):
        fx = int(f['iGridX'])
        lo = max([fx] + [int(a['iGridX']) for a in al if a])
        for x in tl:
            tx = int(x['iGridX'])
            if tx <= fx: errs.append('to %s not after from' % x['name'])
            elif tx - lo < 2: errs.append('to %s (x%d) too close to latest prereq x%d - needs inserted column' % (x['name'], tx, lo))
    if rank not in 'ABC': errs.append('rank')
    info = 'from x%s' % (f['iGridX'] if f else '?')
    if al: info += ' also x' + ','.join(a['iGridX'] for a in al if a)
    info += ' -> to x' + ','.join(x['iGridX'] for x in tl if x)
    print('%-6s %-26s %-11s %s %s  %s' % (d, name, era, rank, info, '; '.join(errs)))
    if errs: bad += 1
    out.append([d, T, name, era, frm, also, to, note, dup, unl, rank])
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', encoding='utf-8', newline='') as fh:
    fh.write('\t'.join('domain type name era from also to note dup_check unlocks rank'.split()) + '\n')
    for o in out:
        for v in o:
            assert '\t' not in v and '\n' not in v
        fh.write('\t'.join(o) + '\n')
from collections import Counter
print('rows', len(out), 'flagged', bad, Counter((o[0], o[10]) for o in out))
