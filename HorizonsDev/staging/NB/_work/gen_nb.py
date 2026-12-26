# -*- coding: utf-8 -*-
"""Batch NB (round 11 "Grandeur"): new role promotion lines.

    python gen_nb.py

ONE table (LINES) holds every name, number and text; it writes
  Modules/Horizons/Horizons_NB_CIV4PromotionLineInfos.xml   7 PROMOTIONLINE_HZ_<LINE>
  Modules/Horizons/Horizons_NB_CIV4PromotionInfos.xml       28 PROMOTION_HZ_<LINE>1..4
  XML/GameText/Modules/Horizons/Horizons_NB_CIV4GameText.xml
  promos_NB.tsv (what was made), art_NB.tsv
Never hand-edit the outputs. Shape from staged NV (round 8) and NT; tag order from the unit schema (read at run time).

Technologies: each rank names (draft_tech, live_fallback). A round-11 draft technology is used only while
content/r11/TECH_PLAN_R11.tsv holds it (else the live fallback, printed as FALLBACK: ...). Every rank-I technology
lies at live column 25 or later (DECISIONS_R11 3); ranks climb the post-weave grid (content/r11/weave/grid_after.tsv).
"""
import os, re, io, sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)                       # HZ\staging\NB
HZ = os.path.dirname(os.path.dirname(B))
MOD = os.path.dirname(HZ)
SCHEMA = os.path.join(MOD, 'Assets', 'XML', 'Schema', 'C2C_CIV4UnitSchema.xml')
PLAN = os.path.join(HZ, 'content', 'r11', 'TECH_PLAN_R11.tsv')

SHIPS = ['WOODEN_SHIPS', 'STEAM_SHIPS', 'DIESEL_SHIPS', 'NUCLEAR_SHIPS', 'SUBMARINE']
AIR = ['EARLY_FIGHTERS', 'EARLY_BOMBERS', 'JET_FIGHTERS', 'BOMBERS', 'SUPERSONIC_PLANES', 'STEALTH', 'AIR_RECON',
       'ORBITAL_AIRCRAFT']
ROMAN = ['I', 'II', 'III', 'IV', 'V']


def plan_types():
    try:
        with io.open(PLAN, encoding='utf-8') as fh:
            return set(l.split('\t')[1] for l in fh.read().splitlines()[1:] if '\t' in l)
    except IOError:
        return set()


PLAN_TYPES = plan_types()


def tech_of(rank):
    draft, live = rank['tech']
    if draft and draft in PLAN_TYPES:
        return draft
    if draft:
        print('FALLBACK: %s -> %s' % (draft, live))
    return live


# ------------------------------------------------------------------------------------------------------------------
# LINES: key, name, combats (line UnitCombatPrereqTypes + rank I UnitCombats), aiw (AIWeightbyUnitCombatTypes on
# every rank, 0 = none), who (words), art (emblem), ranks: tech (draft or None, live), fx, pedia
# ------------------------------------------------------------------------------------------------------------------
LINES = [
    dict(key='STRATAGEMS', name='Stratagems', combats=['MELEE', 'ARCHER', 'THROWING', 'MOUNTED'], aiw=0,
         who='melee, archer, throwing and mounted units (the armies before gunpowder)',
         art='an open scroll with a small chess knight standing on it',
         ranks=[
             dict(tech=('TECH_HZ_MILITARY_TREATISES', 'TECH_MILITARY_TRAINING'), fx={'iWithdrawalChange': 10},
                  pedia='Sextus Julius Frontinus, governor of Roman Britain in the 70s AD, collected in his Strategemata the ruses of earlier generals, Greek and Roman: how to hide one\'s plans, choose the ground, deceive the enemy and break off a fight on one\'s own terms. Soldiers who know such tricks of war are hard to pin down.'),
             dict(tech=(None, 'TECH_FEUDALISM'), fx={'iCityAttack': 10},
                  pedia='The fourth book of Vegetius\' Epitome of Military Science, written in the late fourth or early fifth century AD, deals with the attack and defence of fortified places: towers, rams, mines and the starving of a garrison. It was copied again and again in the monasteries and courts of medieval Europe and read by commanders who had to take walled towns.'),
             dict(tech=(None, 'TECH_CHIVALRY'), fx={'iChanceFirstStrikesChange': 1},
                  pedia='The Strategikon, a handbook of war written in the East Roman empire about AD 600 and traditionally ascribed to the emperor Maurice, teaches commanders to study each enemy\'s way of fighting, to keep reserves and to strike where the enemy is weakest before he is ready.'),
             dict(tech=(None, 'TECH_LEADERSHIP'), fx={'iCombatPercent': 5},
                  pedia='Niccolo Machiavelli published his Art of War in Florence in 1521, a dialogue that read the Roman writers on war for an age of pikes and guns and argued for trained citizen soldiers led by commanders who had studied their trade. Units that have learned all the stratagems of the old masters fight with the confidence of it.'),
         ]),
    dict(key='COUNTER_BATTERY', name='Counter-Battery Fire', combats=['SIEGE', 'ROCKET_LAUNCHER'], aiw=0,
         who='siege units and rocket artillery',
         art='a pair of crossed gun barrels inside a range-finding circle with cross hairs',
         ranks=[
             dict(tech=(None, 'TECH_MILITARY_SCIENCE'), fx={'UnitCombatMods': [('UNITCOMBAT_SIEGE', 15), ('UNITCOMBAT_ROCKET_LAUNCHER', 15)]},
                  pedia='From 1915 the young physicist Lawrence Bragg led a British section on the Western Front that located German guns by sound: microphones set out in a measured line recorded the moment the boom of a gun reached each of them, and the differences in time gave the gun\'s position. Gunners who can find the enemy\'s batteries can silence them.'),
             dict(tech=(None, 'TECH_RADIO'), fx={'iVisibilityChange': 1},
                  pedia='In the first years of the First World War the Royal Flying Corps fitted aircraft with wireless transmitters, so that an observer circling over the enemy\'s lines could signal to the guns below where each shell had fallen and correct their aim. Batteries with eyes in the air see far beyond their own hill.'),
             dict(tech=(None, 'TECH_ELECTRONICS'), fx={'UnitCombatMods': [('UNITCOMBAT_SIEGE', 15), ('UNITCOMBAT_ROCKET_LAUNCHER', 15)]},
                  pedia='Weapon-locating radars, fielded by many armies from the 1970s and 1980s, track an enemy shell or rocket in flight and work back along its path to the place it was fired from, so that the guns that fired it can be answered within minutes.'),
             dict(tech=(None, 'TECH_COMPUTER_NETWORKS'), fx={'iChanceFirstStrikesChange': 1},
                  pedia='Digital fire-direction computers, and the data networks that later linked them to radars and observers, cut the time between finding an enemy battery and firing on it from many minutes to seconds. The side that answers first wins the duel of the guns.'),
         ]),
    dict(key='HORSE_CARE', name='Horse Care', combats=['MOUNTED'], aiw=10,
         who='mounted units',
         art='a horse\'s head in profile above a small green cross',
         ranks=[
             dict(tech=(None, 'TECH_CAVALRY_TACTICS'), fx={'iFriendlyHealChange': 10},
                  pedia='In 1550 Federico Grisone, who kept a riding academy at Naples, published Gli ordini di cavalcare, the first great printed manual of horsemanship, on the schooling, keeping and handling of horses. Riders schooled in the care of their mounts bring them back fit from every march at home.'),
             dict(tech=('TECH_HZ_VETERINARY_SCHOOLS', 'TECH_MILITARY_TRADITION'), fx={'iNeutralHealChange': 10},
                  pedia='Claude Bourgelat founded the first veterinary school in the world at Lyon in the early 1760s, with the support of the king of France; a second followed at Alfort near Paris in 1765. Their graduates served the cavalry and the horse-drawn artillery, and horses treated by them recovered on campaign that would once have been left behind.'),
             dict(tech=(None, 'TECH_MILITARY_SCIENCE'), fx={'iEnemyHealChange': 10},
                  pedia='The Grande Armee that invaded Russia in 1812 lost almost all of its horses to hunger, cold and disease, and with them its cavalry, its supply trains and much of its artillery. Armies that learned from it took farriers, fodder and horse doctors with them into the enemy\'s country.'),
             dict(tech=(None, 'TECH_MEDICINE'), fx={'iWithdrawalChange': 10},
                  pedia='In the First World War the British Army Veterinary Corps ran hospitals in France for sick and wounded horses and mules and healed most of those it treated. A horse in good condition carries its rider out of trouble.'),
         ]),
    dict(key='REPLENISHMENT', name='Replenishment at Sea', combats=SHIPS, aiw=10,
         who='ships (wooden, steam, diesel, nuclear and submarines)',
         art='two ships sailing side by side joined by a hose line',
         ranks=[
             dict(tech=(None, 'TECH_NAVAL_TACTICS'), fx={'iNeutralHealChange': 5},
                  pedia='Through the summer and autumn of 1759 Admiral Edward Hawke kept a British fleet off Brest for months on end, supplied at sea with fresh meat, vegetables and beer by victualling ships from England, so that his crews stayed healthy. In November he followed the French fleet into Quiberon Bay and destroyed it.'),
             dict(tech=(None, 'TECH_STEAM_POWER'), fx={'iEnemyHealChange': 5},
                  pedia='Steamships needed coal, and a steam navy depended on coaling stations and colliers. When the sixteen battleships of the American Great White Fleet sailed around the world between December 1907 and February 1909, they had to be coaled by colliers hired for the voyage, most of them British.'),
             dict(tech=(None, 'TECH_LOGISTICS'), fx={'iNeutralHealChange': 5, 'iEnemyHealChange': 5},
                  pedia='In 1944 the United States Navy\'s Service Squadron Ten turned the lagoons of Majuro and Ulithi in the Pacific into floating bases, with tankers, ammunition ships, repair ships and floating docks, and its oilers refuelled the fleet at sea, so that carrier groups could stay at sea for weeks thousands of miles from any home port.'),
             dict(tech=(None, 'TECH_SATELLITES'), fx={'iNeutralHealChange': 5, 'iUpkeepModifier': -10},
                  pedia='From the 1960s navies built fast combat support ships that carried fuel, ammunition and stores together, kept pace with the warships they served and passed everything across by hose, line and helicopter while both ships steamed on. A fleet supplied so has no need to turn for home.'),
         ]),
    dict(key='NIGHT_OPERATIONS', name='Night Operations', combats=['STRIKE_TEAM', 'RECON'], aiw=0,
         who='strike teams and recon units',
         art='a crescent moon over a dark silhouette of a soldier with a rifle',
         ranks=[
             dict(tech=(None, 'TECH_GUERRILLA_WARFARE'), fx={'iWithdrawalChange': 10},
                  pedia='In February 1943 Orde Wingate led the first Chindit expedition, about 3,000 men in columns supplied from the air, across the Chindwin into Japanese-held Burma, where they cut railways and moved by night through the jungle. Troops trained to move in darkness slip away before the enemy can close.'),
             dict(tech=(None, 'TECH_ELECTRONICS'), fx={'iAttackCombatModifierChange': 10},
                  pedia='Image-intensifier sights, which multiply the faint light of the stars, reached the infantry in the 1960s; American troops in Vietnam called theirs the Starlight scope. Soldiers who can see in the dark choose when and where a fight begins.'),
             dict(tech=(None, 'TECH_LASER'), fx={'iChanceFirstStrikesChange': 1},
                  pedia='A laser designator marks a target with an invisible spot of light on which a guided bomb or shell homes. Laser-guided bombs were first used in war in 1968, and small teams on the ground have carried designators ever since to bring down precise fire on a target they can see and the enemy cannot see them marking.'),
             dict(tech=(None, 'TECH_STEALTH'), fx={'iWithdrawalChange': 10, 'iAttackCombatModifierChange': 5},
                  pedia='In the night of 3 to 4 July 1976 Israeli commandos flew some 4,000 kilometres to Entebbe in Uganda, landed in the dark, freed the hostages of a hijacked airliner and flew them home the same night. Night raids of such precision need long rehearsal and perfect timing.'),
         ]),
    dict(key='ELECTRONIC_WARFARE', name='Electronic Warfare', combats=AIR + ['HELICOPTER'], aiw=0,
         who='aircraft and helicopters',
         art='a jagged lightning wave crossing a radar screen with a small aircraft at its centre',
         ranks=[
             dict(tech=(None, 'TECH_ELECTRONICS'), fx={'iEvasionChange': 5},
                  pedia='In the night of 24 to 25 July 1943, in the first raid of the battle of Hamburg, British bombers dropped Window for the first time: bundles of strips of aluminium foil cut to the wavelength of the German radars, which filled their screens with false echoes. Aircraft that blind the enemy\'s eyes are hard to intercept.'),
             dict(tech=(None, 'TECH_COMPUTER_SCIENCE'), fx={'iEvasionChange': 5},
                  pedia='From 1965 the United States Air Force flew Wild Weasel aircraft over North Vietnam, two-seaters whose crews listened for the radars of surface-to-air missile sites, located them and attacked them, so that the strike aircraft behind them could get through.'),
             dict(tech=(None, 'TECH_STEALTH'), fx={'iEvasionChange': 10},
                  pedia='On 9 June 1982, over the Bekaa Valley in Lebanon, the Israeli air force first sent in drones to make the Syrian missile batteries switch on their radars, then jammed and destroyed most of the batteries in a few hours. Electronic warfare had become the opening move of any air battle.'),
             dict(tech=(None, 'TECH_MILITARY_ROBOTICS'), fx={'iEvasionChange': 10},
                  pedia='Uncrewed decoys and escort drones that fly ahead of the crewed aircraft, jam the defences and draw their fire are the next step of the long contest between radar and countermeasure.'),
         ]),
    dict(key='PROTOCOL', name='Diplomatic Protocol', combats=['DIPLOMAT', 'EXECUTIVE'], aiw=20,
         who='diplomats and the executives of great companies',
         art='a sealed letter of credence tied with a red ribbon',
         ranks=[
             dict(tech=(None, 'TECH_DIPLOMACY'), fx={'iUpkeepModifier': -20},
                  pedia='The Amarna letters, clay tablets of the fourteenth century BC found at the Egyptian city of Akhetaten, record the correspondence of the pharaohs with the kings of Babylon, Mitanni, Hatti and Assyria: envoys travelled for months, carried gifts both ways and were housed and fed at the host\'s expense. Envoys received by custom cost their senders little.'),
             dict(tech=('TECH_HZ_COURT_CEREMONIAL', 'TECH_PHILOSOPHY'), fx={'iCaptureResistanceModifierChange': 25},
                  pedia='Liutprand of Cremona, sent to Constantinople as an envoy in 949, described in his Antapodosis his audience with the emperor: golden lions that roared, mechanical birds that sang and a throne that rose toward the ceiling. Envoys of a court that keeps such ceremony are guarded as a matter of its own honour.'),
             dict(tech=(None, 'TECH_NATIONALISM'), fx={'iMovesChange': 1},
                  pedia='The Congress of Vienna set down on 19 March 1815 the ranks of diplomatic agents and settled that envoys of the same rank take precedence by the date of their arrival, ending centuries of quarrels over who should go first. Envoys who need not fight over precedence get on with their business.'),
             dict(tech=(None, 'TECH_GLOBALIZATION'), fx={'iCaptureResistanceModifierChange': 25, 'iUpkeepModifier': -10},
                  pedia='The Vienna Convention on Diplomatic Relations, adopted on 18 April 1961, wrote into a treaty the old custom that the person of a diplomatic agent is inviolable: he may not be arrested or detained, and the receiving state must protect him. Nearly every state in the world has since joined it.'),
         ]),
]

# ------------------------------------------------------------------------------------------------------------------
# Writers
# ------------------------------------------------------------------------------------------------------------------
def schema_order(name):
    t = io.open(SCHEMA, encoding='utf-8', errors='replace').read()
    m = re.search(r'<ElementType name="%s"[^>]*>(.*?)</ElementType>' % name, t, re.S)
    return re.findall(r'<element type="(\w+)"', m.group(1))


PROMO_ORDER = schema_order('PromotionInfo')
# AIWeightbyUnitCombatTypes is read by tag name (CvInfos.cpp 5063, CvPromotionInfo::read) but missing from the
# schema's PromotionInfo sequence; live core and NV put it right before Button - so does NB.
if 'AIWeightbyUnitCombatTypes' not in PROMO_ORDER:
    PROMO_ORDER.insert(PROMO_ORDER.index('Button'), 'AIWeightbyUnitCombatTypes')
LINE_ORDER = schema_order('PromotionLineInfo')
I2, I3, I4, I5 = '\t\t', '\t\t\t', '\t\t\t\t', '\t\t\t\t\t'


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def uc(c):
    return 'UNITCOMBAT_' + c


def ptype(L, n):
    return 'PROMOTION_HZ_%s%d' % (L['key'], n)


def artid(L, n):
    return 'hz_promo_%s%d' % (L['key'].lower(), n)


def button(a):
    return 'Art/Interface/Buttons/Horizons/%s.dds' % a


def render(fields, order):
    unknown = [k for k in fields if k not in order]
    if unknown:
        sys.exit('tag not in schema: %s' % unknown)
    out = []
    for tag in order:
        if tag in fields:
            out += fields[tag]
    return out


def simple(tag, val):
    return [I3 + '<%s>%s</%s>' % (tag, val, tag)]


def effects(fx):
    f = {}
    for tag, val in fx.items():
        if tag == 'UnitCombatMods':
            x = [I3 + '<UnitCombatMods>']
            for c, v in val:
                x += [I4 + '<UnitCombatMod>', I5 + '<UnitCombatType>%s</UnitCombatType>' % c,
                      I5 + '<iUnitCombatMod>%d</iUnitCombatMod>' % v, I4 + '</UnitCombatMod>']
            f[tag] = x + [I3 + '</UnitCombatMods>']
        else:
            f[tag] = simple(tag, int(val))
    return f


def write(path, text):
    p = os.path.join(B, path)
    d = os.path.dirname(p)
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(p, 'w', encoding='utf-8', newline='\r\n') as fh:
        fh.write(text)


def fx_words(fx):
    w = {'iWithdrawalChange': '+%d percent withdrawal', 'iCityAttack': '+%d percent city attack',
         'iChanceFirstStrikesChange': '+%d chance of a first strike', 'iCombatPercent': '+%d percent strength',
         'iVisibilityChange': '+%d sight', 'iFriendlyHealChange': '+%d heal in friendly lands',
         'iNeutralHealChange': '+%d heal in neutral lands', 'iEnemyHealChange': '+%d heal in enemy lands',
         'iUpkeepModifier': '%d percent upkeep', 'iAttackCombatModifierChange': '+%d percent attack',
         'iEvasionChange': '+%d evasion', 'iCaptureResistanceModifierChange': '+%d capture resistance',
         'iMovesChange': '+%d move'}
    out = []
    for k, v in fx.items():
        if k == 'UnitCombatMods':
            out.append(', '.join('+%d percent vs %s' % (b, a.replace('UNITCOMBAT_', '').lower()) for a, b in v))
        else:
            out.append(w[k] % v)
    return '; '.join(out)


def gen():
    texts, art, promos, lines, rows = [], [], [], [], []
    for L in LINES:
        lt = 'PROMOTIONLINE_HZ_' + L['key']
        f = {'Type': simple('Type', lt), 'Description': simple('Description', 'TXT_KEY_' + lt),
             'Button': simple('Button', button(artid(L, 1))),
             'UnitCombatPrereqTypes': [I3 + '<UnitCombatPrereqTypes>'] +
                                      [I4 + '<UnitCombatPrereqType>%s</UnitCombatPrereqType>' % uc(c) for c in L['combats']] +
                                      [I3 + '</UnitCombatPrereqTypes>']}
        lines.append([I2 + '<PromotionLineInfo>'] + render(f, LINE_ORDER) + [I2 + '</PromotionLineInfo>'])
        texts.append(('TXT_KEY_' + lt, L['name'] + ' Promotion Line'))
        for i, R in enumerate(L['ranks']):
            n = i + 1
            t = ptype(L, n)
            tech = tech_of(R)
            f = {'Type': simple('Type', t), 'Description': simple('Description', 'TXT_KEY_' + t),
                 'Help': simple('Help', 'TXT_KEY_%s_PEDIA' % t), 'Sound': simple('Sound', 'AS2D_IF_LEVELUP'),
                 'TechPrereq': simple('TechPrereq', tech), 'PromotionLine': simple('PromotionLine', lt),
                 'iLinePriority': simple('iLinePriority', n), 'Button': simple('Button', button(artid(L, n)))}
            if n > 1:
                f['PromotionPrereq'] = simple('PromotionPrereq', ptype(L, n - 1))
            else:
                # rank I lists the line's combats in its own UnitCombats (NV decision 1: switches canAcquireExperience on)
                x = [I3 + '<UnitCombats>']
                for c in L['combats']:
                    x += [I4 + '<UnitCombat>', I5 + '<UnitCombatType>%s</UnitCombatType>' % uc(c),
                          I5 + '<bUnitCombat>1</bUnitCombat>', I4 + '</UnitCombat>']
                f['UnitCombats'] = x + [I3 + '</UnitCombats>']
            if L['aiw']:
                x = [I3 + '<AIWeightbyUnitCombatTypes>']
                for c in L['combats']:
                    x += [I4 + '<AIWeightbyUnitCombatType>', I5 + '<UnitCombatType>%s</UnitCombatType>' % uc(c),
                          I5 + '<iAIWeight>%d</iAIWeight>' % L['aiw'], I4 + '</AIWeightbyUnitCombatType>']
                f['AIWeightbyUnitCombatTypes'] = x + [I3 + '</AIWeightbyUnitCombatTypes>']
            f.update(effects(R['fx']))
            promos.append([I2 + '<PromotionInfo>'] + render(f, PROMO_ORDER) + [I2 + '</PromotionInfo>'])
            disp = '%s %s' % (L['name'], ROMAN[i])
            texts += [('TXT_KEY_' + t, disp), ('TXT_KEY_%s_PEDIA' % t, R['pedia'])]
            art.append((artid(L, n), 'promo', disp + ' (promotion)',
                        'The emblem of the line: %s; %s small gold pip%s along the bottom edge mark the rank. One bold emblem that reads at 32 pixels; no text.'
                        % (L['art'], ['one', 'two', 'three', 'four', 'five'][i], '' if i == 0 else 's')))
            rows.append('\t'.join([t, disp, lt, str(n), tech, L['who'], fx_words(R['fx'])]))

    head = '<?xml version="1.0" encoding="UTF-8"?>'
    note = '<!-- Horizons module, batch NB (round 11): new role promotion lines. Generated by HorizonsDev/staging/NB/_work/gen_nb.py - do not edit. -->'
    x = [head, note, '<Civ4PromotionLineInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<PromotionLineInfos>']
    for l in lines:
        x += l
    x += ['\t</PromotionLineInfos>', '</Civ4PromotionLineInfos>', '']
    write(r'Modules\Horizons\Horizons_NB_CIV4PromotionLineInfos.xml', '\n'.join(x))

    x = [head, note, '<Civ4PromotionInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<PromotionInfos>']
    for p in promos:
        x += p
    x += ['\t</PromotionInfos>', '</Civ4PromotionInfos>', '']
    write(r'Modules\Horizons\Horizons_NB_CIV4PromotionInfos.xml', '\n'.join(x))

    x = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in texts:
        x += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    x += ['</Civ4GameText>', '']
    write(r'XML\GameText\Modules\Horizons\Horizons_NB_CIV4GameText.xml', '\n'.join(x))

    write('promos_NB.tsv', '\n'.join(['promotion\tname\tline\trank\ttech\twho\teffect'] + rows) + '\n')
    write('art_NB.tsv', '\n'.join(['id\tkind\tsubject\tbrief'] + ['\t'.join(a) for a in art]) + '\n')
    print('gen_nb: %d promotions, %d lines, %d texts, %d art rows' % (len(promos), len(lines), len(texts), len(art)))


if __name__ == '__main__':
    gen()
