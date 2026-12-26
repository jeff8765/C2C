# -*- coding: ascii -*-
"""Generator for Horizons batch JP (round 14 "Cavalcade"): the thread "the Pass" - mountain roads and passes.

    python gen_jp.py

ONE table (below) holds every name, number and text of the batch. It writes (through emit_r14t.py, which holds no
names, numbers or texts): Modules/Horizons/Horizons_JP_CIV4BuildingInfos.xml (10 ordinary - one of them a space
building -, 2 World Wonders, capstone), XML/GameText/Modules/Horizons/Horizons_JP_CIV4GameText.xml, techs_JP.tsv,
art_JP.tsv. Prices: content/r14/tools/cost_r14.py at every run. Never hand-edit the XML.
Pattern: HZ/staging/RK/_work/gen_rk.py; sister batch JI. Sources: notes_JP.md section 4.
"""
import os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import emit_r14t as X  # noqa: E402
from emit_r14t import (EARTH, SPACE, commerce, yields, blist, gbec, amount, bonuses, terrain_or, heal)  # noqa: E402

CODE, TITLE = 'JP', 'the Pass'
PLAN = X.plan_techs(CODE)
PR, AH, CP, AT, LET = ('TECH_HZ_PASS_ROADS', 'TECH_HZ_ALPINE_HOSPICES', 'TECH_HZ_CARRIAGE_PASSES',
                       'TECH_HZ_ALPINE_TUNNELS', 'TECH_HZ_LOW_ENERGY_TRANSFERS')
HILLS = terrain_or(['TERRAIN_HILL', 'TERRAIN_PEAK'])          # vicinity gate (construction only), as the live Observatory
ROAD_LINE = ['BUILDING_ROADS', 'BUILDING_PAVED_ROADS', 'BUILDING_ASPHALT_ROADS']   # as the live Mansio / Pilgrim Hospice
PEOPLE = 'UNITCOMBAT_HEALS_AS_PEOPLE'                        # as the live Hospital

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[PR] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:4;FLAVOR_GOLD:3;FLAVOR_MILITARY:2', '',
    'Strabo, Geography 4.6.6, trans. H. L. Jones (Loeb Classical Library, 1923), text at LacusCurtius '
    '(penelope.uchicago.edu/Thayer/E/Roman/Texts/Strabo/4F*.html, fetched 2026-12-05)',
    "The Alps were crossed long before Rome: the Great St Bernard was in use in the Bronze Age, and Celtic tribes came "
    "over it into Italy in 390 BC. Roman engineers turned such tracks into roads. In 15 BC Augustus ordered his "
    "stepson Drusus to improve a passage through the Alps for his armies, and in AD 46 and 47 the Emperor Claudius, "
    "the son of Drusus, completed the Via Claudia Augusta, which ran from the Po valley by Tridentum and the Reschen "
    "Pass to Augusta Vindelicorum, now Augsburg, with posting stations where fresh horses could be had. By AD 43 a "
    "good road crossed the Great St Bernard as well, with a mansio and a temple of Jupiter at the top. Where a "
    "mountainside stood in the way, the builders cut the road bed into the rock, and gradients of fifteen to twenty "
    "in a hundred are known on Roman mountain roads. The Brenner was opened to wheeled traffic in the second century.",
    '"...Augustus Caesar built up the roads as much as he possibly could; for it was not everywhere possible to '
    'overcome nature by forcing a way through masses of rock..." - Strabo, Geography',
    "Pass Roads bring the Road Cutting Gang, the Summit Shrine and the Mansio of the Pass for cities among hills and "
    "mountains.",
    'A paved Roman road cut into a grey cliff, climbing in a hairpin bend toward a snowy saddle. Grey stone, white '
    'snow and sky blue.')
TECHS[AH] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_RELIGION:3;FLAVOR_GOLD:2', '',
    '"Reuben and Sholto Percy" (Thomas Byerley and Joseph Clinton Robertson), The Percy Anecdotes (London, 1820s); '
    'wording checked by the reviewer in the verbatim reprint ed. John Timbs (London: Warne, 1868) vol. 1, archive.org '
    'percyanecdotesco01perc (fetched 2026-12-05)',
    "A high pass in winter killed travellers by cold, by avalanche and by robbers, and the Church answered with "
    "hospices. The first hospice near the Great St Bernard stood at Bourg-Saint-Pierre in the ninth century and was "
    "destroyed in the Saracen raids of the tenth. Around 1050 Bernard of Menthon, archdeacon of Aosta, founded a new "
    "hospice at the summit itself, 2,469 metres up, to shelter travellers and put an end to the brigands; a community "
    "of canons regular has kept it ever since. Other passes had their hospices too, and the canons of the Great St "
    "Bernard also came to own the hospice on the Simplon. In the late seventeenth century the hospice began to keep "
    "large dogs, first as guards and then as rescuers that could cross deep snow and track a lost traveller by scent. "
    "Shelter and rescue on the passes came long before anyone climbed mountains for their own sake.",
    '"This animal served the hospital for the space of twelve years, during which time he saved the lives of forty '
    'individuals." - The Percy Anecdotes, of the dog Barry',
    "Alpine Hospices bring the Pass Hospice, the Muleteers' Guild, the Rescue Dog Kennel and the Great St Bernard "
    "Hospice.",
    'An iron lantern glowing on a tall wooden staff planted in deep snow on a mountain saddle, a stone cross on a '
    'rock behind it. White snow, black iron and warm orange light.')
TECHS[CP] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_PRODUCTION:3;FLAVOR_CULTURE:1', '',
    'Johann Wolfgang von Goethe, Italian Journey, entry written at Trent in September 1786 (the night drive down from '
    'the Brenner), trans. A. J. W. Morrison, Letters from Switzerland and Travels in Italy (London: George Bell and '
    'Sons, 1881), Project Gutenberg 53205 (fetched 2026-12-05 by the reviewer; replaces a second-hand Hyde quote)',
    "For most of their history the Alpine passes were mule tracks: a traveller walked or rode, and goods went on the "
    "backs of pack animals or on sledges in winter. In the eighteenth century governments began to build passes for "
    "carriages. In 1777 Empress Maria Theresa had a carriage road laid out over the Brenner, the lowest of the main "
    "passes of the Eastern Alps. Between 1801 and 1805 the engineer Nicolas Ceard built the Simplon road on "
    "Napoleon's orders, so that guns and carriages could cross where "
    "only mules had gone before. Such roads needed constant care: stone walls held up "
    "the road bed, posts marked its edges in snow, and roadmen lived along the route to keep it clear. Their "
    "posting stations, inns and toll houses carried the trade of whole regions, and the passes they made easy "
    "became the routes of the first tourists.",
    '"The postilion fell asleep, and the horses set off at a quick trot down-hill, always taking the well-known '
    'route." - Johann Wolfgang von Goethe, Italian Journey, 1786',
    "Carriage Passes bring the Coaching Inn of the Pass, the Mountain Road Depot and the Pass Road Administration, "
    "the thread's crowning institution.",
    'A yellow coach with four horses on a zigzag mountain road between stone parapets, peaks behind. Yellow, grey '
    'stone and alpine blue.')
TECHS[AT] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:5;FLAVOR_GOLD:3', '',
    '"The Mont Cenis Tunnel", Michigan Argus (Ann Arbor), 22 September 1871; wording checked by the reviewer in the '
    'Ann Arbor District Library scan, aadl.org/node/289011 (fetched 2026-12-05; Wikipedia misquotes it)',
    "Railways could not climb like roads, so they went under or round the mountains. On the Semmering in Austria, "
    "built from 1848 to 1854, Carl von Ghega took a standard-gauge line over the pass with fourteen tunnels and "
    "sixteen viaducts. The great summit tunnels came next. Work on the Frejus tunnel under Mont Cenis began in 1857 "
    "under the engineer Germain Sommeiller; at twice the length of any earlier tunnel it was driven from both ends "
    "only, and frames of ten drills worked by compressed air, piped from compressors driven by mountain "
    "streams, bored the holes for the blasting charges. It opened on 17 September 1871. The Gotthard tunnel, 15 "
    "kilometres long, was begun in 1871 under Louis Favre and saw the first large-scale use of dynamite; its two "
    "headings met on 29 February 1880, so exactly had the surveyors aligned them, and the line opened in 1882. "
    "Many workers died in the heat and foul air of the headings.",
    '"The opening of the Mont Cenis tunnel ... is one of the greatest, perhaps the greatest engineering feat of the '
    'age..." - Michigan Argus, 1871',
    "Alpine Tunnels bring the Tunnel Portal Works and the Semmering Railway.",
    'A wheeled drilling carriage with a frame of long rock drills pressed against a rough rock face, an air hose '
    'trailing behind it. Iron black, grey rock and brass.')
TECHS[LET] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_SCIENCE:3;FLAVOR_PRODUCTION:2', '',
    'Henri Poincare, Les Methodes nouvelles de la mecanique celeste, vol. III (Paris: Gauthier-Villars, 1899), chap. '
    'XXXIII, sect. 397; French checked by the reviewer in archive.org lesmthodesnouv03poin; English as en.wikiquote.org '
    'prints the 2013 translation of A. Chenciner (wikiquote dates it 1889 in error)',
    "In the 1890s Henri Poincare studied the paths of a small body moving under the pull of two large ones and found "
    "that the orbits leading to and from the Lagrange points, where their pulls balance, wind into an endlessly "
    "folded tangle. In 1968 the mathematician Charles Conley and a colleague derived such paths. When the small lunar "
    "orbiter released by the Japanese probe Hiten failed in 1990, two scientists of the Jet Propulsion Laboratory "
    "found a ballistic capture route by which Hiten itself could reach lunar orbit with the little fuel it had left. "
    "In a series of papers from 1997 on, trajectory designers described the tubes of such paths as a network "
    "through the Solar System, an interplanetary superhighway, and applied it to the Genesis mission, which "
    "gathered particles of the solar wind near a Lagrange point and brought them home. These routes cost very little "
    "change of speed but take a long time, the slow, cheap passes between the worlds.",
    '"...these intersections form a kind of mesh, of fabric, of infinitely tight network..." - Henri Poincare, New '
    'Methods of Celestial Mechanics, 1899',
    "Low-Energy Transfers bring the Transfer Planning Office, which makes freight between the worlds pay in space "
    "cities.",
    'A thin glowing green ribbon winding through dark space between a blue planet and a grey moon, looping around '
    'an empty point. Green, black and blue.')

# ---------------------------------------------------------------- buildings
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    k.setdefault('props', [])
    SPEC.append(k)


CUT, SHRINE, MANSIO, HOSPICE, MULE, KENNEL, INN, DEPOT, PORTAL, TPO = (
    'BUILDING_HZ_ROAD_CUTTING_GANG', 'BUILDING_HZ_SUMMIT_SHRINE', 'BUILDING_HZ_MANSIO_OF_THE_PASS',
    'BUILDING_HZ_PASS_HOSPICE', 'BUILDING_HZ_MULETEERS_GUILD', 'BUILDING_HZ_RESCUE_DOG_KENNEL',
    'BUILDING_HZ_COACHING_INN_OF_THE_PASS', 'BUILDING_HZ_MOUNTAIN_ROAD_DEPOT', 'BUILDING_HZ_TUNNEL_PORTAL_WORKS',
    'BUILDING_HZ_TRANSFER_PLANNING_OFFICE')

# ------------------------------------------------------------------ Pass Roads (Classical)
B(key='HZ_ROAD_CUTTING_GANG', kind='REG', name='Road Cutting Gang', tech=PR, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrTerrain', HILLS)], eff=[('YieldChanges', yields(0, 2))], flav=[('PRODUCTION', 4)],
  into=(DEPOT, CP),
  summary='+2 production; needs hills or peaks nearby; becomes the Mountain Road Depot at Carriage Passes',
  pedia="Where a mountain road met a cliff, a gang of quarrymen made room for it. They cut a shelf into the rock "
        "with picks, wedges and fire, built retaining walls of dry stone below the road bed and parapets on the outer "
        "edge, and in the worst places carried the road through short galleries. On the Via delle Gallie in the "
        "Aosta valley the Romans cut the road bed out of the steep rock slope itself. The gang also kept the road: "
        "every spring it cleared rockfalls and rebuilt the walls that frost and water had pushed out. The stone it "
        "broke went into the road, the walls and the houses of the town below.",
  strategy="Quarrymen who cut and keep the mountain road add production to a city among hills or mountains; the gang "
           "later becomes a Mountain Road Depot.",
  icon='Workers with picks cutting a shelf into a grey rock face, a dry-stone wall below them. Grey rock, brown and '
       'dusty white.')

B(key='HZ_SUMMIT_SHRINE', kind='REG', name='Summit Shrine', tech=PR, adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrTerrain', HILLS)], eff=[('CommerceChanges', commerce(1, 0, 2))], props=[('TOURISM', 1)],
  flav=[('CULTURE', 3), ('RELIGION', 2), ('GOLD', 1)], into=(HOSPICE, AH),
  summary='+1 gold, +2 culture, tourism 1; needs hills or peaks nearby; becomes the Pass Hospice at Alpine Hospices',
  pedia="Travellers who reached the top of a pass gave thanks for it. On the Great St Bernard the Romans built a "
        "temple to Jupiter Poeninus beside the road at the summit, and the Latin name of the pass, Poeninus, was "
        "given to the whole range. Archaeologists have found coins and bronze votive tablets left there by soldiers, "
        "merchants and officials asking for a safe journey or thanking the god for one. Later the place of the old "
        "temple on the Great St Bernard was marked by a cross, and chapels and statues of saints stood on many other "
        "passes. A small shrine at the top was a landmark, a resting place and a source of offerings.",
  strategy="A shrine at the top of the pass brings culture, a little gold and visitors; it later becomes a Pass "
           "Hospice.",
  icon='A small stone shrine with a gabled roof on a windswept saddle, a bronze tablet nailed to its post. Grey '
       'stone, bronze and pale blue.')

B(key='HZ_MANSIO_OF_THE_PASS', kind='REG', name='Mansio of the Pass', tech=PR, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrTerrain', HILLS), ('PrereqOrBuildings', blist(ROAD_LINE))],
  eff=[('CommerceChanges', commerce(1)), ('iTradeRouteModifier', 10)], flav=[('GOLD', 4)], into=(INN, CP),
  summary='+1 gold, +10 percent trade route yield; needs hills or peaks nearby and Roads (or Paved or Asphalt Roads); '
          'becomes the Coaching Inn of the Pass at Carriage Passes',
  pedia="A mansio was an official stopping place on a Roman road, kept by the state for officials and those on public "
        "business, who had to show a pass to use it. At the foot of a climb or at the top of a pass it mattered more "
        "than anywhere: there travellers rested, ate and slept, and changed their tired animals before or after the "
        "hard stage. The road over the Great St Bernard had a mansio at its summit by the reign of Claudius. Around "
        "such stations grew stables, baths, smithies and storehouses, the villas of local officials and in time whole "
        "villages, and the station's lists of distances made the itineraries by which travellers planned a journey.",
  strategy="A posting station below the climb adds gold and trade route income to a city among hills or mountains "
           "that has roads; it later becomes a Coaching Inn of the Pass.",
  icon='A low Roman stone building with a red-tiled roof and a stable yard at the foot of a steep road. Terracotta '
       'red, cream stone and green.')

# ------------------------------------------------------------------ Alpine Hospices (Medieval)
B(key='HZ_PASS_HOSPICE', kind='REG', name='Pass Hospice', tech=AH, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrTerrain', HILLS)],
  eff=[('CommerceChanges', commerce(1)), ('iHealth', 1), ('HealUnitCombatTypes', heal([(PEOPLE, 5)]))],
  props=[('TOURISM', 1)], flav=[('GROWTH', 3), ('RELIGION', 2), ('GOLD', 1)],
  summary='+1 gold, +1 health, units heal faster (HEALS_AS_PEOPLE +5), tourism 1; needs hills or peaks nearby; '
          'successor of the Summit Shrine',
  pedia="A hospice on a pass gave bed and bread to anyone who arrived, rich or poor, without asking for payment. It "
        "was a plain, thick-walled house with a chapel, kitchens, dormitories and stores of food and firewood for "
        "the winter, run by a small religious community. In bad weather its servants went down the road with poles, "
        "spades and later dogs to look for travellers caught by snow or exhaustion, and brought them in to be warmed "
        "and fed. The dead were laid in a mortuary chapel until the thaw. Such houses stood on the Great St Bernard, "
        "the Simplon and many lesser passes.",
  strategy="Shelter and rescue on the pass add health and a little gold and help wounded units recover; the hospice "
           "takes over from the Summit Shrine. Two of them are needed for the Pass Road Administration.",
  icon='A thick-walled white hospice with a small bell tower on a snowy pass, smoke from its chimney. White, grey '
       'and warm yellow windows.')

B(key='HZ_MULETEERS_GUILD', kind='REG', name="Muleteers' Guild", tech=AH, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  gates=[('PrereqBonuses', bonuses(['BONUS_DONKEY', 'BONUS_HORSE']))],
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(2)), ('iTradeRouteModifier', 5)],
  flav=[('GOLD', 4), ('PRODUCTION', 1)], into=(DEPOT, CP),
  summary='+1 production, +2 gold, +5 percent trade route yield; needs Donkeys or Horses; becomes the Mountain Road '
          'Depot at Carriage Passes',
  pedia="Over the high passes goods went for centuries on the backs of pack animals, above all mules, sure-footed "
        "and strong. The muleteers who led the trains were a trade of their own: they owned or hired the "
        "animals, loaded them, knew every stage of the road and answered for what they carried. A train of animals carried salt, wine, cloth, grain and metal goods from one "
        "valley to the next. The English word muleteer comes through French "
        "from mulet, a mule; in Spain and Latin America the muleteer was the arriero.",
  strategy="Sworn carriers with their pack trains add gold, a little production and trade route income to a city with "
           "donkeys or horses; the guild later becomes a Mountain Road Depot.",
  icon='A line of laden mules with packs and bells climbing a stony path, a man with a stick leading them. Brown, '
       'grey and red.')

B(key='HZ_RESCUE_DOG_KENNEL', kind='REG', name='Rescue Dog Kennel', tech=AH, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  gates=[('PrereqInCityBuildings', blist([HOSPICE]))],
  eff=[('iHealth', 1), ('iHappiness', 1)], flav=[('GROWTH', 3)],
  summary='+1 health, +1 happiness; needs a Pass Hospice',
  pedia="The dogs of the Great St Bernard were bred at the hospice from large dogs probably given by families of the "
        "Valais in the 1660s and 1670s. Paintings of 1690 show them there, and the first written mention of them "
        "is from 1707. At first they guarded the hospice, but they proved strong enough to cross deep snow and could "
        "follow a lost traveller by scent, so they went out with the servants on rescue. The young dogs learned the "
        "work from the old ones rather than from any training by the canons. The most famous of them, Barry, is said "
        "to have saved forty people in twelve years; his body is kept in a museum in Bern.",
  strategy="The big dogs of the hospice make the city healthier and happier. It needs a Pass Hospice in the city.",
  icon='A large brown and white mountain dog standing in deep snow, ears alert, breath steaming. Brown, white and '
       'pale blue.')

B(key='HZ_GREAT_ST_BERNARD_HOSPICE', kind='WW', name='Great St Bernard Hospice', tech=AH, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 2, 3), gates=[('iPrereqPopulation', 5), ('PrereqInCityBuildings', blist([HOSPICE]))],
  eff=[('CommerceChanges', commerce(2, 0, 3)), ('iHappiness', 2), ('iHealth', 2),
       ('HealUnitCombatTypes', heal([(PEOPLE, 10)])),
       ('GlobalBuildingExtraCommerces', gbec([(HOSPICE, (1,))]))],
  gp=('UNIT_PROPHET', 1), props=[('TOURISM', 3)], flav=[('GROWTH', 5), ('RELIGION', 3), ('GOLD', 2)], nuke=True,
  summary='+2 gold, +3 culture, +2 happiness, +2 health, units heal faster (HEALS_AS_PEOPLE +10), every Pass Hospice '
          '+1 gold, Great Prophet points, tourism 3; needs pop 5 and a Pass Hospice',
  pedia="The hospice on the Great St Bernard Pass stands at 2,469 metres in the Pennine Alps, a few hundred metres "
        "from the Italian border, on the old road from Martigny in the Valais to Aosta. Around 1050 Bernard of "
        "Menthon, archdeacon of Aosta, founded it to shelter travellers and drive out the bandits of the pass; it was "
        "first dedicated to Saint Nicholas, and the church is first mentioned in a document of 1125. A community of "
        "canons regular has run it ever since. Its two buildings date from 1560 and 1898. In 1800 Napoleon's army "
        "crossed the pass into Italy. The hospice bred the dogs that bear its name and still welcomes travellers.",
  strategy="The hospice that has sheltered travellers on the pass for nearly a thousand years brings health, "
           "happiness, culture, Great Prophets and faster healing, and every Pass Hospice you own earns more. It "
           "needs a Pass Hospice in the city.",
  icon='A massive grey stone hospice with rows of small windows beside a dark mountain lake under snowy peaks. Grey '
       'stone, dark blue water and white.',
  splash='The summit of the Great St Bernard Pass in winter: a massive grey stone hospice with rows of small windows '
         'stands beside a frozen lake between snowy peaks; canons in black cassocks and two big brown and white dogs '
         'lead a half-frozen traveller through deep snow toward the lit doorway, while a storm blows over the ridge. '
         'Grey stone, white snow, black cloth and warm lamplight.')

# ------------------------------------------------------------------ Carriage Passes (Renaissance)
B(key='HZ_COACHING_INN_OF_THE_PASS', kind='REG', name='Coaching Inn of the Pass', tech=CP, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrTerrain', HILLS)],
  eff=[('CommerceChanges', commerce(3)), ('iTradeRouteModifier', 10)], props=[('TOURISM', 3)],
  flav=[('GOLD', 4), ('CULTURE', 1)],
  summary='+3 gold, +10 percent trade route yield, tourism 3; needs hills or peaks nearby; successor of the Mansio of '
          'the Pass',
  pedia="When carriage roads crossed the Alps, the posting inn at the foot of the climb became one of the busiest "
        "houses of its valley. Teams were changed there, extra horses were hired to help the coach up the hairpins, "
        "and the passengers ate and slept before the crossing or after it. The postmaster kept the stables, the "
        "relays and the timetable, and the inn kept the travellers. As the passes grew easier, the inns filled with "
        "a new kind of guest who came for the mountains themselves, and many valley inns of the coaching age became "
        "the first hotels of Alpine tourism.",
  strategy="Changing horses and feeding travellers at the foot of the hairpins brings gold, trade route income and "
           "visitors; the inn takes over from the Mansio of the Pass.",
  icon='A tall white inn with green shutters, a hanging painted inn sign and a row of arched stable doors on its '
       'ground floor. White, green and yellow.')

B(key='HZ_MOUNTAIN_ROAD_DEPOT', kind='REG', name='Mountain Road Depot', tech=CP, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrTerrain', HILLS)],
  eff=[('YieldChanges', yields(0, 2)), ('iTradeRoutes', 1)], flav=[('PRODUCTION', 3), ('GOLD', 3)],
  summary='+2 production, +1 trade route; needs hills or peaks nearby; successor of the Road Cutting Gang and the '
          'Muleteers\' Guild',
  pedia="A carriage road over a pass needed people living along it. A road depot housed the roadmen of a section with "
        "their tools, carts, sledges and stores of gravel and timber. In summer they mended the road bed and the "
        "walls; in winter they kept the road open as long as they could, shovelled the drifts, set out poles to mark "
        "the edges in snow and watched the slopes from which avalanches came down. Where avalanches ran every year, "
        "roofed galleries were built over the road. When the road had to close, the depot's men guided travellers "
        "across on foot or by sledge.",
  strategy="Roadmen who keep the pass open in every season add production and a trade route to a city among hills or "
           "mountains, taking over from the road gangs and the muleteers. Two of them are needed for the Pass Road "
           "Administration.",
  icon='A stone roadmen\'s house beside a snowy mountain road, shovels and a sledge at the door, marker poles along '
       'the road. Grey stone, white and red poles.')

B(key='HZ_CAPSTONE_PASS', kind='NW', name='Pass Road Administration', tech=CP, adv='ADVISOR_ECONOMY',
  capstone='PASS', sizes=(1, 0, 0, 2),
  # capstone rule (PRIMER 4.2, tools/capstone_plan.py): value >= 1.5 x Renaissance 4.07 x own iCost / 1000 (ordinary
  # prerequisites that never obsolete)
  gates=[('PrereqAmountBuildings', amount([(HOSPICE, 2), (DEPOT, 2)])), ('bForceNoPrereqScaling', 1)],
  eff=[('CommerceChanges', commerce(2, 1)), ('iTradeRoutes', 1),
       ('GlobalBuildingExtraCommerces', gbec([(DEPOT, (2,)), (HOSPICE, (1,))]))],
  flav=[('GOLD', 4), ('PRODUCTION', 2)],
  summary='capstone: every Mountain Road Depot +2 gold, every Pass Hospice +1 gold; +2 gold, +1 research, +1 trade '
          'route; needs 2 Pass Hospices and 2 Mountain '
          'Road Depots (not scaled by map size)',
  pedia="Once a pass carried a carriage road, someone had to answer for it all the year round. Mountain states and "
        "provinces set up offices for their passes that hired and paid the roadmen, kept the depots and the "
        "galleries, fixed the tolls and the posting fares, and decided when the road was closed and when it opened "
        "again. Keeping a high road open through the winter long remained beyond them: most Alpine passes at the "
        "height of the Simplon closed from October to late April, and only in 1950 did the canton that held the "
        "Simplon adopt a plan, with long avalanche galleries, to keep that pass open the whole year.",
  strategy="The office that keeps the mountain crossings open makes every Mountain Road Depot you own pay. It needs "
           "two Pass Hospices and two Mountain Road Depots in your empire.",
  icon='A stone office house at the top of a pass with a barrier pole across the road and a signal bell. Grey, '
       'red and white.',
  splash='A government office at the top of an Alpine pass around 1830: in front of a solid stone house with a flag, '
         'a clerk checks papers at a red and white barrier while roadmen with shovels clear the snow from a long '
         'zigzag road below, and a mail coach waits to cross. Grey stone, red and white, deep blue sky and snow.')

# ------------------------------------------------------------------ Alpine Tunnels (Industrial)
B(key='HZ_TUNNEL_PORTAL_WORKS', kind='REG', name='Tunnel Portal Works', tech=AT, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2), gates=[('PrereqOrTerrain', HILLS)],
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(2)), ('iTradeRouteModifier', 10)],
  props=[('AIR_POLLUTION', 1)], flav=[('PRODUCTION', 4), ('GOLD', 3)],
  summary='+3 production, +2 gold, +10 percent trade route yield, air pollution 1; needs hills or peaks nearby',
  pedia="At each end of a great Alpine tunnel a small industrial town grew up. At the portal stood the compressors "
        "that sent air through iron pipes to the drills at the face and gave the miners something to breathe, the "
        "workshops that sharpened and repaired the drills, the magazines for powder and later dynamite, and the "
        "barracks, canteens and hospital of the workforce. Trains of wagons brought the broken rock out and dumped it "
        "beside the valley. On the Mont Cenis works the compressors were driven by the water of mountain streams. "
        "When the tunnel opened, the portal town became a station where engines were changed.",
  strategy="The works at the mouth of the mountain tunnel add production, gold and trade route income to a city among "
           "hills or mountains.",
  icon='A stone-faced tunnel portal with a narrow-gauge rock wagon coming out and an air pipe along the wall. Grey, '
       'black and rust.')

B(key='HZ_SEMMERING_RAILWAY', kind='WW', name='Semmering Railway', tech=AT, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 2, 3), gates=[('iPrereqPopulation', 10), ('PrereqInCityBuildings', blist([PORTAL]))],
  eff=[('YieldChanges', yields(0, 8)), ('CommerceChanges', commerce(6, 0, 4)), ('iTradeRoutes', 2),
       ('GlobalBuildingExtraCommerces', gbec([(PORTAL, (1,))]))],
  gp=('UNIT_GREAT_ENGINEER', 3), props=[('TOURISM', 4)], flav=[('PRODUCTION', 5), ('GOLD', 4), ('CULTURE', 2)],
  nuke=True,
  summary='+8 production, +6 gold, +4 culture, +2 trade routes, every Tunnel Portal Works +1 gold, Great Engineer '
          'points, tourism 4; needs pop 10 and a Tunnel Portal Works',
  pedia="The Semmering railway in Austria runs from Gloggnitz over the Semmering pass to Muerzzuschlag. It was built "
        "from 1848 to 1854 by some 20,000 workers under its designer and director Carl von Ghega, and it is commonly "
        "called the first true mountain railway: the first in Europe built over such terrain with standard-gauge "
        "track. On 41 kilometres it climbs 460 metres through 14 tunnels, among them a summit tunnel of 1,431 metres, "
        "and over 16 viaducts, several of two storeys, and more than 100 stone arch bridges. New surveying methods and "
        "new locomotives had to be developed for it. It opened the region to tourism, is still in use and became a "
        "UNESCO World Heritage site in 1998.",
  strategy="The first true mountain railway brings production, gold, trade routes, culture and Great Engineers, and "
           "every Tunnel Portal Works you own earns more. It needs a Tunnel Portal Works in the city.",
  icon='A tall two-storey stone railway viaduct curving across a wooded gorge, a small steam train on top. Grey '
       'stone, dark green and white steam.',
  splash='The Semmering pass in Austria in the 1850s: a tall two-tiered stone viaduct of arches curves across a deep '
         'wooded gorge between limestone crags, a small steam locomotive with green carriages crosses it trailing '
         'white smoke, and a tunnel mouth opens in the cliff beyond while hikers watch from a meadow. Grey stone, '
         'dark fir green, white steam and blue sky.')

# ------------------------------------------------------------------ Low-Energy Transfers (Stellar) - space building
B(key='HZ_TRANSFER_PLANNING_OFFICE', kind='REG', name='Transfer Planning Office', tech=LET, adv='ADVISOR_ECONOMY',
  cats=SPACE, sizes=(1, 1, 1, 1), gates=[],
  eff=[('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(18, 4))], flav=[('GOLD', 5), ('PRODUCTION', 2)],
  summary='space: +6 production, +18 gold, +4 research',
  pedia="Bulk freight between the worlds does not need to hurry. A transfer planning office books water, ice, metals "
        "and machinery onto the slow routes of the Interplanetary Transport Network, low-energy paths that wind "
        "through the Lagrange points of the Sun, the planets and their moons and need only small burns of the "
        "engines. Its planners compute the windows in which cargoes can leave, watch them for months or years in "
        "flight and correct their courses, and combine many shipments so that tugs and propellant are used as "
        "sparingly as possible.",
  strategy="Planning the slow, cheap routes for freight between the worlds adds gold, production and some research "
           "to a space city.",
  icon='A dark control room window looking out on a planet, with a glowing green looping route drawn across the '
       'glass. Black, green and blue.')

UNITS = []


# ====================================================================================== WRITE
def main():
    want = set(r['type'] for r in PLAN)
    missing = sorted(want ^ set(TECHS))
    if missing:
        sys.exit('techs not matching the plan: %s' % missing)
    entries, art = X.write_all(sys.modules[__name__])
    print('written: %d buildings, %d text entries, %d art rows' % (len(SPEC), len(entries), len(art) - 1))
    X.report(sys.modules[__name__])


if __name__ == '__main__':
    sys.modules.setdefault('gen_jp', sys.modules[__name__])
    main()
