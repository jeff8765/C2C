# -*- coding: ascii -*-
"""Generator for Horizons batch RX (round 11 "Grandeur"): the thread "the Helix" - heredity and biotechnology.

    python gen_rx.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_RX_CIV4BuildingInfos.xml       8 ordinary buildings (2 orbital), 4 World Wonders, 1 capstone
  Modules\\Horizons\\Horizons_RX_CIV4UnitInfos.xml           1 unit (deep copy of a live unit + edit list)
  Modules\\Horizons\\Horizons_RX_CIV4ArtDefines_Unit.xml     its art define (live model, own button)
  XML\\GameText\\Modules\\Horizons\\Horizons_RX_CIV4GameText.xml   buildings, unit, the four texts of the 7 technologies
  techs_RX.tsv, art_RX.tsv, rehome_RX.tsv, gp_names_RX.tsv, hints_RX.json, _work\\items_RX.tsv (summary for verify_rx.py)
Edit here and re-run; never hand-edit the generated files. notes_RX.md is written by hand.
Patterns: round-11 batches RW (gen_rw.py: buildings, texts, units) and RY (plan reading, tradition switch).

Prices (ROUND11_GUIDE 4.2): read TECH_PLAN_R11.tsv (round 11, thread RX; else weave\\plan_by_thread_r11.tsv) at EVERY
run; a technology not yet in the plan gets a PROVISIONAL cost_col = the middle cost_col of the live technologies of its
draft era, and one line "PROVISIONAL: <type>" is printed.
"""
import copy, io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
RX = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RX))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
PLAN_BY_THREAD = os.path.join(R11, 'weave', 'plan_by_thread_r11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
COLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']     # "orbital building" (ROUND9_GUIDE 2)
MULT = {'REG': 'rule_REG', 'NW': 'rule_NW', 'WW': 'rule_WW'}
THREAD = 'RX'
TRADITION = 'PROMOTION_HZ_TRADITION_HELIX'   # the capstone's free promotion; batch NA writes it (ROUND11_GUIDE 3.1)


def read_tsv(path):
    if not os.path.isfile(path):
        return []
    lines = io.open(path, encoding='utf-8').read().splitlines()
    if not lines:
        return []
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l.strip()]


def tradition_known():
    """True once the promotion exists (installed game or a staged batch's PromotionInfos). Until then the capstone's
    FreePromoTypes block is left out (DECISIONS_R11 9: kept behind this switch; re-run after NA is staged)."""
    if TRADITION in set(R.get('types') or []):
        return True
    stg = os.path.dirname(RX)
    for b in os.listdir(stg):
        d = os.path.join(stg, b, 'Modules', 'Horizons')
        if not os.path.isdir(d):
            continue
        for f in os.listdir(d):
            if f.endswith('PromotionInfos.xml'):
                if ('<Type>%s</Type>' % TRADITION) in io.open(os.path.join(d, f), encoding='utf-8', errors='replace').read():
                    return True
    return False


USE_TRADITION = tradition_known()


def plan_rows():
    """round-11 rows of this thread (TECH_PLAN_R11.tsv, else weave\\plan_by_thread_r11.tsv)"""
    for path in (PLAN, PLAN_BY_THREAD):
        rows = [r for r in read_tsv(path) if r.get('thread') == THREAD and r.get('round', '11') == '11'
                and r.get('type', '').startswith('TECH_')]
        if rows:
            return dict((r['type'], r) for r in rows), path
    return {}, None


PLAN_ROWS, PLAN_SRC = plan_rows()
DRAFT_ALL = dict((d['type'], d) for d in read_tsv(DRAFT))
DRAFT_ROWS = dict((t, d) for t, d in DRAFT_ALL.items() if d.get('batch') == THREAD)
MUST = [t for t, d in DRAFT_ROWS.items() if d['priority'] == 'must']
LEVEL = {}
UNIT_MEDIAN = {}
for d in read_tsv(LEVELS):
    if not d.get('cost_col', '').strip() or not d.get('rule_REG', '').strip():
        continue
    cc = int(d['cost_col'])
    LEVEL.setdefault(cc, d)
    if d.get('median_unit'):
        UNIT_MEDIAN.setdefault(cc, []).append(int(float(d['median_unit'])))


def live_cost_cols():
    out = {}
    for ln in io.open(COLS, encoding='utf-8').read().splitlines()[1:]:
        p = ln.split('\t')
        if len(p) > 1 and p[1].strip():
            out[p[0]] = int(float(p[1]))
    return out


LIVE_COLS = live_cost_cols()
PROVISIONAL = []


def era_middle(era):
    """middle cost_col of the enabled live technologies of a draft era (ROUND11_GUIDE 4.2)"""
    key = 'C2C_ERA_GALACTIC' if era == 'STELLAR' else 'C2C_ERA_' + era
    vals = sorted(LIVE_COLS[t] for t, d in R['techs'].items()
                  if d.get('enabled') and d.get('era') == key and t in LIVE_COLS)
    return vals[len(vals) // 2]


def cost_col(tech):
    if tech in PLAN_ROWS and PLAN_ROWS[tech].get('cost_col', '').strip():
        return int(float(PLAN_ROWS[tech]['cost_col']))
    if tech in DRAFT_ROWS:
        if tech not in PROVISIONAL:
            PROVISIONAL.append(tech)
        return era_middle(DRAFT_ROWS[tech]['era'])
    return LIVE_COLS[tech]


def tech_era(tech):
    if tech in PLAN_ROWS:
        return PLAN_ROWS[tech]['era'].upper()
    return DRAFT_ROWS[tech]['era'].upper()


def tech_name(t):
    if t in PLAN_ROWS:
        return PLAN_ROWS[t]['name']
    if t in DRAFT_ALL:
        return DRAFT_ALL[t]['name']
    return R['techs'].get(t, {}).get('desc') or t


def leads_to(t):
    if t in PLAN_ROWS and PLAN_ROWS[t].get('required_by', '').strip():
        return [tech_name(x.split(':')[0]) for x in PLAN_ROWS[t]['required_by'].split()]
    return [tech_name(x) for x in re.findall(r'TECH_[A-Z0-9_]+', DRAFT_ROWS[t]['to'])]


def cost(e):
    cols = [cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])]
    return int(LEVEL[max(cols)][MULT[e['kind']]])


# ------------------------------------------------------------------ XML value helpers (CL / RW pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def yields(f=0, p=0, c=0):                    # food, production, commerce
    return ('list', 'iYield', trim([f, p, c]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


CT, NS, MI, DS, GE, GD, EE = ('TECH_HZ_CELL_THEORY', 'TECH_HZ_NATURAL_SELECTION', 'TECH_HZ_MENDELIAN_INHERITANCE',
                              'TECH_HZ_DNA_SEQUENCING', 'TECH_HZ_GENOME_EDITING', 'TECH_HZ_GENE_DRIVES',
                              'TECH_HZ_EXTREMOPHILE_ENGINEERING')

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[CT] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_GROWTH:3', '',
    'Rudolf Virchow, "Cellular-Pathologie", Archiv fuer pathologische Anatomie und Physiologie 8 (1855); the Latin '
    'formula, used earlier by F.-V. Raspail (1825), became famous as Virchow\'s motto',
    "Robert Hooke saw little chambers in a slice of cork in 1665 and called them cells, and Antoni van Leeuwenhoek "
    "watched tiny animals swim in a drop of water, but nobody knew what the units of life were. Better microscopes, "
    "with lenses corrected for colour, changed that. In 1838 the botanist Matthias Schleiden argued that every plant "
    "is built of cells, and in 1839 the physiologist Theodor Schwann extended the claim to animals: all living things "
    "are made of cells or of what cells produce. Where new cells came from was disputed until Robert Remak and Rudolf "
    "Virchow showed that they arise by division, and Virchow made the formula every cell from a cell famous in 1855. "
    "In his lectures on cellular pathology, printed in 1858, he moved the seat of disease from the humours of old "
    "medicine to the cells themselves; the microscope became a tool of diagnosis, and the pathology laboratory "
    "followed. Once bacteria were seen to be cells as well, the way lay open to the germ theory of disease and to "
    "scientific medicine.",
    '"Omnis cellula e cellula." - Rudolf Virchow',
    "Cell Theory brings the Histology Laboratory and Virchow's Pathological Museum",
    'A round brass microscope with a glass slide under it, and a magnified circle beside it showing a honeycomb of '
    'pink cells with dark nuclei. Brass, pink and violet.')
TECHS[NS] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_CULTURE:2;FLAVOR_GROWTH:2', '',
    'Charles Darwin, On the Origin of Species (London, 1859), last paragraph',
    "Naturalists had long suspected that species change, but nobody could say how. Charles Darwin came home from five "
    "years on the Beagle in 1836 and filled notebooks on the transmutation of species; in 1838, reading Thomas "
    "Malthus on population, he saw a mechanism. More young are born than can survive, they vary, and the variations "
    "that help in the struggle for life are passed on more often, so that over many generations species are shaped "
    "to their ways of life. He worked for twenty years at Down House in Kent, breeding pigeons and writing to breeders "
    "and gardeners, until a letter from Alfred Russel Wallace, collecting in the Malay Archipelago, arrived in 1858 "
    "with the same idea. Papers by both men were read at the Linnean Society in London on 1 July 1858, and On the "
    "Origin of Species appeared on 24 November 1859. The book divided scientists and churches alike, and the debate "
    "at Oxford in June 1860 became a legend. Within a generation most biologists accepted that all species descend "
    "from common ancestors, and evolution became the organising idea of the study of life, of animal behaviour and of "
    "living things in their surroundings.",
    '"There is grandeur in this view of life." - Charles Darwin',
    "Natural Selection brings the Hall of Evolution and Down House",
    'A branching tree of life drawn in brown ink on cream paper, with a finch on one twig and a fossil shell at the '
    'root. Cream, sepia and green.')
TECHS[MI] = (
    'ADVISOR_GROWTH', 'FLAVOR_SCIENCE:6;FLAVOR_GROWTH:4', '',
    'Gregor Mendel, "Versuche ueber Pflanzen-Hybriden" (Brno, 1866), section 2 "Selection of the Experimental '
    'Plants", trans. William Bateson, "Experiments in Plant Hybridisation" (1901), as printed by mendelweb.org '
    '(checked 2026-11-28)',
    "Breeders knew that offspring resemble their parents, but most believed that inheritance blended, like paints "
    "mixed in a pot. In the garden of the Augustinian abbey of Saint Thomas in Brno, the friar Gregor Mendel crossed "
    "varieties of the garden pea from 1856 to 1863, following seven clear traits such as the shape of the seed and "
    "the colour of the flower, and counting tens of thousands of plants. The traits did not blend. They were carried "
    "by paired factors, one from each parent, that separated again in the next generation in fixed ratios, three to "
    "one where one form was dominant. He read his results to the natural history society of Brno in 1865 and "
    "published them in 1866, and for thirty-four years they were almost ignored. In 1900 Hugo de Vries, Carl Correns "
    "and Erich von Tschermak came upon the same laws and found Mendel's paper; William Bateson championed it and named "
    "the new science genetics in 1905, and in Thomas Hunt Morgan's fly room in New York the factors were placed on "
    "the chromosomes. Breeders could now plan their crosses, and the search began for the substance of the gene.",
    '"The value and utility of any experiment are determined by the fitness of the material to the purpose for which '
    'it is used." - Gregor Mendel',
    "Mendelian Inheritance brings the Plant Breeding Station, Mendel's Garden and the John Innes Horticultural "
    "Institution, the capstone of the Helix",
    'Four green pea pods in a row, three with round yellow peas and one with wrinkled green peas, on a garden-bed '
    'background. Pea green, yellow and soil brown.')
TECHS[DS] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:7;FLAVOR_GROWTH:2', '',
    'Frederick Sanger, "Sequences, Sequences, and Sequences", Annual Review of Biochemistry 57 (1988), opening '
    'sentence, as printed by Paul Berg, "Fred Sanger: a memorial tribute", PNAS 111 (2014), PMC3903207 (checked '
    '2026-11-28; a secondary printing - the 1988 article itself was not seen)',
    "By the 1950s genes were known to be made of DNA, a double helix built from four kinds of bases, but reading the "
    "order of those bases was another matter. Frederick Sanger of Cambridge, who had already won a Nobel Prize for "
    "the sequence of the protein insulin, turned to the nucleic acids. In 1977 his group published the chain "
    "termination method, and in the same year Allan Maxam and Walter Gilbert at Harvard described a chemical one; "
    "Sanger's team also read the complete genome of a small virus, more than five thousand bases long. Fluorescent "
    "dyes and automated machines turned sequencing into an industry in the late 1980s, and the international Human "
    "Genome Project, begun in 1990, completed its reference sequence of about three billion bases in April 2003. "
    "From 2005 machines that read millions of short fragments at once cut the price of a human genome from billions "
    "of dollars to about a thousand within ten years. Medicine, the study of evolution and the tracing of outbreaks "
    "all came to rest on reading DNA, and so did the databases built to store and compare it.",
    '"Of the three main activities involved in scientific research, thinking, talking, and doing, I much prefer the '
    'last and am probably best at it." - Frederick Sanger',
    "DNA Sequencing brings the Sequencing Centre and the Sanger Centre",
    'A strip of DNA sequence shown as four coloured peaks, green, blue, black and red, rising from a glowing '
    'double helix. Dark background with bright dye colours.')
TECHS[GE] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:7;FLAVOR_GROWTH:3', '',
    'Nobel Prize in Chemistry 2020, citation for Emmanuelle Charpentier and Jennifer A. Doudna (nobelprize.org)',
    "Reading genomes was one thing; changing them at a chosen place was another. Early genetic engineering inserted "
    "genes more or less where they happened to land. In 1996 researchers joined a DNA-cutting enzyme to zinc-finger "
    "proteins that could be designed to recognise a chosen sequence, and let the cell's own repair of the cut make "
    "the change; TALENs, built from proteins of bacteria that attack plants, followed in 2010. In 2012 Emmanuelle "
    "Charpentier and Jennifer Doudna showed that the CRISPR-Cas9 system of bacteria could be guided by a short piece "
    "of RNA to cut almost any stretch of DNA, and within months it worked in human cells; they shared the Nobel Prize "
    "in Chemistry in 2020. Base editing in 2016 and prime editing in 2019 changed single letters without breaking the "
    "double strand. The first medicine made this way, for sickle-cell disease and beta thalassaemia, was approved in "
    "Britain in November 2023. Many countries forbid heritable changes to human embryos, and the editing of twin girls "
    "announced in China in 2018 was condemned and punished. Gene therapy and the reviving of lost traits in living "
    "relatives of extinct animals rest on these tools.",
    '"For the development of a method for genome editing." - Nobel Prize in Chemistry, 2020',
    "Genome Editing brings the Gene Therapy Clinic",
    'A pair of tiny golden scissors cutting one rung of a blue double helix, a new rung waiting beside it. Blue, '
    'gold and white.')
TECHS[GD] = (
    'ADVISOR_GROWTH', 'FLAVOR_SCIENCE:6;FLAVOR_GROWTH:3', '',
    'Convention on Biological Diversity (Rio de Janeiro, 1992), Article 8(h), text at cbd.int',
    "Ordinary inheritance gives each version of a gene a one in two chance of reaching any offspring, so a gene that "
    "is a burden soon fades from a wild population. Some natural genetic elements beat these odds, and in 2003 the "
    "evolutionary geneticist Austin Burt proposed that such selfish elements could be used to spread a chosen trait "
    "through a whole species, for example to reduce the mosquitoes that carry malaria. Genome editing made the idea "
    "practical. In 2015 researchers reported drives built with CRISPR that copied themselves onto the partner "
    "chromosome in yeast, fruit flies and mosquitoes, and in 2018 a drive brought caged populations of the malaria "
    "mosquito Anopheles gambiae to collapse within about ten generations. Because a drive released into "
    "the wild could cross borders and could not easily be recalled, scientists, governments and the African "
    "communities most at risk from malaria debated it long before any release, and the World Health Organization "
    "published guidance for testing such mosquitoes. Other proposals aim drives at invasive rats and mice "
    "on islands, and at pests in places that must be kept free of them.",
    '"Prevent the introduction of, control or eradicate those alien species which threaten ecosystems, habitats or '
    'species." - Convention on Biological Diversity, Article 8',
    "Gene Drives bring the Containment Insectary",
    'A single mosquito drawn in fine line inside a glass bell jar, with a small double helix glowing on the glass. '
    'Glass blue, black and amber.')
TECHS[EE] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_GROWTH:3;FLAVOR_PRODUCTION:2', '',
    'Treaty on Principles Governing the Activities of States in the Exploration and Use of Outer Space (1967), '
    'Article IX, second sentence (excerpt), as printed by Wikisource (Outer Space Treaty of 1967, from UN '
    'A/RES/21/2222); honest epigraph from the treaty text, checked 2026-11-28',
    "Life on Earth turned out to be far tougher than biologists had assumed. In 1956 a bacterium was found alive in "
    "tinned meat that had been sterilised with radiation; named Deinococcus radiodurans, it survives a dose about a "
    "thousand times greater than the one that kills a human, mending its shattered DNA. Microbes were found in "
    "boiling springs, inside Antarctic rocks and kilometres down in the crust, and in September 2007 tardigrades "
    "survived ten days of open space on the outside of the Russian capsule Foton-M3. Astrobiologists began to ask "
    "whether such organisms could work for people on other worlds. In 2016 Cyprien Verseux and colleagues argued "
    "that cyanobacteria fed on Martian rock, water and air could supply oxygen, nutrients and feedstock for other "
    "microbes at a Mars base, and in 2021 a team in Bremen grew one strain in a bioreactor under a thin atmosphere of "
    "nitrogen and carbon dioxide. Extremophile engineering joins such hardy natural strains to designed genes, so "
    "that pioneer organisms can make soil and air for settlements far from the Earth, the first step toward bringing "
    "life to a dead world.",
    '"States Parties to the Treaty shall pursue studies of outer space, including the Moon and other celestial '
    'bodies, and conduct exploration of them so as to avoid their harmful contamination." - Outer Space Treaty',
    "Extremophile Engineering brings the Regolith Bioreactor for orbital cities and the Perchlorate Bioremediation "
    "Plant for cities on Mars",
    'A small water bear, a tardigrade, drawn plump and segmented, floating in front of a red planet disc and a '
    'green drop of algae. Rust red, green and pale pink.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('power', 0)
    SPEC.append(k)


# ------------------------------------------------------------------ Cell Theory (Industrial)
B(key='HZ_HISTOLOGY_LABORATORY', kind='REG', name='Histology Laboratory', tech=CT, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('CommerceChanges', commerce(0, 3)), ('iHealth', 1)],
  props=[('DISEASE', -10), ('EDUCATION', 4)], flav=[('SCIENCE', 5), ('GROWTH', 2)],
  summary='+3 research, +1 health, disease -10, education 4',
  pedia="Histology, the study of tissues under the microscope, became a laboratory science in the decades after "
        "cell theory. Tissue was hardened in alcohol or formalin, cut by a microtome into slices a few thousandths of "
        "a millimetre thick and coloured with dyes, many of them from the new aniline industry: haematoxylin and "
        "eosin, still the standard pair, stain the nuclei blue and the rest pink, and in 1873 Camillo Golgi's silver "
        "stain made single nerve cells visible for the first time. Every medical school and large hospital came to "
        "keep such a laboratory, where students learned what healthy tissue looks like and pathologists recognised "
        "cancer and infection in samples taken from patients or at autopsy. The slides were labelled and filed, so "
        "that a diagnosis could be checked again years later.",
  strategy="Looking at tissue under the microscope adds research and makes the city healthier. Two of them are "
           "needed for the John Innes Horticultural Institution, and Virchow's Pathological Museum needs one in its "
           "city.",
  icon='A microscope slide with a pink-and-purple stained tissue section on it, lying beside a small glass bottle of '
       'violet dye. Glass, pink and violet.',
  splash=None)

B(key='HZ_VIRCHOW_PATHOLOGICAL_MUSEUM', kind='WW', name="Virchow's Pathological Museum", tech=CT,
  adv='ADVISOR_GROWTH', sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist(['BUILDING_HZ_HISTOLOGY_LABORATORY']))],
  eff=[('iHealth', 4), ('CommerceChanges', commerce(0, 8, 4)),
       ('SpecialistCounts', specialists([('SPECIALIST_DOCTOR', 2)]))],
  gp=('UNIT_DOCTOR', 2), props=[('DISEASE', -30), ('EDUCATION', 8), ('TOURISM', 3)],
  flav=[('GROWTH', 5), ('SCIENCE', 4)], nuke=True,
  summary='+4 health, +8 research, +4 culture, 2 Doctor slots, Great Doctor points, disease -30, education 8, tourism '
          '3; needs pop 8 and a Histology Laboratory',
  pedia="Rudolf Virchow collected specimens of diseased organs for most of his working life, and for them he built a "
        "museum on the grounds of the Charite hospital in Berlin. He opened it on 27 June 1899, at the age of "
        "seventy-seven: more than twenty-three thousand preparations in great glass cases on five floors, showing "
        "nearly every form of disease then known, arranged by organ according to the cellular pathology he had "
        "founded. Until 1914 interested lay visitors could see them as well as students and doctors; after the "
        "First World War it served only for teaching. The Second World War struck the building hard, and only about "
        "eighteen hundred specimens survived. In 1998 the Berlin Museum of Medical History of the Charite opened in "
        "the old building, and shows Virchow's surviving specimens again beside the history of medicine.",
  strategy="Virchow's collection makes its city a centre of medicine: much better health, research and Great Doctors. "
           "It needs a Histology Laboratory.",
  icon='Rows of glass specimen jars on dark wooden shelves inside a tall museum gallery. Glass green, amber and '
       'dark brown.',
  splash='Berlin around 1900: in a long, high gallery with iron columns and tall windows, rows of glass jars holding '
         'pale specimens stand on tiered shelves, while medical students in dark coats and a bearded old professor '
         'with spectacles look at them. Cool daylight; dark wood, glass green and amber.')

# ------------------------------------------------------------------ Natural Selection (Industrial)
B(key='HZ_HALL_OF_EVOLUTION', kind='REG', name='Hall of Evolution', tech=NS, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('CommerceChanges', commerce(0, 2, 3))],
  props=[('EDUCATION', 3), ('TOURISM', 3)], flav=[('CULTURE', 4), ('SCIENCE', 3)],
  summary='+2 research, +3 culture, education 3, tourism 3',
  pedia="After the Origin of Species the great museums slowly rearranged their halls to tell the story of descent. "
        "In 1876 Thomas Henry Huxley, Darwin's best-known champion, visited Othniel Marsh at Yale and saw in his "
        "fossil horses from the American West a step-by-step change from small three-toed ancestors to the modern "
        "horse; Marsh's drawing of the series became one of the most famous pictures in palaeontology, and such "
        "series became the centrepieces of museum displays. In "
        "1885 a marble statue of Darwin was unveiled in the great hall of the new Natural History Museum in London, "
        "whose chief promoter, the anatomist Richard Owen, had been one of his sharpest critics. A hall of evolution "
        "sets fossils, skeletons and living specimens side by side, so that visitors can follow the branching of life "
        "for themselves.",
  strategy="A museum hall that tells the story of descent adds culture, research and visitors. Down House needs one "
           "in its city.",
  icon='Four horse skeletons in a row, growing from small to large, standing on a museum plinth. Bone ivory and '
       'museum green.',
  splash=None)

B(key='HZ_DOWN_HOUSE', kind='WW', name='Down House', tech=NS, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist(['BUILDING_HZ_HALL_OF_EVOLUTION']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 10, 4)),
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 2)]))],
  gp=('UNIT_SCIENTIST', 3), props=[('EDUCATION', 10), ('TOURISM', 4)], flav=[('SCIENCE', 6), ('CULTURE', 3)],
  nuke=True,
  summary='+2 happy, +10 research, +4 culture, 2 Scientist slots, Great Scientist points, education 10, tourism 4; '
          'needs pop 8 and a Hall of Evolution',
  pedia="Charles Darwin moved with his family to Down House, a former parsonage at Downe in Kent, in September 1842 "
        "and lived there until his death in 1882. The house was his laboratory as well as his home. In its garden and "
        "greenhouse he grew orchids, primulas and climbing plants, measured the work of earthworms in the soil and "
        "bred fancy pigeons to show how far selection could change a species, and along the Sandwalk, a gravel path "
        "at the edge of the grounds, he walked every day to think. From his study he wrote thousands of letters to "
        "breeders, gardeners and naturalists around the world, and there he wrote On the Origin of Species and his "
        "later books on plants, on emotions and on the descent of man. Down House opened to the public as a museum in "
        "1929.",
  strategy="Darwin's home and workplace brings research, Great Scientists and contentment to its city. It needs a "
           "Hall of Evolution.",
  icon='A plain three-storey Georgian country house with a bow window, a gravel path curving into trees beside it. '
       'Cream render, slate grey and green.',
  splash='Kent in the 1850s: a broad cream-rendered country house with tall windows and a veranda stands behind a '
         'lawn, and an elderly bearded man in a dark cloak and hat walks with a stick along a gravel path into a strip '
         'of woodland, a white terrier at his heels. Soft English afternoon light; green, cream and grey.')

# ------------------------------------------------------------------ Mendelian Inheritance (Industrial)
B(key='HZ_PLANT_BREEDING_STATION', kind='REG', name='Plant Breeding Station', tech=MI, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('YieldChanges', yields(2)), ('CommerceChanges', commerce(0, 2))],
  props=[('EDUCATION', 2)], flav=[('GROWTH', 5), ('SCIENCE', 2)],
  summary='+2 food, +2 research, education 2',
  pedia="Plant breeding became a science when breeders learned to treat traits as Mendel's separate factors. The "
        "Swedish seed association at Svaloev, founded in 1886, selected pure lines of cereals descended from single "
        "plants. In Cambridge Rowland Biffen, an early champion of genetics in farming, bred the rust-resistant wheat "
        "Little Joss, released in 1910, and became the first director of the Plant Breeding Institute there. A "
        "breeding station has trial plots, glasshouses, a seed "
        "store and a laboratory, and keeps careful records of crosses through many generations, because a new "
        "variety of wheat takes ten years or more to make. Hybrid maize, grown from crosses of inbred lines, spread "
        "across the American corn belt in the 1930s.",
  strategy="Planned crosses give the city more food and a little research. Two of them are needed for the John Innes "
           "Horticultural Institution, and Mendel's Garden needs one in its city.",
  icon='Neat rows of small wheat plots with white labels on stakes in front of a glasshouse. Wheat gold, label white '
       'and glass blue.',
  splash=None)

B(key='HZ_MENDELS_GARDEN', kind='WW', name="Mendel's Garden", tech=MI, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist(['BUILDING_HZ_PLANT_BREEDING_STATION']))],
  eff=[('iHappiness', 1), ('YieldChanges', yields(4)), ('CommerceChanges', commerce(0, 8, 4))],
  gp=('UNIT_SCIENTIST', 3), props=[('EDUCATION', 8), ('TOURISM', 3)], flav=[('GROWTH', 5), ('SCIENCE', 5)],
  nuke=True,
  summary='+1 happy, +4 food, +8 research, +4 culture, Great Scientist points, education 8, tourism 3; needs pop 8 '
          'and a Plant Breeding Station',
  pedia="As a young man Gregor Mendel entered the Augustinian abbey of Saint Thomas in Brno. The abbey was a house of "
        "learning, and its abbot Cyril Napp sent him to study at the University of Vienna. Between 1856 and 1863 "
        "Mendel grew and examined some twenty-eight thousand plants, most of them peas, in a strip of garden beside the abbey and in its "
        "glasshouse, crossing varieties by hand, covering the flowers against stray pollen and counting the seeds and "
        "plants of every generation. When he was elected abbot, the duties of the office ended his "
        "experiments. His work was recognised only after his death in 1884. The abbey in Brno now keeps a museum "
        "devoted to his life and work beside the site of his garden.",
  strategy="The garden where heredity was first counted brings food, research and Great Scientists to its city. It "
           "needs a Plant Breeding Station.",
  icon='A small walled garden bed of climbing pea plants on sticks, white and purple flowers, before a monastery '
       'wall. Green, white and brick.',
  splash='Brno in the 1860s: in a narrow garden bed beside the brick walls of an abbey, a stout friar in a black habit '
         'and spectacles bends over tall pea plants tied to sticks, a small paper bag in his hand, while a glasshouse '
         'glints behind him. Summer morning light; green, black and warm brick.')

B(key='HZ_CAPSTONE_HELIX', kind='NW', name='John Innes Horticultural Institution', tech=MI, adv='ADVISOR_SCIENCE',
  capstone='HELIX', sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_HISTOLOGY_LABORATORY', 2),
                                           ('BUILDING_HZ_PLANT_BREEDING_STATION', 2)])),
         ('bForceNoPrereqScaling', 1)],     # review: the stated 2 + 2 also on the player's Giant map (DECISIONS_R11 13)
  # review: trimmed to the capstone rule EXACTLY - tools/capstone_plan.py's model: 1.5 x (own iCost + the iCost
  # of prerequisite WONDERS; this capstone's prerequisites are ordinary buildings) x Industrial 5.63 / 1000
  # = 1.5 x 1740 x 5.63 / 1000 = 14.69
  #   (was 62.5)
  # integration r11 (DECISIONS_R11 23): investment = own 1740 + 2 x 870 + 2 x 870 = 5220; target 1.5 x 5220 x 5.63 /
  # 1000 = 44.1; Histology Laboratory +1 -> +3 research, Plant Breeding Station +1 -> +4 research: value 45.0
  eff=[('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_HISTOLOGY_LABORATORY', (0, 3)),
                                               ('BUILDING_HZ_PLANT_BREEDING_STATION', (0, 4))]))],
  gp=('UNIT_SCIENTIST', 1), props=[], flav=[('SCIENCE', 6), ('GROWTH', 3)], nuke=False,
  summary='capstone: every Histology Laboratory +3 and Plant Breeding Station +4 research; Great Scientist '
          'points, Tradition of the Helix for units trained here; needs 2 Histology Laboratories and 2 '
          'Plant Breeding Stations',
  pedia="The merchant John Innes left his estate at Merton Park in Surrey for horticultural research, and the "
        "institution named after him opened there in 1910 with William Bateson, the man who had named genetics, as "
        "its first director. It was one of the first research centres anywhere devoted to the new science. Bateson "
        "and his colleagues worked out the inheritance of colour and form in sweet peas, primulas and other garden "
        "plants, trained a generation of geneticists and welcomed visitors from abroad, among them the young Russian "
        "botanist Nikolai Vavilov in 1913 and 1914. In the 1930s its staff devised the John Innes composts, standard "
        "soil mixtures for seeds and pot plants that gardeners still use. The institution later moved twice, finally "
        "to Norwich in 1967, where its successor continues the study of plant and microbial genetics.",
  strategy="The capstone of the Helix strengthens every Histology Laboratory and Plant Breeding "
           "Station you own and gives units trained in its city the Tradition of the Helix. It needs two Histology "
           "Laboratories and two Plant Breeding Stations in your empire.",
  icon='A red-brick Edwardian house with white window frames behind a walled garden full of tall sweet peas in '
       'many colours. Brick red, white and flower pink.',
  splash='Surrey in 1912: in the walled garden of a red-brick house, a lean scientist with a moustache, in a tweed '
         'jacket, and two young women assistants with notebooks study rows of sweet peas in pink, purple and white, '
         'while a glasshouse catches the light behind them. Warm summer light; brick red, green and pastel flowers.')

# ------------------------------------------------------------------ DNA Sequencing (Atomic)
B(key='HZ_SEQUENCING_CENTRE', kind='REG', name='Sequencing Centre', tech=DS, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1)],
  eff=[('CommerceChanges', commerce(0, 5)), ('iHealth', 1)],
  props=[('DISEASE', -10), ('EDUCATION', 4)], flav=[('SCIENCE', 6), ('GROWTH', 2)],
  summary='+5 research, +1 health, disease -10, education 4; needs power',
  pedia="A sequencing centre turns biological samples into readings of DNA. In the 1990s such centres were halls of "
        "identical machines running day and night, fed by robots that prepared thousands of samples a day and backed "
        "by computer clusters that assembled the short readings into whole genomes; later a few machines on a bench "
        "did the work of a building. Hospitals send it tumours and the genomes of children with rare diseases, "
        "public-health laboratories send the bacteria and viruses of outbreaks, and farmers, breeders and "
        "conservationists send their plants and animals. The products of the centre are files rather than things, "
        "and its greatest costs came to be the storage of data and the people who interpret it.",
  strategy="Reading DNA adds research and helps the city's doctors find disease early. It needs power, and the Sanger "
           "Centre needs one in its city.",
  icon='A row of grey sequencing machines with small glowing screens on a white laboratory bench. White, grey and '
       'cyan.',
  splash=None)

B(key='HZ_SANGER_CENTRE', kind='WW', name='The Sanger Centre', tech=DS, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 10), ('bPrereqPower', 1),
         ('PrereqInCityBuildings', blist(['BUILDING_HZ_SEQUENCING_CENTRE']))],
  eff=[('iHealth', 2), ('CommerceChanges', commerce(0, 19, 3)), ('CommerceModifiers', commerce(0, 10)),   # review: 14 -> 19
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 2)]))],
  gp=('UNIT_SCIENTIST', 3), props=[('EDUCATION', 12)], flav=[('SCIENCE', 7), ('GROWTH', 2)], nuke=True,
  summary='+2 health, +19 research, +3 culture, +10 percent research, 2 Scientist slots, Great Scientist points, '
          'education 12; needs pop 10, power and a Sequencing Centre',
  pedia="The Sanger Centre was founded in 1992 and moved in 1993 into Hinxton Hall, a country house south of "
        "Cambridge. It was set up by the Wellcome Trust and the Medical Research Council to sequence genomes on a scale "
        "no university laboratory "
        "could manage, and it was named after Frederick Sanger, the inventor of the chain termination method, who told "
        "its founding director John Sulston that it had better be good. With American partners it read the genome of "
        "the nematode worm Caenorhabditis elegans, published in 1998 as the first complete genome of an animal, and it "
        "then made the largest single contribution to the human genome sequence. Its scientists insisted that "
        "every stretch of human sequence be released to the public within a day, under the Bermuda principles of "
        "1996, so that the genome could not be owned by anyone.",
  strategy="The great genome factory brings a large share of research and Great Scientists to its city. It needs "
           "power and a Sequencing Centre.",
  icon='A long modern laboratory building of glass and pale brick beside an old country house among trees. Glass '
       'blue, pale brick and green.',
  splash='Cambridgeshire in the late 1990s: inside a long bright hall, rows of identical grey sequencing machines with '
         'small screens hum while scientists in white coats load trays of samples, and through the windows an old '
         'country house stands among green trees. Clean white light; white, grey and green.')

# ------------------------------------------------------------------ Genome Editing (Information)
B(key='HZ_GENE_THERAPY_CLINIC', kind='REG', name='Gene Therapy Clinic', tech=GE, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1)],
  eff=[('iHealth', 3), ('CommerceChanges', commerce(0, 5))],
  props=[('DISEASE', -15)], flav=[('GROWTH', 5), ('SCIENCE', 3)],
  summary='+3 health, +5 research, disease -15; needs power',
  pedia="Gene therapy treats a disease by repairing or replacing a faulty gene instead of easing its symptoms. The "
        "first approved trial, at the National Institutes of Health in the United States in 1990, gave a four-year-old "
        "girl with an inherited immune deficiency her own white blood cells carrying a working copy of the missing "
        "gene. Setbacks followed, among them the death of a young volunteer in 1999 and cases of leukaemia in a French "
        "trial, and the field moved slowly until safer carriers and genome editing arrived. A gene therapy clinic "
        "takes blood stem cells or other cells from a patient, corrects them in a clean laboratory and returns them, "
        "or delivers the corrected gene into the body directly, and then follows the patient for years. Its first "
        "successes were against blood disorders and inherited blindness.",
  strategy="Correcting faulty genes makes the city much healthier and adds research. It needs power.",
  icon='A drip bag of glowing blue fluid marked with a small double helix, hanging over a clean hospital bed. White, '
       'blue and silver.',
  splash=None)

# ------------------------------------------------------------------ Gene Drives (Nanotech)
B(key='HZ_CONTAINMENT_INSECTARY', kind='REG', name='Containment Insectary', tech=GD, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 2),
  gates=[],
  eff=[('iHealth', 2), ('CommerceChanges', commerce(0, 6))],
  props=[('DISEASE', -25)], flav=[('GROWTH', 5), ('SCIENCE', 3)],
  summary='+2 health, +6 research, disease -25',
  pedia="An insectary is a building where insects are bred and studied; a containment insectary is one built so "
        "that none of them can escape. Laboratories that work on gene-drive mosquitoes keep them behind several doors "
        "and air curtains, in rooms held at tropical warmth and damp, with traps between the doors and staff who "
        "account for every cage. Large indoor cages that imitate a natural breeding site let researchers watch a "
        "drive spread over many generations before anyone decides on a release; in 2021 researchers reported such "
        "a trial with the malaria mosquito Anopheles gambiae from large cages at Terni in Italy. The insectary also "
        "rears the ordinary strains against which every result is compared, and it trains scientists from the "
        "countries where the mosquito lives.",
  strategy="Sealed rooms for the study of disease-carrying insects add research and cut disease in the city.",
  icon='A sealed white room seen through a glass door, mesh cages of mosquitoes on steel racks inside and a red '
       'warning light above. White, steel and red.',
  splash=None)

# ------------------------------------------------------------------ Extremophile Engineering (Transhuman; orbital)
B(key='HZ_REGOLITH_BIOREACTOR', kind='REG', name='Regolith Bioreactor', tech=EE, adv='ADVISOR_GROWTH', cats=SPACE,
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('iHealth', 3), ('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(0, 12))],
  props=[('AIR_POLLUTION', -20)], flav=[('GROWTH', 5), ('PRODUCTION', 3), ('SCIENCE', 2)],
  summary='space: +3 health, +6 production, +12 research, air pollution -20',
  pedia="A regolith bioreactor grows cyanobacteria on crushed rock from outside the habitat, with water and the "
        "carbon dioxide and nitrogen of the habitat's air. Cyprien Verseux and colleagues set out the idea in 2016, "
        "and in 2021 a team in Bremen grew the cyanobacterium Anabaena in thin nitrogen and carbon dioxide at a tenth "
        "of the Earth's air pressure, feeding it on imitation Martian rock. "
        "The green mass gives off oxygen, frees nutrients locked in the rock and becomes the feedstock of other "
        "microbes that make medicines, plastics and fertiliser. Engineered pioneer strains work faster and tolerate "
        "cold and radiation.",
  strategy="Cyanobacteria grown on raw rock clean the habitat's air and feed its workshops and laboratories.",
  icon='A tall transparent cylinder full of bright green water and grey gravel, bubbles rising, set in a steel frame '
       'against black space. Green, grey and steel.',
  splash=None)

B(key='HZ_PERCHLORATE_BIOREMEDIATION_PLANT', kind='REG', name='Perchlorate Bioremediation Plant', tech=EE,
  adv='ADVISOR_GROWTH', cats=['MAPCATEGORY_MARTIAN'], sizes=(1, 1, 1, 1),   # review: Mars-only (DECISIONS_R11 10, RX)
  gates=[],
  eff=[('iHealth', 2), ('YieldChanges', yields(0, 5)), ('CommerceChanges', commerce(10, 8))],
  props=[('WATER_POLLUTION', -15)], flav=[('GROWTH', 4), ('PRODUCTION', 3), ('GOLD', 2)],
  summary='Mars: +2 health, +5 production, +10 gold, +8 research, water pollution -15',
  pedia="The soil of Mars holds perchlorate salts, found by the Phoenix lander in 2008, and they are poisonous to people, so the "
        "soil must be cleaned before it can be farmed or brought indoors. In 2013 Alfonso Davila and colleagues "
        "proposed a cheap biochemical way to strip the perchlorate from Martian soil and to recover its oxygen, using "
        "the chemistry of the microbes that break perchlorate down in polluted ground on Earth. A bioremediation plant "
        "runs the local regolith through tanks of such microbes, engineered for cold brine, and returns clean soil to "
        "the settlement's gardens and oxygen to its air.",
  strategy="Microbes that clean poisoned soil turn Martian regolith into a resource and keep the settlement's water "
           "clean. Only a city on Mars can build it.",
  icon='A row of round steel tanks with small windows showing rusty red slurry turning grey-brown, pipes between '
       'them. Rust red, steel and soil brown.',
  splash=None)

# ---------------------------------------------------------------- units
# deep copy of a live UnitInfo + an edit list (ENGINE_FACTS_R8_UNITS 11.1); costs between the live line neighbours
# review 2026-11-28: the Seed Collecting Expedition is DROPPED (DECISIONS_R11 10, RX): on the final grid
# Mendelian Inheritance is x 95, after both its upgrade targets (Motorcycle x 79, Long-Range Patrol x 90),
# so it was hidden from the start (window 0); it would also have been the fourth Industrial recon party.
UNIT_SPEC = []

# ---------------------------------------------------------------- re-home proposals
# review 2026-11-28: the CRISPR Toolkit re-home (Gene Manipulation -> Genome Editing) is WITHDRAWN:
# rehome_check_r11.py says SAFE-LATER, but on the new grid the live World Wonder would move 121 -> 135 =
# 14 columns later (11 cost columns); no re-home may move a live wonder more than 9 (DECISIONS_R11 10).
REHOME = []

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_SCIENTIST', 'Matthias Schleiden', 'German botanist, 1804-1881; cells as the units of plants (1838)'),
    ('UNIT_SCIENTIST', 'Theodor Schwann', 'German physiologist, 1810-1882; cell theory extended to animals (1839)'),
    ('UNIT_DOCTOR', 'Rudolf Virchow', 'German pathologist, 1821-1902; cellular pathology (1858), Pathological Museum of the Charite (1899)'),
    ('UNIT_SCIENTIST', 'Gregor Mendel', 'Moravian friar and abbot, 1822-1884; laws of inheritance from pea crosses (1866)'),
    ('UNIT_SCIENTIST', 'William Bateson', 'English geneticist, 1861-1926; named genetics (1905), first director of the John Innes (1910)'),
    ('UNIT_SCIENTIST', 'Nettie Stevens', 'American geneticist, 1861-1912; sex determined by chromosomes (1905)'),
    ('UNIT_SCIENTIST', 'Thomas Hunt Morgan', 'American geneticist, 1866-1945; genes on chromosomes, the fly room at Columbia'),
    ('UNIT_SCIENTIST', 'Hugo de Vries', 'Dutch botanist, 1848-1935; rediscovered Mendel\'s laws (1900)'),
    ('UNIT_SCIENTIST', 'Barbara McClintock', 'American cytogeneticist, 1902-1992; mobile genetic elements in maize'),
    ('UNIT_SCIENTIST', 'Frederick Sanger', 'English biochemist, 1918-2013; sequences of insulin and of DNA, two Nobel Prizes'),
]

HINTS = [
    "The John Innes Horticultural Institution, the capstone of the Helix, needs two Histology Laboratories and two "
    "Plant Breeding Stations in your empire, and then makes every one of them earn more research.",
    "Each World Wonder of the Helix needs its thread building in the city: a Histology Laboratory for Virchow's "
    "museum, a Hall of Evolution for Down House, a Plant Breeding Station for Mendel's Garden and a Sequencing Centre "
    "for the Sanger Centre.",
]


# ====================================================================================== EMIT: buildings and texts
def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
    return s


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        _, ch, vals = v
        out.append('%s<%s>' % (t, tag))
        for x in vals:
            out.append('%s\t<%s>%s</%s>' % (t, ch, x, ch))
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, tuple) and v[0] == 'raw':
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v[1]:
            emit_value(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, list):
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v:
            emit_value(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    else:
        out.append('%s<%s>%s</%s>' % (t, tag, v, tag))


def is_space(e):
    return e['cats'] != EARTH


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    if e.get('capstone') and USE_TRADITION:      # schema: immediately before MapCategoryTypes (ROUND8_GUIDE 4.3)
        L.append(('FreePromoTypes', [('FreePromoType', [('PromotionType', 'PROMOTION_HZ_TRADITION_' + e['capstone'])])]))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    if e.get('obsolete'):
        L.append(('ObsoleteTech', e['obsolete']))
    s = e['sizes']
    L += [('iCost', cost(e)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if is_space(e) else 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', 20 if (e['kind'] == 'WW' and is_space(e)) else {'WW': 10, 'NW': 6, 'REG': 4}[e['kind']]))
    if e.get('power'):
        L.append(('iPower', e['power']))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66 if is_space(e) else 75))
    if e.get('nuke'):
        L.append(('bNukeImmune', 1))
    if e['props']:
        L.append(('PropertyManipulators', props(e['props'])))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def tech_order():
    return [CT, NS, MI, DS, GE, GD, EE]


def strategy_text(t):
    # review 2026-11-28: no text may end on "leads to <technology>" (REVIEW_BRIEF_R11 5; layout arrows)
    return TECHS[t][6] + '.'


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, tech_name(t)), (base + '_PEDIA', pedia), (base + '_QUOTE', quote),
                (base + '_STRATEGY', strategy_text(t))]
    for e in SPEC:
        k = 'TXT_KEY_BUILDING_' + e['key']
        out += [(k, e['name']), (k + '_PEDIA', e['pedia']), (k + '_STRATEGY', e['strategy'])]
    for u in UNIT_SPEC:
        k = 'TXT_KEY_' + u['type']
        out += [(k, u['name']), (k + '_PEDIA', u['pedia']), (k + '_HELP', u['help'])]
    return out


# ====================================================================================== EMIT: units (MC / RW pattern)
def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def load_live(kind, wanted):
    out = {}
    for rel in R['kinds'][kind]['files']:
        if os.path.basename(rel).lower().startswith('zdepend'):
            continue
        path = os.path.join(MOD, rel)
        if not os.path.isfile(path):
            continue
        root = etree.parse(path, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        for e in root.iter():
            if ln(e) == kind:
                tt = [c for c in e if ln(c) == 'Type']
                if tt and tt[0].text and tt[0].text.strip() in wanted and tt[0].text.strip() not in out:
                    out[tt[0].text.strip()] = (e, rel)
    return out


def strip_ns(el):
    for e in el.iter():
        if isinstance(e.tag, str) and '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    return el


def child(el, tag):
    for c in el:
        if ln(c) == tag:
            return c
    return None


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
        el.append(new)
        return
    a = child(el, after)
    if a is None:
        raise KeyError('anchor <%s> not found for <%s>' % (after, tag))
    a.addnext(new)


def lst(outer, inner, items):
    return etree.fromstring('<%s>%s</%s>' % (outer, ''.join('<%s>%s</%s>' % (inner, i, inner) for i in items), outer))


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


def build_units():
    live_u = load_live('UnitInfo', set(u['clone'] for u in UNIT_SPEC))
    live_a = load_live('UnitArtInfo', set(u['art'] for u in UNIT_SPEC))
    units, arts, diffs = [], [], []
    for u in UNIT_SPEC:
        src, rel = live_u[u['clone']]
        el = strip_ns(copy.deepcopy(src))
        put(el, 'Type', u['type'])
        put(el, 'Description', 'TXT_KEY_%s' % u['type'])
        put(el, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % u['type'])
        put(el, 'Help', 'TXT_KEY_%s_HELP' % u['type'], after='Civilopedia')
        if child(el, 'Strategy') is not None:
            el.remove(child(el, 'Strategy'))
        put(el, 'PrereqTech', u['tech'])
        if u['and_techs']:
            put(el, 'TechTypes', lst('TechTypes', 'PrereqTech', u['and_techs']), after='PrereqTech')
        if u['obsolete']:
            put(el, 'ObsoleteTech', u['obsolete'], after='PrereqTech')
        elif child(el, 'ObsoleteTech') is not None:
            el.remove(child(el, 'ObsoleteTech'))
        put(el, 'UnitUpgrades', lst('UnitUpgrades', 'UnitType', u['upgrades']))
        for k, v in u['set'].items():
            if v is not None:
                put(el, k, v)
        if child(el, 'Capture') is not None and (child(el, 'Capture').text or '').strip() == u['clone']:
            put(el, 'Capture', u['type'])
        mg = child(el, 'UnitMeshGroups')
        g0 = [c for c in mg if ln(c) == 'UnitMeshGroup'][0]
        put(g0, 'EarlyArtDefineTag', 'ART_DEF_' + u['type'])
        for g in [c for c in mg if ln(c) == 'UnitMeshGroup'][1:]:
            if child(g, 'EarlyArtDefineTag') is not None:
                put(g, 'EarlyArtDefineTag', 'ART_DEF_' + u['type'])
            for tg in ('LateArtDefineTag', 'MiddleArtDefineTag'):
                if child(g, tg) is not None:
                    g.remove(child(g, tg))
        for tg in ('LateArtDefineTag', 'MiddleArtDefineTag'):
            if child(g0, tg) is not None:
                g0.remove(child(g0, tg))
        units.append((u, el, rel))
        a, arel = live_a[u['art']]
        a = strip_ns(copy.deepcopy(a))
        put(a, 'Type', 'ART_DEF_' + u['type'])
        put(a, 'Button', 'Art/Interface/Buttons/Horizons/%s.dds' % u['type'][len('UNIT_'):].lower())
        arts.append((u, a))
        diffs.append(unit_diff(strip_ns(copy.deepcopy(src)), el))
    return units, arts, diffs


def flat(el, prefix=''):
    out = {}
    for c in el:
        if not ln(c):
            continue
        k = prefix + ln(c)
        kids_ = [x for x in c if ln(x)]
        if kids_:
            out[k] = ' '.join(sorted(etree.tostring(x, encoding='unicode').replace('\n', '').replace('\t', '')
                                     for x in kids_))
        else:
            out[k] = (c.text or '').strip()
    return out


def unit_diff(a, b):
    fa, fb = flat(a), flat(b)
    lines = []
    for k in sorted(set(fa) | set(fb)):
        if fa.get(k) != fb.get(k):
            va, vb = fa.get(k, '-'), fb.get(k, '-')
            lines.append('  %-22s %s  ->  %s' % (k, va[:90], vb[:90]))
    return lines


# ====================================================================================== main
def main():
    missing = [t for t in MUST if t not in TECHS] + [t for t in TECHS if t not in MUST]
    if missing:
        sys.exit('techs not matching the draft musts: %s' % missing)
    if PLAN_ROWS:
        extra = [t for t in PLAN_ROWS if t not in TECHS]
        if extra:
            print('WARNING: plan places RX technologies without content (a placed spare?): %s' % extra)
        if os.path.isfile(os.path.join(R11, 'TECH_PLAN_R11.final')):
            dropped = [t for t in TECHS if t not in PLAN_ROWS]
            if dropped:
                print('WARNING: the final plan dropped %s - move their content to a thread neighbour' % dropped)
    n = lambda k: sum(1 for e in SPEC if e['kind'] == k)
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RX (round 11 "Grandeur", thread "the Helix"): heredity and biotechnology - '
           '%d ordinary buildings, %d World Wonders, %d National Wonder. Generated by _work/gen_rx.py -->'
           % (n('REG'), n('WW'), n('NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(RX, 'Modules', 'Horizons', 'Horizons_RX_CIV4BuildingInfos.xml'), '\n'.join(xml))

    units, arts, diffs = build_units()
    if not UNIT_SPEC:        # review: the batch has no unit - no unit files (stale ones are removed)
        for fn in ('Horizons_RX_CIV4UnitInfos.xml', 'Horizons_RX_CIV4ArtDefines_Unit.xml'):
            fp = os.path.join(RX, 'Modules', 'Horizons', fn)
            if os.path.isfile(fp):
                os.remove(fp)
        if os.path.isfile(os.path.join(HERE, 'diff_RX.txt')):
            os.remove(os.path.join(HERE, 'diff_RX.txt'))
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 11, batch RX: one unit of the Helix. A copy of a live unit of the same role with a '
           'short list of edits (staging/RX/notes_RX.md), reusing a live model; generated by _work/gen_rx.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for u, el, rel in units:
        out.append('\t\t<!-- %s: clone of %s (%s) -->' % (u['name'], u['clone'], rel.replace('\\', '/')))
        ser(el, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    if UNIT_SPEC:
        write(os.path.join(RX, 'Modules', 'Horizons', 'Horizons_RX_CIV4UnitInfos.xml'), '\n'.join(out))
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, round 11, batch RX: unit art defines. Every model, animation and shadow is a live one; '
           'new are the Type and the Button -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<UnitArtInfos>']
    for u, a in arts:
        out.append('\t\t<!-- %s: clone of %s (model %s) -->' % (u['name'], u['art'], (child(a, 'NIF').text or '').strip()))
        ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    if UNIT_SPEC:
        write(os.path.join(RX, 'Modules', 'Horizons', 'Horizons_RX_CIV4ArtDefines_Unit.xml'), '\n'.join(out))
        dl = []
        for u, d in zip(UNIT_SPEC, diffs):
            dl.append('%s (clone %s):' % (u['type'], u['clone']))
            dl += d
        write(os.path.join(HERE, 'diff_RX.txt'), '\n'.join(dl) + '\n')

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(RX, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RX_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(RX, 'techs_RX.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', tech_name(t) + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    for u in UNIT_SPEC:
        art.append('\t'.join((u['type'][len('UNIT_'):].lower(), 'icon', u['name'] + ' (unit)',
                              u['brief'] + ' Unit button; one group or figure, readable at 64 px; no text.')))
    write(os.path.join(RX, 'art_RX.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(RX, 'rehome_RX.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(RX, 'gp_names_RX.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(RX, 'hints_RX.json'), json.dumps(HINTS, indent=2) + '\n')

    items = ['kind\ttype\tname\ttech\tand_techs\tcost\tcost_col\tcats\tsummary']
    for e in SPEC:
        items.append('\t'.join((e['kind'], 'BUILDING_' + e['key'], e['name'], e['tech'], ','.join(e.get('and_techs', [])),
                                str(cost(e)), str(max([cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])])),
                                ','.join(e['cats']), e['summary'])))
    for u in UNIT_SPEC:
        cc = max([cost_col(u['tech'])] + [cost_col(t) for t in u['and_techs']])
        items.append('\t'.join(('UNIT', u['type'], u['name'], u['tech'], ','.join(u['and_techs']), str(u['set']['iCost']),
                                str(cc), 'MAPCATEGORY_EARTH', u['neighbours'])))
    write(os.path.join(HERE, 'items_RX.tsv'), '\n'.join(items) + '\n')

    print('plan source: %s; tradition promotion %s' % (PLAN_SRC or 'none (no RX rows yet)',
                                                         'ON' if USE_TRADITION else 'OFF (NA not staged)'))
    print('written: %d buildings, %d units, %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), len(UNIT_SPEC), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-36s %-34s %6d  cc%s' % (e['kind'], e['key'], e['tech'], cost(e), cost_col(e['tech'])))
    for u in UNIT_SPEC:
        cc = max([cost_col(u['tech'])] + [cost_col(t) for t in u['and_techs']])
        med = sorted(UNIT_MEDIAN.get(cc, [0]))
        print('  UNIT %-34s %-34s %6d  cc%d (column median unit cost %s)' % (u['type'], u['tech'], u['set']['iCost'], cc,
                                                                            med[len(med) // 2]))
    for t in PROVISIONAL:
        print('PROVISIONAL: %s (cost_col %d = middle of the live %s technologies)' % (t, cost_col(t), DRAFT_ROWS[t]['era']))


if __name__ == '__main__':
    main()
