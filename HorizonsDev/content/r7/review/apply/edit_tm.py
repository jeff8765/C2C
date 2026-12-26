# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from editlib import apply, ST


def pop(n):
    return ("('ConstructCondition', ('raw', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), "
            "('Constant', %d)])]))" % (n - 1))


apply(ST + r'\TM\_work\gen_tm.py', [
    # disease cuts
    ("  eff=[('iHealth', 1), ('CommerceChanges', commerce(-2)), ('iConquestProb', 75)],\n  props=[('DISEASE', -30)],",
     "  eff=[('iHealth', 1), ('CommerceChanges', commerce(-2)), ('iConquestProb', 75)],\n  props=[('DISEASE', -15)],"),
    ("('BonusHealthChanges', bonus_health([('BONUS_COW', 1)]))],\n  props=[('DISEASE', -30)],",
     "('BonusHealthChanges', bonus_health([('BONUS_COW', 1)]))],\n  props=[('DISEASE', -20)],"),
    ("  eff=[('iHealth', 1), ('CommerceChanges', commerce(-3))],\n  props=[('DISEASE', -40)],",
     "  eff=[('iHealth', 1), ('CommerceChanges', commerce(-3))],\n  props=[('DISEASE', -25)],"),
    # Mansuri Bimaristan: one-time population gate
    ("  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 7), ('PrereqInCityBuildings', blist(['BUILDING_HZ_INFIRMARY']))],",
     "  sizes=(2, 0, 1, 2), gates=[" + pop(7) + ", ('PrereqInCityBuildings', blist(['BUILDING_HZ_INFIRMARY']))],"),
    # Ether Dome: +2 health
    ("  eff=[('BuildingHappinessChanges', bhappy([('BUILDING_HZ_OPERATING_THEATRE', 1)])),\n"
     "       ('HealUnitCombatTypes', heal([('PEOPLE', 15)]))] + culture(4),",
     "  eff=[('iHealth', 2), ('BuildingHappinessChanges', bhappy([('BUILDING_HZ_OPERATING_THEATRE', 1)])),\n"
     "       ('HealUnitCombatTypes', heal([('PEOPLE', 15)]))] + culture(4),"),
    # Groote Schuur: one-time population gate
    ("  gates=[('iPrereqPopulation', 7), ('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_TRANSPLANT_CENTER']))],",
     "  gates=[" + pop(7) + ", ('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_TRANSPLANT_CENTER']))],"),
    # Diagnostic Imaging Center: needs the MRI Lab (or its replacement), +1 health
    ("  gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_COMPUTERS'), ('PrereqOrBuildings', blist(HOSPITALS))],\n"
     "  eff=[('iHealth', 2), ('CommerceChanges', commerce(-10, 5)), ('SpecialistCounts', slots([('DOCTOR', 1)]))],",
     "  gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_COMPUTERS'),\n"
     "         ('PrereqOrBuildings', blist(['BUILDING_MRI_LAB', 'BUILDING_HEALTHCARE_MEGACOMPLEX']))],\n"
     "  eff=[('iHealth', 1), ('CommerceChanges', commerce(-10, 5)), ('SpecialistCounts', slots([('DOCTOR', 1)]))],"),
    ('  strat="Scanners find disease early: health, a doctor and research for a powered hospital city with computers.",',
     '  strat="CT, ultrasound and PET beside the MRI Lab find disease early: health, a doctor and research for a powered "\n'
     '        "city with an MRI Lab and computers.",'),
])
