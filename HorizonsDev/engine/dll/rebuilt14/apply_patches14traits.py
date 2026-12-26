# -*- coding: ascii -*-
"""Engine rebuilt14 = rebuilt13 + four Python calls for resetting leader traits (2026-11-21).

The user (2026-11-21), in their Developing Leaders game that was started WITHOUT Complex Traits: "Can you switch the
game and also somehow remove all the traits so i can pick again?"

Python could already switch a game option (CyGame.setOption) but could not take traits away or lower the leader
level, and a recalculation of modifiers could only be asked for from the keyboard (Ctrl+Shift+R).  New calls, all
plain pass-throughs to existing engine functions (no game rule changes, no save-format change):

  CyPlayer.getLeaderHeadLevel()        CvPlayer::getLeaderHeadLevel   (number of trait picks earned so far)
  CyPlayer.setLeaderHeadLevel(i)       CvPlayer::setLeaderHeadLevel
  CyPlayer.clearLeaderTraits()         CvPlayer::clearLeaderTraits    (removes every non-civilization trait,
                                                                       undoing its effects, and sets the level to 0)
  CyGame.recalculateModifiers()        CvGame::recalculateModifiers   (what Ctrl+Shift+R does; also re-resolves the
                                                                       option-dependent info replacements)

    python apply_patches14traits.py --src=<copy>\\Sources            apply to a build copy
    python apply_patches14traits.py --check --src=<copy>\\Sources    report only
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = '--check' in sys.argv
TAG = 'Horizons trait reset calls (rebuilt14)'

# file -> [(what, text to find exactly once, replacement)]
EDITS = {
    'CyPlayer.h': [
        ('declarations',
         '\tbool hasTrait(int /*TraitTypes*/ iIndex) const;\n',
         '\tbool hasTrait(int /*TraitTypes*/ iIndex) const;\n'
         '\t// ' + TAG + '\n'
         '\tint getLeaderHeadLevel() const;\n'
         '\tvoid setLeaderHeadLevel(int iValue);\n'
         '\tvoid clearLeaderTraits();\n'),
    ],
    'CyPlayer.cpp': [
        ('definitions',
         'bool CyPlayer::hasTrait(int /*TraitTypes*/ iIndex) const\n{\n',
         '// ' + TAG + ': see HorizonsDev\\engine\\apply_patches14traits.py\n'
         'int CyPlayer::getLeaderHeadLevel() const\n{\n\treturn m_pPlayer->getLeaderHeadLevel();\n}\n\n'
         'void CyPlayer::setLeaderHeadLevel(int iValue)\n{\n\tm_pPlayer->setLeaderHeadLevel(iValue);\n}\n\n'
         'void CyPlayer::clearLeaderTraits()\n{\n\tm_pPlayer->clearLeaderTraits();\n}\n\n'
         'bool CyPlayer::hasTrait(int /*TraitTypes*/ iIndex) const\n{\n'),
    ],
    'CvPythonPlayerLoader.cpp': [
        ('python names',
         '\t\t.def("hasTrait", &CyPlayer::hasTrait, "bool hasTrait(int /*TraitTypes*/ iIndex) - returns True if player is the Trait Type.")\n',
         '\t\t.def("hasTrait", &CyPlayer::hasTrait, "bool hasTrait(int /*TraitTypes*/ iIndex) - returns True if player is the Trait Type.")\n'
         '\t\t.def("getLeaderHeadLevel", &CyPlayer::getLeaderHeadLevel, "int () - leader level (trait picks earned); ' + TAG + '")\n'
         '\t\t.def("setLeaderHeadLevel", &CyPlayer::setLeaderHeadLevel, "void (int) - ' + TAG + '")\n'
         '\t\t.def("clearLeaderTraits", &CyPlayer::clearLeaderTraits, "void () - remove all non-civilization traits, level 0; ' + TAG + '")\n'),
    ],
    'CyGame.h': [
        ('declaration',
         '\tvoid setOption(GameOptionTypes eIndex, bool bEnabled);\n',
         '\tvoid setOption(GameOptionTypes eIndex, bool bEnabled);\n'
         '\tvoid recalculateModifiers(); // ' + TAG + '\n'),
    ],
    'CyGame.cpp': [
        ('definition',
         'void CyGame::setOption(GameOptionTypes eIndex, bool bEnabled)\n{\n',
         '// ' + TAG + ': see HorizonsDev\\engine\\apply_patches14traits.py\n'
         'void CyGame::recalculateModifiers()\n{\n\tm_pGame.recalculateModifiers();\n}\n\n'
         'void CyGame::setOption(GameOptionTypes eIndex, bool bEnabled)\n{\n'),
    ],
    'CyGameInterface.cpp': [
        ('python name',
         '\t\t.def("setOption", &CyGame::setOption, "void (GameOptionIndex, bEnabled) - sets a Game Option")\n',
         '\t\t.def("setOption", &CyGame::setOption, "void (GameOptionIndex, bEnabled) - sets a Game Option")\n'
         '\t\t.def("recalculateModifiers", &CyGame::recalculateModifiers, "void () - what Ctrl+Shift+R does; ' + TAG + '")\n'),
    ],
}


def main():
    src = os.path.normpath(os.path.join(HERE, 'c2c', 'Sources'))
    for a in sys.argv[1:]:
        if a.startswith('--src='):
            src = a[6:]
    out = {}
    for name, edits in sorted(EDITS.items()):
        path = os.path.join(src, name)
        raw = io.open(path, encoding='latin-1', newline='').read()
        nl = '\r\n' if '\r\n' in raw else '\n'
        if TAG in raw:
            print('applied already : %s' % name)
            continue
        new = raw
        for what, before, after in edits:
            b = before.replace('\n', nl)
            if new.count(b) != 1:
                raise SystemExit('!!! NOT APPLICABLE: %s "%s" found %d times - nothing written' % (name, what, new.count(b)))
            new = new.replace(b, after.replace('\n', nl))
        out[path] = (name, new, len(edits))
    for path, (name, new, n) in sorted(out.items()):
        if CHECK:
            print('applicable      : %s (%d edits)' % (name, n))
        else:
            io.open(path, 'w', encoding='latin-1', newline='').write(new)
            print('applied         : %s (%d edits)' % (name, n))


if __name__ == '__main__':
    main()
