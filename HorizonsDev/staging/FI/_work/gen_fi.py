# -*- coding: ascii -*-
"""Generator of batch FI (round 17 "Mosaic", infill I, Industrial era): buildings and wonders for the 24 thin
technologies of the plan rows `batch` = FI in content\\r17\\research\\thin_techs_r17.tsv (columns 81-99).

    python -B gen_fi.py

ONE table (SPEC, below) holds every name, number and text. It writes (writer emit_r17.py, same folder)
  Modules\\Horizons\\Horizons_FI_CIV4BuildingInfos.xml, Modules\\Horizons\\Horizons_FI_CIV4ArtDefines_Building.xml,
  XML\\GameText\\Modules\\Horizons\\Horizons_FI_CIV4GameText.xml, _work\\art_FI.tsv
Prices from content\\r17\\tools\\cost_r17.py at every run. Edit here and re-run; never hand-edit the generated files.
notes_FI.md is by hand (the list, neighbours, values, sources, doubts). Sources of every fact: notes_FI.md and src\\.
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from emit_r17 import *  # noqa: F401,F403  (helpers only)
import emit_r17 as X

BATCH, TITLE = 'FI', 'Industrial'
WP = 'https://en.wikipedia.org/wiki/'
SPEC = []


def B(**k):
    k.setdefault('kind', 'ORD')
    k.setdefault('gates', [])
    k.setdefault('props', [])
    SPEC.append(k)


HILLS = ['TERRAIN_HILL', 'TERRAIN_PEAK']

# ------------------------------------------------------------------ Industrial Lifestyle (81)
B(key='HZ_SAVINGS_BANK', name='Savings Bank', tech='TECH_INDUSTRIAL_LIFESTYLE', adv='ADVISOR_ECONOMY',
  eff=[('CommerceChanges', commerce(3)), ('CommerceModifiers', commerce(10)), ('iHappiness', 1)],
  flav=[('GOLD', 4), ('GROWTH', 1)],
  summary='+3 gold, +10 percent gold, +1 happiness',
  anchor='Ruthwell Parish Savings Bank (Henry Duncan, 1810)',
  sources=[WP + 'Savings_bank', WP + 'Henry_Duncan_(minister)'],
  pedia="Savings banks grew out of the Enlightenment: places where wage earners, servants and small farmers could lay "
        "by a few coins at a time, earn interest on them and so meet sickness, old age or a hard winter without "
        "the parish. Landmark banks opened at Gottingen in 1801, the first run by a town, and at Boston in 1816, "
        "Paris in 1818 and Vienna in 1819. In 1810 Henry Duncan, the Church of Scotland minister of Ruthwell in "
        "Dumfriesshire, founded the Ruthwell Parish Savings Bank, often called the first in Britain. His own bank "
        "was not a great success, but Duncan worked without rest for the cause and used his influence to win the "
        "first act of parliament passed to encourage such banks. From 1861 the Post Office Savings Bank took "
        "small deposits at post offices across Britain as well.",
  strategy="A bank for small savers turns the wages of the city into a steady flow of gold and a little more "
           "contentment.",
  icon='A small sandstone bank front with a heavy panelled door, a brass plate and a tin money box on the step. '
       'Sandstone, brass and dark green.')

# ------------------------------------------------------------------ Deputization (82)
B(key='HZ_MOUNTED_POLICE_POST', name='Mounted Police Post', tech='TECH_DEPUTIZATION', adv='ADVISOR_MILITARY',
  eff=[('CommerceChanges', commerce(-2)),
       ('UnitCombatFreeExperiences', ucombat_xp([('UNITCOMBAT_MOUNTED', 3), ('UNITCOMBAT_LAW_ENFORCEMENT', 3)]))],
  props=[('CRIME', -2)], flav=[('MILITARY', 2), ('GROWTH', 2)],
  summary='crime -2, +3 experience for mounted and law-enforcement units built here, -2 gold',
  anchor='North-West Mounted Police posts (Canada, from 1874)',
  sources=[WP + 'North-West_Mounted_Police'],
  pedia="In May 1873 the Parliament of Canada passed the Mounted Police Act to keep order in the North-West "
        "Territories, the plains that had passed from the Hudson's Bay Company to Canada in 1870. Whisky traders "
        "from the United States were selling alcohol across the border, fuelling violence, and in June 1873 about "
        "thirty Assiniboine were killed in the Cypress Hills Massacre. In 1874 the North-West Mounted Police rode "
        "out onto the plains in what became known as the March West. Over the next few years they built a wide "
        "network of forts, posts and patrols and extended Canadian law across the region. A post was the "
        "smallest link in that chain: a few constables and their horses, far from any town, who rode out to "
        "settle disputes, arrest traders and carry the law to the scattered farms and camps around them.",
  strategy="A post of mounted constables keeps the countryside safe and trains riders and lawmen for the city.",
  icon='A small log police post with a flagpole and a hitching rail, a horse in red saddle cloth tied outside. '
       'Log brown, scarlet and prairie gold.')

# ------------------------------------------------------------------ Military Science (82)
B(key='HZ_SCHOOL_OF_MUSKETRY', name='School of Musketry', tech='TECH_MILITARY_SCIENCE', adv='ADVISOR_MILITARY',
  eff=[('YieldChanges', yields(0, 1)), ('UnitCombatFreeExperiences', ucombat_xp([('UNITCOMBAT_GUN', 4)])),
       ('UnitCombatProdModifiers', ucombat_prod([('UNITCOMBAT_GUN', 20)])),
       ('SpecialistCounts', specialists([('SPECIALIST_MILITARY_INSTRUCTOR', 1)]))],
  props=[('EDUCATION', 5)], flav=[('MILITARY', 4)],
  summary='+4 experience and +20 percent production for gunpowder infantry, +1 production (range workshop), 1 '
          'Military Instructor slot, education 5',
  anchor='School of Musketry, Hythe (1853), now the Small Arms School Corps',
  sources=[WP + 'Small_Arms_School_Corps'],
  pedia="In 1849 Claude-Etienne Minie produced a rifle that was still loaded from the muzzle but had a rifled "
        "bore, an expanding bullet that was accurate out to 600 yards and reloaded far faster, and percussion "
        "ignition. Soldiers drilled to fire volleys from smoothbore muskets now had to learn to aim. In March "
        "1853 the British Army estimates set aside 1,000 pounds for Lord Hardinge to form an establishment for "
        "the instruction of the Army in rifle and target practice, and in June 1853 Colonel Hay arrived at "
        "Hythe in Kent with a small staff of officers. The Army List of 1854 calls it the School of Musketry. In "
        "September 1855 a corps of two hundred instructors was added, to be sent out to depots and regiments "
        "once they had learned the work. Muskets were already being withdrawn, but the name stuck; the corps "
        "lives on as the Small Arms School Corps.",
  strategy="A school of rifle shooting gives the riflemen trained in the city a head start in experience.",
  icon='A row of round white targets on a grassy range by the sea, a rifle lying on a firing mound in front. '
       'Grass green, target white and sea grey.')

# ------------------------------------------------------------------ Emancipation (83)
B(key='HZ_FREEDMENS_SCHOOL', name="Freedmen's School", tech='TECH_EMANCIPATION', adv='ADVISOR_GROWTH',
  eff=[('CommerceChanges', commerce(0, 1, 1)), ('iHappiness', 1)],
  props=[('EDUCATION', 5)], flav=[('GROWTH', 3), ('SCIENCE', 2)],
  summary='+1 research, +1 culture, +1 happiness, education 5',
  anchor="Freedmen's Bureau schools (United States, 1865-1872)",
  sources=[WP + "Freedmen's_Bureau"],
  pedia="Before the American Civil War no Southern state had a system of universal public schooling, and most "
        "forbade both enslaved and free black people to be taught at all. Freedmen had a strong desire to learn "
        "to read and write; some had started schools in the refugee camps before any government acted. The "
        "Freedmen's Bureau, established on 3 March 1865 under General Oliver Otis Howard, made education its "
        "most widely recognised work: it provided transport, room and board for teachers, and with northern aid "
        "and missionary societies it opened schools across the South, spending five million dollars on them. By "
        "the end of 1865 more than 90,000 former slaves were enrolled. Teachers were attacked by the Ku Klux "
        "Klan and other terrorist groups, yet the work went on, and its normal schools and colleges, such as the "
        "Hampton Institute of 1868, trained the teachers of the next generation.",
  strategy="A school for the newly free spreads learning, a little culture and hope through the city.",
  icon='A plain white clapboard schoolhouse with a small bell tower, slates and primers on its steps. White '
       'clapboard, slate grey and warm brown.')

# ------------------------------------------------------------------ Steampunk (83)
B(key='HZ_STEAM_HAMMER_FORGE', name='Steam Hammer Forge', tech='TECH_STEAMPUNK', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 4)), ('YieldModifiers', yields(0, 10)),
       ('DomainProductionModifiers', domain_prod([('DOMAIN_SEA', 10)]))],
  props=[('AIR_POLLUTION', 2)], flav=[('PRODUCTION', 4)],
  summary='+4 production, +10 percent production, +10 percent sea unit production (shafts and cranks), air '
          'pollution 2',
  anchor='Nasmyth and Bourdon steam hammers (Le Creusot 1840, Patricroft 1842)',
  sources=[WP + 'Steam_hammer'],
  pedia="James Watt described a steam hammer in his patent of 28 April 1784, but none was built until the "
        "forgings of the railway age grew too large for the old tilt hammers. In 1839 the Scottish engineer "
        "James Nasmyth and the Frenchman Francois Bourdon reinvented it independently, both wanting to forge the "
        "shafts and cranks of ever larger steam engines; Nasmyth's sketch of 24 November 1839 was drawn for the "
        "paddle shaft of Brunel's Great Britain. In 1840 Bourdon built the first steam hammer in the world at "
        "the Schneider works at Le Creusot, and after returning from France in 1842 Nasmyth built his own "
        "at his Patricroft foundry near Manchester. The two men quarrelled over who had "
        "invented it, but the forge with a steam hammer, hissing and thundering over white-hot iron, became an "
        "emblem of the age of steam.",
  strategy="A forge with a great steam hammer shapes the heaviest iron and adds much production, at a cost in "
           "smoke.",
  icon='A tall black steam hammer frame over an anvil, a glowing orange ingot beneath the falling ram. Iron black, '
       'glowing orange and steam white.')

B(key='HZ_GREAT_EASTERN', name='Great Eastern', tech='TECH_STEAMPUNK', kind='WW', adv='ADVISOR_ECONOMY',
  gates=[('bWater', 1), ('iMinAreaSize', 10)],
  eff=[('iTradeRoutes', 2), ('CommerceChanges', commerce(6, 3)),
       ('DomainProductionModifiers', domain_prod([('DOMAIN_SEA', 25)]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 6)], flav=[('GOLD', 6), ('PRODUCTION', 3)],
  summary='Brunel\'s "floating city": +2 trade routes, gold 6, research 3, +25 percent sea unit production, Great '
          'Engineer 2, visitors; coastal',
  anchor='SS Great Eastern (launched 1858; laid the first lasting Atlantic cable 1866)', place='London, England',
  sources=[WP + 'SS_Great_Eastern'],
  pedia="On 25 March 1852 Isambard Kingdom Brunel sketched a steamship in his diary and wrote beneath it: Say 600 "
        "ft x 65 ft x 30 ft. Built by John Scott Russell and Company, the iron Great Eastern was by far the "
        "largest ship ever built when she was launched in 1858: 692 feet long, a length not surpassed until "
        "1899, with paddle wheels, a screw and sails, and room for 4,000 passengers bound for Australia without "
        "taking on coal. The papers called her a floating city. Brunel, who knew her as the Great Babe, died in "
        "1859, days after her first sea trials, on which a steam explosion blew off a funnel. She never paid as a "
        "liner, but in 1866 she laid the first lasting transatlantic telegraph cable. She ended as a floating music "
        "hall and advertising hoarding in Liverpool, and breaking her up on the Mersey from 1889 took a year and a "
        "half.",
  strategy="The giant iron steamship of the Victorian age brings trade routes, gold, research, faster shipbuilding, "
           "Great Engineer points and curious visitors to a coastal city.",
  icon='A huge black iron steamship with five funnels, six masts and great side paddle boxes.',
  splash='A colossal black-hulled iron steamship with five funnels, six masts and huge paddle boxes lies on the '
         'slipway beside a grey river, dwarfing the crowds, cranes and warehouses around her; smoke drifts over '
         'the docks and a top-hatted engineer watches from a pile of chains.',
  palette='Iron black, river grey, brick red and coal smoke; vast, Victorian.')

# ------------------------------------------------------------------ Thermodynamics (83)
B(key='HZ_STEAM_USERS_ASSOCIATION', name="Steam Users' Association", tech='TECH_THERMODYNAMICS', kind='NW',
  adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 3)), ('YieldModifiers', yields(0, 10)), ('CommerceChanges', commerce(0, 3)),
       ('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 2)]))],
  gp=('UNIT_GREAT_ENGINEER', 2), once=[('FLAMMABILITY', -20)], flav=[('PRODUCTION', 5), ('SCIENCE', 2)],
  summary='boiler inspection and fuel economy: +3 production, +10 percent production, research 3, 2 Engineer '
          'slots, Great Engineer 2, flammability -20 (once)',
  anchor="Manchester Steam Users' Association (1855)", place='Manchester, England',
  sources=[WP + "Manchester_Steam_Users'_Association", WP + 'Boiler_explosion'],
  pedia="By the 1840s thousands of high-pressure boilers were at work in Britain, many of them poorly built and "
        "badly kept, and a boiler could burst without warning and hurl its debris into the streets and fields "
        "around. In the 1860s nearly 500 explosions were recorded, killing more than 700 people. In 1854 "
        "engineers and mill owners, among them William Fairbairn and Joseph Whitworth, met in Manchester, and in "
        "1855 they founded the Association for the Prevention of Steam Boiler Explosions and for Effecting "
        "Economy in the Raising and Use of Steam, later known as the Manchester Steam Users' Association. Its "
        "members paid for periodical inspection by an experienced engineer, which gave security against "
        "explosions and also saved fuel, for the inspector was to know the principle on which perfect "
        "combustion depends. Fairbairn also helped found the first insurance company for such losses, and "
        "regular inspection later became a duty of law.",
  strategy="A national body of boiler inspectors makes the city's engines safer and more efficient: production, "
           "research, Engineers and Great Engineer points.",
  icon='A riveted steam boiler with a large pressure gauge and an inspector\'s brass plate on its front.',
  splash='Inside a soot-dark Victorian mill engine house, an inspector in a bowler hat holds a lamp to the open '
         'manhole of a huge riveted boiler while firemen stand by the furnace doors; pressure gauges, pipes and a '
         'notebook of readings on a wooden desk.',
  palette='Boiler green, brass, soot black and lamplight; careful, industrial.')

# ------------------------------------------------------------------ Balloon Warfare (84)
B(key='HZ_BALLOON_FACTORY', name='Balloon Factory', tech='TECH_BALLOON_WARFARE', adv='ADVISOR_MILITARY',
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(0, 2)),
       ('DomainFreeExperiences', domain_xp([('DOMAIN_AIR', 4)])),
       ('DomainProductionModifiers', domain_prod([('DOMAIN_AIR', 15)]))],
  flav=[('MILITARY', 3), ('PRODUCTION', 2)],
  summary='+3 production, +2 research, +4 experience and +15 percent production for air units',
  anchor='Army Balloon Factory, Farnborough (1905); Union Army Balloon Corps (1861-1863)',
  sources=[WP + 'Royal_Aircraft_Establishment', WP + 'Union_Army_Balloon_Corps'],
  pedia="The first army balloons were filled at a town's gas works and towed, already inflated, to the field. "
        "In June 1861 the aeronaut Thaddeus Lowe went up in a tethered balloon above the Columbian Armory in "
        "Washington and telegraphed a message to President Lincoln from the air; as chief aeronaut of the Union Army Balloon Corps, which flew seven "
        "specially built balloons from October 1861 until the summer of 1863, he saw that portable hydrogen "
        "generators were needed to fill them where the armies stood. Britain came to build its balloons in a "
        "factory of its own. Between 1905 and 1906 the Army Balloon Factory moved from Aldershot to Farnborough "
        "Common to have room to inflate an airship, and it also tried war kites and aeroplanes; in October 1908 "
        "Samuel Cody made the first aeroplane flight in the United Kingdom there. In 1912 it became the Royal "
        "Aircraft Factory.",
  strategy="A factory of balloons and airships adds production and research and trains better air crews.",
  icon='A big grey balloon shed with an open door, a half-inflated cigar-shaped airship emerging on its ropes. '
       'Shed grey, silk cream and rope brown.')

# ------------------------------------------------------------------ Steam Dredging (84)
B(key='HZ_HARBOUR_TRUST', name='Harbour Trust', tech='TECH_HZ_STEAM_DREDGING', adv='ADVISOR_ECONOMY',
  gates=[('bWater', 1)],
  eff=[('iTradeRoutes', 1), ('iTradeRouteModifier', 10), ('CommerceChanges', commerce(2)),
       ('YieldChanges', yields(0, 1))],
  flav=[('GOLD', 3), ('PRODUCTION', 1)],
  summary='+1 trade route, +10 percent trade route yield, +2 gold, +1 production; coastal',
  anchor='Mersey Docks and Harbour Board (1857)',
  sources=[WP + 'Mersey_Docks_and_Harbour_Company', WP + 'Dredging'],
  pedia="In 1709 Liverpool was authorised to build the Old Dock, the first commercial wet dock in the world, and "
        "the town corporation became trustee of the docks. As steamships grew, the port needed a body that "
        "could borrow, build and dredge on a far larger scale. The Mersey Docks and Harbour Act of 1857 created "
        "the Mersey Docks and Harbour Board, which in 1858 took over the docks of Liverpool from the old "
        "trustees and the insolvent docks of Birkenhead across the river. Unlike the old dock committee, the new "
        "board was controlled by the people who used the docks rather than by local politicians. Trusts of this "
        "kind paid for capital dredging, which deepens a harbour or cuts a new berth so that larger ships can "
        "come in, and for the maintenance dredging that keeps the silt from coming back.",
  strategy="A trust that runs and deepens the harbour brings more and richer trade and some production to a "
           "coastal city.",
  icon='A stately harbour office with a clock tower above a quay, a dredger with a bucket ladder moored in front. '
       'Portland stone, harbour blue and rust red.')

# ------------------------------------------------------------------ Firefighting (85)
B(key='HZ_SALVAGE_CORPS_STATION', name='Salvage Corps Station', tech='TECH_FIREFIGHTING', adv='ADVISOR_GROWTH',
  eff=[('CommerceChanges', commerce(2)), ('iHappiness', 1)],
  once=[('FLAMMABILITY', -30)], flav=[('GROWTH', 2), ('GOLD', 2)],
  summary='+2 gold, +1 happiness, flammability -30 (once)',
  anchor='Liverpool Salvage Corps (1842), London Salvage Corps (1865-1866)',
  sources=[WP + 'London_Salvage_Corps'],
  pedia="Fire brigades put fires out; salvage corps saved what the fire and the water had not yet ruined. The "
        "Liverpool Salvage Corps was formed in 1842 to reduce the loss and damage caused by fires and by "
        "fire-fighting itself, and to salvage both buildings and goods. In London the insurance offices had run "
        "the London Fire Engine Establishment since 1833 under James Braidwood, who did salvage work as part of "
        "his duties. After Braidwood was killed at the great Tooley Street fire in 1861, a public Metropolitan "
        "Fire Brigade was created under Captain Eyre Massey Shaw, but the act of 1865 let its board refuse "
        "responsibility for salvage. So the fire offices formed the London Salvage Corps in 1865, and it began work early "
        "in 1866: its men covered goods with tarpaulins and kept the water from collecting on the lower "
        "floors. It was disbanded in the 1980s.",
  strategy="A salvage corps paid by the fire insurers lowers the risk of fire, adds a little gold and keeps the "
           "citizens calmer.",
  icon='A red horse-drawn salvage van loaded with rolled tarpaulins outside a brick station with a big arched '
       'door. Fire red, canvas tan and brick.')

# ------------------------------------------------------------------ Vulcanization (85)
B(key='HZ_TYRE_WORKS', name='Tyre Works', tech='TECH_HZ_VULCANIZATION', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 3)), ('YieldModifiers', yields(0, 10)), ('CommerceChanges', commerce(1)),
       ('UnitCombatProdModifiers', ucombat_prod([('UNITCOMBAT_WHEELED', 15)])),
       ('BonusYieldModifiers', bonus_yield_mod([('BONUS_RUBBER', (0, 10))]))],  # r17-rev3: rubber trades at Chemistry (71)
  props=[('AIR_POLLUTION', 1)], flav=[('PRODUCTION', 3), ('GOLD', 1)],
  summary='+3 production, +10 percent production (+10 percent more with Rubber), +15 percent production for wheeled '
          'units, +1 gold, air pollution 1',
  anchor='pneumatic tyres of R. W. Thomson (1845) and J. B. Dunlop (Belfast, 1888)',
  sources=[WP + 'Tire'],
  pedia="Vulcanized rubber made a tyre that stayed elastic in heat and cold. In 1845 the Scottish inventor Robert "
        "William Thomson lodged the first patent for what looks like a standard pneumatic tyre, and in 1867 he "
        "patented solid but flexible India-rubber tyres for the road steamers of his day, whose rigid wheels "
        "had broken the roads; a set for the Indian road train service cost 241 pounds. The first successful "
        "pneumatic tyre was made in 1888 on May Street in Belfast by the veterinary surgeon John Boyd Dunlop, to "
        "spare his ten-year-old son the jolting of his tricycle. A cyclist won the first races on the new tyres "
        "in 1889, and in 1895 pneumatic tyres were fitted to a racing car in France. Dunlop's patent fell in 1892 "
        "because of Thomson's forgotten prior art, but the tyre works had arrived.",
  strategy="A works making tyres from vulcanized rubber adds production and a little gold, with some smoke, and more "
           "production where the city has rubber.",
  icon='A stack of black pneumatic tyres beside a steaming moulding press, one tyre rolling away. Rubber black, '
       'steel grey and steam white.')

# ------------------------------------------------------------------ Refining (85)
B(key='HZ_LUBRICATING_OIL_WORKS', name='Lubricating Oil Works', tech='TECH_REFINING', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 2)), ('YieldModifiers', yields(0, 10)), ('CommerceChanges', commerce(3))],
  props=[('WATER_POLLUTION', 1)], once=[('FLAMMABILITY', 4)], flav=[('PRODUCTION', 3), ('GOLD', 2)],
  summary='+2 production, +10 percent production, +3 gold, water pollution 1, flammability 4 (once)',
  anchor="James Young's oil works (Bathgate, 1851)",
  sources=[WP + 'James_Young_(chemist)'],
  pedia="In 1847 the Scottish chemist James Young was shown a natural petroleum seep in the Riddings colliery at "
        "Alfreton in Derbyshire. From it he distilled a light, thin oil fit for lamps and a thicker oil fit for "
        "lubricating machinery, and in 1848 he and his assistant Edward Meldrum set up a small business refining "
        "it. When the seep began to fail, Young reasoned that the oil came from the action of heat on coal, and by "
        "distilling cannel coal at a low heat he made a fluid like petroleum; his patent is dated 17 October "
        "1850. His works at Bathgate in West Lothian, completed in 1851, became the first truly commercial "
        "oil-works in the world, making naphtha and lubricating oils from local shales and coals; paraffin for "
        "lamps was not sold until 1856. Every engine and loom of the age ran smoother for such oils.",
  strategy="A works refining oils for every bearing and engine makes the city's machines run smoother: more "
           "production and some gold.",
  icon='A row of wooden barrels of dark oil beside a copper still with a curling pipe and a dripping tap. Oak '
       'brown, copper and amber oil.')

B(key='HZ_BOBRKA_OIL_MINE', name='Bobrka Oil Mine', tech='TECH_REFINING', kind='WW', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(8)), ('iHappiness', 2)],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 5)], flav=[('PRODUCTION', 4), ('GOLD', 5)],
  summary='the first oil field and refinery of Ignacy Lukasiewicz: +6 production, gold 8, +2 happiness '
          '(kerosene light), Great Engineer 2, visitors',
  anchor='Bobrka oil field (1854) and the Ulaszowice refinery (1856), Ignacy Lukasiewicz', place='Bobrka, Poland',
  sources=[WP + 'Ignacy_%C5%81ukasiewicz', WP + 'B%C3%B3brka,_Gmina_Chork%C3%B3wka'],
  pedia="Ignacy Lukasiewicz, a pharmacist at the Golden Star pharmacy in Lwow, found how to distil kerosene from "
        "the crude oil that seeped from the ground in the hills of Galicia, and in 1853 he made the first modern "
        "kerosene lamp and lit the first modern street lamp in Europe. In 1854 he and his partners opened an "
        "oil mine in the forest near Bobrka, by Krosno, with a regular output from that year; it is the oldest "
        "oil field in the world and was still worked in 2020. In 1856, at Ulaszowice near Jaslo, he opened what is "
        "counted the world's first industrial oil refinery. This liquid, he said in 1854, is the future wealth "
        "of the country and a new branch of industry which shall bear plentiful fruit. He became a benefactor "
        "of the region, founding a spa at Bobrka and churches nearby, and the old mine is a registered Historic Monument of Poland.",
  strategy="The world's oldest oil field and its first refinery bring production, gold, the comfort of lamplight, "
           "Great Engineer points and visitors.",
  icon='A wooden oil derrick over a hand-dug shaft in a forest, a glowing kerosene lamp hung on its beam.',
  splash='A clearing in a Carpathian beech forest with tall wooden derricks over hand-dug oil shafts, workers '
         'with buckets and barrels, a low wooden distillery steaming at the edge; at dusk a pharmacist lights a '
         'glass kerosene lamp on a table, its warm glow over the mud and timber.',
  palette='Forest green, timber brown, crude black and lamp gold; earnest, pioneering.')

# ------------------------------------------------------------------ Combustion (86)
B(key='HZ_GAS_ENGINE_WORKS', name='Gas Engine Works', tech='TECH_COMBUSTION', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 4)), ('YieldModifiers', yields(0, 10)), ('CommerceChanges', commerce(1, 1))],
  props=[('AIR_POLLUTION', 2)], flav=[('PRODUCTION', 4), ('GOLD', 1)],
  summary='+4 production, +10 percent production, +1 gold, +1 research, air pollution 2',
  anchor='Otto and Langen gas engines (Cologne 1864, Deutz 1869, four-stroke 1876)',
  sources=[WP + 'Nicolaus_Otto', WP + 'Otto_engine'],
  pedia="Late in 1860 Nicolaus Otto read of the gas engine Etienne Lenoir had built in Paris. On 31 March 1864 he "
        "and the sugar manufacturer's son Eugen Langen went into partnership at Cologne, and their atmospheric "
        "engine, in which an explosion of gas drove the piston up and the air pressed it down again, "
        "won the gold medal at the Paris exhibition of 1867 for beating Lenoir's engine on fuel. By 1875 the "
        "firm, moved to Deutz in 1869, made 634 engines a year, but each gave only three horsepower and needed "
        "three metres of headroom. On 9 May 1876 Otto made the engine that compressed its charge before firing "
        "it, the four-stroke cycle. Running on town gas, such engines drove the lathes, pumps and printing "
        "presses of workshops too small for a steam boiler.",
  strategy="A works building gas engines gives the city's workshops their own power: much production, some gold "
           "and smoke.",
  icon='A tall green stationary gas engine with a big flywheel and a brass oiler on a tiled floor. Engine green, '
       'brass and red tile.')

B(key='HZ_BERTHA_BENZ_DRIVE', name="Bertha Benz's Drive", tech='TECH_COMBUSTION', kind='WW', adv='ADVISOR_ECONOMY',
  eff=[('iTradeRoutes', 1), ('iTradeRouteModifier', 15), ('CommerceChanges', commerce(5, 0, 4)),
       ('iHappiness', 2)],
  gp=('UNIT_GREAT_ENGINEER', 3), props=[('TOURISM', 8)], flav=[('GOLD', 4), ('PRODUCTION', 3), ('CULTURE', 2)],
  summary='the first long-distance car journey: +1 trade route, +15 percent trade route yield, gold 5, culture 4, '
          '+2 happiness, Great Engineer 3, visitors',
  anchor='the drive from Mannheim to Pforzheim, 5 August 1888', place='Mannheim to Pforzheim, Germany',
  sources=[WP + 'Bertha_Benz', WP + 'Bertha_Benz_Memorial_Route'],
  pedia="On 3 July 1886 Karl Benz showed his Patent-Motorwagen in Mannheim, but he was a poor salesman. On 5 "
        "August 1888 his wife Bertha, 39, set off at dawn for her home town of Pforzheim with their sons Richard "
        "and Eugen, thirteen and fifteen, in the newest model, without telling her husband and without leave from "
        "the authorities. Following wagon tracks for about 106 kilometres, she bought the solvent ligroin as "
        "fuel at the town pharmacy of Wiesloch, cleared a blocked fuel line with her hat pin, used her garter to "
        "insulate a wire, and had a cobbler fit leather to the failing wooden brakes, the first brake linings. "
        "The boys pushed the car up the steep hills. She reached Pforzheim after dusk and telegraphed her "
        "husband, and she told him the car needed another gear for climbing. Since 2008 her road has been the "
        "Bertha Benz Memorial Route.",
  strategy="The drive that proved the motor car brings trade, gold, culture, happiness, Great Engineer points and "
           "visitors who follow the route.",
  icon='A three-wheeled open motor carriage with a big rear flywheel on a country road, two boys pushing.',
  splash='A three-wheeled motor carriage with spoked wheels and a high bench climbs a dusty road through vineyards '
         'and half-timbered villages, a woman in a long dark dress at the tiller, two boys pushing behind; a '
         'small-town pharmacy with a sign of a mortar in the background.',
  palette='Summer gold, vine green, carriage black and dust beige; bold, hopeful.')

# ------------------------------------------------------------------ Marxism (86)
B(key='HZ_WORKERS_EDUCATIONAL_SOCIETY', name="Workers' Educational Society", tech='TECH_MARXISM',
  adv='ADVISOR_GROWTH',
  eff=[('CommerceChanges', commerce(0, 2, 1)), ('iHappiness', 1)],
  props=[('EDUCATION', 5)], flav=[('GROWTH', 2), ('SCIENCE', 2)],
  summary='+2 research, +1 culture, +1 happiness, education 5',
  anchor="German Workers' Educational Association, London (Karl Schapper, 1840s)",
  sources=[WP + 'Karl_Schapper', WP + 'Communist_League'],
  pedia="German craftsmen who went into exile in the 1830s and 1840s carried their politics with them. In "
        "Switzerland the forestry worker and typesetter Karl Schapper helped the exiled democrat Georg Fein set up "
        "educational circles for workers; in Paris he joined the secret League of the Just, which was drawn into "
        "a failed rising in 1839. Expelled from France in 1840, Schapper went to London, where he organised the German Workers' Educational "
        "Association and worked with the Chartist leader Julian Harney to link the radicals of many countries. "
        "In the 1840s the League came under the influence of Karl Marx and Friedrich Engels; in June 1847 it "
        "became the Communist League, and Schapper saw to the printing of their Manifesto in 1848. Behind the "
        "politics lay the plain aim of such societies: reading, lectures and debate for working people after "
        "the day's work was done.",
  strategy="A society where workers read, listen to lectures and debate adds research, culture, education and "
           "contentment.",
  icon='A crowded upstairs room with benches, a speaker at a lectern and a shelf of books under a gas lamp. '
       'Warm brown, gaslight yellow and red cloth.')

B(key='HZ_DAS_KAPITAL', name='Das Kapital', tech='TECH_MARXISM', kind='WW', adv='ADVISOR_SCIENCE',
  eff=[('CommerceChanges', commerce(0, 11, 4)), ('CommerceModifiers', commerce(0, 10))],
  gp=('UNIT_GREAT_STATESMAN', 4), props=[('EDUCATION', 12)], flav=[('SCIENCE', 6), ('CULTURE', 3)],
  summary='the critique of political economy: research 11 +10 percent, culture 4, Great Statesman 4, education',
  anchor='Capital, volume I (Hamburg, 1867)', place='London and Hamburg',
  sources=[WP + 'Das_Kapital'],
  pedia="Karl Marx spent most of two decades in exile working on a critique of political economy, supported in "
        "money and ideas by Friedrich Engels, who urged him for years to finish it. In April 1867 he delivered "
        "the German manuscript of the first volume of Capital to his publisher, Otto Meissner of Hamburg, and it "
        "appeared that year. It examined the process of production of capital in great historical detail. Sales "
        "were slow, and the first edition of 1,000 copies took four years to sell; the first translation, into "
        "Russian, came in the spring of 1872. Marx did not live to finish the work: Engels edited his manuscripts "
        "into the second volume in 1885 and the third in 1894. Capital is counted among the most influential "
        "works of social science ever written, and it remains central to Marxian economics.",
  strategy="The great critique of political economy adds research and a research bonus, culture, Great Statesman "
           "points and education.",
  icon='A thick dark red book with a plain cover lying on a stack of handwritten manuscript pages.',
  splash='A cluttered nineteenth-century study in London: a bearded writer bent over a desk heaped with books, '
         'newspapers, ledgers and manuscript pages by the light of an oil lamp; a printer\'s parcel of freshly '
         'bound dark red volumes on a chair; factory chimneys smoking beyond the window.',
  palette='Book red, ink black, paper cream and lamplight; serious, crowded.')

# ------------------------------------------------------------------ Meteorology (86)
B(key='HZ_BEN_NEVIS_OBSERVATORY', name='Ben Nevis Observatory', tech='TECH_METEOROLOGY', kind='WW',
  adv='ADVISOR_SCIENCE', terrain=HILLS,
  eff=[('CommerceChanges', commerce(0, 12)), ('CommerceModifiers', commerce(0, 10)),
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 2)]))],
  gp=('UNIT_SCIENTIST', 3), props=[('EDUCATION', 8), ('TOURISM', 2)], flav=[('SCIENCE', 8)],
  summary='the weather station on the highest summit of Britain: research 12 +10 percent, 2 Scientist slots, '
          'Great Scientist 3, education, climbers; hills or peaks nearby',
  anchor='Ben Nevis summit observatory (1883-1904)', place='Ben Nevis, Scotland',
  sources=[WP + 'Ben_Nevis'],
  pedia="In the late 1870s, when high-altitude weather stations were being built around the world, the Scottish "
        "Meteorological Society proposed one on the summit of Ben Nevis, the highest mountain in the British "
        "Isles, above Fort William. In the summer of 1881 Clement Wragge climbed the mountain every day to take "
        "readings, which earned him the nickname Inclement Rag, and on 17 October 1883 a permanent observatory "
        "opened on the summit. It was staffed without a break until 1904, when it closed for lack of money. Its "
        "observers found the summit in fog almost four days in five from November to January, and their records "
        "are still used to understand Scottish mountain weather. A spare room let to climbers grew into a small "
        "hotel, and a young physicist, C. T. R. Wilson, worked there for a time and was inspired to "
        "invent the cloud chamber.",
  strategy="A weather observatory on a mountain summit adds research and a research bonus, Scientists, Great "
           "Scientist points and education; the city needs hills or peaks nearby.",
  icon='A low stone hut with a small square tower on a rocky summit above the clouds.',
  splash='A squat granite observatory with a small square tower on a bare rocky summit, rime ice on every wall, '
         'an observer in oilskins reading instruments in a wind-blown cloud; far below, glimpses of a loch and '
         'a small town through a gap in the clouds.',
  palette='Granite grey, rime white, cloud silver and a strip of loch blue; bleak, devoted.')

# ------------------------------------------------------------------ Polymerization (86)
B(key='HZ_PHENOLIC_RESIN_WORKS', name='Phenolic Resin Works', tech='TECH_POLYMERIZATION', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 3)), ('YieldModifiers', yields(0, 5)), ('PowerYieldModifiers', yields(0, 5)),
       ('CommerceChanges', commerce(2))],
  props=[('AIR_POLLUTION', 2)], once=[('FLAMMABILITY', 3)], flav=[('PRODUCTION', 3), ('GOLD', 2)],
  summary='+3 production, +5 percent production, +5 percent more with power (insulators), +2 gold, air '
          'pollution 2, flammability 3 (once)',
  anchor='Bakelite, Leo Baekeland (Yonkers, 1907)',
  sources=[WP + 'Bakelite', WP + 'Phenol_formaldehyde_resin'],
  pedia="Adolf von Baeyer reported the reaction between phenol and an aldehyde in 1872, but no one made use of it. "
        "In 1907, at Yonkers in New York, the chemist Leo Baekeland controlled the pressure and temperature of "
        "phenol and formaldehyde and obtained a hard material that could be moulded and then set by heat for "
        "good; he named it Bakelite, after himself. He filed his patent on 13 July 1907, announced the invention "
        "to the American Chemical Society on 5 February 1909, and was granted the patent in December 1909. It "
        "was the first plastic made from wholly synthetic parts and the first synthetic thermosetting plastic, "
        "and Baekeland foresaw a thousand and one uses for it. Because it resists heat and does not conduct "
        "electricity, it became insulators and the casings of radios and telephones.",
  strategy="A works pressing synthetic resin into insulators and cases adds production and gold, with smoke and "
           "some fire risk.",
  icon='A dark brown moulded telephone and a radio case on a heated steel press. Bakelite brown, steel and '
       'ivory.')

B(key='HZ_LINOLEUM_WORKS', name='Linoleum Works', tech='TECH_POLYMERIZATION', adv='ADVISOR_GROWTH',
  eff=[('YieldChanges', yields(0, 2)), ('YieldModifiers', yields(0, 5)), ('CommerceChanges', commerce(2)), ('iHealth', 1)],
  once=[('FLAMMABILITY', 3)], flav=[('PRODUCTION', 2), ('GROWTH', 2)],
  summary='+2 production, +5 percent production, +2 gold, +1 health (washable floors), flammability 3 (once)',
  anchor='Frederick Walton, linoleum (patents 1860 and 1863; Staines works 1864)',
  sources=[WP + 'Linoleum'],
  pedia="In 1855 Frederick Walton noticed the rubbery skin of solidified linseed oil on a can of oil paint and "
        "thought it might replace India rubber. Raw linseed oil hardens very slowly as it takes up oxygen, so he "
        "hastened it with lead acetate and zinc sulfate, and on 27 January 1860 he was granted a patent for the "
        "process. He soon found an easier way, hanging cotton sheets and sprinkling the oil over them from "
        "above, and mixed the hardened oil with sawdust and cork dust. His patent of 1863 covered canvas coated "
        "with oxidised oil, cork dust and resin, and in 1864 he opened a factory at Staines near London. The "
        "polymerised oil made a floor that was warm, quiet and easy to wash, and by 1877 the Scottish town of "
        "Kirkcaldy, with six makers, was the largest producer of linoleum in the world.",
  strategy="A works making linoleum from linseed oil and cork adds production and gold and keeps homes cleaner "
           "and healthier.",
  icon='A big roll of patterned linoleum unrolling across a factory floor beside sacks of cork dust. Ochre, '
       'brick red and cork brown.')

# ------------------------------------------------------------------ Barbed Wire (87)
B(key='HZ_WIRE_MILL', name='Wire Mill', tech='TECH_BARBED_WIRE', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(1, 3)), ('YieldModifiers', yields(0, 10)), ('CommerceChanges', commerce(1))],
  props=[('AIR_POLLUTION', 2)], flav=[('PRODUCTION', 4), ('GOLD', 1)],
  summary='+3 production, +10 percent production, +1 food (fenced fields), +1 gold, air pollution 2',
  anchor='Washburn and Moen wire mills and the barbed wire of Joseph Glidden (patent 1874)',
  sources=[WP + 'Barbed_wire'],
  pedia="The railways crossing the American West needed to keep livestock off their tracks, and farmers needed to "
        "keep stray cattle out of their crops, but the plains had little timber for fences. At a fair in DeKalb, "
        "Illinois, in 1873 the farmer Joseph Glidden saw a wooden strip set with metal points, and he went home "
        "and twisted two wires together with a grindstone so that they held barbs in place. After a patent fight "
        "with Jacob Haish, his wire, called The Winner, was patented on 24 November 1874. Production grew so fast "
        "that it drew Charles Francis Washburn, vice-president of Washburn and Moen, a great maker of plain wire "
        "in the East, who bought Glidden's share. Barbed wire is made of steel wire, usually galvanised, drawn "
        "through ever smaller dies in a wire mill.",
  strategy="A mill drawing steel into wire for fences and cables adds much production and a little gold, with "
           "smoke.",
  icon='Big coils of grey steel wire on wooden drums beside a drawing bench, a strand of barbed wire in front. '
       'Steel grey, zinc silver and oak.')

# ------------------------------------------------------------------ Women's Suffrage (88)
B(key='HZ_WOMENS_COLLEGE', name="Women's College", tech='TECH_WOMENS_SUFFRAGE', adv='ADVISOR_SCIENCE',
  eff=[('CommerceChanges', commerce(0, 3, 1)), ('iHappiness', 1)],
  props=[('EDUCATION', 6)], flav=[('SCIENCE', 3), ('GROWTH', 2)],
  summary='+3 research, +1 culture, +1 happiness, education 6',
  anchor='Girton College, Cambridge (1869)',
  sources=[WP + 'Girton_College,_Cambridge'],
  pedia="The early women's movement of the 1860s argued for better education for women. Emily Davies and "
        "Barbara Bodichon met through this cause, and in 1862 they formed a committee to find out whether girls "
        "could sit the Local Examinations of Oxford and Cambridge. On 16 October 1869 they opened a College for "
        "Women at Benslow House in Hitchin, a convenient distance from both Cambridge and London; money raised "
        "from 1871 bought land nearer Cambridge, and the college became Girton, the first women's college at the "
        "university. From 1873 its students sat the Tripos examinations of the university unofficially, "
        "yet only in 1948 was Girton granted full college status, which marked the official "
        "admittance of women to the University of Cambridge. Colleges like it trained a generation of women "
        "teachers, scholars and campaigners in the years when women were fighting for the vote.",
  strategy="A college for women adds research, culture, education and contentment to the city.",
  icon='A red-brick Gothic college with a gatehouse tower and tall chimneys, two women in gowns at the gate. '
       'Red brick, ivy green and academic black.')

# ------------------------------------------------------------------ Animation (91)
B(key='HZ_GERTIE_THE_DINOSAUR', name='Gertie the Dinosaur', tech='TECH_ANIMATION', kind='WW', adv='ADVISOR_CULTURE',
  eff=[('CommerceChanges', commerce(3, 0, 10)), ('iHappiness', 3)],
  gp=('UNIT_ARTIST', 3), props=[('TOURISM', 10)], flav=[('CULTURE', 7), ('GOLD', 2)],
  summary='the first animated star: culture 10, gold 3, +3 happiness, Great Artist 3, visitors',
  anchor='Gertie the Dinosaur, Winsor McCay (1914)', place='New York, United States',
  sources=[WP + 'Gertie_the_Dinosaur'],
  pedia="The cartoonist Winsor McCay, famous for his newspaper strip Little Nemo, saw the flip books his son "
        "brought home and began to draw moving pictures; his first film, of Little Nemo, appeared in 1911. "
        "Audiences suspected he had traced photographs, so for his next he chose a creature no camera could "
        "have filmed. Gertie the Dinosaur, released in 1914, was the first animated film with a dinosaur. McCay "
        "showed it in his vaudeville act, standing beside the screen and giving orders that the frisky, childlike "
        "Gertie seemed to obey. She was a character with a personality, not a trick, and the film was the first "
        "to use keyframes, registration marks, tracing paper and animation loops. When his employer cut back his "
        "stage work, McCay added a live-action opening for the cinemas. The Library of Congress has chosen it "
        "for preservation.",
  strategy="The first animated star of the screen brings culture, gold, happiness, Great Artist points and crowds "
           "of visitors.",
  icon='A cheerful long-necked dinosaur bowing beside a rocky lake, drawn in black ink lines.',
  splash='A vaudeville stage with velvet curtains: a cartoonist in a dark suit points with a whip at a huge '
         'projection screen where a friendly black-and-white line-drawn dinosaur rears up beside a lake and '
         'rocks; an amazed audience in straw boaters and feathered hats in the stalls.',
  palette='Velvet red, ink black on paper white, gilt; playful, wondrous.')

# ------------------------------------------------------------------ Expressionism (91)
B(key='HZ_WOODCUT_STUDIO', name='Woodcut Studio', tech='TECH_EXPRESSIONISM', adv='ADVISOR_CULTURE',
  eff=[('CommerceChanges', commerce(1, 0, 4)),
       ('SpecialistCounts', specialists([('SPECIALIST_ARTIST', 1)]))],
  gp=('UNIT_ARTIST', 1), props=[('TOURISM', 2)], flav=[('CULTURE', 4)],
  summary='+4 culture, +1 gold, 1 Artist slot, Great Artist points, tourism 2',
  anchor='Die Bruecke (Dresden, 1905) and its woodcuts and linocuts',
  sources=[WP + 'Die_Br%C3%BCcke'],
  pedia="In 1905 four architecture students in Dresden, Fritz Bleyl, Erich Heckel, Ernst Ludwig Kirchner and "
        "Karl Schmidt-Rottluff, founded an artists' group they called Die Bruecke, the Bridge, meant as a link "
        "to the art of the future. Turning against the academic style, they looked back to Albrecht Durer, "
        "Matthias Grunewald and Lucas Cranach and out to the avant-garde of their own day. Their programme of "
        "1906 called all young people together to wrest freedom for their lives from the older, comfortably "
        "established forces. They cut harsh, angular woodcuts in the old German manner and invented the "
        "linocut, and their passive members received a portfolio of original prints each year in return for "
        "their subscription. The group broke up around 1913, but the woodcut had become a voice of "
        "Expressionism; a museum in Berlin bears the group's name.",
  strategy="A studio of woodcut printmakers adds culture, an Artist, Great Artist points and a few visitors.",
  icon='A carved woodblock with an angular face, a roller and a fresh black-and-red print beside it. Pale wood, '
       'ink black and vermilion.')

# ------------------------------------------------------------------ Synthetic Gems (94)
B(key='HZ_JEWEL_BEARING_WORKS', name='Jewel Bearing Works', tech='TECH_HZ_SYNTHETIC_GEMS', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 2)), ('YieldModifiers', yields(0, 10)), ('CommerceChanges', commerce(3))],
  flav=[('PRODUCTION', 3), ('GOLD', 2)],
  summary='+2 production, +10 percent production, +3 gold',
  anchor='synthetic ruby jewel bearings after the Verneuil process (1902)',
  sources=[WP + 'Jewel_bearing'],
  pedia="A jewel bearing is a tiny pivot of hard stone in which a steel axle turns. Jewel bearings were invented "
        "for watches in 1704 by Nicolas Fatio de Duillier and the brothers Peter and Jacob Debaufre, who took "
        "out an English patent, and at first they were cut from natural diamond, sapphire, ruby or garnet. In "
        "1902 Auguste Verneuil found a way to make synthetic sapphire and ruby, crystalline aluminium oxide, and "
        "jewelled bearings became far cheaper; today nearly all are synthetic. They are small and light, very "
        "accurate, steady in heat and cold, and can even run without oil; sapphire running on steel has less than half the "
        "friction of brass on steel, and sapphire keeps its smoothness for decades. Their main use is in "
        "mechanical watches, but meters, compasses and other precision instruments need them too.",
  strategy="A works turning synthetic rubies into bearings for watches and instruments adds production and gold.",
  icon='A watch movement with tiny red jewels set in its brass plates, tweezers holding one ruby. Brass gold, '
       'ruby red and steel.')

# ------------------------------------------------------------------ Marginalism (96)
B(key='HZ_BRITISH_ECONOMIC_ASSOCIATION', name='British Economic Association', tech='TECH_HZ_MARGINALISM',
  kind='NW', adv='ADVISOR_ECONOMY',
  eff=[('CommerceChanges', commerce(4, 8)), ('CommerceModifiers', commerce(10, 10)),
       ('SpecialistCounts', specialists([('SPECIALIST_MERCHANT', 2)]))],
  gp=('UNIT_MERCHANT', 2), props=[('EDUCATION', 6)], flav=[('GOLD', 5), ('SCIENCE', 3)],
  summary='a learned society of economists: gold 4, research 8, +10 percent gold and research, 2 Merchant slots, '
          'Great Merchant 2, education',
  anchor='British Economic Association (London, 1890; Royal Economic Society from 1902)', place='London, England',
  sources=[WP + 'Royal_Economic_Society'],
  pedia="Between 1871 and 1874 the marginal revolution recast economics as the study of choices at the margin, "
        "and through the 1880s attitudes to the subject changed. Oxford scholars started the Economic Review in "
        "1889, and the next year the British Economic Association was inaugurated in London; its own journal, "
        "the Economic Journal, first appeared in 1891. Its founders, Herbert Foxwell, Inglis Palgrave and Edward "
        "Gonner among them, wanted the support of Alfred Marshall, professor at Cambridge, but Marshall, busy "
        "finishing his Principles of Economics, could not be brought to act, and they went ahead without him. On "
        "2 December 1902 the association was incorporated by royal charter, and it became the Royal Economic "
        "Society. Learned societies like it gave economists a common forum, a journal and a standing in public "
        "life.",
  strategy="A national society of economists adds gold and research, bonuses to both, Merchants, Great Merchant "
           "points and education.",
  icon='A thick journal with a plain grey cover open on a lectern in a panelled meeting room.',
  splash='A panelled London meeting room with a long green-baize table, bearded and moustached gentlemen in frock '
         'coats debating over charts of prices and journals, a chairman at the head with a gavel; tall windows '
         'onto a rainy street with omnibuses.',
  palette='Mahogany, baize green, paper grey and rain light; learned, earnest.')

# ------------------------------------------------------------------ Fisheries Science (97)
B(key='HZ_RESEARCH_TRAWLER_BASE', name='Research Trawler Base', tech='TECH_HZ_FISHERIES_SCIENCE',
  adv='ADVISOR_GROWTH', gates=[('bWater', 1)],
  eff=[('YieldChanges', yields(3, 1)), ('CommerceChanges', commerce(1, 3))],
  props=[('EDUCATION', 2)], flav=[('GROWTH', 3), ('SCIENCE', 2)],
  summary='+3 food, +1 production, +3 research, +1 gold, education 2; coastal',
  anchor='Johan Hjort and the research steamer Michael Sars (Bergen, from 1900); ICES (1902)',
  sources=[WP + 'Johan_Hjort'],
  pedia="Johan Hjort, a Norwegian zoologist, led the marine research institute at Bergen from 1900 to 1916, and "
        "its research steamer was the Michael Sars. He was among the founders of the International Council for the "
        "Exploration of the Sea in 1902, which brought the fishing nations of northern Europe to study the sea "
        "together. Hjort was the first to apply the statistical methods of insurance actuaries to the rise and "
        "fall of fish stocks, helped by new ways of telling the age of sampled fish, and in 1914 he published "
        "Fluctuations in the Great Fisheries of Northern Europe, a pivotal work of fisheries science. The "
        "oceanographer Sir John Murray offered to pay for a four-month cruise of the Michael Sars under Hjort's "
        "command, and their book The Depths of the Ocean of 1912 became a classic. A base for such ships, with its laboratory and its records, told a nation how many fish it "
        "could take.",
  strategy="A base for research trawlers adds food, research and a little gold to a coastal city.",
  icon='A small steam trawler with a laboratory deckhouse moored at a wooden quay, nets and sample jars ashore. '
       'Sea blue, white and rust.')

# ------------------------------------------------------------------ Statistical Mechanics (98)
B(key='HZ_PHYSICAL_CHEMISTRY_LABORATORY', name='Physical Chemistry Laboratory', tech='TECH_HZ_STATISTICAL_MECHANICS',
  adv='ADVISOR_SCIENCE',
  eff=[('CommerceChanges', commerce(0, 3)), ('YieldModifiers', yields(0, 5)), ('CommerceModifiers', commerce(0, 5))],
  gp=('UNIT_SCIENTIST', 1), props=[('EDUCATION', 3)], flav=[('SCIENCE', 3), ('PRODUCTION', 2)],
  summary='+3 research, +5 percent research, +5 percent production, Great Scientist points, education 3',
  anchor="Wilhelm Ostwald's institute of physical chemistry, Leipzig (from 1887)",
  sources=[WP + 'Wilhelm_Ostwald'],
  pedia="Physical chemistry applied the laws of heat and motion to chemical change, and Wilhelm Ostwald, with "
        "van 't Hoff, Nernst and Arrhenius, is counted among its founders. In 1887 he moved to Leipzig "
        "University as the first professor appointed for physical chemistry anywhere, and he stayed until 1906. "
        "His laboratory drew students from many countries, among them Arthur Noyes and Willis Whitney from "
        "America and Kikunae Ikeda from Japan. Ostwald received the Nobel Prize in Chemistry in 1909 for his "
        "work on catalysis, chemical equilibria and the speed of reactions. He coined the word mole around 1900, "
        "yet he long doubted that atoms were real, and was one of the last to hold out against them; Jean "
        "Perrin's experiments on Brownian motion, the jostling of small grains by unseen molecules, at last "
        "convinced him.",
  strategy="A laboratory of physical chemistry adds research, a research and production bonus, Great Scientist "
           "points and education.",
  icon='A laboratory bench with a thermostat bath, glass flasks and a galvanometer, a chalkboard of curves behind. '
       'Glass blue, brass and chalk white.')

# ------------------------------------------------------------------ Title Registration (99)
B(key='HZ_LAND_MORTGAGE_BANK', name='Land Mortgage Bank', tech='TECH_HZ_TITLE_REGISTRATION', adv='ADVISOR_ECONOMY',
  eff=[('CommerceChanges', commerce(6)), ('YieldChanges', yields(1, 1)), ('CommerceModifiers', commerce(10))],
  flav=[('GOLD', 3), ('GROWTH', 2)],
  summary='+6 gold, +10 percent gold, +1 food, +1 production (loans for land improvement)',
  anchor='Credit Foncier de France (1852) and mortgages on the Torrens register (South Australia, 1858)',
  sources=[WP + 'Torrens_title', WP + 'Cr%C3%A9dit_Foncier_de_France'],
  pedia="A loan secured on land is only as good as the title to that land. In France the Credit Foncier, begun by "
        "Louis Wolowski and Count Xavier Branicki and sanctioned by Napoleon III in 1852, set out to modernise "
        "lending on land; it lent first to communes and came to hold a monopoly on mortgages, and it lasted until "
        "2019. In South Australia the Real Property Act of 1858, brought in by Robert Richard Torrens with the help "
        "of the German lawyer Ulrich Hubbe, made the state's register conclusive evidence of who owned each parcel, "
        "with the state guaranteeing the title and paying for losses from fraud or error. Every mortgage and "
        "every discharge was entered on the register, so a lender could see at a glance what he was lending "
        "against. Banks lending on land could now finance drains, fences and buildings with far less risk.",
  strategy="A bank lending on registered land adds gold, a gold bonus and a little food and production from "
           "improved farms.",
  icon='A solid bank counter with a land deed, a survey map and a stack of coins under a brass lamp. Parchment, '
       'brass and banker green.')


# ====================================================================================== WRITE
if __name__ == '__main__':
    sys.modules.setdefault('gen_fi', sys.modules[__name__])
    sys.exit(X.main(sys.modules[__name__]))
