# -*- coding: ascii -*-
"""Generator of batch ZJ (round 14 "Cavalcade", Part II infill F2): 15 ordinary buildings on thin live pack
technologies of the Renaissance and Industrial eras (columns 65-77).

    python gen_zj.py

ONE table (below) holds every name, number and text. It writes
  Modules\\Horizons\\Horizons_ZJ_CIV4BuildingInfos.xml, XML\\GameText\\Modules\\Horizons\\Horizons_ZJ_CIV4GameText.xml,
  _work\\art_ZJ.tsv
Prices come from content\\r14\\tools\\cost_r14.py (house rule, cost_col of the live technology) at every run.
Edit here and re-run; never hand-edit the generated files. notes_ZJ.md is by hand (sources, neighbours, doubts).
"""
import os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from emit_infill import *  # noqa: F401,F403  (helpers only)
import emit_infill as X

BATCH, PLAN_CODE = 'ZJ', 'F2'
ROOT = os.path.dirname(HERE)
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('sizes', (1, 1, 1, 1))
    k.setdefault('gates', [])
    k.setdefault('props', [])
    SPEC.append(k)


POLICE_LINE = ['BUILDING_SHERIFFS_OFFICE', 'BUILDING_POLICE_STATION', 'BUILDING_POLICE_PRECINCT']

# ====================================================================================== THE TABLE
# ------------------------------------------------------------------ Reformation (Renaissance, column 65)
B(key='HZ_CONSISTORY_COURT', name='Consistory Court', tech='TECH_HZ_REFORMATION', adv='ADVISOR_RELIGION',
  eff=[('iHappiness', -1), ('CommerceChanges', commerce(0, 0, 1))],
  props=[('CRIME', -10), ('EDUCATION', 3)], flav=[('RELIGION', 3), ('CULTURE', 1)],
  summary='crime -10, education 3, +1 culture, -1 happiness',
  pedia="When John Calvin was invited to supervise the church of Geneva, he insisted on a new disciplinary "
        "body, the Consistory, and himself drafted the ecclesiastical ordinances that created it in November "
        "1541. It was made up of all the pastors paid by the Republic of Geneva and about a dozen lay elders, whose "
        "duty was to visit households and look into the conduct of the inhabitants. From 1555 it could also "
        "excommunicate. Each year "
        "about one adult in fifteen in the republic was summoned to appear. In the Reformed churches that followed "
        "Geneva, a consistory of ministers and ruling elders became the governing body of the local congregation "
        "and the keeper of its discipline.",
  strategy="A church court of pastors and elders lowers crime and teaches, at the cost of a little happiness.",
  icon='A plain wooden table with an open Bible and a quill, four black-robed elders seated behind it in a bare '
       'whitewashed room. Black, white and oak brown.')

# ------------------------------------------------------------------ Silver Amalgamation (Renaissance, column 65)
B(key='HZ_ASSAY_OFFICE', name='Assay Office', tech='TECH_HZ_SILVER_AMALGAMATION', adv='ADVISOR_ECONOMY',
  gates=[('PrereqBonuses', bonuses(['BONUS_SILVER_INGOTS', 'BONUS_GOLD_INGOTS']))],
  eff=[('CommerceChanges', commerce(3))],
  props=[('CRIME', -2)], flav=[('GOLD', 4)],
  summary='+3 gold, crime -2; needs Silver Ingots or Gold Ingots',
  pedia="An assay office tests the purity of gold and silver and, if a piece is at least as fine as its maker "
        "claims and the law requires, strikes a hallmark on it. Hallmarking began in France with the goldsmiths' "
        "statute of 1260, issued under Etienne Boileau, provost of Paris, for King Louis IX. In the guild age the "
        "trusted mark was often the master's own initials or arms, but from the late Middle Ages local governments "
        "appointed assayers who examined every piece of precious metal before it could be sold. A full set of marks "
        "came to name the metal's fineness, the assay office, the maker and the year, so that a buyer could trust a "
        "spoon or a cup without testing it himself.",
  strategy="Testing and marking precious metal adds gold and curbs fraud in a city that refines silver or gold.",
  icon='A small brass balance with a silver ingot on one pan, a steel punch and a tiny stamped lion mark beside '
       'it. Brass, silver and dark green baize.')

# ------------------------------------------------------------------ Scientific Societies (Renaissance, column 68)
B(key='HZ_LEARNED_JOURNAL_PRESS', name='Learned Journal Press', tech='TECH_HZ_SCIENTIFIC_SOCIETIES',
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_PHILOSOPHICAL_SOCIETY'])), ('Bonus', 'BONUS_PAPER')],
  eff=[('CommerceChanges', commerce(0, 3, 1))], gp=('UNIT_SCIENTIST', 1),
  props=[('EDUCATION', 4)], flav=[('SCIENCE', 4), ('CULTURE', 1)],
  summary='+3 research, +1 culture, Great Scientist points, education 4; needs Paper and a Philosophical Society',
  pedia="The first issue of the Philosophical Transactions was published in London on 6 March 1665, edited and "
        "printed by Henry Oldenburg, the first secretary of the Royal Society. It was the second journal in the "
        "world given wholly to science, after the Journal des scavans of Paris, and is now the oldest still "
        "running. The council of the society ordered it to be printed on the first Monday of every month if "
        "Oldenburg had enough matter for it, and licensed by the council. Oldenburg paid for it himself and kept "
        "any profit, and he put out 136 issues before his death in 1677. Its full title promised to give some "
        "account of the present undertakings, studies and labours of the ingenious in many considerable parts of "
        "the world.",
  strategy="Printing the society's journal adds research, culture and Great Scientists to a city with a "
           "Philosophical Society and paper.",
  icon='A stack of small printed journals tied with string beside a quill and a magnifying glass on green cloth. '
       'Cream paper, black ink and green.')

# ------------------------------------------------------------------ Air Pressure (Renaissance, column 68)
B(key='HZ_AIR_PUMP_LABORATORY', name='Air-Pump Laboratory', tech='TECH_HZ_AIR_PRESSURE', adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('Bonus', 'BONUS_BRASS_WARES')],
  eff=[('CommerceChanges', commerce(0, 3))],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 4)],
  summary='+3 research, education 3; needs Brass Wares',
  pedia="Having read in 1657 of the vacuum pump of Otto von Guericke, Robert Boyle set out with the help of his "
        "assistant Robert Hooke to improve it. Their pneumatical engine, finished in 1659, could stand on a table, "
        "and its glass receiver could be opened to put in candles, bells, pendulums, birds and mice before the air "
        "was pumped out. With it Boyle began a series of experiments on the properties of air, published in 1660 "
        "as New Experiments Physico-Mechanical, Touching the Spring of the Air, and its Effects. Boyle had found two "
        "important limitations in Guericke's pump; the machine Hooke built could be worked on a desktop and "
        "opened at will, and it made the emptied glass a place for experiment.",
  strategy="A laboratory built round an air pump adds research and teaches, in a city with brass wares.",
  icon='A brass air pump with a crank wheel and a tall clear glass dome on top, a small bell inside it. Brass, '
       'clear glass and dark wood.')

# ------------------------------------------------------------------ Psychiatry (Industrial, column 74)
B(key='HZ_MORAL_TREATMENT_RETREAT', name='Moral Treatment Retreat', tech='TECH_HZ_PSYCHIATRY', adv='ADVISOR_GROWTH',
  eff=[('iHealth', 1), ('iHappiness', 1), ('CommerceChanges', commerce(-2))],
  props=[('CRIME', -3)], flav=[('GROWTH', 3)],
  summary='+1 health, +1 happiness, -2 gold, crime -3 (a cheaper sidegrade to the Insane Asylum)',
  # reviewer: the York Retreat is the live world wonder of this tech; the text now tells the Italian and French
  # beginnings of moral treatment instead (same source page)
  pedia="Moral treatment, the humane care of the insane, grew up at the end of the eighteenth century, when the "
        "mad were often kept in chains, whipped and beaten. In Florence the physician Vincenzo Chiarugi outlawed "
        "chains at the Santa Dorotea hospital between 1785 and 1788. At the Bicetre in Paris Jean-Baptiste Pussin, "
        "a former patient now in charge of its mental wards, showed the physician Philippe Pinel that patients "
        "could be managed with sympathy and kindness, and in 1797 he freed them from their chains and banned "
        "physical punishment. Patients walked freely in the grounds, and sunny, airy rooms replaced dark cells. "
        "Pinel called the approach traitement moral, and his pupil Jean Esquirol helped to found ten new hospitals "
        "run on the same principles.",
  strategy="A small humane asylum adds health and happiness and lowers crime at a modest cost in gold; it is a "
           "cheaper alternative to the Insane Asylum.",
  icon='A low brick country house with a kitchen garden and a bench under a tree, smoke curling from one chimney. '
       'Warm brick, green garden and pale sky.')

# ------------------------------------------------------------------ Modern Policing (Industrial, column 74)
B(key='HZ_WATCH_HOUSE', name='Watch House', tech='TECH_HZ_MODERN_POLICING', adv='ADVISOR_ECONOMY',
  obs=('TECH_DEPUTIZATION', 'BUILDING_SHERIFFS_OFFICE', POLICE_LINE),
  eff=[('CommerceChanges', commerce(-1))],
  props=[('CRIME', -10)], flav=[('GOLD', 1), ('GROWTH', 1)],
  summary='crime -10, -1 gold; obsolete at Deputization, when it becomes a free Sheriff\'s Office',
  pedia="In medieval English towns the dark brought danger, and from the thirteenth century rules on who might be "
        "abroad at night were enforced by a night watch; at curfew a bell rang, the gates closed and the streets "
        "were cleared. Every householder of the City of London was bound to take his turn at watching, to keep the "
        "peace and arrest night-walkers and suspected persons, but by the late seventeenth century the duty was "
        "being met with a watch fund that paid hired men, and an act of the Common Council of 1705 asked for "
        "watchmen who were strong and able-bodied. A watch house was the station from which they went out on their "
        "rounds under a constable.",
  strategy="A night-watch station lowers crime cheaply until Deputization, when it is replaced by a Sheriff's "
           "Office.",
  icon='A small brick watch house with a lantern over its door, a watchman\'s rattle and staff leaning by the '
       'step. Brick red, lantern yellow and night blue.')

B(key='HZ_HUE_AND_CRY_OFFICE', name='Hue and Cry Office', tech='TECH_HZ_MODERN_POLICING', adv='ADVISOR_ECONOMY',
  gates=[('Bonus', 'BONUS_PAPER')],
  eff=[('CommerceChanges', commerce(-1, 0, 0, 3)), ('iInvestigation', 5)],
  props=[('CRIME', -5)], flav=[('GOLD', 1), ('SCIENCE', 1)],
  summary='+3 espionage, investigation 5, crime -5, -1 gold; needs Paper',
  pedia="In 1749 the magistrate and novelist Henry Fielding gathered six men at his office in Bow Street, London, "
        "into the force later called the Bow Street Runners, often counted the first British police force. His "
        "brother John Fielding, who succeeded him as magistrate, made them professional and effective. The "
        "brothers believed that crime was best fought with information: the clerks at Bow Street recorded offences "
        "and offenders, victims were urged to report thefts and describe stolen goods, and the office advertised in "
        "the newspapers. The Fieldings wanted such information to circulate through the whole country, so that "
        "offenders would be caught wherever they fled and others would be deterred. The Police Gazette of Great "
        "Britain and Ireland goes back to a paper first published in 1772.",
  strategy="Printing descriptions of wanted men and stolen goods adds espionage and helps catch criminals, in a "
           "city with paper.",
  icon='A printed broadsheet nailed to a post, a woodcut of a running figure at its top and a magistrate\'s seal '
       'below. Grey paper, black ink and red wax.')

# ------------------------------------------------------------------ Enclosed Docks (Industrial, column 75)
B(key='HZ_RIVER_POLICE_OFFICE', name='River Police Office', tech='TECH_HZ_ENCLOSED_DOCKS', adv='ADVISOR_ECONOMY',
  gates=[('bWater', 1)],
  eff=[('CommerceChanges', commerce(2))],
  props=[('CRIME', -8)], flav=[('GOLD', 3)],
  summary='+2 gold, crime -8; coastal',
  # reviewer: the Thames Marine Police (1798, Harriott, Colquhoun, Wapping) is the live world wonder of the
  # previous column; the ordinary office's text now describes the work without retelling it
  pedia="Ships waiting to unload in a crowded river lay at the mercy of thieves. Lightermen, dock labourers and "
        "night plunderers rowed out to the moored vessels, cut open bales and casks and carried off sugar, coffee, "
        "rope and anything else that could be sold. A river police office fought them from the water. Its officers "
        "patrolled the anchorage by day and night in rowing boats, boarded lighters and barges to check that what "
        "they carried matched the ship's papers, watched the quays where stolen goods were passed ashore and called "
        "on the dealers who bought them. Its station stood on the waterfront, with steps down to its boats.",
  strategy="Policing the docks and the river protects cargoes, adding gold and lowering crime in a coastal city.",
  icon='A rowing galley with uniformed oarsmen and a lantern at the bow, gliding past moored sailing ships at '
       'night. Dark water, navy blue and lantern gold.')

# ------------------------------------------------------------------ Court Society (Industrial, column 75)
# HZ_MASQUING_HOUSE dropped by the reviewer (DROPPED below, review_ZJ.md)

# ------------------------------------------------------------------ Celestial Mechanics (Industrial, column 75)
B(key='HZ_BOARD_OF_LONGITUDE_OFFICE', name='Board of Longitude Office', tech='TECH_HZ_CELESTIAL_MECHANICS',
  adv='ADVISOR_SCIENCE',
  eff=[('CommerceChanges', commerce(0, 3)), ('DomainFreeExperiences', domain_xp([('DOMAIN_SEA', 2)]))],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 3), ('MILITARY', 1)],
  summary='+3 research, education 3, +2 experience for ships built here',
  pedia="In 1707 four ships of Admiral Sir Cloudesley Shovell's fleet were wrecked off the Isles of Scilly with "
        "heavy loss of life, and the old problem of finding a ship's longitude at sea became a matter of state. The "
        "Longitude Act of 1714 named twenty-four Commissioners of Longitude from politics, the Navy, astronomy and "
        "mathematics, and offered prizes of ten thousand pounds and more for a practical method. The Board did not "
        "meet until at least 1737, when John Harrison's marine timekeeper drew its interest. It made many smaller "
        "awards, to Harrison, to the widow of Tobias Mayer, whose lunar tables were the basis of The Nautical "
        "Almanac, and to Leonhard Euler; its greatest prize was never given to anyone. With the main problems "
        "solved, Parliament abolished the Board in 1828.",
  strategy="An office that tests and rewards methods of navigation adds research and trains better crews for the "
           "ships built here.",
  icon='A brass marine chronometer in an open wooden box beside a rolled chart and a sextant. Brass, mahogany and '
       'sea blue.')

# ------------------------------------------------------------------ Veterinary Schools (Industrial, column 76)
B(key='HZ_HORSE_INFIRMARY', name='Horse Infirmary', tech='TECH_HZ_VETERINARY_SCHOOLS', adv='ADVISOR_MILITARY',
  # reviewer: the live Veterinary College of the same tech is the school with its animal hospital (heal 10,
  # research, disease); the infirmary is made its add-on, the college's horse wards
  gates=[('Bonus', 'BONUS_HORSE'), ('PrereqInCityBuildings', blist(['BUILDING_HZ_VETERINARY_COLLEGE']))],
  eff=[('CommerceChanges', commerce(0, 1)), ('UnitCombatProdModifiers', ucombat_prod([('UNITCOMBAT_MOUNTED', 15)])),
       ('HealUnitCombatTypes', heal([('UNITCOMBAT_HEALS_AS_ANIMALS', 5)]))],
  props=[('DISEASE', -2)], flav=[('MILITARY', 3), ('SCIENCE', 1)],
  summary='+15 percent mounted unit production, animals heal +5, +1 research, disease -2; needs Horses and a '
          'Veterinary College',
  pedia="The first school of veterinary medicine in Europe opened at Lyon in France in 1762. In "
        "London a group led by Granville Penn, a grandson of William Penn, founded the Veterinary College in 1791 "
        "on fields to the north of the city bought from Earl Camden, where Camden Town later grew up around it. "
        "Charles Benoit Vial de St Bel came from Lyon to be its first principal; the first four students began in "
        "1792, and the first horse was admitted for treatment in 1793. Among the first students were Delabere "
        "Pritchett Blaine and Bracy Clark. The college opened the Beaumont Animals' Hospital in 1932 and "
        "still treats horses in an equine referral hospital.",
  strategy="Stables for sick and lame horses speed the training of mounted units and heal animals, in a city with "
           "horses and a Veterinary College.",
  icon='A brick stable block with a wide arched door, a grey horse with a bandaged foreleg led out by a groom. '
       'Brick, grey horse and straw yellow.')

# ------------------------------------------------------------------ Plate Glass (Industrial, column 76)
B(key='HZ_MIRROR_SILVERING_WORKS', name='Mirror Silvering Works', tech='TECH_HZ_PLATE_GLASS', adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_PLATE_GLASS_WORKS']))],
  eff=[('CommerceChanges', commerce(3, 0, 1))],
  props=[('WATER_POLLUTION', 2)], flav=[('GOLD', 4), ('CULTURE', 1)],
  summary='+3 gold, +1 culture, water pollution 2; needs a Plate Glass Works',
  pedia="A pane of glass becomes a mirror when its back is given a reflecting coat. Small glass mirrors backed "
        "with lead, tin or antimony were made in Ptolemaic Egypt, and tin-coated mirrors were first made in Europe "
        "in the fifteenth century; the thin tinfoil was called tain. When glass mirrors came into wide use in "
        "Europe in the sixteenth century most were silvered with an amalgam of tin and mercury. In 1835 the German "
        "chemist Justus von Liebig found a way to deposit real silver on the back of glass, and once he had "
        "improved it in 1856 the method spread. In 1856 and 1857 Karl August von Steinheil and Leon Foucault "
        "learned to lay a thin film of silver on the front of glass, which made the first optical-quality glass "
        "mirrors for telescopes.",
  strategy="Backing plate glass to make mirrors adds gold and some culture to a city with a Plate Glass Works.",
  icon='A large framed mirror leaning against a workshop wall, reflecting a window, beside a stone table with a '
       'sheet of foil. Silver, grey stone and warm wood.')

# ------------------------------------------------------------------ Mutual Aid (Industrial, column 76)
# HZ_BURIAL_CLUB dropped by the reviewer (DROPPED below, review_ZJ.md)

# ------------------------------------------------------------------ Street Lighting (Industrial, column 76)
B(key='HZ_LAMPLIGHTERS_DEPOT', name="Lamplighters' Depot", tech='TECH_HZ_STREET_LIGHTING', adv='ADVISOR_ECONOMY',
  obs=('TECH_HZ_ARC_LIGHTING', 'BUILDING_HZ_ARC_LIGHT_STATION', ['BUILDING_HZ_ARC_LIGHT_STATION']),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_STREET_LANTERNS']))],
  eff=[('CommerceChanges', commerce(2))],
  props=[('CRIME', -6)], once=[('FLAMMABILITY', 3)], flav=[('GOLD', 2), ('GROWTH', 1)],
  summary='+2 gold, crime -6, flammability 3 (once); needs Street Lanterns; at Arc Lighting it becomes a free Arc '
          'Light Station',
  pedia="A lamplighter was employed to light and keep the street lamps, whether candles, oil lamps or gas. At "
        "dusk he toured the streets lighting each lamp with a wick on a long pole, and at dawn he came back to put "
        "it out with a small hook on the same pole; he also carried a ladder to renew the candles, the oil or the "
        "gas mantles. After Frederick Albert Winsor's exhibition in Pall Mall in 1807, gas lamps steadily took "
        "the place of candles and oil, and the lamplighters' depots kept the poles, ladders, wicks and spares for "
        "a district. By the late nineteenth century systems were developed that let the lamps light themselves, "
        "and the trade slowly died out; Zagreb and Wroclaw still keep lamplighters on duty.",
  strategy="The men who light the lamps every evening add gold and lower crime in a city with Street Lanterns; "
           "at Arc Lighting their depot becomes an Arc Light Station.",
  icon='A tall slim lamp post with a lit gas lantern and a long lighting pole leaning against it, a ladder at its '
       'foot. Iron black, lamp yellow and dusk violet.')

# ------------------------------------------------------------------ River Regulation (Industrial, column 77)
B(key='HZ_RIVER_CONSERVANCY', name='River Conservancy', tech='TECH_HZ_RIVER_REGULATION', adv='ADVISOR_GROWTH',
  gates=[('bRiver', 1)],
  eff=[('iHealth', 1), ('RiverPlotYieldChanges', yields(0, 0, 1))],
  props=[('HZ_PREPAREDNESS', 5)], flav=[('GROWTH', 3), ('GOLD', 2)],
  summary='+1 health, +1 commerce on river tiles, preparedness 5; needs a river',
  pedia="Johann Gottfried Tulla, an engineer from Karlsruhe, had studied hydraulic works across Central Europe and "
        "Scandinavia and worked on the channelling of the Linth in Switzerland from 1807. In 1817 he was made "
        "director of the Directorate of Water and Road Construction, and he set about straightening the "
        "Upper Rhine. The river was deepened and held between embankments in a channel 200 to 250 metres wide, "
        "new cuts were dug through its meanders and many small islands were removed, so that its course from Basel "
        "to Worms shrank from 355 to 275 kilometres. Navigation improved and floods eased along the upper river, "
        "but the faster stream raised the flood risk downstream on the Middle and Lower Rhine, where Germany and "
        "France still restore parts of the floodplain.",
  strategy="A board that embanks and keeps the river makes a river city healthier and readier for floods and adds "
           "trade along the water.",
  icon='A straight river channel between grassy embankments, an engineer\'s survey pole and a stone marker on the '
       'bank. River blue, green and grey stone.')

RENAMED = {}
MOVED = {}
# reviewer r14-rev-f, 2026-12-05 (review_ZJ.md): two plan rows duplicated live buildings; claims released
DROPPED = {
    'Masquing House': 'duplicates the live Court Theatre (TECH_HZ_OPERA col 63: the court theatre of palace '
                      'spectacle with the same +1 happiness, +3 culture, Great Artist and tourism 2 lines)',
    'Burial Club': 'duplicates the live Friendly Society Hall (same tech Mutual Aid; its text and its own source call '
                   'a burial club a kind of friendly society, which paid for funerals)',
}


# ====================================================================================== WRITE
def main():
    X.write_all(sys.modules[__name__])
    X.report(sys.modules[__name__])


if __name__ == '__main__':
    sys.modules.setdefault('gen_zj', sys.modules[__name__])
    main()
