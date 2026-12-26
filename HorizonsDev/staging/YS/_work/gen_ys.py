# -*- coding: utf-8 -*-
"""Batch YS (round 8 "Crescendo"): three new specialists - Envoy, Athlete, Civil Warden.

Writes, from the ONE table below:
  Modules\\Horizons\\Horizons_YS_CIV4SpecialistInfos.xml     the three SpecialistInfo entries
  XML\\GameText\\Modules\\Horizons\\Horizons_YS_CIV4GameText.xml
  art_YS.tsv                                                 one icon per specialist (Texture = Button)
  specialists_YS.tsv                                         Types, names, roles, slot block for the thread authors
Never hand-edit the outputs; change the table and run:  python gen_ys.py

Engine facts used (HZ\\engine\\c2c\\Sources, read by this author):
  CvInfos.cpp CvSpecialistInfo::read 700-780   tags read (Texture, bVisible, GreatPeopleUnitType, iGreatPeopleRateChange,
                                                Categories, Yields, Commerces, PropertyManipulators, iHealthPercent,
                                                iHappinessPercent, UnitCombatExperienceTypes); Help via CvInfoBase::read 178
  CvCity.cpp processSpecialist 5229-5300       what each tag does in the city
  CvCityAI.cpp AI_specialistValue 566-780      governor / AI value: health and happiness are read as percent / 100
                                                (so 100 = one point; 50 would be worth 0 to the AI); property sources
                                                count ONLY if GameObjectType is GAMEOBJECT_CITY or _PLOT (749)
  CvPropertySource.cpp isActive 65-76 and CvPropertySolver.cpp instantiateManipulators 250-256: a source with
                                                GameObjectType CITY and no RelationType acts on the city it sits in,
                                                exactly like a source with no object type -> same effect, AI sees it
  CvGameObject.cpp 692-700                     specialist manipulators run once PER specialist in the city
  CvGameTextMgr.cpp parseSpecialistHelpActual  hover shows yields, commerces, XP, GP rate, health / happiness,
                                                manipulators, then <Help> (not in the Pedia)
"""
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
YS = os.path.dirname(HERE)

# Guide 3.4 / YP preparedness_block.md: the Warden's Preparedness source goes behind ONE switch. If YP is not
# installed, PROPERTY_HZ_PREPAREDNESS does not resolve and the module fails to load -> switch off together with YP.
USE_PREPAREDNESS = True
PREP_TYPE = 'PROPERTY_HZ_PREPAREDNESS'

# ----------------------------------------------------------------------------------------------------------------
# THE TABLE
# ----------------------------------------------------------------------------------------------------------------
# yields: food, production, commerce;  commerces: gold, research, culture, espionage (CIV4CommerceInfo order)
# health / happy: percent, 100 = one point (CvCityAI 724-725 divide by 100)
SPECIALISTS = [
    dict(
        key='ENVOY',
        name='Envoy',
        role='diplomacy: culture and espionage, a little gold; Great Statesman points; free XP for diplomat units',
        threads='Seal (CD), Altar (CP), Tale (CT); destiny Concord (DC)',
        category='CATEGORY_SPECIALIST_GROUP_POLITICAL',
        gp_unit='UNIT_GREAT_STATESMAN', gp_name='Great Statesman', gp_rate=3,
        yields=(0, 0, 0), commerces=(1, 0, 2, 2),
        health=0, happy=0,
        xp=[('UNITCOMBAT_DIPLOMAT', 1)],
        prep=0,
        pedia=(
            "An envoy carries one ruler's word to another and brings the answer home. The oldest diplomatic archive "
            "that survives is the Amarna letters, clay tablets of the fourteenth century BC found at el-Amarna in "
            "Egypt around 1887. Written mostly in Akkadian, the shared language of diplomacy in their age, they hold "
            "the bargaining of the kings of Babylon, Assyria, Mitanni and the Hittites with the pharaohs Amenhotep "
            "III and Akhenaten over gifts, marriages and gold; Tushratta of Mitanni reminded Egypt that his own "
            "messengers, staying there, had seen with their own eyes the gold promised for his statues. In "
            "fifteenth-century Italy the envoy began to stay: Nicodemo Tranchedini, the agent of Francesco Sforza, "
            "Duke of Milan from 1450, lived in the Florence of Cosimo de' Medici for most of the years from 1445 to "
            "1468, and some historians call him the first resident ambassador. By the late sixteenth century permanent missions "
            "were the custom in Europe. The Congress of Vienna fixed the ranks of diplomats in its regulation of 19 "
            "March 1815, with ambassadors first and envoys and ministers below them, and the Vienna Convention on "
            "Diplomatic Relations of 18 April 1961 still governs the embassies of the world."
            "[NEWLINE][NEWLINE]"
            "Cities gain posts for Envoys from buildings of statecraft, of religious and philosophical thought and "
            "of letters. Each Envoy adds culture, espionage and a little gold, earns points towards a Great "
            "Statesman and gives experience to diplomat units trained in the city."),
        icon=('A robed envoy seen from the waist up, holding a sealed letter with a red wax seal forward in both '
              'hands, a small furled pennant over one shoulder. Deep blue robe, cream letter, red seal; plain '
              'warm-grey background. One clear figure that reads at the size of a city-screen button; no text.'),
    ),
    dict(
        key='ATHLETE',
        name='Athlete',
        role='sport: happiness and culture, a little gold; Great Artist points; free XP for entertainer units',
        threads='Arena (CA), Stage (CS), Inn (CI)',
        category='CATEGORY_SPECIALIST_GROUP_CULTURAL',
        gp_unit='UNIT_ARTIST', gp_name='Great Artist', gp_rate=2,
        yields=(0, 0, 0), commerces=(1, 0, 2, 0),
        health=0, happy=100,
        xp=[('UNITCOMBAT_ENTERTAINER', 1)],
        prep=0,
        pedia=(
            "Greek tradition dated the first Olympic Games to 776 BC and named Coroebus of Elis, winner of the "
            "footrace called the stadion, as the first champion; a victor's prize was a wreath of olive leaves. "
            "Milo of Croton, a wrestler of the sixth century BC, won at Olympia six times, once as a boy and five "
            "times as a man, and seven times at the Pythian Games. Rome's chariot races made their drivers rich: an "
            "inscription set up in Rome records that Gaius Appuleius Diocles, a Lusitanian who first raced in Rome "
            "in AD 122 and drove for twenty-four years, started 4,257 four-horse races, won 1,462 of them and earned "
            "35,863,120 sesterces. The International Olympic Committee, founded at a congress in Paris in 1894 at "
            "the call of Pierre de Coubertin, revived the Games at Athens in April 1896. There James Connolly of the "
            "United States won the triple jump on 6 April, the first Olympic title in more than fifteen centuries, "
            "and a water carrier, Spyridon Louis, won the first marathon and became a national hero."
            "[NEWLINE][NEWLINE]"
            "Cities gain places for Athletes from buildings of sport, theatre and hospitality. Each Athlete makes "
            "the city happier, adds culture and a little gold, earns points towards a Great Artist and gives "
            "experience to entertainer units trained in the city."),
        icon=('A runner in mid-stride seen from the side, one arm forward, a laurel wreath on the head, crossing a '
              'white finishing line on a red running track. Bronze-toned figure, red track, white line, pale sky. '
              'One clear figure that reads at the size of a city-screen button; no text.'),
    ),
    dict(
        key='WARDEN',
        name='Civil Warden',
        role=('public safety: health and a little production, raises Preparedness (+2 a turn each); Great Doctor '
              'points; free XP for health-care units'),
        threads='Bell (CU), Wall (CR), Shadow (CH)',
        category='CATEGORY_SPECIALIST_GROUP_MEDICAL',
        gp_unit='UNIT_DOCTOR', gp_name='Great Doctor', gp_rate=3,
        yields=(0, 1, 0), commerces=(0, 0, 0, 0),
        health=100, happy=0,
        xp=[('UNITCOMBAT_HEALTH_CARE', 1)],
        prep=2,                 # YP block section 2: exactly +2 per Warden (one small source)
        pedia=(
            "Every town has needed people whose task is to see trouble coming. The Statute of Winchester, given "
            "royal assent by Edward I of England on 8 October 1285, set the hours at which the gates of great towns "
            "were shut and the night watch began and ended, and ordered that the hue and cry be raised and followed "
            "after a robbery. In January 1648 the council of New Amsterdam forbade new wooden chimneys and appointed "
            "four firewardens, one councillor and three townsmen, to inspect the chimneys of the town and fine the "
            "owner of every dirty one three guilders. The best-known wardens served in Britain's Air Raid Wardens' "
            "Service, set up in April 1937: about 1.4 million people were wardens during the Second World War, most "
            "of them part-time volunteers on duty a few nights a week and one in six a woman. They enforced the "
            "blackout, handed out and checked gas masks, guided people into the shelters and reported fires and "
            "damage to their control centres; in 1941 the service took the name Civil Defence."
            "[NEWLINE][NEWLINE]"
            "Cities gain posts for Civil Wardens from buildings of public safety, fortification and security. Each "
            "Civil Warden adds health and a little production, %searns points towards a Great Doctor and gives "
            "experience to health-care units trained in the city."),
        icon=('A civil defence warden seen from the chest up, wearing a plain steel helmet marked with a white W '
              'and holding up a lit hand lantern, a coiled whistle cord on the chest. Dark navy coat, grey helmet, '
              'warm yellow lantern light against a night-blue background. One clear figure that reads at the size '
              'of a city-screen button; the W on the helmet is the only letter.'),
    ),
]

PREP_PHRASE = 'raises the city\'s Preparedness, '      # dropped from the Warden's text when USE_PREPAREDNESS is off

# ----------------------------------------------------------------------------------------------------------------
# writers
# ----------------------------------------------------------------------------------------------------------------


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def stype(s):
    return 'SPECIALIST_HZ_' + s['key']


def button(s):
    return 'Art/Interface/Buttons/Horizons/hz_spec_%s.dds' % s['key'].lower()


def pedia(s):
    t = s['pedia']
    if '%s' in t:
        t = t % (PREP_PHRASE if (USE_PREPAREDNESS and s['prep']) else '')
    return t


def help_text(s):
    return '[ICON_BULLET]Great people points go towards a %s' % s['gp_name']


def specialist_xml():
    o = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch YS (round 8 "Crescendo"): three specialists. Slots come only from buildings '
         'of other round-8 batches (SpecialistCounts). Generated by _work/gen_ys.py - do not edit. -->',
         '<Civ4SpecialistInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">',
         '\t<SpecialistInfos>']
    for s in SPECIALISTS:
        t = stype(s)
        o += ['\t\t<SpecialistInfo>',
              '\t\t\t<Type>%s</Type>' % t,
              '\t\t\t<Description>TXT_KEY_%s</Description>' % t,
              '\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % t,
              '\t\t\t<Help>TXT_KEY_%s_HELP</Help>' % t,
              '\t\t\t<Texture>%s</Texture>' % button(s),
              '\t\t\t<bVisible>1</bVisible>',
              '\t\t\t<Categories>',
              '\t\t\t\t<Category>CATEGORY_ASSIGNABLE_SPECIALISTS</Category>',
              '\t\t\t\t<Category>%s</Category>' % s['category'],
              '\t\t\t</Categories>',
              '\t\t\t<GreatPeopleUnitType>%s</GreatPeopleUnitType>' % s['gp_unit'],
              '\t\t\t<iGreatPeopleRateChange>%d</iGreatPeopleRateChange>' % s['gp_rate'],
              '\t\t\t<Yields>']
        o += ['\t\t\t\t<iYield>%d</iYield>' % v for v in s['yields']]
        o += ['\t\t\t</Yields>', '\t\t\t<Commerces>']
        o += ['\t\t\t\t<iCommerce>%d</iCommerce>' % v for v in s['commerces']]
        o += ['\t\t\t</Commerces>']
        if s['health']:
            o.append('\t\t\t<iHealthPercent>%d</iHealthPercent>' % s['health'])
        if s['happy']:
            o.append('\t\t\t<iHappinessPercent>%d</iHappinessPercent>' % s['happy'])
        o.append('\t\t\t<UnitCombatExperienceTypes>')
        for uc, mod in s['xp']:
            o += ['\t\t\t\t<UnitCombatExperienceType>',
                  '\t\t\t\t\t<UnitCombatType>%s</UnitCombatType>' % uc,
                  '\t\t\t\t\t<iModifier>%d</iModifier>' % mod,
                  '\t\t\t\t</UnitCombatExperienceType>']
        o.append('\t\t\t</UnitCombatExperienceTypes>')
        o.append('\t\t\t<Button>%s</Button>' % button(s))
        if USE_PREPAREDNESS and s['prep']:
            # YP preparedness_block.md section 2, plus GameObjectType CITY so that the governor / AI values the
            # source (CvCityAI.cpp 748-749); without a RelationType it acts on the specialist's own city exactly as
            # an untyped source does (CvPropertySolver.cpp 252-255, CvPropertySource.cpp 67).
            o += ['\t\t\t<PropertyManipulators>',
                  '\t\t\t\t<PropertySource>',
                  '\t\t\t\t\t<PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType>',
                  '\t\t\t\t\t<PropertyType>%s</PropertyType>' % PREP_TYPE,
                  '\t\t\t\t\t<GameObjectType>GAMEOBJECT_CITY</GameObjectType>',
                  '\t\t\t\t\t<iAmountPerTurn>%d</iAmountPerTurn>' % s['prep'],
                  '\t\t\t\t</PropertySource>',
                  '\t\t\t</PropertyManipulators>']
        o.append('\t\t</SpecialistInfo>')
    o += ['\t</SpecialistInfos>', '</Civ4SpecialistInfos>', '']
    return '\n'.join(o)


def text_entries():
    e = []
    for s in SPECIALISTS:
        t = stype(s)
        e.append(('TXT_KEY_%s' % t, s['name']))
        e.append(('TXT_KEY_%s_PEDIA' % t, pedia(s)))
        e.append(('TXT_KEY_%s_HELP' % t, help_text(s)))
    return e


def gametext_xml():
    o = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for tag, eng in text_entries():
        o += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % tag, '\t\t<English>%s</English>' % esc(eng), '\t</TEXT>']
    o += ['</Civ4GameText>', '']
    return '\n'.join(o)


def art_tsv():
    o = ['id\tkind\tsubject\tbrief']
    for s in SPECIALISTS:
        o.append('hz_spec_%s\ticon\t%s (specialist; city-screen button and Pedia icon, file %s)\t%s'
                 % (s['key'].lower(), s['name'], button(s), s['icon']))
    return '\n'.join(o) + '\n'


def slot_block(s):
    return ('<SpecialistCounts><SpecialistCount><SpecialistType>%s</SpecialistType><iSpecialistCount>1'
            '</iSpecialistCount></SpecialistCount></SpecialistCounts>' % stype(s))


def specialists_tsv():
    o = ['type\tname\trole\tgreat_person\tthreads_that_give_slots\tslot_tag']
    for s in SPECIALISTS:
        o.append('\t'.join([stype(s), s['name'], s['role'], s['gp_unit'], s['threads'], slot_block(s)]))
    return '\n'.join(o) + '\n'


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    text.encode('ascii')          # ASCII only (guide 1.2) - raises if not
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def main():
    write(os.path.join(YS, 'Modules', 'Horizons', 'Horizons_YS_CIV4SpecialistInfos.xml'), specialist_xml())
    write(os.path.join(YS, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_YS_CIV4GameText.xml'), gametext_xml())
    write(os.path.join(YS, 'art_YS.tsv'), art_tsv())
    write(os.path.join(YS, 'specialists_YS.tsv'), specialists_tsv())
    print('YS: %d specialists, %d texts, %d art rows, USE_PREPAREDNESS=%s'
          % (len(SPECIALISTS), len(text_entries()), len(SPECIALISTS), USE_PREPAREDNESS))


if __name__ == '__main__':
    main()
