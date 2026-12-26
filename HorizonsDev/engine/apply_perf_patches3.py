# -*- coding: utf-8 -*-
"""Round 3 of the Horizons performance patches for the engine source in engine\\c2c\\Sources (v44.BETA.8419):
automated workers.  Apply after rounds 1 and 2.

    python apply_perf_patches3.py            apply
    python apply_perf_patches3.py --check    report

Profile (bench\\out\\auto1\\profile.txt, the player's 102 automated workers): CvUnitAI::AI_routeTerritory walks every
plot the player owns, asks CvPlayer::getBestRoute for each, and that asks, for every route build, the Python callback
canBuild(x, y, build, player).  That is millions of Python calls per turn; the 64-entry cache in front of it cannot
help.  The callback of this build of the mod (Assets\\Python\\CvGameUtils.py, the only handler registered) answers
-1 = "no opinion" for every build whose type does not start with BUILD_BONUS_, and for every plot that has a bonus or
is water.  The patch gives that same answer without calling Python.

THIS TIES THE DLL TO THAT SCRIPT: if canBuild() in CvGameUtils.py is ever changed to have an opinion on other builds,
remove this patch (or use the mod's own DLL: dllswap.py use original).
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'c2c', 'Sources')
CHECK = '--check' in sys.argv

PATCHES = []


def P(name, path, before, after):
    PATCHES.append((name, path, before, after))


P('python canBuild prefilter: helper', 'CvPlot.cpp', '''long CvPlot::canBuildFromPython(BuildTypes eBuild, PlayerTypes ePlayer) const
{
	PROFILE_FUNC();
''', '''// Horizons performance patch, round 3 (2026-11).  The Python callback canBuild() of this build of the mod
// (Assets/Python/CvGameUtils.py; no other handler is registered) reads:
//     plot has no bonus and is not water, and the build's type starts with "BUILD_BONUS_"  ->  1 or 0
//     anything else                                                                       ->  -1 ("no opinion")
// An automated worker asks it for every route build on every plot its owner has (CvUnitAI::AI_routeTerritory ->
// CvPlayer::getBestRoute): millions of calls a turn that all answer -1.  The same answer is now given here, without
// the call, for every build that is not a bonus-placing build and for every plot that has a bonus or is water.
// If that script is ever changed to have an opinion on other builds, this shortcut has to go.
static bool isBonusPlacingBuild(BuildTypes eBuild)
{
	static std::vector<char>* pFlags = NULL;

	if (pFlags == NULL)
	{
		pFlags = new std::vector<char>(GC.getNumBuildInfos(), 0);

		for (int iI = 0; iI < GC.getNumBuildInfos(); iI++)
		{
			const char* szType = GC.getBuildInfo((BuildTypes)iI).getType();
			(*pFlags)[iI] = (szType != NULL && strncmp(szType, "BUILD_BONUS_", 12) == 0) ? 1 : 0;
		}
	}
	return eBuild >= 0 && eBuild < (int)pFlags->size() && (*pFlags)[eBuild] != 0;
}

long CvPlot::canBuildFromPython(BuildTypes eBuild, PlayerTypes ePlayer) const
{
	PROFILE_FUNC();
''')

P('python canBuild prefilter: use', 'CvPlot.cpp', '''	if ( !GET_PLAYER(ePlayer).canHaveBuilder(eBuild) )
	{
		return 0L;
	}

	struct canBuildCacheEntry* entry;
''', '''	if ( !GET_PLAYER(ePlayer).canHaveBuilder(eBuild) )
	{
		return 0L;
	}

	// Horizons performance patch, round 3: the answer Python would give, without asking (see isBonusPlacingBuild)
	if (!isBonusPlacingBuild(eBuild) || getBonusType() != NO_BONUS || isWater())
	{
		return -1L;
	}

	struct canBuildCacheEntry* entry;
''')


def main():
    bad = 0
    texts = {}
    for name, path, before, after in PATCHES:
        full = os.path.join(SRC, path)
        if path not in texts:
            raw = io.open(full, encoding='latin-1', newline='').read()
            texts[path] = [raw, '\r\n' if '\r\n' in raw else '\n', False]
        t, nl, _ = texts[path]
        b = before.replace('\n', nl)
        a = after.replace('\n', nl)
        if a in t:
            print('applied already : %s (%s)' % (name, path))
            continue
        n = t.count(b)
        if n != 1:
            print('!!! NOT APPLICABLE: %s (%s): before-text found %d times' % (name, path, n))
            bad += 1
            continue
        if CHECK:
            print('applicable      : %s (%s)' % (name, path))
        else:
            texts[path][0] = t.replace(b, a)
            texts[path][2] = True
            print('applied         : %s (%s)' % (name, path))
    if bad:
        raise SystemExit('%d patch(es) not applicable - nothing written' % bad)
    if not CHECK:
        for path, (t, nl, changed) in texts.items():
            if changed:
                io.open(os.path.join(SRC, path), 'w', encoding='latin-1', newline='').write(t)
                print('wrote %s' % path)


if __name__ == '__main__':
    main()
