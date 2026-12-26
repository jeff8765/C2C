# -*- coding: ascii -*-
"""Leader traits without technology requirements (2026-11-20).

The user: "Oh, can you remove the tech requirements for leader traits?"

The only technology requirements of traits are the <PrereqTech> lines of the second and third step of each trait line
in Assets/Modules/Thunderbrd/Traits/C2C_TB_CIV4TraitInfos.xml (TECH_RENAISSANCE_LIFESTYLE / TECH_INFORMATION_LIFESTYLE;
the trait promotion lines have none, the core trait file has none).  They are set to NONE.  Everything else that
gates a trait stays: the earlier step of the same line (<TraitPrereq>), the game options, the points to earn.

    python trait_tech_free.py            apply (backup in HorizonsDev/backups, once)
    python trait_tech_free.py --check    report only
    python trait_tech_free.py --undo     put the original file back
"""
import io, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.normpath(os.path.join(HERE, '..', '..'))
PATH = os.path.join(MOD, 'Assets', 'Modules', 'Thunderbrd', 'Traits', 'C2C_TB_CIV4TraitInfos.xml')
BACKUP = os.path.join(HERE, '..', 'backups', 'C2C_TB_CIV4TraitInfos.before-trait-tech-free.xml')
RX = re.compile(r'<PrereqTech>(TECH_\w+)</PrereqTech>')


def main():
    if '--undo' in sys.argv:
        if not os.path.exists(BACKUP):
            print('no backup: nothing to undo')
            return
        shutil.copy2(BACKUP, PATH)
        print('undone: the original trait file is back')
        return
    raw = io.open(PATH, encoding='latin-1', newline='').read()
    found = RX.findall(raw)
    counts = {}
    for t in found:
        counts[t] = counts.get(t, 0) + 1
    if not found:
        print('applied already: no trait has a technology requirement')
        return
    print('technology requirements found: %d  %s' % (len(found), counts))
    if '--check' in sys.argv:
        return
    if not os.path.exists(BACKUP):
        shutil.copy2(PATH, BACKUP)
    io.open(PATH, 'w', encoding='latin-1', newline='').write(RX.sub('<PrereqTech>NONE</PrereqTech>', raw))
    print('applied: all set to NONE')


if __name__ == '__main__':
    main()
