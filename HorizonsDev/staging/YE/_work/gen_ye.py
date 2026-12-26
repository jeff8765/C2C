# -*- coding: utf-8 -*-
"""Batch YE (round 8 "Crescendo"): eight espionage missions.

Writes, from the ONE table below:
  Modules\\Horizons\\Horizons_YE_CIV4EspionageMissionInfo.xml   (root Civ4EspionageMissionInfo - singular "Info", as
                                                                the core file; CvXMLLoadUtilitySet.cpp 1048)
  XML\\GameText\\Modules\\Horizons\\Horizons_YE_CIV4GameText.xml  one name per mission (the only text the game shows)
  art_YE.tsv                                                    header only: missions have no button of their own
Never hand-edit the outputs; change the table and run:  python gen_ye.py

Engine facts (HZ\\engine\\c2c\\Sources, read by this author; details in notes_YE.md):
  CvInfos.cpp CvEspionageMissionInfo::read 24628-24679   the 41 fields
  CvPlayer.cpp getEspionageMissionBaseCost 15931-16315   COST: an else-if chain - only the FIRST effect field in the
                                                          chain's order prices the mission (order kept in COST_ORDER)
  CvPlayer.cpp doEspionageMission 16450-16914             EFFECTS: independent ifs - every non-zero effect happens
  CvPlayer.cpp canDoEspionageMission 15815-15907          tech, game option, war weariness needs the target at war,
                                                          disable power needs a powered city
  CvPlayerAI.cpp AI_bestPlotEspionage 15549-15897         which fields make the AI consider a mission at all
  CvPlayerAI.cpp AI_espionageVal 15901-16319              how the AI scores each effect (summed)
  CvDLLButtonPopup.cpp 1766-1795, 1797-1959              spy popup; two-phase target list (first data field wins)
  CvGameTextMgr.cpp setEspionageCostHelp 33680-33900      cost hover lists every effect of the mission
"""
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
YE = os.path.dirname(HERE)

ADV = 'GAMEOPTION_ADVANCED_ESPIONAGE'

# The 41 fields in live house order (CIV4EspionageMissionInfo.xml: 33 base fields; the advanced entries add the rest)
BASE_FIELDS = ['iCost', 'bIsPassive', 'bIsTwoPhases', 'bTargetsCity', 'bSelectPlot', 'TechPrereq', 'iVisibilityLevel',
               'bInvestigateCity', 'bSeeDemographics', 'bNoActiveMissions', 'bSeeResearch', 'bDestroyImprovement',
               'iDifficultyMod', 'iDestroyBuildingCostFactor', 'iDestroyUnitCostFactor', 'iDestroyProjectCostFactor',
               'iDestroyProductionCostFactor', 'iBuyUnitCostFactor', 'iBuyCityCostFactor', 'iStealTreasuryTypes',
               'iCityInsertCultureAmountFactor', 'iCityInsertCultureCostFactor', 'iCityPoisonWaterCounter',
               'iCityUnhappinessCounter', 'iCityRevoltCounter', 'iBuyTechCostFactor', 'iSwitchCivicCostFactor',
               'iSwitchReligionCostFactor', 'iPlayerAnarchyCounter', 'iCounterespionageNumTurns',
               'iCounterespionageMod']
ADV_FIELDS = ['PrereqGameOption', 'bNuke', 'bRevolt', 'bDisablePower', 'iWarWearinessCounter',
              'iSabatogeResearchCostFactor', 'iRemoveReligionsCostFactor', 'iRemoveCorporationsCostFactor']

# getEspionageMissionBaseCost: the order of its else-if chain (the first non-zero field prices the mission)
COST_ORDER = ['iStealTreasuryTypes', 'iBuyTechCostFactor', 'iSwitchCivicCostFactor', 'iSwitchReligionCostFactor',
              'iDestroyUnitCostFactor', 'iDestroyProjectCostFactor', 'iDestroyProductionCostFactor',
              'iBuyUnitCostFactor', 'iDestroyBuildingCostFactor', 'iBuyCityCostFactor', 'iCityInsertCultureCostFactor',
              'bDestroyImprovement', 'iCityPoisonWaterCounter', 'iCityUnhappinessCounter', 'iCityRevoltCounter',
              'iCounterespionageMod', 'iPlayerAnarchyCounter', 'iSabatogeResearchCostFactor',
              'iRemoveReligionsCostFactor', 'iRemoveCorporationsCostFactor']

# ----------------------------------------------------------------------------------------------------------------
# THE TABLE
#   key, name (the only text the player sees), tech, option (None or ADV), fields that differ from 0,
#   price (which branch prices it, for the notes), why (one line: what it is and which live missions it combines)
# ----------------------------------------------------------------------------------------------------------------
#   Design rule (verify_ye.py enforces it): the branch that PRICES a mission must also bound every other effect it
#   carries, because the engine applies all effects but prices and guards only the first (notes_YE.md, "Safety"):
#   - counters that stack (unhappiness, revolt, war weariness) only under a guarded branch (unhappiness: city not
#     already unhappy from espionage, 16193; revolt: no occupation timer, 16204) or behind the power guard of
#     bDisablePower (canDo 15886-15901 + CvCity::isPower 10120-10123), and revolt shorter than unhappiness;
#   - counterespionage only priced by its own branch (the team-wide modifier is ADDED per use, CvTeam.cpp 6319-6324,
#     and only its own branch refuses while one runs, 16211);
#   - sabotage research only priced by its own branch (the effect reads the target's current research without the
#     NO_TECH check its branch makes, 16226 vs 16649-16654);
#   - destroy production only under its own branch or under steal technology (priced at 175 percent of a whole
#     technology).
MISSIONS = [
    dict(key='SOW_DISSENSION', name='Sow Dissension',
         tech='TECH_HZ_SPYCRAFT', option=None,
         f=dict(iCost=700, bTargetsCity=1, iDifficultyMod=30, iCityUnhappinessCounter=4, iCityRevoltCounter=1),
         why='Foment Unhappiness + Support City Revolt (one turn of disorder): agents who spread rumours against the '
             'governor. The Arthashastra describes a state network of secret agents used at home and abroad.'),
    dict(key='READ_DISPATCHES', name='Read Their Dispatches',
         tech='TECH_HZ_CRYPTANALYSIS', option=None,
         f=dict(iCost=150, bTargetsCity=1, iDifficultyMod=-100, iCounterespionageNumTurns=20,
                iCounterespionageMod=150),
         why='Counterespionage, long and mild (20 turns, their missions against us cost 150 percent): a cipher '
             'office reading their letters. Model: Thomas Phelippes deciphering the Babington letters for '
             'Walsingham, 1586.'),
    dict(key='AGENTS_PROVOCATEURS', name='Hire Agents Provocateurs',
         tech='TECH_HZ_MODERN_POLICING', option=None,
         f=dict(iCost=1200, bTargetsCity=1, iDifficultyMod=45, iCityUnhappinessCounter=3, iCityRevoltCounter=2),
         why='Foment Unhappiness + Support City Revolt, riot-heavy (two turns of disorder, three of anger): paid '
             'informers who incite a riot. The police technique the French term names (Vidocq, early 19th century; '
             'the Okhrana\'s Azef).'),
    dict(key='RAID_DESIGN_BUREAU', name='Raid the Design Bureau',
         tech='TECH_HZ_SECRET_SERVICES', option=None,
         f=dict(iCost=250, bIsTwoPhases=1, bTargetsCity=1, iDifficultyMod=50, iBuyTechCostFactor=75,
                iDestroyProductionCostFactor=500),
         why='Steal Technology + Sabotage Production: the plans copied and the work in hand wrecked. Priced as '
             'stealing at 175 percent of the technology (live Steal Technology: 150).'),
    dict(key='BLACK_PROPAGANDA', name='Broadcast Black Propaganda',
         tech='TECH_HZ_SIGNALS_INTELLIGENCE', option=ADV,
         f=dict(iCost=2000, bTargetsCity=1, iDifficultyMod=60, iCityUnhappinessCounter=6, iWarWearinessCounter=100),
         why='Foment Unhappiness + Stage Anti-War Rally (target must be at war): a radio station that pretends to '
             'be the enemy\'s own. Model: Gustav Siegfried Eins, 23 May 1941 to October 1943 (Sefton Delmer, PWE).'),
    dict(key='CYBERATTACK', name='Launch a Cyberattack',
         tech='TECH_CYBERWARFARE', option=ADV,
         f=dict(iCost=1000, bTargetsCity=1, iDifficultyMod=70, iDestroyProductionCostFactor=400, bDisablePower=1),
         why='Sabotage Production + Disable Power Grid (target city must have power): malicious code in the '
             'control systems of a city\'s grid and factories. Model: the Ukrainian grid attack, 23 December 2015.'),
    dict(key='BLIND_SATELLITES', name='Blind Their Satellites',
         tech='TECH_HZ_SPACE_DOMAIN_AWARENESS', option=None,
         f=dict(iCost=500, bTargetsCity=1, iDifficultyMod=-100, iCounterespionageNumTurns=10,
                iCounterespionageMod=300),
         why='Counterespionage, short and strong (10 turns, 300 percent): their reconnaissance satellites tracked '
             'and their passes over our cities known in advance.'),
    dict(key='QUANTUM_SAFE', name='Harden Our Ciphers',
         tech='TECH_HZ_POST_QUANTUM_CRYPTOGRAPHY', option=None,
         f=dict(iCost=900, bTargetsCity=1, iDifficultyMod=-100, iCounterespionageNumTurns=40,
                iCounterespionageMod=250),
         why='Counterespionage, long and strong (40 turns, 250 percent): our secrets moved to quantum-safe ciphers '
             'before their recorded traffic can be read ("harvest now, decrypt later"; NIST FIPS 203-205, '
             'August 2024).'),
]


# ----------------------------------------------------------------------------------------------------------------
# writers
# ----------------------------------------------------------------------------------------------------------------
def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def mtype(m):
    return 'ESPIONAGEMISSION_HZ_' + m['key']


def tkey(m):
    return 'TXT_KEY_ESPIONAGE_HZ_' + m['key']


def needs_adv_fields(m):
    return m['option'] is not None or any(m['f'].get(x) for x in ADV_FIELDS[1:])


def price_branch(m):
    for fld in COST_ORDER:
        if m['f'].get(fld):
            return fld
    return 'fallback (iCost x speed)'


def field_value(m, fld):
    if fld == 'TechPrereq':
        return m['tech'] or 'NONE'
    if fld == 'PrereqGameOption':
        return m['option'] or 'NONE'
    return '%d' % m['f'].get(fld, 0)


def mission_xml():
    o = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch YE (round 8 "Crescendo"): eight espionage missions that combine live effect '
         'fields. Generated by _work/gen_ye.py - do not edit. -->',
         '<Civ4EspionageMissionInfo xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">',
         '\t<EspionageMissionInfos>']
    for m in MISSIONS:
        o += ['\t\t<EspionageMissionInfo>',
              '\t\t\t<Type>%s</Type>' % mtype(m),
              '\t\t\t<Description>%s</Description>' % tkey(m)]
        # live advanced entries write the first five extra fields always and the last three only up to the one
        # they use (38, 39 or 40 tags) - keep one of those live shapes
        extra = []
        if needs_adv_fields(m):
            last = max([4] + [i for i, x in enumerate(ADV_FIELDS) if m['f'].get(x)])
            extra = ADV_FIELDS[:last + 1]
        fields = BASE_FIELDS + extra
        for fld in fields:
            o.append('\t\t\t<%s>%s</%s>' % (fld, field_value(m, fld), fld))
        o.append('\t\t</EspionageMissionInfo>')
    o += ['\t</EspionageMissionInfos>', '</Civ4EspionageMissionInfo>', '']
    return '\n'.join(o)


def text_entries():
    return [(tkey(m), m['name']) for m in MISSIONS]


def gametext_xml():
    o = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for tag, eng in text_entries():
        o += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % tag, '\t\t<English>%s</English>' % esc(eng), '\t</TEXT>']
    o += ['</Civ4GameText>', '']
    return '\n'.join(o)


def art_tsv():
    # Missions have no button of their own: the spy popup draws the interface art ESPIONAGE_BUTTON for every one
    # (CvDLLButtonPopup.cpp 1775, 1783), the advisor lists text only (CvEspionageAdvisor.py 433).
    return 'id\tkind\tsubject\tbrief\n'


def table_md():
    """The table for notes_YE.md (printed with --table)."""
    o = ['| Type | name | technology | option | effects (non-zero fields) | priced by |',
         '|---|---|---|---|---|---|']
    for m in MISSIONS:
        eff = ', '.join('%s %s' % (k, v) for k, v in sorted(m['f'].items())
                        if k not in ('iCost', 'bTargetsCity', 'iDifficultyMod', 'bIsTwoPhases'))
        o.append('| `%s` | %s | `%s` | %s | iCost %d; %s; difficulty %+d | %s |'
                 % (mtype(m), m['name'], m['tech'], 'Advanced Espionage' if m['option'] else '-', m['f']['iCost'], eff,
                    m['f'].get('iDifficultyMod', 0), price_branch(m)))
    return '\n'.join(o)


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    text.encode('ascii')          # ASCII only (guide 1.2) - raises if not
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def main():
    import sys
    if '--table' in sys.argv:
        print(table_md())
        return
    write(os.path.join(YE, 'Modules', 'Horizons', 'Horizons_YE_CIV4EspionageMissionInfo.xml'), mission_xml())
    write(os.path.join(YE, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_YE_CIV4GameText.xml'), gametext_xml())
    write(os.path.join(YE, 'art_YE.tsv'), art_tsv())
    print('YE: %d missions, %d texts' % (len(MISSIONS), len(text_entries())))


if __name__ == '__main__':
    main()
