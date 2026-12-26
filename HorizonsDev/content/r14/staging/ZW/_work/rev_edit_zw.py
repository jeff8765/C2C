# -*- coding: ascii -*-
"""Reviewer r14-rev-c: apply the ZW review fixes to gen_zw.py (exact string replaces, each must match once)."""
import os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(HERE, 'gen_zw.py')
if not os.path.exists(G + '.pre_review'):
    shutil.copy2(G, G + '.pre_review')
s = open(G, encoding='utf-8').read()

R = [
    # Flexitime: decision 19 - Wilhelm Haller's life status unconfirmed, name out
    ('"a month, provided the necessary work is done. The idea is credited to Christel Kammerer and Wilhelm Haller; "\n'
     '        "Haller founded a company in Britain in 1971 and registered Flextime as a trademark. Its advantages were plain in "',
     '"a month, provided the necessary work is done. The idea is credited in part to Christel Kammerer, and in 1971 "\n'
     '        "Flextime was registered as a trademark in Britain. Its advantages were plain in "'),
    # Sharecropping: farm +1 food +1 commerce dominated Agricultural Guilds and Private Owned by hand (flat per-farm
    # yields beat 2-5 percent at column 60); the landlord's half becomes commerce only
    ("('ImprovementYieldChanges', [('IMPROVEMENT_FARM', (1, 0, 1))])],\n  flav=[('GROWTH', 3), ('GOLD', 2)],",
     "('ImprovementYieldChanges', [('IMPROVEMENT_FARM', (0, 0, 1))])],  # r14-rev-c: was (1, 0, 1)\n  flav=[('GOLD', 3), ('GROWTH', 1)],  # r14-rev-c: was GROWTH 3, GOLD 2"),
    ('"system attractive to owners and farmers alike, since one had land and the other labour but no land or cash. "',
     '"system attractive to owners and farmers alike, since free land was scarce. "'),
    ('strategy="Croppers pay the landlord half the harvest: every farm yields more food and commerce, but the countryside is "',
     'strategy="Croppers pay the landlord half the harvest: every farm yields more commerce, but the countryside is "'),
    # Pay-as-You-Throw: Recycled (109) beat it in happiness, health, yields and pollution (-15/-15); now the cheap gold civic
    ("eff=[('iCivicHappiness', -1), ('CommerceModifiers', (8, 0, 0, 0)),\n       ('PropertyManipulators', [('PROPERTY_AIR_POLLUTION', -5), ('PROPERTY_WATER_POLLUTION', -10)]),",
     "eff=[('CommerceModifiers', (10, 0, 0, 0)),  # r14-rev-c: was iCivicHappiness -1, gold +8\n       ('PropertyManipulators', [('PROPERTY_AIR_POLLUTION', -5), ('PROPERTY_WATER_POLLUTION', -10)]),"),
    ('"built faster, but people grumble and Recycled keeps the better yields."',
     '"built faster, but Recycled keeps the better yields, health and cleaner air."'),
    # Development Assistance: Soft Power (103) beat it in nearly every line
    ("eff=[('iTradeRoutes', 1), ('CommerceModifiers', (0, 0, 4, 0)), ('iAttitudeShareMod', 1),",
     "eff=[('iTradeRoutes', 1), ('CommerceModifiers', (2, 0, 6, 0)), ('iAttitudeShareMod', 1),  # r14-rev-c: was 0/0/4/0"),
    ('strategy="Your aid wins friends abroad: an extra trade route, more culture, warmer relations among donors and with "\n'
     '           "non-aligned states, paid for by a moderate upkeep.",',
     'strategy="Your aid wins friends abroad: an extra trade route, more culture and a little gold; donor states think "\n'
     '           "better of one another and of non-aligned states, for a moderate upkeep.",'),
    # Detente: SALT I did not lead to the ABM Treaty, both were signed on 26 May 1972
    ('"hotline between Washington and Moscow. Detente brought the Strategic Arms Limitation Talks: the SALT I agreement, "\n'
     '        "signed on 26 May 1972, led to the Anti-Ballistic Missile Treaty and an interim agreement between the two "\n'
     '        "countries. In 1975',
     '"hotline between Washington and Moscow. Detente brought the Strategic Arms Limitation Talks: on 26 May 1972 Nixon "\n'
     '        "and Brezhnev signed in Moscow the Anti-Ballistic Missile Treaty and SALT I, an interim agreement capping "\n'
     '        "strategic arms. In 1975'),
    # Problem-Solving Courts: Rehabilitative Justice (104) beat it in happiness, crime and education for +1 gold
    ("eff=[('iExtraHealth', 1), ('CommerceModifiers', (-2, 0, 0, 0)),\n       ('PropertyManipulators', [('PROPERTY_CRIME', -5), ('PROPERTY_DISEASE', -2)])],",
     "eff=[('iExtraHealth', 2), ('CommerceModifiers', (-2, 0, 0, 0)),  # r14-rev-c: health was 1\n       ('PropertyManipulators', [('PROPERTY_CRIME', -5), ('PROPERTY_DISEASE', -2)])],"),
    # Right to Counsel: Rehabilitative Justice beat it in happiness, crime and education at the same upkeep and gold
    ("('BuildingHappinessChanges', [('BUILDING_HZ_LEGAL_AID_OFFICE', 1)]), ('PropertyManipulators', [('PROPERTY_CRIME', -3)])],",
     "('BuildingHappinessChanges', [('BUILDING_HZ_LEGAL_AID_OFFICE', 1)]), ('PropertyManipulators', [('PROPERTY_CRIME', -5)])],  # r14-rev-c: crime was -3"),
    ('"employed and crime falls a little, for a high upkeep and some gold."',
     '"employed and crime falls, for a high upkeep and some gold."'),
]
for a, b in R:
    n = s.count(a)
    if n != 1:
        sys.exit('match %d: %s' % (n, a[:90]))
    s = s.replace(a, b)
open(G, 'w', encoding='utf-8', newline='').write(s)
print('applied', len(R))
