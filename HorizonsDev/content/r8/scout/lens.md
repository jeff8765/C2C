# Thread `lens` - the Lens (optics and the sciences of seeing)

Scout: `r8-scout-matter`, 2026-11-14. Rows: `scout\candidates_r8-scout-matter.tsv` (domain `lens`, 10 rows).
Sources: `r8\tech_tree_r8.tsv` (live tree after round 7, enabled techs only), `names_existing_r8.tsv`
(unlocks per tech, name clashes), civilopedia texts in `Assets\XML\GameText\Tech_CIV4GameText.xml` and the Horizons
text module (READ). Helper scripts: `r8\research\r8-scout-matter\tt.py`, `namecheck.py`, `cands.py` (validates every row:
techs exist and are enabled, `to` column > `from`/`also` column + 1, type and name unused).

## What exists (enabled; era, column x / row y)

| tech | era | x/y | what it holds (pedia / unlocks) |
|---|---|---|---|
| Stargazing | Ancient | 24/3 | naked-eye sky, Stargazer's Hut, Serpent Mound |
| Glass Blowing | Ancient | 32/5 | glassware, Glassblower's Workshop |
| Stained Glass | Medieval | 47/9 | windows, Notre Dame |
| **Optics** | Medieval | 47/11 | pedia: "eye glasses, telescopes and microscopes", Galileo, Janssen, Leeuwenhoek; Book of Optics (Alhazen) WW, Optometrist |
| Perspective | Medieval | 50/11 | painters' geometry, Sistine Chapel |
| Astrolabe | Renaissance | 54/15 | navigation instrument |
| Astronomy | Renaissance | 55/15 | Observatory, Copernicus, Uraniborg |
| Lead Glass | Renaissance | 56/19 | Ravenscroft crystal glass 1674 - **no successor in the tree** |
| Heliocentrism | Renaissance | 58/11 | Rudolphine, Transit of Venus |
| Microbiology | Renaissance | 61/15 | Leeuwenhoek's Microscopes WW |
| Photography | Industrial | 67/1 | pedia names camera obscura as forerunner |
| X-Rays (r7) | Industrial | 74/7 | Radiology Clinic, Radium Institute |
| Motion Pictures / Television | Ind/Atomic | 75/3, 82/15 | film, TV |
| Cosmology | Atomic | 80/5 | Mount Wilson Observatory, Planetarium |
| Radio Astronomy | Atomic | 86/13 | Arecibo, Radio Telescope, SETI |
| Laser | Atomic | 88/17 | Accelerator, Laser Eye Surgery |
| Fiber Optics | Information | 95/11 | TAT-8, the Internet |
| Exoplanet Discovery | Information | 97/9 | E-ELT, JWST, Kepler, Great Observatories; pedia mentions the 2008 Keck/Gemini direct images |
| Medical Imaging (r7) | Information | 98/19 | MRI |
| Imaginary Physics | Information | 101/17 | holds the LIGO wonder |
| Organic Photonics | Information | 104/15 | OLED |
| Holographics / Interactive Glass / Amplified Wavelengths | Nanotech | 113/7, 117/7, 117/9 | holograms, smart glass, ZBLAN fibre |
| Optronics | Transhuman | 126/7 | Starshade Flotilla WW |
| Photonic Satellites | Transhuman | 129/7 | Asteroid Belt Astronomical Telescope WW, lightsails |
| Gravitational Lensing (r7) | Stellar | 141/15 | Solar Gravitational Lens Telescope WW |
| Planet Scouting / Planet Scanning | Stellar | 142/13, 144/5 | interstellar settlement / nanomorphic surveillance; "Cislunar Interferometry Baseline" building |

Also seen in the live content: Astronautics holds the *Hubble Space Telescope* project, Jovian Exploration the
ATLAST telescope.

**Searched** (regex on names and types, then pedia reads): optic, lens, glass, mirror, spectac, microscop, telescop,
spectro, photo, imag, radio astron, interfer, observ, astronom, camera, vision, light, laser, holo, exoplan, sight;
names table for Telescope, Microscop, Spectac, Interferometry, Hubble, LIGO, Fraunhofer, Zeiss, Starshade.

## Candidates in historical order

1. **Mirrors** (Ancient, C) - obsidian (Catalhoyuk c. 6000 BCE), copper, Chinese bronze mirrors; ornaments and
   sacred objects (Yata no Kagami). from Copper Working; to Ornamentation, Shinto. Thin `to`.
2. **Catoptrics** (Classical, B) - Euclid's Optics, Diocles on burning mirrors, Hero, Ptolemy's refraction tables;
   Alhazen built on them. from Geometry; to **Optics** (Optics today hangs from Alchemy only).
3. **Camera Obscura** (Renaissance, C) - pinhole/lens camera of Mozi, Alhazen, Cardano 1550, della Porta 1558;
   the box Niepce photographed in. from Perspective; to Photography.
4. **Achromatic Lenses** (Renaissance, A) - crown + flint glass doublet (Hall c. 1733, Dollond 1758); precise
   theodolites (Ramsden 1787) and the microscopes of germ theory. from Lead Glass (gives it its first successor);
   to Geodesy, Germ Theory.
5. **Spectroscopy** (Industrial, A) - Fraunhofer lines 1814, Kirchhoff-Bunsen 1859, helium in the Sun 1868, redshifts
   1912-29. from Chemistry (+Gas Lighting: the Bunsen flame); to Quantum Physics, Cosmology.
6. **Interferometry** (Industrial, A) - Michelson 1881, Michelson-Morley 1887 null result; later stellar diameters,
   VLA, EHT. from Electromagnetism (+Physics); to Theory of Relativity.
7. **Electron Microscopy** (Atomic, A) - Ruska-Knoll 1931, viruses 1939, STM 1981 (atoms seen and moved). from
   Electronics (+Quantum Physics); to Molecular Biology, Nanotechnology.
8. **Photolithography** (Atomic, A) - circuits printed with light (1957, planar 1959) up to EUV (2019). from
   Semiconductors (+Photography); to Microprocessor, Nanoelectronics.
9. **Adaptive Optics** (Information, A) - Babcock 1953, astronomy from 1989-90; the first exoplanet images (2008).
   from Laser (+Early Computing); to Exoplanet Discovery.
10. **Exo-Earth Imaging** (Nanotech, A) - Habitable Worlds Observatory (Astro2020, 2040s), LIFE interferometer:
    images and atmospheres of Earth-like planets. from Exoplanet Discovery (+Orbital Flight); to Generation Ships,
    Gravitational Lensing.

## The thread I would pick (7)

Catoptrics - Achromatic Lenses - Spectroscopy - Interferometry - Electron Microscopy - Adaptive Optics -
Exo-Earth Imaging (Photolithography as the 8th if a slot is free).

Why: each one is a new *way of seeing* that the next science stood on (Greek geometry of light -> Alhazen; the
doublet -> surveys and bacteria; spectral lines -> quantum atom and expanding universe; interference -> relativity;
electrons -> viruses and atoms; correcting the air -> other planets; blocking a star -> another Earth). Seven eras
(Classical to Nanotech), every `to` lands on a mandatory existing tech, and two of them repair odd spots in the live
tree: Optics gets a real ancestor, and Lead Glass stops being a dead end. Photolithography is just as strong but is
"seeing" only by its method; it fits the thread if the coordinator wants an Information-age industrial payoff.
Mirrors and Camera Obscura are spares.

## Into the finale (the Exodus)

Exo-Earth Imaging is the survey that tells a civilization *where* to send a worldship: a catalogue of nearby stars
with planets whose air shows oxygen and water. It feeds Gravitational Lensing (the solar-lens telescope at 550 AU that
maps such a planet's surface) and Generation Ships. A finale tech or project of the Exodus ("Target Star Survey",
"choose the destination") should require Exo-Earth Imaging; buildings such as a Target Star Catalogue (NW) and the
existing Starshade Flotilla (moved from Optronics) can sit on it. If the coordinator places it in the Transhuman era
instead (between Photonic Satellites and the Stellar techs), the dates still allow it - the weave decides.

## Doubts

* **Optics is an umbrella.** Its pedia claims spectacles, the telescope and the microscope, so I did not propose
  "Telescopes", "Microscopy" or "Spectacles"; Achromatic Lenses is the nearest distinct step. If the coordinator wants
  the telescope as its own Renaissance step (Galileo 1609 -> Heliocentrism), Optics' pedia must be cut back first.
* **Space telescopes** are content-heavy but already scattered (Hubble project under Astronautics, JWST/Kepler under
  Exoplanet Discovery, ATLAST under Jovian Exploration); a "Space Telescopes" tech would mostly move content. Left out.
* **Gravitational-wave astronomy** dropped: LIGO already sits under Imaginary Physics.
* The `to` of Exo-Earth Imaging is long (col ~121 -> 139/141); it is an AND requirement, not an arrow, but the weave
  should check how it draws.
