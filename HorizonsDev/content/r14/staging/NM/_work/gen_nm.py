# -*- coding: ascii -*-
"""Generator for Horizons batch NM (round 14 "Cavalcade"): the thread "the Mend" - the protection of monuments.

    python gen_nm.py

ONE table (below) holds every name, number and text of the batch. It writes (through emit_r14t.py):
  Modules\\Horizons\\Horizons_NM_CIV4BuildingInfos.xml        10 ordinary buildings, 2 World Wonders, capstone
  XML\\GameText\\Modules\\Horizons\\Horizons_NM_CIV4GameText.xml   buildings and the four texts of the 3 technologies
  techs_NM.tsv, _work\\art_NM.tsv
Sources: _work\\notes_NM.md (copies in _work\\src). Edit here and re-run; never hand-edit the output.
"""
import os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from emit_r14t import commerce, yields, blist, gbec, amount, specialists, report, SPACE  # noqa: E402

BATCH, TITLE = 'NM', 'the Mend'
ROOT = os.path.dirname(HERE)

MP, DH, OW = 'TECH_HZ_MONUMENT_PROTECTION', 'TECH_HZ_DIGITAL_HERITAGE', 'TECH_HZ_OFF_WORLD_HERITAGE'
ORDER = [MP, DH, OW]
ARTIST, ENGINEER = 'UNIT_ARTIST', 'UNIT_GREAT_ENGINEER'

# ====================================================================================== THE TABLE
TECHS = {}
TECHS[MP] = dict(
    adv='ADVISOR_CULTURE', flavors='FLAVOR_CULTURE:5;FLAVOR_SCIENCE:2', effects='',
    quote_source='John Ruskin, The Seven Lamps of Architecture (1849), chapter VI "The Lamp of Memory", section XX; '
                 'verbatim in Project Gutenberg eBook 35898 (www.gutenberg.org/cache/epub/35898/pg35898.txt, line '
                 '6458-6460), read 2026-12-05',
    pedia="A state that protects its monuments must first know what it has. In October 1830 the French minister "
          "Francois Guizot created the post of inspector of historical monuments; from 1833 the writer Prosper "
          "Merimee held it, and in 1840 a commission published the first list of 1,082 protected monuments. "
          "Britain passed its first act for ancient monuments in 1882. Meanwhile critics such as John Ruskin argued "
          "that the over-eager restoration of old churches destroyed what it claimed to save, and in 1877 William "
          "Morris founded a society against it. The congress at Athens in 1931 agreed a seven-point manifesto for "
          "restoration, and the charter of Venice of 1964, sixteen articles long, asked for respect for the "
          "original material, ruled out reconstruction and required replaced parts to be distinguishable. In 1961 "
          "the Swedish warship Vasa was raised from Stockholm harbour almost whole after 333 years on the sea bed.",
    quote='"We have no right whatever to touch them. They are not ours. They belong partly to those who built them, '
          'and partly to all the generations of mankind who are to follow us." - John Ruskin, 1849',
    strategy="Monument Protection brings the Monuments Office, the Restoration Workshop and the other buildings that "
             "list and repair the old fabric of a nation, and the wonders of Skansen and the rebuilt Old Town of "
             "Warsaw.",
    icon='A weathered stone column capital wrapped in a careful band of scaffolding and a numbered survey tag. Stone '
         'grey, timber brown and tag red.')
TECHS[DH] = dict(
    adv='ADVISOR_SCIENCE', flavors='FLAVOR_CULTURE:4;FLAVOR_SCIENCE:4', effects='',
    quote_source='Thomas Jefferson, letter to Ebenezer Hazard, Philadelphia, 18 February 1791; verified by the reviewer '
                 'in The Writings of Thomas Jefferson, Library Edition, ed. A. A. Lipscomb and A. E. Bergh, vol. 8 '
                 '(Washington, 1903), p. 127 (archive.org writingsofthomas0008andr), read 2026-12-05',
    pedia="Monuments have long been recorded so that they could be studied and, if lost, rebuilt. The German "
          "architect Albrecht Meydenbauer coined the word photogrammetry, measurement from photographs, in "
          "1867, and in 1933 the United States sent architects left jobless by the Depression to make measured "
          "drawings of its historic buildings. From the 1990s laser scanners and computers made the record "
          "three-dimensional. In 1998-99 a team from two universities scanned the sculptures of Michelangelo in "
          "Florence so finely that the chisel marks show; the record of the David alone held two billion polygons. "
          "Fragile places can now be visited as copies: the painted cave of Lascaux, closed to the public in 1963, "
          "has been reproduced several times, most recently in a centre opened in December 2016 that uses digital "
          "technology throughout. A world charter treats such digital records as heritage in their own right.",
    quote='"...let us save what remains; not by vaults and locks..., but by such a multiplication of copies, as shall '
          'place them beyond the reach of accident." - Thomas Jefferson, 1791',
    strategy="Digital Heritage brings the Heritage Agency, the Heritage Data Centre, the Replica Gallery and the "
             "Underwater Heritage Station, and the Monuments Commission, the thread's crowning institution.",
    icon='A Gothic stone arch half drawn as a glowing point cloud of tiny dots beside its solid half. Stone grey, cyan '
         'and dark blue.')
TECHS[OW] = dict(
    adv='ADVISOR_CULTURE', flavors='FLAVOR_CULTURE:5;FLAVOR_SCIENCE:2', effects='',
    quote_source='Apollo 11 lunar plaque inscription (1969), an inscription left on the Moon (primary document); '
                 'wording as transcribed by en.wikipedia.org/wiki/Lunar_plaque, the plaque pictured in NASA image '
                 'article "We Came in Peace for All Mankind" (2020), read 2026-12-05',
    pedia="Humanity's first sites beyond the Earth are already old. At Tranquility Base, where two astronauts walked "
          "on the Moon in July 1969, about a hundred objects and their footprints remain, among them a seismometer "
          "that stopped working after 21 days. Because no nation may claim the Moon, the site cannot be inscribed "
          "on the world heritage list, but the American states of California and New Mexico entered it in their "
          "own heritage registers. When private missions planned to visit landing sites, the American space agency "
          "asked all visitors, human or robotic, to keep at least 75 metres away. In 2020 a law protected the "
          "Apollo sites from damage by American-licensed missions, and the accords signed by eight space agencies "
          "on 13 October 2020 included a pledge to preserve outer space heritage: landing sites, artefacts and "
          "spacecraft. In January 2025 the Moon was added for the first time to an international watch list of "
          "endangered heritage.",
    quote='"Here men from the planet Earth first set foot upon the Moon July 1969, A.D. We came in peace for all '
          'mankind." - plaque left at Tranquility Base, 1969',
    strategy="Off-World Heritage brings the Landing Site Reserve, which guards the first traces of humanity on other "
             "worlds and brings culture to space cities.",
    icon='A single bootprint in grey lunar dust inside a ring of small marker posts, the Earth low on a black sky. '
         'Grey, black and blue.')

# ---------------------------------------------------------------- buildings
SPEC = []


def B(**k):
    SPEC.append(k)


OFFICE, WORKSHOP, OPENAIR, GUARD, ARCHIVE = (
    'BUILDING_HZ_MONUMENTS_OFFICE', 'BUILDING_HZ_RESTORATION_WORKSHOP', 'BUILDING_HZ_OPEN_AIR_MUSEUM',
    'BUILDING_HZ_ANTIQUITIES_GUARD_POST', 'BUILDING_HZ_BUILDING_ARCHIVE')
AGENCY, DATA, REPLICA, UNDERWATER = (
    'BUILDING_HZ_HERITAGE_AGENCY', 'BUILDING_HZ_HERITAGE_DATA_CENTRE', 'BUILDING_HZ_REPLICA_GALLERY',
    'BUILDING_HZ_UNDERWATER_HERITAGE_STATION')

# ------------------------------------------------------------------ Monument Protection (Atomic, cost_col 85)
B(key='HZ_MONUMENTS_OFFICE', kind='REG', name='Monuments Office', tech=MP, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[], replaced_by=[AGENCY],
  eff=[('CommerceChanges', commerce(0, 0, 3)), ('CommerceModifiers', commerce(0, 0, 10))],
  props=[], flav=[('CULTURE', 4)],
  summary='+3 culture, +10 percent culture; replaced by the Heritage Agency',
  pedia="The monuments office is where protection begins: with a list and an inspector. France created the post of "
        "inspector of historical monuments in October 1830, and on 31 July 1834 its second holder, the writer "
        "Prosper Merimee, set out on his first tour, travelling for five months to describe and catalogue the "
        "churches, castles and ruins he found. From such tours grew the lists of protected buildings. France "
        "came to distinguish two levels, classification for monuments of "
        "national importance and registration for those of regional interest, and by 2012 more than 44,000 "
        "monuments stood on its lists.",
  strategy="The office that lists and inspects the monuments of a region adds culture and a bonus to culture. The "
           "Heritage Agency replaces it.",
  icon='An open ledger of numbered entries beside a small sketch of a church facade and an inspector\'s round stamp. '
       'Cream, ink black and red.',
  splash=None)

B(key='HZ_RESTORATION_WORKSHOP', kind='REG', name='Restoration Workshop', tech=MP, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(0, 0, 4)),
       ('SpecialistCounts', specialists([('SPECIALIST_ARTIST', 1)]))],
  props=[], flav=[('CULTURE', 4), ('PRODUCTION', 1)],
  summary='+1 production, +4 culture, 1 Artist slot',
  pedia="How an old building should be mended was fiercely argued. In 1849 John Ruskin wrote that restoration was "
        "a lie from beginning to end, and in 1877 William Morris and the architect Philip Webb founded a society against the "
        "scraping of plaster and later additions from old churches, which Morris called forgery; its members "
        "nicknamed it Anti-scrape. The National Trust took up its approach of protection "
        "rather than restoration from 1895, and the charter of Venice of 1964 asked that replaced parts be "
        "distinguishable from the original so that restoration does not falsify the evidence. A restoration workshop of masons, "
        "carpenters and painters puts these rules into practice, repairing stone, timber and fresco in kind.",
  strategy="A workshop of masons, carpenters and painters who repair old buildings adds culture, a little production "
           "and an Artist slot. Two of them are needed for the Monuments Commission.",
  icon='A mason\'s mallet and chisel resting on a carved stone block, a fresco fragment on the wall behind. Sandstone, '
       'steel grey and faded fresco blue.',
  splash=None)

B(key='HZ_OPEN_AIR_MUSEUM', kind='REG', name='Open-Air Museum', tech=MP, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(2, 0, 3)), ('iHappiness', 1)],
  props=[('TOURISM', 2)], flav=[('CULTURE', 4), ('GOLD', 2)],
  summary='+2 gold, +3 culture, +1 happiness, tourism 2',
  pedia="An open-air museum saves the buildings of ordinary life by moving them. The Swiss writer Charles de "
        "Bonstetten first proposed the idea; in 1881 King Oscar II had four old farm buildings and the stave "
        "church of Gol moved to his estate at Bygdoy near Oslo, and ten years later Skansen opened in "
        "Stockholm. The museums re-erect farmhouses, barns, mills and workshops in a landscape like the one they "
        "came from, fill them with their tools and furniture, and often keep old breeds of animals and the "
        "crafts that went with them alive. Many open-air museums were founded across northern Europe in the "
        "following decades.",
  strategy="A museum of farmhouses and workshops saved and re-erected brings culture, gold, contentment and tourism. "
           "Skansen can only be built in a city with one.",
  icon='A turf-roofed log farmhouse and a small stave church on a green hillside, visitors on the path. Green, '
       'timber brown and dark red.',
  splash=None)

B(key='HZ_ANTIQUITIES_GUARD_POST', kind='REG', name='Antiquities Guard Post', tech=MP, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(1, 0, 2)), ('iEspionageDefense', 3)],
  props=[('CRIME', -10)], flav=[('CULTURE', 2), ('MILITARY', 2)],
  summary='+1 gold, +2 culture, +3 percent espionage defence, crime -10 per turn',
  pedia="Wherever old graves and buried cities lie, looters dig for objects to sell. On 3 May 1969 Italy founded "
        "the first specialist police force in the world against art and antiquities crime, a year before an "
        "international convention against the illicit trade in cultural property. It watches archaeological "
        "sites, dealers and restorers, keeps a database of stolen works and recovers objects abroad; in 2009 it "
        "recovered 39,584 looted antiquities, and the illegal excavations it found fell from 238 to 58 in a year "
        "as site security improved. Elsewhere many sites are left unguarded for lack of money. A guard post of "
        "wardens on a site is the first defence against clandestine digging.",
  strategy="Wardens who watch over excavations and monuments lower crime, guard against spies and add a little "
           "culture and gold.",
  icon='A warden\'s hut and a lantern beside a fenced excavation trench with broken amphorae in the earth. Ochre, '
       'night blue and lamp yellow.',
  splash=None)

B(key='HZ_BUILDING_ARCHIVE', kind='REG', name='Building Archive', tech=MP, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), gates=[], replaced_by=[DATA],
  eff=[('CommerceChanges', commerce(0, 3, 1))],
  props=[('EDUCATION', 2)], flav=[('SCIENCE', 3), ('CULTURE', 2)],
  summary='+3 research, +1 culture, education 2; replaced by the Heritage Data Centre',
  pedia="A building that has been measured can be rebuilt. In 1933 the United States began its survey of historic "
        "buildings as a ten-week programme for architects, draughtsmen and photographers left jobless by the "
        "Depression; it never stopped, and its measured drawings, photographs and histories are kept in the "
        "Library of Congress. In England a national buildings record was founded in 1940, during the war, to "
        "photograph and draw the buildings threatened by bombing, and the royal commission worked with it to "
        "record whole towns at risk. The American survey gave the young preservation movement its primary "
        "sources, and the English record's present successor holds over twelve million photographs, plans and drawings.",
  strategy="An archive of measured drawings and photographs of every monument adds research, culture and "
           "education. The Heritage Data Centre replaces it.",
  icon='Rolled architectural drawings in pigeonhole shelves with a large measured elevation of a church pinned on a '
       'board. Paper white, blueprint blue and oak.',
  splash=None)

B(key='HZ_SKANSEN', kind='WW', name='Skansen', tech=MP, adv='ADVISOR_CULTURE', sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 8), ('PrereqOrBuildings', blist([OPENAIR]))],
  eff=[('CommerceChanges', commerce(8, 0, 12)), ('CommerceModifiers', commerce(0, 0, 20)), ('iHappiness', 3),
       ('GlobalBuildingExtraCommerces', gbec([(OPENAIR, (1, 0, 1))]))],
  gp=(ARTIST, 3), props=[('TOURISM', 4)], flav=[('CULTURE', 5), ('GOLD', 3)], nuke=False,
  summary='+8 gold, +12 culture, +20 percent culture, +3 happiness, every Open-Air Museum +1 gold and +1 culture, '
          'Great Artist points, tourism 4; needs pop 8 and an Open-Air Museum',
  pedia="Artur Hazelius, a teacher and folklorist, saw on his travels how the folk culture of Sweden was wearing "
        "away under industry and emigration. He founded a museum of everyday objects in Stockholm and then went "
        "further: he bought about 150 houses from all over the country, and one from Norway, had them taken "
        "apart, shipped piece by piece and rebuilt on the hill that dominates the island of Djurgarden. Skansen "
        "opened on 11 October 1891, the oldest open-air museum and zoo in Sweden. On some 30 hectares it shows "
        "Swedish life from the sixteenth-century farmhouses of Alvros to a manor house of 1680 and a "
        "nineteenth-century town where tanners, shoemakers, silversmiths, bakers and glass-blowers in "
        "traditional dress work at their trades. It became the model for open-air museums across northern "
        "Europe.",
  strategy="The first great open-air museum brings culture, a bonus to culture, gold, contentment, tourism and "
           "Great Artists, and every Open-Air Museum you own earns more. It needs an Open-Air Museum in the city.",
  icon='A tall red-painted wooden bell tower among birches on a hilltop above water, the spires of a city across the '
       'bay. Falu red, birch green and lake blue.',
  splash='The hill of Skansen above Stockholm on a summer evening in the 1890s: red-painted log farmhouses, a wooden '
         'bell tower and a windmill stand among birches, women in folk costume carry baskets along a gravel path, a '
         'glass-blower works at an open door, and below the hill the water and church spires of the city shine. '
         'Falu red, birch green, gold and lake blue.')

B(key='HZ_WARSAW_OLD_TOWN_RECONSTRUCTION', kind='WW', name='Warsaw Old Town Reconstruction', tech=MP,
  adv='ADVISOR_CULTURE', sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 10), ('PrereqOrBuildings', blist([ARCHIVE, DATA]))],
  eff=[('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(4, 4, 10)), ('iHappiness', 4),
       ('GlobalBuildingExtraCommerces', gbec([(WORKSHOP, (0, 0, 2))]))],
  gp=(ENGINEER, 3), props=[('TOURISM', 3)], flav=[('CULTURE', 5), ('PRODUCTION', 3)], nuke=True,
  summary='+6 production, +4 gold, +4 research, +10 culture, +4 happiness, every Restoration Workshop +2 culture, '
          'Great Engineer points, tourism 3; needs pop 10 and a Building Archive (or Heritage Data Centre)',
  pedia="The Old Town of Warsaw grew from the thirteenth century around the castle of the dukes of Mazovia. After "
        "the Warsaw Uprising of August to October 1944, what was left of it was systematically blown up by the "
        "German army. A reconstruction office created for the purpose prepared the work from 1945 to 1947 and "
        "carried most of it out from 1947 to 1951; the rebuilt Old Town was inaugurated on 22 July 1953. As many "
        "original bricks as possible were reused, and the essential sources were the drawings made by "
        "architecture students before the war and the views of the city that Bernardo Bellotto had painted "
        "for the king between 1770 and 1780, returned from Russia in 1921. It was the first attempt in the world "
        "to resurrect a whole historic city centre, and in 1980 it was inscribed on the World Heritage list.",
  strategy="A historic centre rebuilt from drawings and paintings brings culture, production, contentment and Great "
           "Engineers, and every Restoration Workshop you own earns more. It needs a Building Archive in the city.",
  icon='A row of tall colourful burgher houses around a market square, scaffolding on one facade and a small bronze '
       'fountain at the centre. Ochre, terracotta, cream and green.',
  splash='The Old Town Market Square of Warsaw in the early 1950s: scaffolding still stands against half-finished '
         'tall burgher houses painted in ochre, rose and green, masons lay salvaged bricks, an architect compares a '
         'facade with an old painted view of the square held up on a board, and the castle tower rises behind. '
         'Ochre, brick red, rose and pale blue.')

# ------------------------------------------------------------------ Digital Heritage (Information, cost_col 90)
B(key='HZ_HERITAGE_AGENCY', kind='REG', name='Heritage Agency', tech=DH, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(2, 0, 5)), ('CommerceModifiers', commerce(0, 0, 15))],
  props=[], flav=[('CULTURE', 5), ('GOLD', 1)],
  summary='+2 gold, +5 culture, +15 percent culture; replaces the Monuments Office',
  pedia="In the late twentieth century the separate offices for listing, recording and repairing monuments were "
        "joined into national heritage agencies. In England the royal commission that had inventoried monuments "
        "since 1908 was merged on 1 April 1999 into the national heritage body. In France the classification "
        "of a monument now follows the heritage code and takes fifteen to eighteen months. An agency of this kind "
        "holds the lists, the money and the right to be heard, and so decides more about the old fabric of a "
        "country than any single owner.",
  strategy="A national agency with grants, lists and a voice in planning adds culture, a strong bonus to culture and "
           "some gold. It replaces the Monuments Office.",
  icon='A modern office building with a classical portico preserved in its front, a planning map on an easel '
       'before it. Glass blue, white stone and green.',
  splash=None)

B(key='HZ_HERITAGE_DATA_CENTRE', kind='REG', name='Heritage Data Centre', tech=DH, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), gates=[('bPrereqPower', 1)],
  eff=[('CommerceChanges', commerce(0, 5, 3))],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 4), ('CULTURE', 3)],
  summary='+5 research, +3 culture, education 3; needs power; replaces the Building Archive',
  pedia="A laser scanner records a building as millions of measured points, and photogrammetry builds the same kind "
        "of model from overlapping photographs. In 1998-99 a team of thirty from two universities scanned the "
        "sculptures of Michelangelo in Florence; the data for the David alone, two billion polygons and 7,000 "
        "colour images, filled sixty gigabytes. Later projects scanned whole cathedrals, and archaeologists map "
        "wrecks in three dimensions that can be explored in virtual reality. A heritage data centre stores these "
        "point clouds and models, keeps them readable as formats change, and gives them to scholars, restorers "
        "and, if a monument is lost, to those who must rebuild it.",
  strategy="A centre that keeps the point clouds and models of every monument adds research, culture and education. "
           "It replaces the Building Archive; two of them are needed for the Monuments Commission.",
  icon='A server rack beside a large screen showing a cathedral facade as a cloud of coloured points. Dark grey, '
       'cyan and amber.',
  splash=None)

B(key='HZ_REPLICA_GALLERY', kind='REG', name='Replica Gallery', tech=DH, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(3, 0, 4)), ('iHappiness', 1)],
  props=[('TOURISM', 3)], flav=[('CULTURE', 4), ('GOLD', 3)],
  summary='+3 gold, +4 culture, +1 happiness, tourism 3',
  pedia="Some places are too fragile to be visited. The painted cave of Lascaux, about 19,000 years old, was closed "
        "to the public in 1963 because its paintings were deteriorating. From 1983 an exact copy of its two main "
        "halls, painted with the same kinds of pigment, iron oxide, charcoal and ochre, received visitors about "
        "200 metres away; from 2012 five exact reproductions of other parts travelled abroad; and in December "
        "2016 a complete replica opened 400 metres from the cave in a centre built with digital technology "
        "throughout. A replica gallery lets the public see, and sometimes touch, what the original can no longer "
        "bear.",
  strategy="A gallery of exact copies of fragile works brings culture, gold, contentment and tourism.",
  icon='A cave wall painted with red and black aurochs and horses, lit by soft lamps, a visitor\'s silhouette in '
       'front. Ochre, charcoal black and warm light.',
  splash=None)

B(key='HZ_UNDERWATER_HERITAGE_STATION', kind='REG', name='Underwater Heritage Station', tech=DH,
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 1), gates=[('bWater', 1)],
  eff=[('CommerceChanges', commerce(0, 3, 4))],
  props=[('TOURISM', 2)], flav=[('CULTURE', 3), ('SCIENCE', 3)],
  summary='+3 research, +4 culture, tourism 2; coastal cities only',
  pedia="The sea keeps what it swallows. The Swedish warship Vasa sank in 1628 after sailing about 1,300 metres "
        "on her maiden voyage; she was found again in the 1950s and raised almost whole in 1961, "
        "after 333 years on the sea bed, and over 45 million people have visited her since. A convention "
        "adopted on 2 November 2001 protects all traces of human existence that have lain under water for at "
        "least a hundred years, forbids their commercial exploitation and makes preservation in place the first "
        "option. An underwater heritage station surveys and maps wrecks and drowned settlements, watches over "
        "them and raises only what cannot be saved where it lies.",
  strategy="A station that surveys and guards wrecks and drowned sites adds culture, research and tourism. It can "
           "only be built on the coast.",
  icon='A diver with a lamp measuring the timbers of an old wooden wreck on the sea floor with a grid frame. Sea '
       'blue, timber brown and lamp yellow.',
  splash=None)

B(key='HZ_CAPSTONE_MEND', kind='NW', name='Monuments Commission', tech=DH, adv='ADVISOR_CULTURE',
  sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([(WORKSHOP, 2), (DATA, 2)])), ('bForceNoPrereqScaling', 1)],
  # capstone pass (DECISIONS_R14 23 / 25): investment counting copies = 4210 + 2 x 1685 + 2 x 2105 = 11790,
  # bar 1.5 x 3.49 x 11.790 = 61.7; per-copy rewards tripled
  eff=[('GlobalBuildingExtraCommerces', gbec([(OFFICE, (0, 0, 3)), (AGENCY, (0, 0, 3)), (OPENAIR, (0, 0, 3)),
                                               (GUARD, (0, 0, 3)), (DATA, (0, 3))]))],
  gp=(ARTIST, 1), props=[], flav=[('CULTURE', 5), ('SCIENCE', 2)],
  summary='capstone: every Monuments Office, Heritage Agency, Open-Air Museum and Antiquities Guard Post +3 '
          'culture, every Heritage Data Centre +3 research; Great Artist points; needs 2 '
          'Restoration Workshops and 2 Heritage Data Centres (not scaled by map size)',
  pedia="A nation's monuments are guarded by a commission that keeps the inventory and decides what is protected. "
        "France established its commission for historic monuments on 29 September 1837: seven volunteers who "
        "inventoried and classified buildings and published their first list in 1840. In 1908 Britain founded "
        "royal commissions for Scotland, Wales and England with a warrant to make an inventory of the ancient "
        "and historical monuments, and they compiled their inventories county by county. "
        "Such a commission joins the inspectors, the archives and the restorers of a country into one record "
        "and one judgement of what must be kept.",
  strategy="The national commission for monuments brings Great Artists and makes every monuments office, heritage "
           "agency, open-air museum, guard post and data centre you own more valuable. It needs two "
           "Restoration Workshops and two Heritage Data Centres in your empire.",
  icon='A plaster model of a Gothic cathedral under a tall glass case on a carved wooden plinth, in a panelled room. '
       'Dark wood, plaster white and stone grey.',
  splash='A meeting room in an old palace in the nineteenth century: commissioners in dark coats bend over a long '
         'table covered with drawings of churches and castles, a register lies open at a page of numbered entries, '
         'plaster models of a cathedral and a city gate stand on a side table, and a tall window shows a Gothic '
         'tower outside. Dark wood, parchment, stone grey and window light.')

# ------------------------------------------------------------------ Off-World Heritage (Stellar, cost_col 127)
B(key='HZ_LANDING_SITE_RESERVE', kind='REG', name='Landing Site Reserve', tech=OW, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[], cats=SPACE,
  eff=[('CommerceChanges', commerce(10, 10, 30)), ('CommerceModifiers', commerce(0, 0, 3)), ('iHappiness', 2)],
  props=[], flav=[('CULTURE', 5), ('SCIENCE', 2)],
  summary='+10 gold, +10 research, +30 culture, +3 percent culture, +2 happiness; space cities only',
  pedia="About a hundred objects and two sets of footprints have lain at Tranquility Base since July 1969, and the "
        "accords signed by eight space agencies on 13 October 2020 pledged to preserve such landing sites, "
        "artefacts and spacecraft. A landing site reserve puts the first traces of people on another world "
        "under a no-go rule like the 75-metre distance asked of visitors to the Apollo sites, records them, and "
        "lets the settlers of a space city see them from a respectful distance.",
  strategy="A reserve that guards the first landing sites and tracks brings culture, research, gold and contentment "
           "to a space city.",
  icon='A ring of slender marker posts around an old lander base and a trail of bootprints in grey dust. Grey, '
       'silver and gold foil.',
  splash=None)

# ---------------------------------------------------------------- plan rows changed (shown by the coverage check)
PLAN_CHANGES = {}

if __name__ == '__main__':
    report(sys.modules[__name__])
