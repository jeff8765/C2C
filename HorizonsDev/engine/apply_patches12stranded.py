# -*- coding: ascii -*-
"""Engine rebuilt12: a group that stands still is not asked every turn whether it is stranded (2026-11-19).

Measured on rebuilt11 (bench\\out\\tp_n2, sampler window on the Neanderthal and barbarian phases of the player's Giant
Sol game): CvReachablePlotSet::enumerateReachablePlotsInternal is 10 % of the window and half of it comes from
CvSelectionGroup::isStranded -> calculateIsStranded -> isHasPathToAreaPlayerCity / ...EnemyCity, which floods the
whole land area reachable by the group (range MAX_INT) and then searches a path to the first city in it.  The answer
is cached in the group, but the cache is dropped at every turn (CvSelectionGroup::doTurn), so every group whose unit
AI asks - Neanderthal "city defenders" that have no city to stand in, barbarians outside their cities, and later the
AI civs' units as well - pays for the flood every turn while standing on the same plot.

The change: "not stranded" is remembered per group (owner, group id) with the plot, the head unit and the game turn.
While the group still stands on that plot with that head unit, the answer is reused for three to five turns (by
group id, so that they do not all ask again in the same turn).  "Stranded" is never remembered, and a group that
moved is always asked.  The memory is not saved; it empties itself when the turn counter runs backwards (another
game loaded).  Worst case in play: a group that stood still learns up to five turns late that it has become stranded.

    python apply_patches12stranded.py --src=<copy>\\Sources            apply to a build copy
    python apply_patches12stranded.py --check --src=<copy>\\Sources    report only
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = '--check' in sys.argv
TAG = 'Horizons stranded memory (rebuilt12)'

BEFORE = '''bool CvSelectionGroup::isStranded()
{
\tPROFILE_FUNC();

\tif (!m_bIsStrandedCacheValid)
\t{
\t\tm_bIsStrandedCache = calculateIsStranded();
\t\tm_bIsStrandedCacheValid = true;
\t}
\treturn m_bIsStrandedCache;
}
'''

AFTER = '''// ''' + TAG + ''': see HorizonsDev\\engine\\apply_patches12stranded.py.  Where and when a group was last
// found "not stranded"; while it stands there with the same head unit the whole-area search is not repeated.
struct HzNotStranded
{
\tint iX;
\tint iY;
\tint iHeadUnit;
\tint iTurn;
};
static std::map<std::pair<int, int>, HzNotStranded> g_hzNotStranded;\t// (owner, group id)
static int g_hzNotStrandedTurn = -1;

bool CvSelectionGroup::isStranded()
{
\tPROFILE_FUNC();

\tif (!m_bIsStrandedCacheValid)
\t{
\t\tconst int iHzTurn = GC.getGame().getGameTurn();
\t\tif (iHzTurn < g_hzNotStrandedTurn || g_hzNotStranded.size() > 16384)
\t\t{
\t\t\tg_hzNotStranded.clear();\t// another game was loaded (or the map grew out of hand)
\t\t}
\t\tg_hzNotStrandedTurn = iHzTurn;

\t\tconst std::pair<int, int> hzKey((int)getOwner(), getID());
\t\tconst CvUnit* pHzHead = getHeadUnit();
\t\tconst bool bHzPlaced = (pHzHead != NULL && plot() != NULL);
\t\tstd::map<std::pair<int, int>, HzNotStranded>::iterator itHz = g_hzNotStranded.find(hzKey);

\t\tif (itHz != g_hzNotStranded.end() && bHzPlaced
\t\t&& itHz->second.iX == getX() && itHz->second.iY == getY()
\t\t&& itHz->second.iHeadUnit == pHzHead->getID()
\t\t&& iHzTurn >= itHz->second.iTurn && iHzTurn - itHz->second.iTurn <= 3 + (getID() % 3))
\t\t{
\t\t\tm_bIsStrandedCache = false;
\t\t}
\t\telse
\t\t{
\t\t\tm_bIsStrandedCache = calculateIsStranded();

\t\t\tif (!m_bIsStrandedCache && bHzPlaced)
\t\t\t{
\t\t\t\tHzNotStranded kHzNew;
\t\t\t\tkHzNew.iX = getX();
\t\t\t\tkHzNew.iY = getY();
\t\t\t\tkHzNew.iHeadUnit = pHzHead->getID();
\t\t\t\tkHzNew.iTurn = iHzTurn;
\t\t\t\tg_hzNotStranded[hzKey] = kHzNew;
\t\t\t}
\t\t\telse if (itHz != g_hzNotStranded.end())
\t\t\t{
\t\t\t\tg_hzNotStranded.erase(itHz);
\t\t\t}
\t\t}
\t\tm_bIsStrandedCacheValid = true;
\t}
\treturn m_bIsStrandedCache;
}
'''


def main():
    src = os.path.normpath(os.path.join(HERE, 'c2c', 'Sources'))
    for a in sys.argv[1:]:
        if a.startswith('--src='):
            src = a[6:]
    path = os.path.join(src, 'CvSelectionGroup.cpp')
    raw = io.open(path, encoding='latin-1', newline='').read()
    nl = '\r\n' if '\r\n' in raw else '\n'
    b = BEFORE.replace('\n', nl)
    a = AFTER.replace('\n', nl)
    if TAG in raw:
        print('applied already : CvSelectionGroup.cpp')
        return
    if raw.count(b) != 1:
        raise SystemExit('!!! NOT APPLICABLE: CvSelectionGroup::isStranded found %d times in the expected form - nothing written' % raw.count(b))
    if CHECK:
        print('applicable      : CvSelectionGroup.cpp (isStranded)')
        return
    io.open(path, 'w', encoding='latin-1', newline='').write(raw.replace(b, a))
    print('applied         : CvSelectionGroup.cpp (isStranded)')


if __name__ == '__main__':
    main()
