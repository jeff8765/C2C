# -*- coding: ascii -*-
"""Generator for batch ZX (round 14 "Cavalcade", civics V3): 17 SIDEGRADES from column 120 in live categories - the V3 rows
of content\\r14\\plan\\civics_r14.tsv (decision 11's two optional replacement rows are not used, see notes_ZX.md).

    python gen_zx.py        writes Modules\\Horizons\\Horizons_ZX_CIV4CivicInfos.xml, the GameText file, _work\\art_ZX.tsv,
                            _work\\table_ZX.txt (writer: ..\\..\\ZV\\_work\\civwriter_r14.py)
    then python ..\\..\\ZV\\_work\\side_r14.py ZX   (sidegrade test against both live neighbours, 16 and 160 cities)

ONE table (CIVICS, filled by C(...)) holds every name, number and text. Rules of the numbers as in gen_zw.py (notes_ZX.md):
2-4 lines + upkeep, a real trade against both live neighbours, the category's anarchy and conventions (Garbage attitude block,
Workforce modern specialists + free labour, Currency gold hurry), iAIWeight only where a main line is invisible to the AI.
"""
import os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'ZV', '_work'))
import civwriter_r14 as W

BATCH = 'ZX'
CIVICS = []


def C(**k):
    CIVICS.append(k)


GARBAGE_BLOCK = [('CIVIC_WASTE_TO_SEA', -1, 'TXT_KEY_CIVIC_ATTITUDE_SEA_TRASH_TO_EVERYONE'),
                 ('CIVIC_WASTE_EXPORTATION', -1, 'TXT_KEY_CIVIC_ATTITUDE_EXPORT_TRASH_TO_EVERYONE')]
MODERN_WORK = [('SPECIALIST_SCIENTIST', 1), ('SPECIALIST_ENGINEER', 1), ('SPECIALIST_MERCHANT', 1), ('SPECIALIST_DOCTOR', 1)]
FREE_LABOUR = [('BUILDING_WORLDVIEW_SLAVERY_ACTIVE', -3), ('BUILDING_EFFECT_EMANCIPATION_PROCLAMATION', 1)]
GOLD_HURRY = [('HURRY_GOLD', 1)]

# ========================================================================================================== RELIGION
# live: Interfaith Dialogue 103 | (here 125) | Liberation Theology 137
C(key='SEEKER_SPIRITUALITY', option='RELIGION', optname='Religion', kind='sidegrade', name='Seeker Spirituality',
  tech='TECH_ONLINE_COMMUNITY', upkeep='LOW', anarchy=1,
  eff=[('iGreatPeopleRateModifier', 5), ('iNonStateReligionHappiness', 1), ('CommerceModifiers', (0, 0, 4, 0))],
  flav=[('CULTURE', 3), ('SCIENCE', 1)],
  pedia="Spiritual but not religious is a phrase many people use for a life of faith or inner search that does not treat "
        "organised religion as its only path. In contemporary usage spirituality has come to mean the interior life of the "
        "individual, and scholars link the trend to deinstitutionalisation, individualisation and globalisation; it may "
        "have begun with a new Romantic movement in the 1960s. A book of 2000, Spiritual but not Religious, described it "
        "as a movement in America. A Pew Research Center study found that the share of "
        "Americans who identify with no religion rose from 15 percent in 2007 to 20 percent in 2012, and it continues to "
        "grow. Seekers draw on many traditions rather than one church, and a state that lets them seek keeps no official "
        "faith.",
  strategy="Faith becomes a personal search: believers of every religion are content and culture and great people "
           "grow, but no state religion is kept.",
  icon=("A lantern on an open path under stars",
        "A small glowing lantern held up on a winding open path under a starry sky, faint symbols of many faiths in the "
        "stars. Indigo, gold and soft white."))

# ========================================================================================================== CURRENCY
# live: Digital 123 | (here 125) | Cryptocurrency 126 | Clearing Union 149
C(key='INFLATION_TARGETING', option='CURRENCY', optname='Currency', kind='sidegrade', name='Inflation Targeting',
  tech='TECH_DERIVATIVES', upkeep='MEDIUM', anarchy=1,
  eff=[('iCivicHappiness', 1), ('iTradeRoutes', 1), ('CommerceModifiers', (4, 0, 0, 0))],
  conv=[('Hurrys', GOLD_HURRY)],
  flav=[('GOLD', 3)],
  pedia="Under inflation targeting a central bank announces a target for the rise in prices and sets its interest rates to "
        "meet it. New Zealand pioneered the method: in March 1990 the government and the Reserve Bank of New Zealand "
        "adopted a Policy Target Agreement under which the bank would keep inflation within a range of 0 to 2 percent. "
        "Canada and the United Kingdom followed in the early 1990s, the first three countries with fully fledged "
        "inflation targets, although Germany had adopted many elements of the approach earlier. Older proposals had "
        "already sought to target prices while keeping the gold standard. The method gives savers, workers and firms a "
        "stable measure for their contracts; its price is that the bank must raise rates and slow the economy whenever "
        "prices run ahead of the target.",
  strategy="The central bank holds prices steady: people are more content and gold flows well at a moderate upkeep, but "
           "commerce lacks the reach of Digital money or Cryptocurrency.",
  icon=("A thermometer of prices held at a steady line",
        "A coin-shaped gauge with a needle held exactly on a marked target line, a small bank column beside it. Silver, "
        "deep green and one red target mark."))

# ========================================================================================================= WORKFORCE
# live: Teleoperated Labor 134 | (here 141) | Automated 147
C(key='FOUR_DAY_WEEK', option='WORKFORCE', optname='Workforce', kind='sidegrade', name='Four-Day Week',
  tech='TECH_AUTOMATED_ROBOTICS', upkeep='MEDIUM', anarchy=1,
  eff=[('iExtraHealth', 1), ('iCivicHappiness', 2), ('YieldModifiers', (0, -4, 0))],
  conv=[('SpecialistValids', MODERN_WORK), ('BuildingHappinessChanges', FREE_LABOUR)],
  flav=[('GROWTH', 3)],
  pedia="The four-day week cuts the working week to four days, often on the 100-80-100 model: full pay for eighty percent "
        "of the time, in exchange for a promise to keep full productivity. Trials, mostly in office work, have reported a "
        "better balance between work and life, lower stress and higher productivity, though experts doubt that the "
        "gains carry over to manual work, where little time is wasted and workers would have to work faster. Belgium allowed employees to "
        "ask to compress their 38-hour week into four days, and the annual economic policy guidelines of the Japanese "
        "government in 2021 recommended that companies let workers choose a four-day week. In 1930 John Maynard Keynes "
        "had predicted that rising productivity would make a 15-hour week possible within a couple of generations.",
  strategy="Workers keep their pay for a four-day week: cities grow happier and healthier, but production falls compared "
           "with Teleoperated Labor.",
  icon=("A calendar week with the fifth day crossed into a sun",
        "A desk calendar week with four working days marked and the fifth day turned into a bright sun with a park bench. "
        "Blue, white and warm yellow."))

# ======================================================================================================= IMMIGRATION
# live: Points-Based Immigration 109 | (here 124, 129) | Climate Passport 139
C(key='FREE_MOVEMENT_AREA', option='IMMIGRATION', optname='Immigration', kind='sidegrade', name='Free Movement Area',
  tech='TECH_HZ_E_GOVERNMENT', upkeep='HIGH', anarchy=0,
  eff=[('iTradeRoutes', 1), ('TradeYieldModifiers', (0, 0, 5)), ('CommerceModifiers', (3, 0, 0, 0)),  # r14-rev-c: + gold 3
       ('PropertyManipulators', [('PROPERTY_CRIME', 2)]),
       ('iPopulationgrowthratepercentage', -5)],
  flav=[('GOLD', 3), ('GROWTH', 2)],
  pedia="In a free movement area the citizens of several states may travel, live and work across their common borders "
        "without passports or permits. In 1952 Denmark, Norway, Sweden and Finland abolished passports for travel between "
        "them; from 1 July 1954 their citizens could reside and work in any of the four without a permit, and Iceland "
        "implemented the agreement in 1966. Europe followed on a larger scale with the Schengen Agreement of 1985 and the "
        "Schengen Convention of 1990, both signed at Schengen in Luxembourg, and twenty-nine European countries have now "
        "abolished controls at their common borders. Free movement lets workers and trade flow to where they are needed, "
        "but it also lets crime cross more easily and leaves each state less control over who arrives.",
  strategy="Borders open among partners: you gain a trade route, trade and gold pay more and cities grow faster, but a little "
           "more crime slips across.",
  icon=("An open border barrier between two flags",
        "A raised red and white border barrier with an empty guard booth, travellers and a lorry passing freely between "
        "two plain flags. Blue and gold on pale grey."))

C(key='REGULARIZATION', option='IMMIGRATION', optname='Immigration', kind='sidegrade', name='Regularization',
  tech='TECH_HZ_DIGITAL_RIGHTS', upkeep='MEDIUM', anarchy=0,
  eff=[('iCivicHappiness', 1), ('YieldModifiers', (0, -2, 0)), ('CommerceModifiers', (4, 0, 0, 0))],
  flav=[('GOLD', 3), ('GROWTH', 1)],
  pedia="Regularization gives legal status to immigrants who live and work in a country without permission, so that they "
        "can work openly and pay taxes. The largest example is the Immigration Reform and Control Act, signed by President "
        "Ronald Reagan on 6 November 1986. It legalised most undocumented immigrants who had arrived before 1 January "
        "1982; nearly three million people applied, and about 2.7 million were finally approved for permanent residence. "
        "In exchange the law set fines for employers who hired workers without papers, although a protection clause "
        "freed employers from checking whether the documents they were shown were valid, and resistance to the fines "
        "faded. A regularized worker pays taxes and can complain about abuse, while employers lose their cheapest "
        "labour.",
  strategy="Workers without papers become legal residents: cities are more content and taxes bring gold, but employers "
           "lose cheap labour and production falls a little.",
  icon=("A worker receiving an identity card",
        "A worker in overalls receiving a plain identity card with a photo from an outstretched official hand, a tax "
        "stamp in the corner. Teal, brown and white."))

# ======================================================================================================= AGRICULTURE
# live: Lab-Grown Food 141 | (here 146, 153) | Bioregenerative Farming 159
C(key='REGENERATIVE_AGRICULTURE', option='AGRICULTURE', optname='Agriculture', kind='sidegrade',
  name='Regenerative Agriculture', tech='TECH_HZ_CARBON_CAPTURE', upkeep='MEDIUM', anarchy=1, ai=3,
  eff=[('iExtraHealth', 2), ('YieldModifiers', (-3, 0, 0)),  # r14-rev-c: pollution was -10 / -10
       ('PropertyManipulators', [('PROPERTY_AIR_POLLUTION', -15), ('PROPERTY_WATER_POLLUTION', -15)])],
  flav=[('GROWTH', 3)],
  pedia="Regenerative agriculture aims to rebuild topsoil, increase biodiversity, strengthen the services of ecosystems "
        "and store carbon in the soil, so that farms become more resilient to a changing climate. The Rodale Institute "
        "began to use the term in the early 1980s, and the Regenerative Agriculture Association formed by Rodale "
        "Publishing printed books on the subject in 1987 and 1988. Its practices include recycling farm waste, adding "
        "compost, cover cropping, integrating livestock and reduced tillage. A review of 2020 of 229 journal articles and "
        "25 practitioner websites found that the term lacked both a legal definition and a broadly accepted one, and its "
        "authors advised defining it carefully for each purpose. Healthier soil and cleaner water cost some yield while "
        "the land recovers.",
  strategy="Farms rebuild their soil: cities are healthier and pollution falls, but food is a little scarcer than under "
           "Lab-Grown Food.",
  icon=("A spade of dark soil with roots and a worm",
        "A spade lifting a slice of dark crumbly soil full of roots and an earthworm, green cover crops above. Earth "
        "brown and fresh green."))

C(key='LAND_SPARING', option='AGRICULTURE', optname='Agriculture', kind='sidegrade', name='Land Sparing',
  tech='TECH_ARTIFICIAL_PHOTOSYNTHESIS', upkeep='HIGH', anarchy=1,
  eff=[('iCivicHappiness', 1), ('CommerceModifiers', (-2, 0, 0, 0)), ('ImprovementYieldChanges', [('IMPROVEMENT_FARM', (2, 0, 0))])],
  flav=[('GROWTH', 4)],
  pedia="Land sparing is one of two answers to the conflict between farming and wild nature. Wildlife-friendly farming, or "
        "land sharing, keeps nature on the farm and accepts lower yields; land sparing instead farms the cultivated land "
        "for the highest yield it can give and leaves the land saved by those yields to the conservation of "
        "biodiversity. The two strategies were set side by side in a study of 2005. The case for sparing rests on the "
        "fall in yield that wildlife-friendly methods usually bring: if each field feeds more people, fewer fields are "
        "needed, and the rest can return to forest, wetland or meadow. In this way producers and conservationists can work "
        "toward the same goal, though intensive farming has its own costs in inputs and capital.",
  strategy="Farm fewer fields harder and give the rest back to nature: every farm yields much more food and people enjoy "
           "the wild land, at a high upkeep and some gold.",
  icon=("A dense field beside a wild forest",
        "A compact, intensely green crop field with a sharp edge, beyond it an untouched forest with a deer. Bright green "
        "against deep forest green."))

# =========================================================================================================== GARBAGE
# live: Recycled 109 | (here 125) | Debris Mitigation 127 | Producer Responsibility 131 | (here 147) | Off-Planet Dumping 148
C(key='HAZARDOUS_WASTE_MANIFESTS', option='GARBAGE', optname='Garbage', kind='sidegrade', name='Hazardous Waste Manifests',
  tech='TECH_ECOLOGICAL_ENGINEERING', upkeep='HIGH', anarchy=0, ai=3,
  eff=[('iExtraHealth', 3),  # r14-rev-c: health was 2, production -1 dropped, disease was -3 (-4 = validator ceiling)
       ('PropertyManipulators', [('PROPERTY_WATER_POLLUTION', -10), ('PROPERTY_DISEASE', -4)])],
  conv=[('CivicAttitudeChanges', GARBAGE_BLOCK)],
  flav=[('GROWTH', 3)],
  pedia="Hazardous waste manifests are the shipping papers that follow dangerous waste from the plant that makes it to the "
        "site that treats or buries it. In the United States the Resource Conservation and Recovery Act of 1976, an "
        "amendment of the Solid Waste Disposal Act of 1965, became the primary federal law on solid and hazardous waste. "
        "Because its rules cover the generators of hazardous waste, its transporters and the facilities that finally "
        "treat, dispose of or recycle it, the framework became known as the cradle to grave system, and generators and "
        "transporters must track every load. The danger was plain at Love Canal, where Hooker Chemical had dumped 19,800 "
        "tonnes of chemical byproducts in the 1940s before selling the land to a school district in 1953. The Basel "
        "Convention, signed in 1989 and in force from 1992, sought to restrict such waste flowing to poorer countries.",
  strategy="Every load of dangerous waste is tracked to its grave: cities are healthier, water cleaner and disease rarer, "
           "for a high upkeep.",
  icon=("A sealed waste drum with a tracking slip",
        "A yellow sealed steel drum with a hazard symbol and a long paper tracking slip tied to it, a lorry silhouette "
        "behind. Hazard yellow, black and white."))

C(key='ZERO_WASTE', option='GARBAGE', optname='Garbage', kind='sidegrade', name='Zero Waste',
  tech='TECH_ENVIRONMENTAL_ECONOMICS', upkeep='EXTREME', anarchy=0, ai=3,
  eff=[('iCivicHappiness', 1), ('YieldModifiers', (0, -2, 0)),
       ('PropertyManipulators', [('PROPERTY_AIR_POLLUTION', -20), ('PROPERTY_WATER_POLLUTION', -20)])],
  conv=[('CivicAttitudeChanges', GARBAGE_BLOCK)],
  flav=[('GROWTH', 3)],
  pedia="Zero waste aims to design products and processes so that all their resources are recovered, in the words of the "
        "Zero Waste International Alliance with no discharges to land, water or air that threaten the environment or "
        "human health. The group that became the alliance held its first meeting in 2002, chaired by the British "
        "economist and environmentalist Robin Murray. In the same year the City and County of San Francisco set itself a "
        "goal of zero waste, which led to its mandatory recycling and composting ordinance of 2009. Advocates hold that "
        "government rules are needed to change the design of products and packaging, manufacturing processes and the "
        "choice of materials. A zero waste city sorts, repairs, composts and reuses nearly everything, which costs labour, "
        "regulation and money.",
  strategy="Nothing is thrown away: pollution falls far and people take pride in clean cities, but production slows and "
           "the upkeep is extreme.",
  icon=("A closed loop arrow around a leaf",
        "A thick circular arrow forming a closed loop around a single green leaf, no bin anywhere. Green and white on "
        "dark slate."))

# =================================================================================================== FOREIGN AFFAIRS
# live: Non-Alignment / Soft Power 103 | (here 123) | Solar Compact 131 | (here 147) | Planetary Defense Coalition 161
C(key='REGIONAL_INTEGRATION', option='HZ_FOREIGN', optname='Foreign Affairs', kind='sidegrade', name='Regional Integration',
  tech='TECH_COMMUNICATION_NETWORKS', upkeep='MEDIUM', anarchy=1,
  eff=[('iWarWearinessModifier', 10), ('iTradeRoutes', 1), ('TradeYieldModifiers', (0, 0, 4)), ('CommerceModifiers', (2, 0, 0, 0)),
       ('iAttitudeShareMod', 1)],
  flav=[('GOLD', 4)],
  pedia="Regional integration binds neighbouring states into a common market or community. Belgium, France, Italy, "
        "Luxembourg, the Netherlands and West Germany founded the European Coal and Steel Community by the Treaty of Paris "
        "in 1951, pooling their coal and steel industries in a single market under supranational institutions; it is "
        "generally seen as the first step of European integration after the Second World War, and the Single Market "
        "Program of the European Union later carried integration deeper. In Southeast Asia the foreign ministers of "
        "Indonesia, Malaysia, the Philippines, Singapore and Thailand signed the ASEAN Declaration in Bangkok on 8 August "
        "1967 to promote regional cooperation, and trade among its members has since grown. Partners trade more freely, "
        "but a member at war strains the whole community.",
  strategy="Trade freely with your neighbours: you gain a trade route, trade and gold rise and members like each other, "
           "but wars weigh more heavily.",
  icon=("Linked hands forming a ring of nations",
        "Several hands of different colours joined in a ring around a small cluster of stylised neighbouring countries, "
        "a cargo crate in the centre. Blue and gold."))

C(key='CLIMATE_DIPLOMACY', option='HZ_FOREIGN', optname='Foreign Affairs', kind='sidegrade', name='Climate Diplomacy',
  tech='TECH_HZ_SOLAR_GEOENGINEERING', upkeep='MEDIUM', anarchy=1, ai=3,
  eff=[('iExtraHealth', 2), ('CommerceModifiers', (-1, 0, 4, 0)), ('iAttitudeShareMod', 1),  # r14-rev-c: was health 1, culture 2
       ('PropertyManipulators', [('PROPERTY_AIR_POLLUTION', -15)])],  # r14-rev-c: was -10
  flav=[('GROWTH', 3)],
  pedia="Climate diplomacy is the bargaining among states to limit climate change. The United Nations Framework Convention "
        "on Climate Change was signed by 154 states at the Earth Summit in 1992 and entered into force in 1994; by 2022 "
        "it had 198 parties. Its work now centres on the Paris Agreement, which entered into force in 2016 and aims to "
        "hold the rise in global temperature well below two degrees above the levels before the Industrial Revolution, "
        "and if possible to 1.5 degrees. The parties meet regularly to bargain over targets, finance and the rules for "
        "counting emissions. A state that leads these talks wins respect and partners, but it must also cut its own "
        "pollution and help pay for the transition of poorer states.",
  strategy="Lead the world's climate talks: pollution falls, cities are healthier, culture rises and members "
           "like each other, at the cost of a little gold.",
  icon=("A globe with a thermometer and a handshake",
        "A blue globe with a small thermometer held at a low mark, two hands shaking in front of it. Blue, green and "
        "white."))

# =========================================================================================================== JUSTICE
# live: Rehabilitative Justice 104 | (here 121, 124, 126) | Restorative Justice 131
C(key='UNIVERSAL_JURISDICTION', option='HZ_JUSTICE', optname='Justice', kind='sidegrade', name='Universal Jurisdiction',
  tech='TECH_FORENSICS', upkeep='MEDIUM', anarchy=1, ai=2,  # r14-rev-c: upkeep was HIGH
  eff=[('iWarWearinessModifier', -10), ('CommerceModifiers', (-2, 0, 5, 0)), ('PropertyManipulators', [('PROPERTY_CRIME', -3)])],  # r14-rev-c: culture was 3
  flav=[('CULTURE', 2), ('GROWTH', 1)],
  pedia="Universal jurisdiction allows a state to prosecute the gravest crimes, such as genocide, war crimes and crimes "
        "against humanity, wherever they were committed and whatever the nationality of the accused. Its supporters argue "
        "that such crimes threaten the international community as a whole, and "
        "that the principle allowed Israel to try Adolf Eichmann in Jerusalem in 1961. In 1993 the Belgian Parliament "
        "passed a law of universal jurisdiction, and in 2001 four Rwandans were convicted under it for their part in the "
        "genocide of 1994. States from Australia and Canada to Senegal, Spain and the United States have such laws. "
        "Critics answer that the principle strains the equal sovereignty of states and their relations.",
  strategy="Your courts try the worst crimes wherever they happened: wars weigh lighter at home, culture rises and crime "
           "falls a little, at the cost of some gold.",
  icon=("A gavel striking over a globe",
        "A judge's gavel striking a sounding block set on top of a globe, the scales of justice faint behind. Dark wood, "
        "gold and deep blue."))

C(key='PARLIAMENTARY_OMBUDSMAN', option='HZ_JUSTICE', optname='Justice', kind='sidegrade', name='Parliamentary Ombudsman',
  tech='TECH_KNOWLEDGE_MANAGEMENT', upkeep='MEDIUM', anarchy=1, ai=3,
  eff=[('iDistanceMaintenanceModifier', -10), ('iCivicPercentAnger', -3), ('CommerceModifiers', (-2, 0, 0, 0)),
       ('PropertyManipulators', [('PROPERTY_CRIME', -2)])],
  flav=[('GROWTH', 2), ('GOLD', 1)],
  pedia="An ombudsman is an official who investigates the complaints of citizens against the administration. The modern "
        "office began in Sweden, where the Instrument of Government of 1809 created the Parliamentary Ombudsman, the "
        "Justitieombudsman, to safeguard the rights of citizens through a supervisory agency independent of the "
        "executive. It was set up beside the still existing Chancellor of Justice, reflecting the separation of powers "
        "described by Montesquieu. The Riksdag elects the ombudsmen for terms of six years, and they review the "
        "authorities to make sure that they comply with the law. Ombudsman offices have since spread to many countries "
        "and international bodies. A citizen with a grievance against an official has somewhere to turn besides the "
        "street.",
  strategy="An ombudsman hears every complaint against officials: anger in growing cities falls, distant provinces cost "
           "less to run and crime falls a little, at the cost of some gold.",
  icon=("An open door in a parliament wall with a letter",
        "A small open door in a classical parliament facade with a hand posting a letter of complaint, a quill beside. "
        "Sandstone, blue and gold."))

C(key='TRUTH_COMMISSIONS', option='HZ_JUSTICE', optname='Justice', kind='sidegrade', name='Truth Commissions',
  tech='TECH_HZ_OPEN_KNOWLEDGE', upkeep='MEDIUM', anarchy=1, ai=2,
  eff=[('iCivicHappiness', 1), ('iWarWearinessModifier', -10), ('CommerceModifiers', (0, 0, 2, 0)),
       ('PropertyManipulators', [('PROPERTY_CRIME', 2)])],
  flav=[('CULTURE', 2), ('GROWTH', 2)],
  pedia="A truth commission investigates the crimes of a past regime and gives its victims a hearing. One of the first sat "
        "in Uganda in 1974 to inquire into disappearances since 1971. The first effective one was Argentina's National "
        "Commission on the Disappearance of Persons, created by President Raul Alfonsin on 15 December 1983; its report "
        "of September 1984 opened the way to the Trial of the Juntas. South Africa's Truth and Reconciliation Commission, "
        "set up under an act of 1995 and assembled in 1996 after apartheid, was authorised by Nelson Mandela and chaired "
        "by Desmond Tutu. Victims gave statements, some in public hearings, and perpetrators could testify and request "
        "amnesty from prosecution. The truth helps a nation heal, but amnesty leaves some offenders free.",
  strategy="Victims are heard and offenders confess: people are more content, wars weigh lighter and culture rises, but "
           "amnesty lets a little more crime go unpunished.",
  icon=("Two chairs facing each other under a candle",
        "Two simple wooden chairs facing each other across a small table with a lit candle and an open book of names. "
        "Warm candlelight on dark purple."))

# =========================================================================================================== PURPOSE
# live: The High Frontier 130 | (here 139, 147, 148) | Harvest of the Sun 155
C(key='SUSTAINABLE_DEVELOPMENT', option='HZ_PURPOSE', optname='Purpose', kind='sidegrade', name='Sustainable Development',
  tech='TECH_ADVANCED_ENVIRONMENTAL_SYSTEMS', upkeep='LOW', anarchy=1, ai=3,
  eff=[('iExtraHealth', 2), ('YieldModifiers', (0, -3, 0)),
       ('PropertyManipulators', [('PROPERTY_AIR_POLLUTION', -10), ('PROPERTY_WATER_POLLUTION', -5)])],
  flav=[('GROWTH', 3)],
  pedia="Sustainable development entered the language of governments with Our Common Future, the report of the World "
        "Commission on Environment and Development, "
        "published by the United Nations in October 1987. Its definition is the best known: development that meets the needs of the present "
        "without compromising the ability of future generations to meet their own needs. The report sought multilateral "
        "cooperation and the interdependence of nations, and it recognised that reducing poverty, gender equity and the "
        "redistribution of wealth were crucial to conserving the environment, while the limits of the environment "
        "constrained growth. A state that adopts this purpose accepts slower industrial growth in exchange for cleaner "
        "air and water and healthier people.",
  strategy="Develop without robbing the future: cities are healthier and cleaner, but production grows more slowly.",
  icon=("A young tree growing out of a cogwheel",
        "A young green tree growing up through the centre of a grey cogwheel, a clear sky behind. Green, grey and sky "
        "blue."))

C(key='MOONSHOT_MISSIONS', option='HZ_PURPOSE', optname='Purpose', kind='sidegrade', name='Moonshot Missions',
  tech='TECH_QUANTUM_COMPUTING', upkeep='LOW', anarchy=1,
  eff=[('iGreatPeopleRateModifier', 10), ('CommerceModifiers', (-5, 1, 0, 0))],
  flav=[('SCIENCE', 4)],
  pedia="Mission-oriented research policy sets bold, measurable goals and directs public research toward them, as the "
        "Apollo programme once aimed at the Moon. The European Union's Horizon Europe programme, proposed in May 2018 with "
        "about one hundred billion euros for research and innovation from 2021 to 2027, adopted five missions to reach by "
        "2030: helping at least 150 European regions and communities become resilient to climate change, improving the "
        "lives of more than three million people through the prevention and cure of cancer, restoring oceans and waters, "
        "making one hundred cities climate-neutral and smart, and a soil deal with one hundred living labs. Each mission "
        "draws scientists, firms and governments from many fields toward one target, with money that could have been "
        "spent elsewhere.",
  strategy="Research is aimed at bold missions: science and great people flourish, but the treasury collects less gold.",
  icon=("A rocket aimed at a target on the Moon",
        "A slim rocket aimed at a bullseye target painted on a crescent Moon, small laboratory flasks along its trail. "
        "Silver, red and night blue."))

C(key='WELLBEING_BUDGET', option='HZ_PURPOSE', optname='Purpose', kind='sidegrade', name='Wellbeing Budget',
  tech='TECH_PLANETARY_ECONOMICS', upkeep='LOW', anarchy=1,
  eff=[('iExtraHealth', 1), ('iCivicHappiness', 2), ('CommerceModifiers', (-5, 0, 0, 0))],
  flav=[('GROWTH', 4)],
  pedia="A wellbeing budget judges public spending by the wellbeing of the people rather than by economic growth alone. "
        "Budget 2019 of New Zealand, the country's first Wellbeing Budget, was presented to the House of Representatives "
        "by the Minister of Finance on 30 May 2019. The Labour-led coalition government directed it at mental "
        "health, the wellbeing of children, the aspirations of Maori and Pacific peoples and other priorities, and sought "
        "to break down the silos between agencies so that departments would work together on policies that improve "
        "wellbeing. Its release was complicated when budget documents were accidentally published on a test website two "
        "days early. Under such a budget contentment and health come before the size of the treasury.",
  strategy="Spending is judged by how people fare: cities are happier and healthier, but less gold reaches the treasury.",
  icon=("A heart on a balance scale outweighing coins",
        "A balance scale with a red heart on one pan outweighing a small stack of coins on the other. Red, gold and "
        "white on soft green."))


if __name__ == '__main__':
    W.write(BATCH, os.path.dirname(HERE), CIVICS, title='Religion, Currency, Workforce, Immigration, Agriculture, Garbage, '
            'Foreign Affairs, Justice, Purpose - sidegrades')
