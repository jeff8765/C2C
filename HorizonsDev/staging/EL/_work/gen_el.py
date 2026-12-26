# -*- coding: utf-8 -*-
"""gen_el.py - single source of truth for Horizons batch EL (random events of the Renaissance, Industrial, Atomic and
Information eras on Earth).

Writes, relative to the batch folder (the parent of this _work folder):
    Modules/Horizons/Horizons_EL_CIV4EventTriggerInfos.xml
    Modules/Horizons/Horizons_EL_CIV4EventInfos.xml
    XML/GameText/Modules/Horizons/Horizons_EL_CIV4GameText.xml
    art_requests_EL.tsv

Derived from staging/EV/_work/gen_ev.py (round 1).  Everything is declared in the DATA section; the emitters keep the
order of C2C_CIV4EventSchema.xml and the self-checks at the end enforce the batch rules (see notes_EL.md).
Run:  python gen_el.py [--table]
"""
import os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'

TRIGGERS = []
ERA_TITLES = collections.OrderedDict([
    ('R', 'Renaissance (TECH_RENAISSANCE_LIFESTYLE x50 .. TECH_INDUSTRIAL_LIFESTYLE x61)'),
    ('I', 'Industrial (TECH_INDUSTRIAL_LIFESTYLE x61 .. TECH_ATOMIC_LIFESTYLE x71)'),
    ('A', 'Atomic (TECH_ATOMIC_LIFESTYLE x71 .. TECH_INFORMATION_LIFESTYLE x86)'),
    ('N', 'Information (TECH_INFORMATION_LIFESTYLE x86 .. TECH_NANOTECH_LIFESTYLE x99)'),
])
ERA_ID = {'R': 'C2C_ERA_RENAISSANCE', 'I': 'C2C_ERA_INDUSTRIAL', 'A': 'C2C_ERA_ATOMIC', 'N': 'C2C_ERA_INFORMATION'}

# ------------------------------------------------------------------ pictures (at most 10, one per theme)
ART = collections.OrderedDict([
    ('hz_el_print_shop', ('The print shop',
        'The inside of a small Renaissance print shop at night: a heavy wooden screw press, freshly printed sheets hanging '
        'to dry on lines overhead, cases of metal type, and two printers in aprons reading one of the sheets by candlelight '
        'with conspiratorial expressions.',
        'Warm candlelight, deep brown and black shadows, ink-stained hands; secretive mood.')),
    ('hz_el_trading_floor', ('The trading floor',
        'A packed exchange hall with a high vaulted ceiling: a crowd of traders in dark coats waving slips of paper and '
        'shouting, a large board of chalked prices at the back, papers scattered on the floor. Nothing in the picture '
        'should date it to one century.',
        'Golden interior light, crowd in motion, a feverish, slightly dangerous mood.')),
    ('hz_el_harbour_quay', ('The harbour quay',
        'A busy stone quay in an early modern port at dawn: tall three-masted sailing ships moored alongside, barrels and '
        'crates being unloaded, and in the foreground a navigator holding up a brass sea watch in an open wooden case '
        'while an older man in a scholar gown looks on doubtfully.',
        'Cool morning light, blue-gray sea, warm brass highlight on the watch.')),
    ('hz_el_sick_ward', ('The sick ward',
        'A long hospital ward with tall windows and rows of iron beds, a physician in a dark coat bending over a patient, '
        'a nurse carrying a basin, and on a table in the foreground a street map of a city with clusters of black marks '
        'drawn on it in ink.',
        'Pale daylight through the windows, muted whites and grays, a concerned but determined mood.')),
    ('hz_el_rail_yard', ('The rail yard',
        'A railway junction in the age of steam: a black locomotive with a tall funnel letting off a cloud of white steam, '
        'two sets of rails of visibly different widths meeting at a platform, porters carrying sacks between wagons, and '
        'a brick station building with a clock.',
        'Smoky gray sky, sooty blacks and brick reds, bustle and noise.')),
    ('hz_el_factory_gate', ('The factory gate',
        'The tall iron gates of a brick factory with smoking chimneys behind; a crowd of workers in caps and shawls stands '
        'outside holding painted banners, a foreman watches from the gatehouse, and a single policeman stands uneasily to '
        'one side.',
        'Overcast industrial light, soot and brick, tense standoff.')),
    ('hz_el_dust_storm', ('The dust storm',
        'A vast black wall of dust rolling across flat farmland toward a lonely wooden farmhouse, a windmill and a parked '
        'tractor; a farmer and his family hurry toward the house, fence posts half buried in drifts of sand.',
        'Brown and ochre palette, dark sky, overwhelming scale.')),
    ('hz_el_broadcast_studio', ('The broadcast studio',
        'A mid-twentieth-century broadcasting studio: a round chrome microphone on a stand, a host in a suit at a desk, '
        'heavy cameras or a glass control-room window behind with engineers in headphones watching dials, and an ON AIR '
        'lamp glowing red.',
        'Warm tungsten light, dark wood and chrome, excited energy.')),
    ('hz_el_control_room', ('The control room',
        'A large technical control room with rows of consoles, screens and dials; operators in shirtsleeves lean toward '
        'one console where a warning light glows, and a big wall display shows a diagram of pipes and a trajectory curve.',
        'Cool blue and green screen light, one red warning glow, hushed tension.')),
    ('hz_el_server_hall', ('The server hall',
        'A long aisle between tall racks of computer servers with blinking green and blue status lights and bundles of '
        'cables overhead; a young technician sits on the floor with a laptop open on her knees, frowning at a screen of '
        'scrolling code.',
        'Cold blue-white light, deep perspective, quiet modern unease.')),
])


def ev(desc, **fx):
    """One choice (or follow-up).  Effects:
    gold, rgold, culture, golden, techpct, prereq, espionage, unit=(UNIT, n), bxy=[(building, yield, n)],
    bxc=[(building, commerce, n)], happy, health, anger, happyturns, revolt, spec=[(specialist, n)], attitude (sets both
    iOurAttitudeModifier and iAttitudeModifier), pop, add=[(index, chance)], followup=True, local=text
    """
    d = dict(fx)
    d['desc'] = desc
    return d


def trigger(name, era, buildings, weight, news, text, art, events, techs=(), obsolete=(), minpop=None, pickplayer=False,
            borders=0, other_tech=None, summary=''):
    TRIGGERS.append(dict(name=name, era=era, buildings=list(buildings), weight=weight, news=news, text=text, art=art,
                         events=events, techs=list(techs), obsolete=list(obsolete), minpop=minpop, pickplayer=pickplayer,
                         borders=borders, other_tech=other_tech, summary=summary))


RESEARCH, GOLDC, CULTURE, ESPIONAGE = 'COMMERCE_RESEARCH', 'COMMERCE_GOLD', 'COMMERCE_CULTURE', 'COMMERCE_ESPIONAGE'
PROD, FOOD, COMM = 'YIELD_PRODUCTION', 'YIELD_FOOD', 'YIELD_COMMERCE'
L_REN, L_IND, L_ATO, L_INF, L_NAN, L_TRA = ('TECH_RENAISSANCE_LIFESTYLE', 'TECH_INDUSTRIAL_LIFESTYLE', 'TECH_ATOMIC_LIFESTYLE',
                                            'TECH_INFORMATION_LIFESTYLE', 'TECH_NANOTECH_LIFESTYLE', 'TECH_TRANSHUMAN_LIFESTYLE')

# ====================================================================================== DATA
# ------------------------------------------------------------------ Renaissance
trigger('FORBIDDEN_PAMPHLET', 'R', ['BUILDING_PRINTERS_WORKSHOP'], 40, techs=[L_REN], obsolete=[L_IND],
        news='An anonymous pamphlet printed in the %s1_civ_adjective city of %s2_city is mocking the powerful.',
        text='Someone at a press in %s2_city has printed a pamphlet that lampoons our ministers by name, and it is selling faster '
             'than the printers can fold it. Copies are nailed to church doors and read aloud in taverns. Nobody knows who '
             'wrote it, though half the city claims to. The magistrates ask whether they should find out.',
        art='hz_el_print_shop',
        summary='seize the presses (fines; anger) / let it circulate (culture) / hire the author (gold; +2 culture on the workshop, festival)',
        events=[
            ev('Seize the presses and burn every copy.', gold=300, rgold=300, anger=2),
            ev('Let it circulate. Ridicule passes; martyrs do not.', culture=400),
            ev('Find the author and put him on the payroll.', gold=-500, bxc=[('BUILDING_PRINTERS_WORKSHOP', CULTURE, 2)],
               happyturns=5),
        ])

trigger('BULB_MANIA', 'R', ['BUILDING_BANK'], 35, techs=[L_REN], obsolete=[L_IND],
        news='A frenzy of speculation in rare flower bulbs has gripped the %s1_civ_adjective city of %s2_city.',
        text='In the counting houses of %s2_city a single bulb of a striped flower has just changed hands for the price of a canal '
             'house, and it has not even been planted. Clerks, bakers and widows are signing contracts for bulbs still in the '
             'ground. The bankers are delighted. The older ones are quietly selling.',
        art='hz_el_trading_floor',
        summary='tax the frenzy (gold; 50%: crash = disorder + anger) / ban futures (anger) / plant the royal gardens (gold; culture, festival)',
        events=[
            ev('Tax every contract while the fever lasts.', gold=300, rgold=500, add=[(4, 50)]),
            ev('Ban trading in bulbs that are still in the ground.', anger=1),
            ev('Plant the royal gardens before prices climb any higher.', gold=-600, culture=300, happyturns=15),
            ev('The bulb market collapses.', followup=True, revolt=1, anger=3,
               local='The flower market of %s2_city has collapsed overnight. Contracts worth a fortune are worthless, and the '
                     'ruined are out in the streets.'),
        ])

trigger('LONGITUDE_PRIZE', 'R', ['BUILDING_COMMERCIAL_PORT'], 35, techs=[L_REN, 'TECH_NAVIGATION'], obsolete=[L_IND],
        news='A clockmaker of %s2_city claims the great %s1_civ_adjective prize for finding longitude at sea.',
        text='Years ago, after a fleet was lost on rocks its navigators swore were leagues away, we promised a fortune to anyone '
             'who could find longitude at sea. Now a self-taught clockmaker in %s2_city has built a watch that kept true time '
             'across an ocean. The astronomers on the prize board say no clock can be trusted, and that their star tables will '
             'do it better.',
        art='hz_el_harbour_quay',
        summary='pay the clockmaker (gold; +3 gold on the port) / back the astronomers (+10 percent research) / keep the money (gold; anger)',
        events=[
            ev('Pay the clockmaker the full prize.', gold=-800, bxc=[('BUILDING_COMMERCIAL_PORT', GOLDC, 3)]),
            ev('Side with the astronomers and fund their tables.', techpct=10),
            ev('Keep the prize money in the treasury.', gold=400, rgold=200, anger=1),
        ])

trigger('VARIOLATION', 'R', ['BUILDING_DOCTORS_OFFICE', 'BUILDING_SURGEONS_OFFICE'], 35, minpop=8,
        techs=[L_REN, 'TECH_ENLIGHTENMENT'], obsolete=[L_IND],
        news='A smallpox epidemic in the %s1_civ_adjective city of %s2_city has divided its physicians.',
        text='Smallpox has come to %s2_city again, and the physicians are quarrelling in public. A few swear by an old practice '
             'brought home by travellers: scratch a little matter from a mild case into the skin of the healthy, and they take '
             'the disease gently and never again. Most patients live. Some do not. The clergy call it presumption.',
        art='hz_el_sick_ward',
        summary='city of size 8+: inoculate by decree (gold; +2 health; 20%: -1 pop + anger) / volunteers only (gold; +1 health) / forbid it (festival; 35%: -1 pop + anger)',
        events=[
            ev('Inoculate the whole city, by decree.', gold=-500, health=2, add=[(4, 20)]),
            ev('Offer it to volunteers and the foundling hospitals.', gold=-200, health=1),
            ev('Forbid it, and pray the sickness passes.', happyturns=10, add=[(5, 35)]),
            ev('Some of the inoculated die.', followup=True, pop=-1, anger=2,
               local='Not all the inoculated of %s2_city took the disease gently. There are fresh graves, and angry families '
                     'outside the physicians\' doors.'),
            ev('The epidemic spreads.', followup=True, pop=-1, anger=1,
               local='Prayer was not enough. The smallpox has swept through the crowded quarters of %s2_city, and the bells '
                     'have been tolling all week.'),
        ])

trigger('DESERTER_COMPANY', 'R', ['BUILDING_GARRISON'], 30, techs=[L_REN, 'TECH_FLINTLOCK'], obsolete=[L_IND], pickplayer=True,
        borders=1, other_tech='TECH_FLINTLOCK',
        news='A company of %s4_civ_adjective musketeers has deserted and offered its services to the %s1_civ_adjective garrison at '
             '%s2_city.',
        text='A company of %s1_civ_adjective musketeers, unpaid for a year and tired of waiting, has marched across the border and '
             'presented itself at the gates of %s2_city with its colours furled. Their captain is a hard, practical man. He '
             'offers us his men at a fair price, or says they would gladly put down their muskets and farm. Their own '
             'government wants them back.',
        art=None,
        summary='met player at peace: enlist (gold; 2 musketmen; relations -1) / send them home (relations +1) / let them settle (+1 pop; relations -1)',
        events=[
            ev('Enlist the whole company.', gold=-400, unit=('UNIT_MUSKETMAN', 2), attitude=-1),
            ev('Return them under escort, with our compliments.', attitude=1),
            ev('Give them land and let them settle here.', pop=1, attitude=-1),
        ])

trigger('SCANDALOUS_ALTARPIECE', 'R', ['BUILDING_PORTRAIT_PAINTER'], 35, techs=[L_REN], obsolete=['TECH_PHOTOGRAPHY'],
        news='A daring new altarpiece has scandalized the %s1_civ_adjective city of %s2_city.',
        text='The painter we commissioned for the great temple of %s2_city has unveiled his altarpiece. It is magnificent, and it is '
             'a scandal: the saints have the faces of dockhands and washerwomen, a drunk snores in a corner of the holy scene, '
             'and one angel is plainly the painter\'s mistress. The priests want it burned. The crowds queuing to see it do not.',
        art=None,
        summary='hang it as it is (culture; anger) / paint out the drunk (festival for the pious) / buy it for the palace (gold; +2 culture on the painter)',
        events=[
            ev('Hang it in the temple exactly as it is.', culture=600, anger=1),
            ev('Have him paint out the drunk and the dockhands.', happyturns=10),
            ev('Buy it for the palace and keep him on retainer.', gold=-500, bxc=[('BUILDING_PORTRAIT_PAINTER', CULTURE, 2)]),
        ])

trigger('FIRST_EXCHANGE', 'R', ['BUILDING_STOCK_MARKET'], -1, obsolete=[L_ATO],
        news='The %s1_civ_adjective people have opened their first stock exchange, at %s2_city.',
        text='The doors of the new exchange at %s2_city opened at nine this morning, and by ten the floor was so packed that brokers '
             'were trading on the steps outside. Shares in voyages, mines and canals now change hands in minutes, and a '
             'merchant who once needed a fleet of his own can own a sliver of a hundred ships. Money has learned to travel '
             'faster than cargo.',
        art='hz_el_trading_floor',
        summary='milestone, first Stock Market: holiday (culture, festival) / charter the exchange (+3 gold on it) / sell listing rights (gold)',
        events=[
            ev('Ring the opening bell with a public holiday.', culture=800, happyturns=15),
            ev('Charter the exchange and take a seat on its board.', bxc=[('BUILDING_STOCK_MARKET', GOLDC, 3)]),
            ev('Sell the first listing rights to the highest bidder.', gold=600, rgold=400),
        ])

# ------------------------------------------------------------------ Industrial
trigger('GAUGE_WAR', 'I', ['BUILDING_RAILROAD_STATION'], 35, techs=[L_IND], obsolete=[L_ATO],
        news='Rival railway companies are feuding over the width of their track at the %s1_civ_adjective city of %s2_city.',
        text='Two railway companies meet at %s2_city, and their rails do not. One laid its track a stride apart, the other a hand '
             'wider, so every wagon of coal and grain must be unloaded at the junction and carried across by porters. Each '
             'company swears its gauge is the better. The porters have never been so busy, and would like the quarrel to last '
             'forever.',
        art='hz_el_rail_yard',
        summary='decree a standard (gold; +3 production on the station) / leave both gauges (small gold) / let the big company buy the small (+2 production; anger, disorder)',
        events=[
            ev('Decree one standard gauge and pay to relay the line.', gold=-1200, bxy=[('BUILDING_RAILROAD_STATION', PROD, 3)]),
            ev('Let both companies keep their gauges.', gold=300, rgold=300),
            ev('Let the larger company swallow the smaller.', bxy=[('BUILDING_RAILROAD_STATION', PROD, 2)], anger=3, revolt=1),
        ])

trigger('FACTORY_STRIKE', 'I', ['BUILDING_FACTORY'], 40, techs=[L_IND, 'TECH_LABOR_UNIONS'], obsolete=[L_ATO],
        news='Workers at the great factory of %s2_city have walked out, and the %s1_civ_adjective government must decide what to do.',
        text='The whistle blew at six this morning at the factory in %s2_city, and nobody went in. Twelve-hour shifts, a crushed '
             'hand last week and a cut in wages yesterday were too much. The workers stand outside the gates with banners, the '
             'owners are asking for soldiers, and the strike committee has sent us its demands.',
        art='hz_el_factory_gate',
        summary='make the owners give in (gold; +1 happy) / break the strike (disorder, anger; +2 production on the factory) / arbitration (gold; festival)',
        events=[
            ev('Press the owners to meet the demands, with a subsidy.', gold=-900, happy=1),
            ev('Send in the troops and reopen the gates.', bxy=[('BUILDING_FACTORY', PROD, 2)], anger=3, revolt=1),
            ev('Appoint an arbitrator and split the difference.', gold=-400, happyturns=10),
        ])

trigger('PUMP_HANDLE', 'I', ['BUILDING_ARTESIAN_WELL'], 40, minpop=10, techs=[L_IND, 'TECH_STATISTICS'], obsolete=['TECH_MEDICINE'],
        news='Cholera has broken out in the %s1_civ_adjective city of %s2_city.',
        text='Cholera is loose in %s2_city: forty dead in three days, all in the crowded streets around the old public well. Most '
             'physicians blame a foul air rising from the river. One stubborn doctor has marked every death on a street map, '
             'and the marks cluster around a single pump. He asks for something simple: take the handle off. The parish says '
             'the well has been sweet for two hundred years.',
        art='hz_el_sick_ward',
        summary='city of size 10+: take the handle off (+1 health; anger) / pipe in clean water (gold; +2 health, short festival) / quarantine the district (-1 pop)',
        events=[
            ev('Take the handle off the pump, as the doctor asks.', health=1, anger=2, aivalue=50),
            ev('Close the well and pipe in clean water from upstream.', gold=-1500, health=2, happyturns=5),
            ev('Quarantine the district until the outbreak burns out.', pop=-1),
        ])

trigger('PATENT_RACE', 'I', ['BUILDING_TELEGRAPH_STATION'], 45, techs=[L_IND], obsolete=['TECH_TELEPHONE'],
        news='Two inventors have filed rival patents for the same invention at the %s1_civ_adjective patent office in %s2_city.',
        text='On the same morning, two hours apart, two inventors walked into the patent office at %s2_city with drawings for the '
             'same marvel: a wire that carries the human voice. One is a fashionable professor with rich backers. The other is '
             'a quiet instrument maker whose notebooks may be older. Their lawyers are already camped in the corridor.',
        art=None,
        summary='window Telegraph to Telephone: grant it to the first filer (gold) / void both and publish (+12 percent research) / buy both patents (gold; 1 free engineer)',
        events=[
            ev('Grant the patent to whoever filed first, and tax the profits.', gold=500, rgold=500),
            ev('Void both claims and publish the drawings.', techpct=12),
            ev('Buy both patents and hire both inventors for the state.', gold=-1000, spec=[('SPECIALIST_ENGINEER', 1)]),
        ])

trigger('GOLD_RUSH', 'I', ['BUILDING_MINE_GOLD'], 30, techs=[L_IND], obsolete=[L_ATO],
        news='A rich new strike at the gold mines of %s2_city has set off a rush of %s1_civ_adjective fortune seekers.',
        text='A miner at %s2_city split a rock this week and found it laced with gold as thick as a finger. The news has outrun the '
             'telegraph. Clerks are deserting their desks and sailors their ships, and a tent city is rising on a hillside '
             'where nobody lived last month. The mine owners want soldiers to keep the newcomers off their claims. The '
             'newcomers want the claims.',
        art=None,
        summary='open the diggings (+1 pop; anger) / grant it to the company (gold) / survey and auction the claims (gold now; +3 gold on the mine)',
        events=[
            ev('Open the diggings to all comers.', pop=1, anger=2),
            ev('Grant the whole field to the mining company for a royalty.', gold=600, rgold=800),
            ev('Survey the field and auction the claims fairly.', gold=-300, bxc=[('BUILDING_MINE_GOLD', GOLDC, 3)]),
        ])

trigger('STOLEN_BLUEPRINTS', 'I', ['BUILDING_FACTORY'], 30, techs=[L_IND], obsolete=[L_ATO], pickplayer=True,
        other_tech='TECH_ASSEMBLY_LINE',
        news='An engineer from the %s4_civ_adjective mills has fled to the %s1_civ_adjective city of %s2_city, carrying industrial secrets in his head.',
        text='A young engineer from one of the %s1_civ_adjective mills has arrived at %s2_city with no luggage and no papers. He left the '
             'drawings behind, he says, because they search everyone who leaves; but he carries every gear and shaft of '
             'their new machines in his head, and can build them for us. The %s1_civ_adjective envoy has already called twice '
             'to ask, very politely, whether we have seen him.',
        art='hz_el_factory_gate',
        summary='met player at peace: hire him (gold; +3 production on the factory; relations -2) / have him draw everything (espionage points; relations -1) / hand him over (relations +1)',
        events=[
            ev('Hire him and build his machines here.', gold=-700, bxy=[('BUILDING_FACTORY', PROD, 3)], attitude=-2),
            ev('Have him draw everything, then let him go.', espionage=600, attitude=-1),
            ev('Hand him over to the envoy.', attitude=1),
        ])

trigger('FIRST_RAILWAY', 'I', ['BUILDING_RAILROAD_STATION'], -1, obsolete=[L_INF],
        news='The first %s1_civ_adjective railway has opened at %s2_city.',
        text='Black smoke, a scream of steam, and the first train has pulled out of %s2_city with flags on the engine and the mayor in '
             'the front carriage holding on to his hat. It reached the next town in forty minutes, a journey of a day by coach. '
             'Farmers stood in their fields to watch it pass, and some of them ran. The country has become smaller this '
             'morning.',
        art='hz_el_rail_yard',
        summary='milestone, first Railroad Station: free excursions (culture, festival) / extend the line (+3 production on the station) / sell shares (gold)',
        events=[
            ev('Run free excursions for the whole city.', culture=1000, happyturns=15),
            ev('Extend the line to the coal fields at once.', bxy=[('BUILDING_RAILROAD_STATION', PROD, 3)]),
            ev('Sell shares in the next line.', gold=1000, rgold=800),
        ])

# ------------------------------------------------------------------ Atomic
trigger('DUST_BOWL', 'A', ['BUILDING_MEGAFARM'], 35, minpop=6, techs=[L_ATO], obsolete=['TECH_ECOLOGY'],
        news='Black dust storms are stripping the fields of the %s1_civ_adjective farm belt around %s2_city.',
        text='Ten years of deep ploughing and three without rain have turned the great farms around %s2_city into a desert on the '
             'move. The wind lifts the topsoil in black walls a mile high; it sifts under doors, buries fences and chokes '
             'cattle in the field. At noon the street lamps are lit. The farmers want relief, and the agronomists want them '
             'to stop ploughing.',
        art='hz_el_dust_storm',
        summary='city of size 6+: shelterbelts (gold; +1 health) / keep ploughing (gold; 50%: -1 pop + anger) / let the fields go to grass (-2 food on the Megafarm; +1 health)',
        events=[
            ev('Plant shelterbelts and pay farmers to rest the land.', gold=-1500, health=1),
            ev('Keep ploughing. Wheat has never sold higher.', gold=800, rgold=800, add=[(4, 50)]),
            ev('Let the worst fields go back to grass.', bxy=[('BUILDING_MEGAFARM', FOOD, -2)], health=1),
            ev('A black blizzard buries the farms.', followup=True, pop=-1, anger=2,
               local='The great storm came after all. A black blizzard has buried the farms around %s2_city, and the ruined '
                     'families are crowding the roads.'),
        ])

trigger('RADIO_PANIC', 'A', ['BUILDING_LOCAL_RADIO_STATION'], 35, techs=[L_ATO], obsolete=[L_INF],
        news='A radio drama mistaken for the news has caused a night of panic in the %s1_civ_adjective city of %s2_city.',
        text='Last night a station in %s2_city broadcast a drama about the great dam upriver giving way, told as a string of urgent '
             'news bulletins. Thousands who tuned in late believed every word. Families fled to the hills in their nightclothes '
             'and the telephone exchange collapsed. This morning the station is the most famous in the land.',
        art='hz_el_broadcast_studio',
        summary='fine the station (gold; anger) / hire the writer (gold; +3 culture on the station) / broadcast it again (culture; 1 turn disorder)',
        events=[
            ev('Fine the station and demand an apology on air.', gold=300, rgold=300, anger=1),
            ev('Give the writer a contract with the national service.', gold=-800, bxc=[('BUILDING_LOCAL_RADIO_STATION', CULTURE, 3)]),
            ev('Broadcast it again next week, with a warning before every act.', culture=800, revolt=1),
        ])

trigger('REACTOR_INSPECTION', 'A', ['BUILDING_NUCLEAR_PLANT'], 40, techs=[L_ATO], obsolete=[L_INF],
        news='Inspectors have found cracks in the reactor of the %s1_civ_adjective power station at %s2_city.',
        text='A routine inspection at the nuclear plant of %s2_city has found hairline cracks in the cooling pipes of the reactor. '
             'The director insists they are within tolerance, and that shutting down would black out half the region for '
             'months. The chief inspector, a careful woman close to retirement, refuses to sign her report until someone '
             'above her has read it. It has reached our desk.',
        art='hz_el_control_room',
        summary='full overhaul (gold; +1 health) / trust the director (25%: -2 health + anger) / publish the report (anger; +3 research on the plant)',
        events=[
            ev('Shut it down for a full overhaul.', gold=-2000, health=1),
            ev('Accept the director\'s word and keep it running.', add=[(4, 25)]),
            ev('Publish the report and invite outside engineers.', bxc=[('BUILDING_NUCLEAR_PLANT', RESEARCH, 3)], anger=2),
            ev('Coolant leaks from the reactor.', followup=True, health=-2, anger=3,
               local='The cracks at %s2_city were not within tolerance. Coolant has leaked into the river, the fishing is '
                     'closed, and the city is frightened and furious.'),
        ])

trigger('MOULD_IN_THE_DISH', 'A', ['BUILDING_VACCINE_LAB'], 35, techs=[L_ATO], obsolete=['TECH_MODERN_HEALTH_CARE'],
        news='A researcher at %s2_city has found a mould that kills germs, and the %s1_civ_adjective medical world is curious.',
        text='A careless researcher at the vaccine laboratory of %s2_city came back from a holiday to find one of his culture dishes '
             'spoiled by a blue-green mould, and around the mould a ring where nothing grew. Something in it kills the germs of '
             'wound fever. Growing enough to treat a single patient is beyond the laboratory, and the researcher seems more '
             'interested in his next holiday.',
        art='hz_el_sick_ward',
        summary='pilot plant (gold; +2 health) / publish it (+12 percent research) / sell the rights (gold; anger)',
        events=[
            ev('Build a pilot plant to grow the mould by the vat.', gold=-1500, health=2),
            ev('Publish the discovery and let every laboratory try.', techpct=12),
            ev('Sell the rights to a drug maker.', gold=1000, rgold=800, anger=1),
        ])

trigger('SOUND_BARRIER', 'A', ['BUILDING_AIRFIELD'], 35, techs=[L_ATO, 'TECH_JET_PROPULSION'], obsolete=[L_INF],
        news='A test pilot of the %s1_civ_adjective air arm at %s2_city wants to fly faster than sound.',
        text='A test pilot at the airfield of %s2_city wants to take the new rocket plane past the speed of sound, which the '
             'textbooks say will tear any aircraft apart. He has two cracked ribs from a riding fall and has told nobody but his '
             'mechanic. The engineers think the plane will hold. The general staff would rather the attempt were secret; the '
             'newspapers would rather it were not.',
        art=None,
        summary='fly it in public (gold; culture, festival) / fly it in secret (1 free Fighter) / sell the flight data (gold)',
        events=[
            ev('Fly it in public and let the nation watch.', gold=-800, culture=1500, happyturns=10),
            ev('Fly it in secret for the general staff.', unit=('UNIT_FIGHTER', 1)),
            ev('Sell the flight data to the aircraft makers.', gold=800, rgold=600),
        ])

trigger('ATOMIC_DEFECTOR', 'A', ['BUILDING_LABORATORY'], 30, techs=[L_ATO, 'TECH_FISSION'], obsolete=[L_INF], pickplayer=True,
        other_tech='TECH_FISSION',
        news='A leading %s4_civ_adjective physicist has asked for asylum in the %s1_civ_adjective city of %s2_city.',
        text='A physicist from the %s1_civ_adjective atomic programme walked into a police station in %s2_city last night and asked, '
             'in careful schoolbook phrases, for asylum. He says he knows the design of their reactors and the names of their '
             'best people. He also says he is afraid. The %s1_civ_adjective embassy has already demanded his return.',
        art=None,
        summary='met player at peace: asylum and a laboratory (1 free scientist; relations -2) / debrief and trade him (espionage points; relations -1) / send him back (relations +1)',
        events=[
            ev('Grant him asylum and a laboratory of his own.', spec=[('SPECIALIST_SCIENTIST', 1)], attitude=-2),
            ev('Debrief him, then trade him for our captured agents.', espionage=1000, attitude=-1),
            ev('Return him to his embassy.', attitude=1),
        ])

trigger('FIRST_TELEVISION', 'A', ['BUILDING_TV_STUDIO'], -1, obsolete=[L_NAN],
        news='The first %s1_civ_adjective television broadcast has gone out from %s2_city.',
        text='At eight this evening a flickering gray picture went out from the new studio at %s2_city: a newsreader too nervous to '
             'blink, a weather map drawn in chalk, and a dance troupe that kept stepping out of the frame. Only a few thousand '
             'homes own a receiver, so crowds stood ten deep outside every shop window that had one. By midnight people were '
             'already arguing about what should be shown next.',
        art='hz_el_broadcast_studio',
        summary='milestone, first TV Studio: variety show in every square (culture, festival) / national network (+4 culture on the studio) / sell advertising (gold)',
        events=[
            ev('Broadcast a free variety show to every square.', culture=1500, happyturns=15),
            ev('Build a national network around the studio.', bxc=[('BUILDING_TV_STUDIO', CULTURE, 4)]),
            ev('Sell advertising time from the very first night.', gold=1500, rgold=1000),
        ])

# ------------------------------------------------------------------ Information
trigger('STRANDED_SATELLITE', 'N', ['BUILDING_COMMUNICATIONS_SATELLITE'], 35, techs=[L_INF], obsolete=[L_NAN],
        news='A new %s1_civ_adjective satellite launched for %s2_city has been stranded in the wrong orbit.',
        text='The launch for %s2_city went perfectly until the last stage, which burned for nine seconds and then simply stopped. The '
             'new communications satellite is alive and healthy, and circling in an orbit far too low and lopsided to be of any '
             'use. The controllers could nudge it up with its own thrusters, using fuel meant for fifteen years of service. '
             'The insurers are already on the phone.',
        art='hz_el_control_room',
        summary='claim the insurance (gold) / nurse it into orbit (gold; +3 gold on the satellite) / make it a test bed (+10 percent research)',
        events=[
            ev('Claim the insurance and order another.', gold=2000, rgold=1000),
            ev('Spend its fuel and nurse it into a working orbit.', gold=-500, bxc=[('BUILDING_COMMUNICATIONS_SATELLITE', GOLDC, 3)]),
            ev('Turn it into a test bed for the engineers.', techpct=10),
        ])

trigger('DATA_LEAK', 'N', ['BUILDING_E_BANK'], 35, techs=[L_INF], obsolete=[L_NAN],
        news='Millions of private records have leaked from an online bank in the %s1_civ_adjective city of %s2_city.',
        text='Every customer record of the largest online bank in %s2_city, names, balances and passwords, has appeared for sale on '
             'an anonymous forum. The bank says the breach is tiny and contained; its own engineers say it is neither. A '
             'twenty-year-old in a suburb found the hole a year ago and reported it twice. Nobody answered, so this week he '
             'told the newspapers instead.',
        art='hz_el_server_hall',
        summary='guarantee every account (gold; festival) / hire the young man (gold; anger; +3 espionage on the E-Bank) / leave it to the courts (anger)',
        events=[
            ev('Guarantee every account from the treasury.', gold=-2500, happyturns=15),
            ev('Hire the young man to secure our own systems.', gold=-800, bxc=[('BUILDING_E_BANK', ESPIONAGE, 3)], anger=2),
            ev('Let the courts sort it out.', anger=3),
        ])

trigger('OPEN_SOURCE', 'N', ['BUILDING_SOFTWARE_FIRM'], 35, techs=[L_INF, 'TECH_ONLINE_COMMUNITY'], obsolete=[L_NAN],
        news='Volunteer programmers in the %s1_civ_adjective city of %s2_city have built free software that rivals anything for sale.',
        text='What began as a student hobby in %s2_city has become a movement: thousands of volunteers who have never met, writing an '
             'operating system together and giving it away. It is rough at the edges and better than anything our software '
             'firms sell. The firms want it banned as unfair competition. The volunteers want to be left alone, and perhaps a '
             'few servers.',
        art='hz_el_server_hall',
        summary='switch the civil service to it (gold; -2 gold on the firm) / fund the volunteers (gold; +4 research on the firm) / protect the firms (+3 gold on the firm; anger)',
        events=[
            ev('Switch the civil service to it and save the licence fees.', gold=1000, rgold=1000,
               bxc=[('BUILDING_SOFTWARE_FIRM', GOLDC, -2)]),
            ev('Donate servers and fund the volunteers.', gold=-1000, bxc=[('BUILDING_SOFTWARE_FIRM', RESEARCH, 4)]),
            ev('Side with the firms and protect their licences.', bxc=[('BUILDING_SOFTWARE_FIRM', GOLDC, 3)], anger=2),
        ])

trigger('MILLENNIUM_BUG', 'N', ['BUILDING_COMPUTER_NETWORK'], 40, techs=[L_INF], obsolete=['TECH_MACHINE_LEARNING'],
        news='Programmers in the %s1_civ_adjective city of %s2_city warn that old software will fail when the calendar turns.',
        text='To save precious memory, the programmers who built the older computer systems of %s2_city stored every year as two '
             'digits. When the calendar turns, the new year will look to those systems like the first year of the last '
             'century. Nobody knows what happens then: perhaps nothing, perhaps frozen bank accounts, stopped trains and dark '
             'hospitals. The consultants know exactly what they would charge to find out.',
        art='hz_el_server_hall',
        summary='check every line (gold; festival) / patch the essentials (gold; 25%: 1 turn disorder) / trust the systems (40%: 2 turns disorder + anger)',
        events=[
            ev('Hire every programmer in the land and check every line.', gold=-2500, happyturns=10),
            ev('Patch only the hospitals, the power grid and the banks.', gold=-1000, add=[(4, 25)]),
            ev('Trust the systems. This is a consultants\' panic.', add=[(5, 40)]),
            ev('A few systems fail at midnight.', followup=True, revolt=1,
               local='The patches held where it mattered, but at midnight the tram signals and half the cash machines of %s2_city '
                     'froze. It took a day to untangle.'),
            ev('Chaos at midnight.', followup=True, revolt=2, anger=2,
               local='At the stroke of midnight the old systems of %s2_city fell over one after another. Bills, trains and '
                     'payrolls are in chaos, and the city wants to know who said it was a panic.'),
        ])

trigger('DOTCOM_BUBBLE', 'N', ['BUILDING_E_STOCK_MARKET'], 35, techs=[L_INF], obsolete=[L_NAN],
        news='Shares in online start-ups are soaring on the %s1_civ_adjective exchange at %s2_city.',
        text='Any firm in %s2_city with a web address in its name can double its share price by lunchtime. A company that sells pet '
             'food by mail is worth more than our largest shipyard; another, which has never made a sale, has just bought a '
             'stadium. Pensioners trade from their kitchens. The economists of the central bank have started using a word that '
             'nobody on the trading floor wants to hear.',
        art='hz_el_trading_floor',
        summary='raise interest rates (anger) / let it run and tax the gains (gold; 50%: crash = disorder + anger) / steer the money into infrastructure (gold; +3 commerce on the exchange)',
        events=[
            ev('Raise interest rates and cool the market now.', anger=1),
            ev('Let it run and collect the capital gains tax.', gold=1500, rgold=2000, add=[(4, 50)]),
            ev('Steer the money into fibre lines and data centres.', gold=-1000, bxy=[('BUILDING_E_STOCK_MARKET', COMM, 3)]),
            ev('The bubble bursts.', followup=True, revolt=1, anger=3,
               local='The bubble has burst. Shares on the exchange of %s2_city have lost nine tenths of their value in a month, '
                     'and the pensioners who traded from their kitchens are marching on the town hall.'),
        ])

trigger('VIRAL_VIDEO', 'N', ['BUILDING_SOCIAL_NETWORKS'], 35, techs=[L_INF], obsolete=[L_NAN],
        news='A homemade video from the %s1_civ_adjective city of %s2_city has been watched by half the world.',
        text='A teenager in %s2_city filmed her grandmother teaching the family dog to dance and posted it before school. By evening '
             'it had been watched a hundred million times, and a dance named after the dog was sweeping three continents. Talk '
             'shows are calling, and so are advertisers. The family would like to be left alone; the tourist board would like '
             'the opposite.',
        art=None,
        summary='make the grandmother an ambassador (gold; 1 free celebrity, culture) / let advertisers bid (gold; anger) / protect the family (festival)',
        events=[
            ev('Make the grandmother the city tourism ambassador.', gold=-500, culture=1500, spec=[('SPECIALIST_CELEBRITY', 1)]),
            ev('Let the advertisers bid for the dog.', gold=1200, rgold=1200, anger=1),
            ev('Protect the family from the cameras.', happyturns=10),
        ])

trigger('BOOK_OF_LIFE', 'N', ['BUILDING_BIOINFORMATICS_LAB'], -1, obsolete=[L_TRA],
        news='%s1_civ_adjective scientists at %s2_city have read the complete human genome.',
        text='Three billion letters, read one fragment at a time by machines humming day and night in %s2_city and stitched together '
             'by computers the size of a room: the complete instructions for building a human being are finished. Printed out, '
             'they would fill a library. Nobody yet understands most of it, but every hospital, court and insurer in the land '
             'will soon have to decide what to do with it.',
        art='hz_el_server_hall',
        summary='milestone, first Bioinformatics Lab: publish it for everyone (culture, festival) / found an institute (+5 research on the lab) / license the data (gold)',
        events=[
            ev('Publish it free for every scientist on Earth.', culture=3000, happyturns=15),
            ev('Found an institute to work out what it means.', bxc=[('BUILDING_BIOINFORMATICS_LAB', RESEARCH, 5)]),
            ev('License the data to the medical industry.', gold=3000, rgold=2000),
        ])


# ====================================================================================== EMITTERS
def ttype(t):
    return 'EVENTTRIGGER_HZ_EL_' + t['name']


def etype(t, i):
    return 'EVENT_HZ_EL_%s_%d' % (t['name'], i)


def k_news(t):
    return 'TXT_KEY_EVENTTRIGGER_HZ_EL_' + t['name']


def k_text(t):
    return 'TXT_KEY_EVENT_TRIGGER_HZ_EL_%s_1' % t['name']


def k_desc(t, i):
    return 'TXT_KEY_EVENT_HZ_EL_%s_%d' % (t['name'], i)


def k_local(t, i):
    return 'TXT_KEY_NEWS_EVENT_HZ_EL_%s_%d' % (t['name'], i)


def choices(t):
    return [(i + 1, e) for i, e in enumerate(t['events']) if not e.get('followup')]


def all_events(t):
    return [(i + 1, e) for i, e in enumerate(t['events'])]


def emit_trigger(t):
    L = []
    a = L.append
    a('\t\t<EventTriggerInfo>')
    a('\t\t\t<Type>%s</Type>' % ttype(t))
    a('\t\t\t<WorldNewsTexts>')
    a('\t\t\t\t<Text>%s</Text>' % k_news(t))
    a('\t\t\t</WorldNewsTexts>')
    a('\t\t\t<TriggerTexts>')
    a('\t\t\t\t<TriggerText>')
    a('\t\t\t\t\t<Text>%s</Text>' % k_text(t))
    a('\t\t\t\t\t<Era>NONE</Era>')
    a('\t\t\t\t</TriggerText>')
    a('\t\t\t</TriggerTexts>')
    if t['art']:
        a('\t\t\t<EventArt>Art/Event_Images/Horizons/%s.dds</EventArt>' % t['art'])
    a('\t\t\t<iPercentGamesActive>100</iPercentGamesActive>')
    a('\t\t\t<iWeight>%d</iWeight>' % t['weight'])
    if t['minpop']:
        a('\t\t\t<iMinPopulation>%d</iMinPopulation>' % t['minpop'])
    a('\t\t\t<BuildingsRequired>')
    for b in t['buildings']:
        a('\t\t\t\t<Building>%s</Building>' % b)
    a('\t\t\t</BuildingsRequired>')
    a('\t\t\t<iNumBuildings>1</iNumBuildings>')
    a('\t\t\t<Events>')
    for i, e in choices(t):
        a('\t\t\t\t<Event>%s</Event>' % etype(t, i))
    a('\t\t\t</Events>')
    if t['techs']:
        a('\t\t\t<AndPreReqs>')
        for x in t['techs']:
            a('\t\t\t\t<PrereqTech>%s</PrereqTech>' % x)
        a('\t\t\t</AndPreReqs>')
    if t['obsolete']:
        a('\t\t\t<ObsoleteTechs>')
        for x in t['obsolete']:
            a('\t\t\t\t<ObsoleteTech>%s</ObsoleteTech>' % x)
        a('\t\t\t</ObsoleteTechs>')
    if t['pickplayer']:
        a('\t\t\t<bPickPlayer>1</bPickPlayer>')
    if t['borders']:
        a('\t\t\t<iOtherPlayerShareBorders>%d</iOtherPlayerShareBorders>' % t['borders'])
    if t['other_tech']:
        a('\t\t\t<OtherPlayerHasTech>%s</OtherPlayerHasTech>' % t['other_tech'])
    a('\t\t\t<bPickCity>1</bPickCity>')
    a('\t\t\t<bShowPlot>0</bShowPlot>')
    a('\t\t</EventTriggerInfo>')
    return L


def emit_event(t, i, e):
    L = []
    a = L.append
    a('\t\t<EventInfo>')
    a('\t\t\t<Type>%s</Type>' % etype(t, i))
    a('\t\t\t<Description>%s</Description>' % k_desc(t, i))
    if e.get('local'):
        a('\t\t\t<LocalInfoText>%s</LocalInfoText>' % k_local(t, i))
    a('\t\t\t<bPickCity>1</bPickCity>')
    if e.get('gold'):
        a('\t\t\t<iGold>%d</iGold>' % e['gold'])
    if e.get('rgold'):
        a('\t\t\t<iRandomGold>%d</iRandomGold>' % e['rgold'])
    if e.get('culture'):
        a('\t\t\t<iCulture>%d</iCulture>' % e['culture'])
    if e.get('espionage'):
        a('\t\t\t<iEspionagePoints>%d</iEspionagePoints>' % e['espionage'])
    if e.get('golden'):
        a('\t\t\t<bGoldenAge>1</bGoldenAge>')
    if e.get('techpct'):
        a('\t\t\t<iTechPercent>%d</iTechPercent>' % e['techpct'])
    if e.get('prereq'):
        a('\t\t\t<PrereqTech>%s</PrereqTech>' % e['prereq'])
    if e.get('unit'):
        a('\t\t\t<FreeUnit>%s</FreeUnit>' % e['unit'][0])
        a('\t\t\t<iNumFreeUnits>%d</iNumFreeUnits>' % e['unit'][1])
    if e.get('gold') or e.get('rgold') or e.get('espionage'):
        a('\t\t\t<bGameSpeedScale>1</bGameSpeedScale>')
    if e.get('bxy'):
        a('\t\t\t<BuildingExtraYields>')
        for b, y, n in e['bxy']:
            a('\t\t\t\t<BuildingExtraYield>')
            a('\t\t\t\t\t<Building>%s</Building>' % b)
            a('\t\t\t\t\t<YieldType>%s</YieldType>' % y)
            a('\t\t\t\t\t<iExtraYield>%d</iExtraYield>' % n)
            a('\t\t\t\t</BuildingExtraYield>')
        a('\t\t\t</BuildingExtraYields>')
    if e.get('bxc'):
        a('\t\t\t<BuildingExtraCommerces>')
        for b, c, n in e['bxc']:
            a('\t\t\t\t<BuildingExtraCommerce>')
            a('\t\t\t\t\t<Building>%s</Building>' % b)
            a('\t\t\t\t\t<CommerceType>%s</CommerceType>' % c)
            a('\t\t\t\t\t<iExtraCommerce>%d</iExtraCommerce>' % n)
            a('\t\t\t\t</BuildingExtraCommerce>')
        a('\t\t\t</BuildingExtraCommerces>')
    if e.get('happy'):
        a('\t\t\t<iHappy>%d</iHappy>' % e['happy'])
    if e.get('health'):
        a('\t\t\t<iHealth>%d</iHealth>' % e['health'])
    if e.get('anger'):
        a('\t\t\t<iHurryAnger>%d</iHurryAnger>' % e['anger'])
    if e.get('happyturns'):
        a('\t\t\t<iHappyTurns>%d</iHappyTurns>' % e['happyturns'])
    if e.get('revolt'):
        a('\t\t\t<iRevoltTurns>%d</iRevoltTurns>' % e['revolt'])
    if e.get('spec'):
        a('\t\t\t<FreeSpecialistCounts>')
        for s, n in e['spec']:
            a('\t\t\t\t<FreeSpecialistCount>')
            a('\t\t\t\t\t<SpecialistType>%s</SpecialistType>' % s)
            a('\t\t\t\t\t<iFreeSpecialistCount>%d</iFreeSpecialistCount>' % n)
            a('\t\t\t\t</FreeSpecialistCount>')
        a('\t\t\t</FreeSpecialistCounts>')
    if e.get('attitude'):
        a('\t\t\t<iOurAttitudeModifier>%d</iOurAttitudeModifier>' % e['attitude'])
        a('\t\t\t<iAttitudeModifier>%d</iAttitudeModifier>' % e['attitude'])
    if e.get('pop'):
        a('\t\t\t<iPopulationChange>%d</iPopulationChange>' % e['pop'])
    if e.get('add'):
        a('\t\t\t<AdditionalEvents>')
        for j, chance in e['add']:
            a('\t\t\t\t<EventChance>')
            a('\t\t\t\t\t<Event>%s</Event>' % etype(t, j))
            a('\t\t\t\t\t<iEventChance>%d</iEventChance>' % chance)
            a('\t\t\t\t</EventChance>')
        a('\t\t\t</AdditionalEvents>')
    a('\t\t\t<Button>%s</Button>' % BUTTON)
    a('\t\t\t<iAIValue>%d</iAIValue>' % e.get('aivalue', 1))
    a('\t\t</EventInfo>')
    return L


def texts():
    out = []
    for t in TRIGGERS:
        out.append((k_news(t), t['news'], 'news', t))
        out.append((k_text(t), t['text'], 'body', t))
        for i, e in all_events(t):
            out.append((k_desc(t, i), e['desc'], 'button', t))
            if e.get('local'):
                out.append((k_local(t, i), e['local'], 'local', t))
    return out


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def build():
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch EL: random event triggers of the Renaissance, Industrial, Atomic and Information eras (Earth). Pure XML, no Python hooks. Generated by HorizonsDev/staging/EL/_work/gen_el.py -->',
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch EL: the choices (and chance follow-ups) of the Horizons late-era Earth event triggers. Pure XML, no Python hooks. Generated by HorizonsDev/staging/EL/_work/gen_el.py -->',
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
           '\t<EventInfos>']
    era = None
    for t in TRIGGERS:
        if t['era'] != era:
            era = t['era']
            trig.append('\t\t<!-- %s -->' % ERA_TITLES[era])
            evs.append('\t\t<!-- %s -->' % ERA_TITLES[era])
        trig.extend(emit_trigger(t))
        for i, e in all_events(t):
            evs.extend(emit_event(t, i, e))
    trig += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>']
    evs += ['\t</EventInfos>', '</Civ4EventInfos>']
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, eng, kind, t in texts():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % eng, '\t</TEXT>']
    txt.append('</Civ4GameText>')
    used = collections.OrderedDict()
    for t in TRIGGERS:
        if t['art']:
            used.setdefault(t['art'], []).append(t['name'])
    art = ['id\tkind\ttitle\tsubject\tnotes']
    for aid, (title, subject, notes) in ART.items():
        users = ', '.join('EVENTTRIGGER_HZ_EL_' + n for n in used.get(aid, []))
        art.append('%s\tevent\t%s\t%s\t%s Used by: %s. File: Art/Event_Images/Horizons/%s.dds (256x256).' % (
            aid, title, subject, notes, users, aid))
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_EL_CIV4EventTriggerInfos.xml'), trig)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_EL_CIV4EventInfos.xml'), evs)
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_EL_CIV4GameText.xml'), txt)
    write(os.path.join(OUT, 'art_requests_EL.tsv'), art)


# ====================================================================================== SELF-CHECKS
PLACEHOLDER = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')


def allowed(kind, t):
    if kind == 'body':
        return {'%s2_city', '%s1_civ_adjective'} if t['pickplayer'] else {'%s2_city'}
    if kind == 'news':
        return {'%s1_civ_adjective', '%s2_city', '%s4_civ_adjective'} if t['pickplayer'] else {'%s1_civ_adjective', '%s2_city'}
    if kind == 'local':
        return {'%s1_civ_adjective', '%s2_city'}
    return set()


def words(s):
    return len(s.split())


def check():
    problems = []
    seen = set()
    for k, eng, kind, t in texts():
        if k in seen:
            problems.append('duplicate text key %s' % k)
        seen.add(k)
        try:
            eng.encode('ascii')
        except UnicodeEncodeError:
            problems.append('%s: non-ASCII' % k)
        for ch in '<>&"[]':
            if ch in eng:
                problems.append('%s: forbidden character %r' % (k, ch))
        ph = set(PLACEHOLDER.findall(eng))
        if ph - allowed(kind, t):
            problems.append('%s (%s): placeholder(s) not allowed here: %s' % (k, kind, sorted(ph - allowed(kind, t))))
        if '%' in PLACEHOLDER.sub('', eng):
            problems.append('%s: bare percent sign' % k)
        if re.search(r"%s\d+_[a-z_]+'", eng):
            problems.append('%s: apostrophe directly after a placeholder' % k)
        if '  ' in eng or eng != eng.strip():
            problems.append('%s: stray whitespace' % k)
        n = words(eng)
        if kind == 'body' and not (40 <= n <= 80):
            problems.append('%s: popup body has %d words (want 40-80)' % (k, n))
        if kind == 'button' and n > 14:
            problems.append('%s: button text has %d words' % (k, n))
        if kind == 'body' and '%s2_city' not in eng:
            problems.append('%s: popup body does not name the city' % k)
        if kind == 'body' and t['pickplayer'] and '%s1_civ_adjective' not in eng:
            problems.append('%s: pick-player popup does not name the other civilization' % k)
    names = set()
    per_era = collections.Counter()
    milestones = collections.Counter()
    for t in TRIGGERS:
        if t['name'] in names:
            problems.append('duplicate trigger %s' % t['name'])
        names.add(t['name'])
        per_era[t['era']] += 1
        if t['weight'] == -1:
            milestones[t['era']] += 1
        elif not (20 <= t['weight'] <= 60):
            problems.append('%s: weight %d outside 20-60' % (t['name'], t['weight']))
        if t['art'] and t['art'] not in ART:
            problems.append('%s: unknown picture %s' % (t['name'], t['art']))
        if not t['obsolete']:
            problems.append('%s: no ObsoleteTechs (era gating)' % t['name'])
        ch = choices(t)
        if not (2 <= len(ch) <= 3):
            problems.append('%s: %d choices' % (t['name'], len(ch)))
        free = False
        for i, e in ch:
            cost = (e.get('gold') or 0) + min(0, e.get('rgold') or 0)
            if cost >= 0 and not e.get('prereq') and not e.get('techpct') and not e.get('culture') and (e.get('pop') or 0) >= 0 \
                    and (e.get('espionage') or 0) >= 0:
                free = True
            if e.get('rgold') and not e.get('gold'):
                problems.append('%s_%d: iRandomGold without iGold does nothing' % (t['name'], i))
            if e.get('gold') and e.get('rgold') and (e['gold'] > 0) != (e['rgold'] > 0):
                problems.append('%s_%d: iGold and iRandomGold have different signs' % (t['name'], i))
            if e.get('techpct') and (e['techpct'] > 15 or t['pickplayer']):
                problems.append('%s_%d: iTechPercent above 15 or on a pick-player trigger (other player must know the tech)' % (t['name'], i))
            if (e.get('attitude') or e.get('espionage')) and not t['pickplayer']:
                problems.append('%s_%d: relations effect without bPickPlayer' % (t['name'], i))
            for b, _, _ in (e.get('bxc') or []) + (e.get('bxy') or []):
                if t['buildings'] != [b]:
                    problems.append('%s_%d: building bonus on %s but the trigger does not require exactly that building' % (t['name'], i, b))
            if t['weight'] == -1:
                bad = (e.get('gold') or 0) < 0 or e.get('techpct') or e.get('prereq') or e.get('pop', 0) < 0 or e.get('anger') \
                    or e.get('revolt') or e.get('add') or (e.get('attitude') or 0) < 0
                if bad:
                    problems.append('%s_%d: milestone choice with a cost or a condition' % (t['name'], i))
        if not free:
            problems.append('%s: no choice that is free of gold, tech, culture and population conditions' % t['name'])
        idx = dict(all_events(t))
        for i, e in all_events(t):
            for j, chance in e.get('add') or []:
                if j not in idx or not idx[j].get('followup'):
                    problems.append('%s_%d: follow-up %d missing' % (t['name'], i, j))
                if not (0 < chance < 100):
                    problems.append('%s_%d: follow-up chance %d' % (t['name'], i, chance))
            if e.get('followup'):
                if not e.get('local'):
                    problems.append('%s_%d: follow-up without LocalInfoText' % (t['name'], i))
                if (e.get('gold') or 0) < 0 or e.get('prereq') or e.get('techpct') or e.get('culture'):
                    problems.append('%s_%d: follow-up could be unavailable when rolled' % (t['name'], i))
                if (e.get('pop') or 0) < 0 and (t['minpop'] or 0) < 1 - e['pop'] + 1:
                    problems.append('%s_%d: follow-up population loss on a trigger without a matching iMinPopulation' % (t['name'], i))
                if e.get('add'):
                    problems.append('%s_%d: follow-up with its own follow-ups (keep chains one level deep)' % (t['name'], i))
                if not any(j == i for _, x in choices(t) for j, _ in (x.get('add') or [])):
                    problems.append('%s_%d: follow-up not reached by any choice' % (t['name'], i))
            if e.get('pop', 0) < 0 and not e.get('followup') and (t['minpop'] or 0) < 2:
                problems.append('%s_%d: population loss on a trigger without iMinPopulation' % (t['name'], i))
    for era in ERA_TITLES:
        if per_era[era] != 7:
            problems.append('era %s has %d triggers (want 7)' % (era, per_era[era]))
        if milestones[era] != 1:
            problems.append('era %s has %d milestones (want 1)' % (era, milestones[era]))
    if len(ART) > 10:
        problems.append('more than 10 pictures')
    unused = [a for a in ART if not any(t['art'] == a for t in TRIGGERS)]
    if unused:
        problems.append('pictures not used: %s' % unused)
    return problems


def table():
    rows = ['| Trigger | Era | Condition | iWeight | Choices |', '|---|---|---|---|---|']
    for t in TRIGGERS:
        cond = ', '.join(b.replace('BUILDING_', '') for b in t['buildings'])
        if t['minpop']:
            cond += '; size >= %d' % t['minpop']
        extra = [x[5:] for x in t['techs']]
        if extra:
            cond += '; needs ' + '+'.join(extra)
        cond += '; obsolete ' + '/'.join(x[5:] for x in t['obsolete'])
        if t['pickplayer']:
            cond += '; picks a met civ at peace'
            if t['other_tech']:
                cond += ' that knows ' + t['other_tech'][5:]
            if t['borders']:
                cond += ' and shares a border'
        rows.append('| %s | %s | %s | %d | %s |' % (t['name'], t['era'], cond, t['weight'], t['summary']))
    return '\n'.join(rows)


if __name__ == '__main__':
    probs = check()
    build()
    ne = sum(len(t['events']) for t in TRIGGERS)
    nf = sum(1 for t in TRIGGERS for e in t['events'] if e.get('followup'))
    print('triggers %d; events %d (choices %d, follow-ups %d); text keys %d; pictures %d' % (
        len(TRIGGERS), ne, ne - nf, nf, len(texts()), len(ART)))
    bw = [words(t['text']) for t in TRIGGERS]
    print('popup body words: min %d max %d mean %.0f' % (min(bw), max(bw), sum(bw) / float(len(bw))))
    for era in ERA_TITLES:
        print('  era %s: weight sum %d' % (era, sum(t['weight'] for t in TRIGGERS if t['era'] == era and t['weight'] > 0)))
    if '--table' in sys.argv:
        print(table())
    if probs:
        print('SELF-CHECK PROBLEMS: %d' % len(probs))
        for p in probs:
            print('  - ' + p)
        sys.exit(1)
    print('self-check OK')
