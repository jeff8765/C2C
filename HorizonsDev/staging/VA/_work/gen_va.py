# -*- coding: ascii -*-
"""Generator for Horizons batch VA (round 8 "Crescendo"): fourteen civics, two in each of the categories Government,
Rule, Power, Military, Religion, Society and Justice (round 7's category, installed).

    python gen_va.py

ONE table (CIVICS, filled by C(...)) holds every name, number and text. From it this script writes
    ..\\Modules\\Horizons\\Horizons_VA_CIV4CivicInfos.xml          14 civics (no civic option: all categories are live)
    ..\\XML\\GameText\\Modules\\Horizons\\Horizons_VA_CIV4GameText.xml
    ..\\art_VA.tsv                                                 14 icon requests
    table_VA.txt (here)                                           the short table for the notes and the hand-back
Edit here, re-run, then run verify_va.py. Do not hand-edit the generated files.
The writer is round 7's (staging\\TV\\_work\\gen_tv.py), extended by the attitude-line form of batch TI.

How an entry is written
    key       <NAME> of CIVIC_HZ_<NAME> (fixed by content\\r8\\CIVICS_PLAN_R8.tsv)
    option    category without CIVICOPTION_
    era, tech as in the plan (every VA civic has a technology: no tech-less civic in a live category)
    upkeep    LOW / MEDIUM / HIGH / EXTREME
    anarchy   iAnarchyLength: the most common value of the live non-default civics of the category (1 in all seven;
              verify_va.py rule L computes it from the live XML)
    eff       ordered (tag, value) list, the civic's effect lines. Value forms:
                int                                 scalar tags
                (f, p, c)                           YieldModifiers, CapitalYieldModifiers, TradeYieldModifiers
                (g, r, c, e)                        CommerceModifiers, CapitalCommerceModifiers, SpecialistExtraCommerces
                [(TYPE, n), ...]                    the pair lists (buildings, units, unit combats, specialists)
                [(PROPERTY, n), ...]                PropertyManipulators: per turn in every city (the live constant form)
                [(CIVIC, n, reason key), ...]       CivicAttitudeChanges: the AI that RUNS this civic feels n toward a
                                                    player who runs CIVIC (CvPlayerAI.cpp:26923-26947)
    ai        iAIWeight: the AI adds this number x its number of cities to its rating (CvPlayerAI.cpp:13150);
              2 to 10 on every civic with a property line (the AI cannot see properties), none elsewhere
    rev       tags that only act with the Revolution option (inert in the player's game), after a similar live civic
    flav      AI flavours (FLAVOR_ omitted)
    wltk      text key of the celebration message (Government civics only, as in the live file)
    pedia, strategy, icon=(subject, brief)
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
VA = os.path.dirname(HERE)
BATCH = 'VA'

CIVICS = []


def C(**k):
    CIVICS.append(k)


A = 'TXT_KEY_CIVIC_ATTITUDE_HZ_VA_'
# texts that are not name / pedia / strategy of a civic: a celebration message and the attitude reasons
# (live form of a reason: Civics_CIV4GameText.xml:1218, %D1_AttitudeChange: "...")
EXTRA_TEXT = [
    ('TXT_KEY_CIVIC_HZ_WE_LOVE_MARKET', 'We love the Market.'),
    (A + 'SWARMS', '%D1_AttitudeChange: "Your machines kill with no human hand on them"'),
]

# ====================================================================================================== GOVERNMENT
C(key='FUTARCHY', option='GOVERNMENT', name='Futarchy', era='NANOTECH', tech='TECH_CYBERSOCIAL_INTEGRATION', upkeep='MEDIUM',
  anarchy=1,
  eff=[('CommerceModifiers', (8, 7, 0, 0)),
       ('BuildingHappinessChanges', [('BUILDING_FUTARCHY_MARKET', 2)]),
       ('iWarWearinessModifier', 25),
       ('iNumCitiesMaintenanceModifier', 10)],
  rev=[('iRevIdxNational', -1), ('iRevIdxSwitchTo', 25), ('iRevDemocracyLevel', 10), ('bCanDoElection', 1)],
  flav=[('GOLD', 5), ('SCIENCE', 4)], wltk='TXT_KEY_CIVIC_HZ_WE_LOVE_MARKET',
  pedia="In 2000 the economist Robin Hanson proposed a form of government he called futarchy, summed up as: vote on values, "
        "but bet on beliefs. Elected representatives would only define a measure of national welfare. Whether a proposed law "
        "would raise it would be settled by markets, in which traders buy and sell contracts that pay out according to the "
        "welfare figure measured years later, with the law and without it; the law passes if the markets price it higher. "
        "Hanson pointed to the Iowa Electronic Markets, which since 1988 had often forecast American elections better than "
        "the polls. A first trial ran into politics in 2003, when the Pentagon cancelled a market on Middle Eastern affairs "
        "after two senators denounced it as betting on terrorism. Critics fear that the rich could move the prices and that "
        "any single welfare number invites gaming.",
  strategy="Markets steer policy: gold and research rise in every city and each Futarchy Market makes its city happier. "
           "Markets punish failure, so war weariness climbs, and every extra city adds maintenance.",
  icon=('A ballot box with a forked price line',
        'A plain grey ballot box seen from the front; out of its slot rises a bright price-chart line that splits into two '
        'branches, one climbing in green, one falling in red. Grey box, green and red lines on a dark blue ground; the fork '
        'is the shape that must read at 48 pixels.'))

C(key='DEMARCHY', option='GOVERNMENT', name='Demarchy', era='TRANSHUMAN', tech='TECH_SOCIAL_CALCULUS', upkeep='HIGH', anarchy=1,
  ai=4,
  eff=[('iCivicHappiness', 3),
       ('PropertyManipulators', [('PROPERTY_CRIME', -8)]),
       ('YieldModifiers', (0, -2, 0)),
       ('iDistanceMaintenanceModifier', 10)],
  rev=[('iRevIdxLocal', -2), ('iRevIdxNational', -2), ('iRevIdxSwitchTo', 25), ('iRevDemocracyLevel', 20)],
  flav=[('CULTURE', 3), ('GROWTH', 3)], wltk='TXT_KEY_CIVIC_HZ_WE_LOVE_ASSEMBLY',
  pedia="Athens filled its council of five hundred and most of its offices by lot, and drew its jurors with a stone allotment "
        "machine, the kleroterion. In 1985 the Australian philosopher John Burnheim proposed to bring the method back in his "
        "book Is Democracy Possible? He would replace the single state of parties and elections with many specialised "
        "bodies, one for each public function such as water, schools or transport, each staffed by citizens chosen by lot so "
        "as to be a fair sample of those affected. He called the system demarchy, borrowing a word that Friedrich Hayek had "
        "used in another sense. Panels drawn by lot have since advised governments: in British Columbia on electoral reform "
        "in 2004, in Ireland from 2016 before a referendum on abortion. Nobody knows in advance whom to bribe. The price is "
        "time, since amateurs must learn each matter afresh.",
  strategy="Citizens chosen by lot run public affairs: every city is happier and crime falls. Panels need time and pay, so "
           "production dips and distant cities cost more to run.",
  icon=('A stone allotment machine with black and white balls',
        'An upright slab of pale stone pierced with neat rows of narrow slots, a bronze tube down one side holding a column '
        'of black and white balls, as on the Athenian kleroterion. Pale stone, bronze and black and white on deep blue.'))

# ====================================================================================================== RULE
C(key='OPEN_GOVERNMENT', option='RULE', name='Open Government', era='INFORMATION', tech='TECH_HZ_E_GOVERNMENT', upkeep='MEDIUM',
  anarchy=1, ai=4,
  eff=[('PropertyManipulators', [('PROPERTY_CRIME', -6)]),
       ('iCivicHappiness', 1),
       ('CommerceModifiers', (0, 3, 0, -10)),
       ('iDistanceMaintenanceModifier', -10)],
  rev=[('iRevIdxLocal', -1), ('iRevIdxNational', -1), ('iRevIdxSwitchTo', 25), ('iRevDemocracyLevel', 5)],
  flav=[('GOLD', 2), ('SCIENCE', 2), ('GROWTH', 2)],
  pedia="In 1766 the Swedish parliament passed a Freedom of the Press Act that let any subject read the documents of the "
        "state, a cause argued by Anders Chydenius, a priest and deputy from Swedish Finland. The principle of public access "
        "is still part of the Swedish constitution. Other countries followed much later. The United States signed its "
        "Freedom of Information Act on 4 July 1966, and more than a hundred states now have laws of the kind. In September "
        "2011 eight governments, those of Brazil, Indonesia, Mexico, Norway, the Philippines, South Africa, the United "
        "Kingdom and the United States, founded the Open Government Partnership, whose members promise to publish more of "
        "what they do and to let citizens take part. Daylight makes bribes and waste harder to hide and lets the public find "
        "errors that officials miss. It also makes secrets hard to keep.",
  strategy="Public records keep officials honest: crime falls, people trust the state, research rises and distant cities "
           "cost less. Secrets are hard to keep, so espionage suffers badly.",
  icon=('A ministry building made of clear glass',
        'A classical government building with columns and a pediment, drawn entirely in clear glass, so that shelves of '
        'files and desks are plainly visible inside. Pale cyan glass edges, warm amber files, on a dark slate ground.'))

C(key='POLYCENTRIC_GOVERNANCE', option='RULE', name='Polycentric Governance', era='GALACTIC', tech='TECH_COLONY_GOVERNANCE',
  upkeep='HIGH', anarchy=1,
  eff=[('iTradeRoutes', 1),
       ('CapitalCommerceModifiers', (-5, -5, -5, 0)),
       ('iNumCitiesMaintenanceModifier', -15),
       ('iDistanceMaintenanceModifier', -15)],
  rev=[('iRevIdxLocal', -2), ('iRevIdxSwitchTo', 10)],
  flav=[('GOLD', 3), ('GROWTH', 3)],
  pedia="In 1961 the political scientists Vincent Ostrom, Charles Tiebout and Robert Warren challenged the reformers who "
        "wanted to merge the many cities, counties and special districts of an American metropolis into one government. The "
        "tangle, they argued, was a polycentric system: many centres of decision, formally independent of each other, which "
        "compete, contract and settle their quarrels without a single master, each working at the scale that suits its "
        "service. In the 1970s Elinor Ostrom and her colleagues at Indiana University studied the police of Indianapolis, "
        "Chicago and other cities and found that small local forces often served residents as well as large ones. Her work on "
        "fisheries, forests and irrigation, summed up in Governing the Commons (1990), won her the Nobel prize in economics "
        "in 2009. Among habitats spread across the Solar System, such a system lets each place rule what it knows. It leaves "
        "the capital weaker.",
  strategy="Many centres, no master: numerous and distant cities are cheap to run and each city opens another trade route. "
           "The capital loses its pull on gold, research and culture.",
  icon=('Overlapping coloured rings with no centre',
        'Five translucent rings of different sizes and colours (orange, teal, violet, gold, green) overlapping each other '
        'loosely, none of them in the middle and none larger than the rest, small points of light where they cross. Soft '
        'bright colours on a black starfield.'))

# ====================================================================================================== POWER
C(key='TRUSTEES_OF_POSTERITY', option='POWER', name='Trustees of Posterity', era='INFORMATION',
  tech='TECH_HZ_EXISTENTIAL_RISK_STUDIES', upkeep='MEDIUM', anarchy=1, ai=4,
  eff=[('iExtraHealth', 2),
       ('PropertyManipulators', [('PROPERTY_AIR_POLLUTION', -10), ('PROPERTY_WATER_POLLUTION', -10)]),
       ('iMilitaryProductionModifier', -15),
       ('iWarWearinessModifier', 20)],
  rev=[('iRevIdxNational', -1), ('iRevIdxSwitchTo', 10)],
  flav=[('GROWTH', 4), ('SCIENCE', 1)],
  pedia="Laws are made by the living for voters who are alive. Some parliaments have tried to give the unborn a voice. "
        "Finland's set up a Committee for the Future in 1993 and made it permanent in 2000. Israel's Knesset created a "
        "Commissioner for Future Generations in 2001, who could examine bills for their long-term effects; the post lapsed "
        "after one five-year term. Hungary named a parliamentary commissioner for future generations in 2008, chiefly to "
        "guard the environment, and from 2012 kept the office as a deputy of its ombudsman. Wales went furthest with its "
        "Well-being of Future Generations Act of 2015, which binds its public bodies to weigh the long term and set up a "
        "commissioner to hold them to it. Such offices favour health, clean air and slow, lasting work over quick returns, "
        "and they make any war harder to justify.",
  strategy="A voice for the unborn: cities are healthier and their air and water cleaner. Wars become hard to justify, so "
           "military units take longer to build and war weariness rises.",
  icon=('An hourglass with a sapling in its lower bulb',
        'A tall hourglass in a dark wooden frame; instead of sand, the lower bulb holds a small green sapling growing from '
        'a little soil, while a few grains still fall from the upper bulb. Wood brown, clear glass, fresh green on a pale '
        'dawn sky.'))

C(key='FRANCHISE_OF_MINDS', option='POWER', name='Franchise of Minds', era='TRANSHUMAN', tech='TECH_SAPIENTROIDS',
  upkeep='HIGH', anarchy=1,
  eff=[('FreeSpecialistCounts', [('SPECIALIST_SCIENTIST', 1)]),
       ('iGreatPeopleRateModifier', 15),
       ('iCivicHappiness', -1),
       ('iNumCitiesMaintenanceModifier', 10)],
  rev=[('iRevIdxLocal', 1), ('iRevIdxSwitchTo', 10), ('iRevDemocracyLevel', 15), ('bCanDoElection', 1)],
  flav=[('SCIENCE', 5), ('GROWTH', 1)],
  pedia="Every widening of the vote, to men without property, to women (New Zealand first, in 1893), to the peoples of "
        "former colonies, began with an argument about who counts. Machines have entered that argument. In 2017 the European "
        "Parliament asked the European Commission to consider a status of electronic persons for the most sophisticated "
        "robots, and in 2018 more than a hundred and fifty experts in law and robotics objected in an open letter. In 2020 "
        "the philosophers Carl Shulman and Nick Bostrom pointed to a difficulty no earlier franchise had met: a digital mind "
        "can be copied, so whoever can afford copies could manufacture voters. One remedy they named was that the maker of "
        "copies must share its own vote with them. A state that solves this gains the work and ideas of tireless synthetic "
        "citizens, and must persuade its born citizens that their vote still counts.",
  strategy="Synthetic minds vote and work: a free Scientist settles in every city and great people appear faster. The born "
           "resent sharing their vote, and testing each new mind for personhood makes every extra city costlier.",
  icon=('A ballot slip that is half paper, half circuit board',
        'One voting slip with a bold tick in a box; its left half is plain white paper, its right half turns seamlessly into '
        'a green circuit board with fine gold traces. White, green and gold on a deep blue ground.'))

# ====================================================================================================== MILITARY
C(key='DETERRENCE', option='MILITARY', name='Deterrence', era='ATOMIC', tech='TECH_FISSION', upkeep='HIGH', anarchy=1,
  eff=[('iWarWearinessModifier', -25),
       ('iFreeExperience', 3),
       ('iFreeUnitUpkeepMilitaryPopPercent', 25),     # review VA finding 2: the standing deterrent carried by the budget
       ('CommerceModifiers', (-5, 0, 0, 0))],
  rev=[('iRevIdxNational', -1), ('iRevIdxSwitchTo', -12)],
  flav=[('MILITARY', 5)],
  pedia="Within a year of Hiroshima the American strategist Bernard Brodie drew the conclusion in The Absolute Weapon "
        "(1946): \"Thus far the chief purpose of our military establishment has been to win wars. From now on its chief "
        "purpose must be to avert them.\" Deterrence rested on a threat that had to be believed and must never be carried out. "
        "The United States and the Soviet Union kept bombers on alert, missiles in hardened silos and, from November 1960, "
        "submarines at sea that no first strike could find, so that any attack would be answered. In 1962 the strategist "
        "Donald Brennan coined the mocking acronym MAD, for mutual assured destruction. Switzerland required shelters in new "
        "homes from 1963. The arsenals cost fortunes and were never fired in war; over Cuba in October 1962 the threat came "
        "within days of being tested.",
  strategy="An arsenal that must never be used: war weariness falls, troops kept on alert start with some experience, and "
           "the standing forces cost little upkeep. Keeping the arsenal ready drains gold from every city.",
  icon=('Two launch keys in a console, unturned',
        'A section of grey steel console with two brass keys standing in their locks side by side, far apart, both unturned, '
        'a small unlit red lamp between them. Steel grey, brass and one red dot on black; calm and symmetrical.'))

C(key='HUMAN_CONTROL', option='MILITARY', name='Meaningful Human Control', era='TRANSHUMAN', tech='TECH_ADVANCED_WARMACHINES',
  upkeep='HIGH', anarchy=1,
  eff=[('iFreeExperience', 5),
       ('iMilitaryProductionModifier', -10),
       ('iAttitudeShareMod', 1),
       ('CivicAttitudeChanges', [('CIVIC_AUTONOMOUS_SWARMS', -2, A + 'SWARMS')])],
  rev=[('iRevIdxLocal', -1), ('iRevIdxSwitchTo', -12)],
  flav=[('MILITARY', 4), ('CULTURE', 2)],
  pedia="On 26 September 1983 a Soviet early-warning satellite reported one American missile launched, then four more. The "
        "duty officer, Lieutenant Colonel Stanislav Petrov, judged it a false alarm and waited for proof that never came; "
        "sunlight on high clouds had fooled the sensors. Thirty years later, as weapons that could select and engage targets "
        "on their own came within reach, the British group Article 36 asked that every attack remain under meaningful human "
        "control. The Campaign to Stop Killer Robots took up the demand at its launch in London in April 2013, and states "
        "began to debate it at Geneva under the Convention on Certain Conventional Weapons in May 2014. In 2021 the "
        "International Committee of the Red Cross called for new rules to forbid unpredictable autonomous weapons and those "
        "made to target people. Armies under such rules move a little slower and pay for trained operators.",
  strategy="Every strike answers to a person: new units start as veterans, and nations that keep the same rule trust each "
           "other while those that field killing swarms are distrusted. Military units take longer to build.",
  icon=('A human hand holding back a robot arm by the wrist',
        'A bare human hand firmly gripping the wrist of a jointed steel robot arm and holding it still, seen close up from '
        'the side. Warm skin tones against cold grey steel, on a dark olive ground.'))

# ====================================================================================================== RELIGION
C(key='INTERFAITH_DIALOGUE', option='RELIGION', name='Interfaith Dialogue', era='ATOMIC', tech='TECH_GLOBALIZATION',
  upkeep='MEDIUM', anarchy=1,
  eff=[('bStateReligion', 1),
       ('iNonStateReligionHappiness', 1),
       ('CommerceModifiers', (0, 0, 5, 0)),
       ('iStateReligionGreatPeopleRateModifier', -10),
       ('iAttitudeShareMod', 1)],
  rev=[('iRevIdxLocal', -1), ('iRevIdxNational', -1), ('iRevIdxSwitchTo', -15), ('iRevReligiousFreedom', 8)],
  flav=[('RELIGION', 3), ('CULTURE', 3)],
  pedia="In September 1893, beside the World's Columbian Exposition, Chicago held a World's Parliament of Religions, where "
        "speakers of the faiths of Asia addressed a Western public as equals; the Hindu monk Swami Vivekananda opened with "
        "\"Sisters and Brothers of America\" and was cheered. Divided churches came together in the World Council of "
        "Churches, founded at Amsterdam in 1948. In 1965 the Second Vatican Council issued the declaration Nostra Aetate, "
        "which said that the Catholic Church rejects nothing that is true and holy in other religions, and deplored hatred "
        "of the Jews. In 2007 one hundred and thirty-eight Muslim scholars wrote to Christian leaders in A Common Word, "
        "appealing to the shared commandments to love God and one's neighbour. Dialogue does not merge the faiths. It teaches "
        "neighbours to honour each other, and it asks an established church to give up the claim to be the only voice.",
  strategy="The state faith remains, every other faith in a city adds contentment and culture rises. The state church no "
           "longer claims to be the only voice, so great people are born a little more slowly in its cities.",
  icon=('A round table with seven different chairs',
        'A round wooden table seen from directly above, with seven empty chairs around it, each of a different shape and '
        'colour (carved, plain, cushioned, a stool, a bench), all facing the centre. Warm wood on a deep red ground.'))

C(key='ECOTHEOLOGY', option='RELIGION', name='Ecotheology', era='NANOTECH', tech='TECH_ENVIRONMENTAL_ECONOMICS', upkeep='MEDIUM',
  anarchy=1, ai=4,
  eff=[('bStateReligion', 1),
       ('iExtraHealth', 2),
       ('PropertyManipulators', [('PROPERTY_AIR_POLLUTION', -15), ('PROPERTY_WATER_POLLUTION', -10)]),
       ('iStateReligionHappiness', 1),
       ('YieldModifiers', (0, -5, 0))],
  rev=[('iRevIdxSwitchTo', -10), ('iRevReligiousFreedom', 2)],
  flav=[('RELIGION', 3), ('GROWTH', 3)],
  pedia="In March 1967 the historian Lynn White argued in the journal Science that the ecological crisis had religious "
        "roots: Western Christianity, he wrote, had taught that nature has no reason to exist save to serve man. He proposed "
        "Francis of Assisi, who praised Brother Sun and preached to the birds, as a patron saint for ecologists, and in 1979 "
        "Pope John Paul II named Francis the patron of those who promote ecology. In 1986, at Assisi, representatives of "
        "Buddhism, Christianity, Hinduism, Islam and Judaism issued declarations on nature at the invitation of the WWF. Pope "
        "Francis made care for creation the subject of his encyclical Laudato si' in 2015, and that year Muslim scholars "
        "meeting in Istanbul adopted an Islamic Declaration on Global Climate Change. Churches planted trees and sold "
        "their shares in coal. A faith that counts restraint a duty asks its people to make and use less.",
  strategy="Care for creation as a duty of faith: cities are healthier, air and water cleaner and the state religion more "
           "beloved. Restraint costs production in every city.",
  icon=('A green leaf between hands pressed together in prayer',
        'Two hands pressed together palm to palm in prayer, seen from the side, with one bright green leaf held upright '
        'between them. Warm skin tones and vivid leaf green on a soft gold ground.'))

# ====================================================================================================== SOCIETY
C(key='MORPHOLOGICAL_FREEDOM', option='SOCIETY', name='Morphological Freedom', era='TRANSHUMAN', tech='TECH_TRANSHUMANISM',
  upkeep='HIGH', anarchy=1,
  eff=[('iPopulationgrowthratepercentage', -10),
       ('iGreatPeopleRateModifier', 15),
       ('iCivicHappiness', 2),
       ('CommerceModifiers', (0, 0, -5, 0))],
  rev=[('iRevIdxLocal', -1), ('iRevIdxSwitchTo', -10)],
  flav=[('GROWTH', 4), ('SCIENCE', 2)],
  pedia="The philosopher Max More gave the idea its name in 1993: morphological freedom, the ability to alter the form of "
        "one's body at will, by surgery, genetic engineering, nanotechnology or, one day, uploading. Anders Sandberg defended "
        "it in 2001 as an extension of the older right to one's own body: the freedom not to be changed against one's will "
        "carries with it the freedom to change oneself. Medicine had long since crossed the line between healing and "
        "enhancing, with implants that restore hearing and surgery chosen for its own sake. The law sets limits as well: the "
        "Charter of Fundamental Rights of the European Union, proclaimed in 2000, protects the integrity of the person and "
        "forbids eugenic practices. A society that leaves the shape of the body to each citizen gains the gifts of the "
        "enhanced, and must hold together people who no longer share one form.",
  strategy="The body is one's own to change: cities grow faster, great people appear sooner and the enhanced are content. "
           "Shared culture frays, and the clinics need a high upkeep.",
  icon=('A human outline half skin, half fine blue lattice',
        'A standing human figure in simple outline, front view, arms slightly apart; its left half is filled with warm skin '
        'tone, its right half with a fine glowing blue lattice of lines and nodes. Warm and cool halves on a black ground.'))

C(key='PLURAL_PERSONHOOD', option='SOCIETY', name='Plural Personhood', era='GALACTIC', tech='TECH_POSTHUMANISM',
  upkeep='EXTREME', anarchy=1,
  eff=[('CommerceModifiers', (0, 0, 10, 0)),
       ('iFreeSpecialist', 1),
       ('iCivicHappiness', 1),
       ('iNumCitiesMaintenanceModifier', 20)],
  rev=[('iRevIdxLocal', -1), ('iRevIdxSwitchTo', -10)],
  flav=[('CULTURE', 5), ('GROWTH', 2)],
  pedia="Law has long known persons that are not human beings: cities, churches and companies own land, sign contracts and "
        "go to court. In 1993 the philosophers Paola Cavalieri and Peter Singer launched the Great Ape Project, whose "
        "declaration asked that the great apes share three rights with us: life, liberty and freedom from torture. In "
        "November 2016 a court at Mendoza in Argentina declared the chimpanzee Cecilia a subject of non-human rights and "
        "sent her to a sanctuary in Brazil. New Zealand made the former Te Urewera National Park a legal person in 2014, and "
        "in 2017 the Te Awa Tupua Act made the Whanganui River one, with two guardians to speak for it, named by the Crown "
        "and by the iwi of the river. A law for persons born, uplifted and built is rich in what each brings, and costly: "
        "every kind needs its own advocates, courts and care.",
  strategy="Persons of every kind share one law: culture flourishes, every city gains a free specialist of its choice and "
           "contentment rises. Such a state is very expensive, in upkeep and in the cost of every city.",
  icon=('Three overlapping profiles: human, ape and machine',
        'Three heads in profile facing right, overlapping like a cameo: in front a human, behind it a chimpanzee, at the back '
        'a smooth machine head with a single glowing eye. Ivory, warm brown and steel blue on a deep green ground.'))

# ====================================================================================================== JUSTICE (round 7's category)
C(key='RESTORATIVE_JUSTICE', option='HZ_JUSTICE', name='Restorative Justice', era='INFORMATION', tech='TECH_COMPUTATIONAL_SOCIOLOGY',
  upkeep='MEDIUM', anarchy=1, ai=4,
  eff=[('PropertyManipulators', [('PROPERTY_CRIME', -5)]),
       ('iCivicPercentAnger', -5),
       ('CommerceModifiers', (-3, 0, 0, 0)),          # review VA finding 3: facilitators and conferences cost gold
       ('iNumCitiesMaintenanceModifier', -5)],
  rev=[],
  flav=[('GROWTH', 3), ('CULTURE', 2)],
  pedia="In 1974 two young men in Elmira, Ontario, went on a rampage, slashing tyres and smashing windows; they damaged "
        "the property of twenty-two people. The probation officer Mark Yantzi, a Mennonite volunteer, proposed that they "
        "meet each of their victims, and the judge in Kitchener agreed. They heard what the damage had meant and paid it "
        "back, and the case grew into the first victim-offender reconciliation programme. New Zealand made the idea law for "
        "young offenders in 1989, after Maori demands for a say over their children: offences too serious for a police "
        "warning now go to a family group conference, where offender, family, victim and police agree on a plan. The criminologist Howard Zehr described crime "
        "in Changing Lenses (1990) as harm done to people rather than an offence against the state. Victims tend to leave "
        "such meetings more satisfied. Against hardened and organised crime the method does little.",
  strategy="Offenders repair the harm they did: crime falls a little, a share of the unrest in every city disappears and "
           "the courts cost less. Facilitators cost gold, and the method does little against hardened crime.",
  icon=('A broken bowl mended with gold seams',
        'One simple clay bowl that was broken into several pieces and has been joined again, the cracks filled with bright '
        'gold lines, as in Japanese kintsugi repair. Earthy brown glaze and gold on a pale grey ground.'))

C(key='COGNITIVE_LIBERTY', option='HZ_JUSTICE', name='Cognitive Liberty', era='TRANSHUMAN', tech='TECH_NEURON_ENGINEERING',
  upkeep='HIGH', anarchy=1, ai=2,
  eff=[('iCivicHappiness', 2),
       ('CommerceModifiers', (0, 6, 0, -10)),
       ('PropertyManipulators', [('PROPERTY_CRIME', -2)])],
  rev=[],
  flav=[('SCIENCE', 4), ('CULTURE', 2)],
  pedia="Scanners and implants that can decode a little of what a person sees, says or intends have raised a new question: "
        "may a thought be searched? The Center for Cognitive Liberty and Ethics, founded in 2000, defined cognitive liberty "
        "as the right of each person to think independently and autonomously. In 2017 the ethicists Marcello Ienca and "
        "Roberto Andorno proposed four new human rights: cognitive liberty, mental privacy, mental integrity and "
        "psychological continuity. Chile acted first. An amendment to its constitution in October 2021 required that brain "
        "activity and the information drawn from it be protected, and in August 2023 its Supreme Court ordered a company to "
        "delete the brain data it had recorded from a former senator. Colorado protected neural data in 2024. A people that "
        "knows its thoughts are its own speaks and invents freely, and its police must work without machines that read "
        "minds.",
  strategy="Free minds think boldly: cities are happier and research rises. Without mind-reading machines police and spies "
           "lose their edge, so crime falls only a little and espionage drops.",
  icon=('A head in profile with a shield over the brain',
        'A human head in clean side profile, drawn in one colour, with a bright heraldic shield shape set where the brain '
        'would be, a few thin lines of light glancing off it. Deep violet head, silver shield, on a warm white ground.'))


# ---------------------------------------------------------------------------------------------------------------- writer
# live tag order of CIV4CivicInfos.xml (round 7's order.py), so that diffs against the core file stay readable
ORDER = ['CivicOptionType', 'Type', 'Description', 'Civilopedia', 'Strategy', 'Button', 'TechPrereq', 'iAnarchyLength', 'Upkeep',
         'iAIWeight', 'iGreatPeopleRateModifier', 'iGreatGeneralRateModifier', 'iStateReligionGreatPeopleRateModifier',
         'iDistanceMaintenanceModifier', 'iNumCitiesMaintenanceModifier', 'iHomeAreaMaintenanceModifier',
         'iOtherAreaMaintenanceModifier', 'iCorporationMaintenanceModifier', 'iExtraHealth', 'iFreeExperience',
         'iWorkerSpeedModifier', 'iImprovementUpgradeRateModifier', 'iMilitaryProductionModifier',
         'iFreeUnitUpkeepMilitaryPopPercent', 'iHappyPerMilitaryUnit', 'iMaxConscript', 'iExpInBorderModifier',
         'iLargestCityHappiness', 'iCivicHappiness', 'iWarWearinessModifier', 'iFreeSpecialist', 'iTradeRoutes', 'bNoForeignTrade',
         'bNoCorporations', 'bNoForeignCorporations', 'iCivicPercentAnger', 'bStateReligion', 'bNoNonStateReligionSpread',
         'iStateReligionHappiness', 'iNonStateReligionHappiness', 'iStateReligionUnitProductionModifier',
         'iStateReligionBuildingProductionModifier', 'iStateReligionFreeExperience', 'YieldModifiers', 'CapitalYieldModifiers',
         'TradeYieldModifiers', 'CommerceModifiers', 'CapitalCommerceModifiers', 'SpecialistExtraCommerces',
         'SpecialistCommercePercentChanges', 'Hurrys', 'SpecialistValids', 'BuildingHappinessChanges', 'BuildingHealthChanges',
         'ImprovementYieldChanges', 'PropertyManipulators', 'bUpgradeAnywhere', 'iRevIdxLocal', 'iRevIdxNational',
         'iRevIdxSwitchTo', 'iRevReligiousFreedom', 'iRevLaborFreedom', 'iRevEnvironmentalProtection', 'iRevDemocracyLevel',
         'bCommunism', 'bCanDoElection', 'iNationalCaptureProbabilityModifier', 'iNationalCaptureResistanceModifier',
         'WeLoveTheKing', 'iAttitudeShareMod', 'UnitCombatProductionModifiers', 'BuildingProductionModifiers',
         'iForeignTradeRouteModifier', 'UnitProductionModifiers', 'CivicAttitudeChanges', 'iPopulationgrowthratepercentage',
         'iFreeUnitUpkeepCivilianPopPercent', 'Flavors', 'FreeSpecialistCounts']

YIELD3 = ('YieldModifiers', 'CapitalYieldModifiers', 'TradeYieldModifiers')
COMM4 = ('CommerceModifiers', 'CapitalCommerceModifiers', 'SpecialistExtraCommerces')
PAIRS = {  # tag -> (entry element, type element, value element)
    'BuildingHappinessChanges': ('BuildingHappinessChange', 'BuildingType', 'iHappinessChange'),
    'BuildingHealthChanges': ('BuildingHealthChange', 'BuildingType', 'iHealthChange'),
    'BuildingProductionModifiers': ('BuildingProductionModifier', 'BuildingType', 'iProductionModifier'),
    'UnitProductionModifiers': ('UnitProductionModifier', 'UnitType', 'iProductionModifier'),
    'UnitCombatProductionModifiers': ('UnitCombatProductionModifier', 'UnitCombatType', 'iProductionModifier'),
    'SpecialistValids': ('SpecialistValid', 'SpecialistType', 'bValid'),
    'FreeSpecialistCounts': ('FreeSpecialistCount', 'SpecialistType', 'iFreeSpecialistCount'),
    'Hurrys': ('Hurry', 'HurryType', 'bHurry'),
    'Flavors': ('Flavor', 'FlavorType', 'iFlavor'),
}


def xml_value(tag, v):
    """table value -> nested (tag, value) structure for emit()"""
    if tag in YIELD3:
        assert len(v) == 3, tag
        return [('iYield', x) for x in v]
    if tag in COMM4:
        assert len(v) == 4, tag
        return [('iCommerce', x) for x in v]
    if tag in PAIRS:
        ent, a, b = PAIRS[tag]
        return [(ent, [(a, t), (b, n)]) for t, n in v]
    if tag == 'CivicAttitudeChanges':          # live shape: CIV4CivicInfos.xml, CIVIC_MONARCHY
        return [('CivicAttitudeChange', [('CivicType', c), ('iAttitudeChange', n), ('Description', k)]) for c, n, k in v]
    if tag == 'PropertyManipulators':
        return [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', p),
                                    ('GameObjectType', 'GAMEOBJECT_CITY'), ('RelationType', 'RELATION_ASSOCIATED'),
                                    ('iAmountPerTurn', n)]) for p, n in v]
    assert isinstance(v, (int, str)), (tag, v)
    return v


def emit(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, list):
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v:
            emit(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    else:
        out.append('%s<%s>%s</%s>' % (t, tag, v, tag))


def civic_tags(e):
    """All tags of one civic as an ordered list of (tag, table value)."""
    t = 'CIVIC_HZ_' + e['key']
    assert e['tech'], '%s: every VA civic needs a technology (live categories)' % t
    d = [('CivicOptionType', 'CIVICOPTION_' + e['option']), ('Type', t), ('Description', 'TXT_KEY_' + t),
         ('Civilopedia', 'TXT_KEY_%s_PEDIA' % t), ('Strategy', 'TXT_KEY_%s_STRATEGY' % t),
         ('Button', 'Art/Interface/Buttons/Horizons/hz_civic_%s.dds' % e['key'].lower()),
         ('TechPrereq', e['tech']), ('iAnarchyLength', e['anarchy']), ('Upkeep', 'UPKEEP_' + e['upkeep'])]
    if e.get('ai'):
        d.append(('iAIWeight', e['ai']))
    d += list(e['eff']) + list(e['rev'])
    if e.get('wltk'):
        d.append(('WeLoveTheKing', e['wltk']))
    if e['flav']:
        d.append(('Flavors', [('FLAVOR_' + f, n) for f, n in e['flav']]))
    names = [k for k, _ in d]
    assert len(names) == len(set(names)), '%s: a tag twice' % t
    for k in names:
        assert k in ORDER, '%s: tag %s has no place in ORDER' % (t, k)
    d.sort(key=lambda kv: ORDER.index(kv[0]))
    return d


def civic_xml(e):
    out = ['\t\t<CivicInfo>']
    for tag, v in civic_tags(e):
        emit(out, 3, tag, xml_value(tag, v))
    out.append('\t\t</CivicInfo>')
    return out


# ---------------------------------------------------------------------------------------------------------------- short forms
def short(tag, v):
    s = {'iCivicHappiness': '%+d happy', 'iLargestCityHappiness': '%+d happy in the largest cities',
         'iDistanceMaintenanceModifier': 'distance maintenance %+d', 'iNumCitiesMaintenanceModifier': 'city-count maintenance %+d',
         'iWarWearinessModifier': 'war weariness %+d', 'iMilitaryProductionModifier': 'military production %+d',
         'iGreatPeopleRateModifier': 'great people %+d', 'iGreatGeneralRateModifier': 'great generals %+d',
         'iFreeExperience': '%+d XP', 'iCivicPercentAnger': 'anger %+d percent of citizens',
         'iWorkerSpeedModifier': 'workers %+d', 'iImprovementUpgradeRateModifier': 'improvement growth %+d',
         'iStateReligionHappiness': '%+d happy with the state religion', 'iNonStateReligionHappiness': '%+d happy per other religion',
         'iStateReligionGreatPeopleRateModifier': 'state religion great people %+d', 'iExtraHealth': '%+d health',
         'iFreeSpecialist': '%d free specialist of any kind', 'iExpInBorderModifier': 'experience inside own borders %+d percent',
         'iFreeUnitUpkeepMilitaryPopPercent': 'free military upkeep %d per 100 citizens',
'iAttitudeShareMod': 'AI attitude %+d between players of this civic',
         'iPopulationgrowthratepercentage': 'food to grow %+d percent'}
    if tag in s:
        return s[tag] % v
    if tag == 'bStateReligion':
        return 'state religion'
    if tag == 'iTradeRoutes':
        return '%+d trade route%s' % (v, '' if abs(v) == 1 else 's')
    if tag in YIELD3:
        return {'YieldModifiers': 'yields', 'CapitalYieldModifiers': 'capital yields', 'TradeYieldModifiers': 'trade yields'}[tag] + \
            ' %s (F/P/C)' % '/'.join('%+d' % x if x else '0' for x in v)
    if tag in COMM4:
        return {'CommerceModifiers': 'commerce', 'CapitalCommerceModifiers': 'capital commerce',
                'SpecialistExtraCommerces': 'per specialist'}[tag] + ' %s (G/R/C/E)' % '/'.join('%+d' % x if x else '0' for x in v)
    if tag == 'PropertyManipulators':
        return ', '.join('%s %+d' % (p.replace('PROPERTY_', '').lower().replace('_', ' '), n) for p, n in v)
    if tag == 'CivicAttitudeChanges':
        return '; '.join('AI attitude %+d toward %s' % (n, c.replace('CIVIC_', '').replace('_', ' ').title()) for c, n, k in v)
    if tag == 'FreeSpecialistCounts':
        return ', '.join('%d free %s%s' % (n, t.replace('SPECIALIST_', '').title(), '' if n == 1 else 's') for t, n in v)
    if tag == 'SpecialistValids':
        return ', '.join('unlimited %ss' % t.replace('SPECIALIST_', '').title() for t, n in v)
    if tag in PAIRS:
        word = {'BuildingHappinessChanges': 'happy', 'BuildingHealthChanges': 'health', 'BuildingProductionModifiers': 'production',
                'UnitProductionModifiers': 'production', 'UnitCombatProductionModifiers': 'production'}[tag]
        names = [t.split('_', 1)[1].replace('_', ' ').title() for t, n in v]
        vals = set(n for t, n in v)
        if len(vals) == 1:
            return '%s: %+d %s' % (' / '.join(names), list(vals)[0], word)
        return '; '.join('%s %+d %s' % (nm, n, word) for nm, (t, n) in zip(names, v))
    return '%s %s' % (tag, v)


def summary(e):
    parts = [short(k, v) for k, v in e['eff']]
    if e.get('ai'):
        parts.append('AI weight %d' % e['ai'])
    return '; '.join(parts)


# ---------------------------------------------------------------------------------------------------------------- checks + main
def words(s):
    return len(s.split())


def sentences(s):
    return len(re.findall(r'[.!?](\s|$)', s))


def main():
    problems = []
    seen = set()
    for e in CIVICS:
        k = e['key']
        if k in seen:
            problems.append('duplicate key ' + k)
        seen.add(k)
        for label, s in (('name', e['name']), ('pedia', e['pedia']), ('strategy', e['strategy']), ('icon subject', e['icon'][0]),
                         ('icon brief', e['icon'][1])):
            if any(ord(ch) > 126 or ord(ch) < 32 for ch in s) or any(ch in s for ch in '%<>&'):
                problems.append('%s %s: bad character' % (k, label))
            if '--' in s:
                problems.append('%s %s: double hyphen' % (k, label))
        if not 90 <= words(e['pedia']) <= 150:
            problems.append('%s pedia has %d words (90-150)' % (k, words(e['pedia'])))
        if re.search(r'\d', e['strategy']):
            problems.append('%s strategy has a digit' % k)
        if not 1 <= sentences(e['strategy']) <= 2:
            problems.append('%s strategy has %d sentences' % (k, sentences(e['strategy'])))
        if words(e['strategy']) > 45:
            problems.append('%s strategy has %d words (at most 45)' % (k, words(e['strategy'])))
    for k, v in EXTRA_TEXT:
        if any(ord(ch) > 126 or ord(ch) < 32 for ch in v) or any(ch in v for ch in '<>&'):
            problems.append('%s: bad character' % k)
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)
        sys.exit(1)

    mod = os.path.join(VA, 'Modules', 'Horizons')
    txt = os.path.join(VA, 'XML', 'GameText', 'Modules', 'Horizons')
    for p in (mod, txt):
        if not os.path.isdir(p):
            os.makedirs(p)

    def write(path, lines):
        open(path, 'w', encoding='ascii', newline='\n').write('\n'.join(lines) + '\n')

    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch VA (round 8 "Crescendo"): %d civics, two in each of the categories Government, Rule, '
           'Power, Military, Religion, Society and Justice. Generated by _work\\gen_va.py - do not edit by hand. -->' % len(CIVICS),
           '<Civ4CivicInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">', '\t<CivicInfos>']
    for e in CIVICS:
        xml += civic_xml(e)
    xml += ['\t</CivicInfos>', '</Civ4CivicInfos>']
    write(os.path.join(mod, 'Horizons_VA_CIV4CivicInfos.xml'), xml)

    t = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

    def text(k, v):
        t.extend(['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>'])
    for e in CIVICS:
        k = 'TXT_KEY_CIVIC_HZ_' + e['key']
        text(k, e['name'])
        text(k + '_PEDIA', e['pedia'])
        text(k + '_STRATEGY', e['strategy'])
    for k, v in EXTRA_TEXT:
        text(k, v)
    t.append('</Civ4GameText>')
    write(os.path.join(txt, 'Horizons_VA_CIV4GameText.xml'), t)

    rows = ['id\tkind\tsubject\tbrief']
    for e in CIVICS:
        cat = 'Justice' if e['option'] == 'HZ_JUSTICE' else e['option'].title()
        rows.append('\t'.join(('hz_civic_' + e['key'].lower(), 'icon', e['icon'][0],
                               'Civic button for "%s" (category %s). %s One bold symbol, no text, readable at 48 pixels.'
                               % (e['name'], cat, e['icon'][1]))))
    write(os.path.join(VA, 'art_VA.tsv'), rows)

    tab = ['category\tname\ttype\tera\ttech\tupkeep\tanarchy\teffects']
    for e in CIVICS:
        tab.append('\t'.join(('Justice' if e['option'] == 'HZ_JUSTICE' else e['option'].title(), e['name'], 'CIVIC_HZ_' + e['key'],
                              e['era'].title(), e['tech'], e['upkeep'], str(e['anarchy']), summary(e))))
    write(os.path.join(HERE, 'table_VA.txt'), tab)

    print('civics %d; text keys %d; art rows %d' % (len(CIVICS), 3 * len(CIVICS) + len(EXTRA_TEXT), len(rows) - 1))
    for e in CIVICS:
        print('  %-10s %-24s %-11s %-34s %-7s pedia %3d w  strategy %2d w / %d s  | %s' % (
            e['option'].replace('HZ_', ''), e['name'], e['era'].title(), e['tech'], e['upkeep'],
            words(e['pedia']), words(e['strategy']), sentences(e['strategy']), summary(e)))
    print('written: Horizons_VA_CIV4CivicInfos.xml, Horizons_VA_CIV4GameText.xml, art_VA.tsv, _work\\table_VA.txt')


if __name__ == '__main__':
    main()
