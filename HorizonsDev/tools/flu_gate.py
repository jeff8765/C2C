# -*- coding: ascii -*-
"""The influenza event only from the Industrial era on (2026-11-20).

The user: "Can you turn off the flu epidemic event? At least until the Industrial Age? Losing 3 population points
from a city is brutal when each one takes 200-300 turns".

EVENTTRIGGER_INFLUENZA (Assets/XML/Events/CIV4EventTriggerInfos.xml, a file of the mod itself that the Horizons pack
does not touch) gets an <OrPreReqs> list of every Industrial-era technology of the mod's own tech file: the trigger
needs one of them (CvPlayer::isEventTriggerPossible), i.e. the player has entered the Industrial era.  The event
still ends with Medicine (canTriggerInfluenza in CvRandomEventInterface.py), itself an Industrial-era technology.
The gate is in the XML, not in that Python file, because the pack's installer owns the Python file.

    python flu_gate.py            apply (backup in HorizonsDev/backups, once)
    python flu_gate.py --check    report only
    python flu_gate.py --undo     take the list out again
"""
import io, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.normpath(os.path.join(HERE, '..', '..'))
TRIG = os.path.join(MOD, 'Assets', 'XML', 'Events', 'CIV4EventTriggerInfos.xml')
TECH = os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml')
BACKUP = os.path.join(HERE, '..', 'backups', 'CIV4EventTriggerInfos.before-flu-gate.xml')
MARK = '<!-- Horizons flu gate: only from the Industrial era on (HorizonsDev/tools/flu_gate.py) -->'
ANCHOR = '\t\t\t\t<Event>EVENT_INFLUENZA_2</Event>\n\t\t\t</Events>\n'


def industrial_techs():
    raw = io.open(TECH, encoding='latin-1').read()
    out = []
    for block in raw.split('<TechInfo>')[1:]:
        block = block.split('</TechInfo>')[0]
        if '<Era>C2C_ERA_INDUSTRIAL</Era>' in block:
            out.append(re.search(r'<Type>(TECH_\w+)</Type>', block).group(1))
    return out


def main():
    raw = io.open(TRIG, encoding='latin-1', newline='').read()
    nl = '\r\n' if '\r\n' in raw else '\n'
    anchor = ANCHOR.replace('\n', nl)
    techs = industrial_techs()
    block = '\t\t\t' + MARK + nl + '\t\t\t<OrPreReqs>' + nl + ''.join(
        '\t\t\t\t<PrereqTech>%s</PrereqTech>%s' % (t, nl) for t in techs) + '\t\t\t</OrPreReqs>' + nl
    if '--undo' in sys.argv:
        m = re.search(re.escape('\t\t\t' + MARK) + r'.*?</OrPreReqs>' + nl, raw, re.S)
        if not m:
            print('not applied: nothing to undo')
            return
        io.open(TRIG, 'w', encoding='latin-1', newline='').write(raw[:m.start()] + raw[m.end():])
        print('undone: the influenza trigger has no tech gate any more')
        return
    if MARK in raw:
        print('applied already (%d Industrial technologies in the mod\'s tech file)' % len(techs))
        return
    if raw.count(anchor) != 1 or len(techs) < 20:
        raise SystemExit('!!! NOT APPLICABLE: anchor found %d times, %d technologies - nothing written' % (raw.count(anchor), len(techs)))
    if '--check' in sys.argv:
        print('applicable: %d Industrial technologies' % len(techs))
        return
    if not os.path.exists(BACKUP):
        shutil.copy2(TRIG, BACKUP)
    io.open(TRIG, 'w', encoding='latin-1', newline='').write(raw.replace(anchor, anchor + block))
    print('applied: EVENTTRIGGER_INFLUENZA needs one of %d Industrial technologies (%s ... %s)' % (len(techs), techs[0], techs[-1]))


if __name__ == '__main__':
    main()
