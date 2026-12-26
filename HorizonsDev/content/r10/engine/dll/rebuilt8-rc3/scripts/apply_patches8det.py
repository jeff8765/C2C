# -*- coding: ascii -*-
"""Round 10 "Strata": engine determinism fix D1 (2026-11-17, agent r10-eng-core1).  HorizonsDev\\content\\r10\\ENGINE_PARITY_FIX.md

The AI walks the plots of a CvReachablePlotSet in the iteration order of a stdext::hash_map<CvPlot*, ...>.  The VC7.1
hash of a pointer is the ADDRESS xor 0xdeadbeef (deps xhash line 72) and the bucket is its low bits, so that order is a
function of where the plot array lies in memory and of sizeof(CvPlot).  AI_explore (CvUnitAI.cpp) draws a map random
number per plot IN THAT ORDER and breaks ties by it, so a DLL whose CvPlot has another size, or a heap that lies
differently (another XML entry), plays another game from the first turn although every game value is equal.

The fix: the plot sets hash a plot by its COORDINATES (mixed), and order plots of one bucket by address as before (one
plot array: address order = index order, independent of sizeof(CvPlot)).  The order then depends on the map only.
This changes the AI's choices against rebuilt7g (same rules, another tie order), so the parity reference for
rebuilt8 becomes rebuilt7h = rebuilt7g + this script.

Apply right AFTER the rebuilt7g state (canonical engine\\c2c\\Sources + engine\\apply_patches7g.py), before the round-10
scripts; it touches only CvReachablePlotSet.h / .cpp, which no other script patches.

    python apply_patches8det.py --src=<copy>\\Sources            apply to a build copy
    python apply_patches8det.py --check --src=<copy>\\Sources    report only
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'engine', 'c2c', 'Sources'))
CHECK = '--check' in sys.argv

TAG = 'Horizons round 10 (rebuilt8, determinism D1)'

PATCHES = [
    ('D1a CvReachablePlotSet.h: the coordinate hash and the map type', 'CvReachablePlotSet.h',
     '''class CvPlot;
class CvSelectionGroup;
''', '''class CvPlot;
class CvSelectionGroup;

// ''' + TAG + ''': the plot set's keys are hashed by the plot COORDINATES, not by the address (the
// stdext default), so that the order in which the AI walks a plot set - and with it the random draws of AI_explore -
// does not depend on where the plot array lies in memory or on sizeof(CvPlot).  Plots of one bucket keep the address
// order (one plot array: the index order).
struct CvReachablePlotHash
{
	enum
	{
		bucket_size = 4,
		min_buckets = 8
	};
	size_t operator()(const CvPlot* pPlot) const;
	bool operator()(const CvPlot* pPlot1, const CvPlot* pPlot2) const
	{
		return pPlot1 < pPlot2;
	}
};
typedef stdext::hash_map<CvPlot*, CvReachablePlotInfo, CvReachablePlotHash> CvReachablePlotMap;
'''),
    ('D1b CvReachablePlotSet.h: iterator constructor', 'CvReachablePlotSet.h',
     '''		const_iterator(const CvReachablePlotSet* parent, stdext::hash_map<CvPlot*,CvReachablePlotInfo>::const_iterator& itr);''',
     '''		const_iterator(const CvReachablePlotSet* parent, CvReachablePlotMap::const_iterator& itr); // ''' + TAG),
    ('D1c CvReachablePlotSet.h: iterator member', 'CvReachablePlotSet.h',
     '''		stdext::hash_map<CvPlot*,CvReachablePlotInfo>::const_iterator m_itr;''',
     '''		CvReachablePlotMap::const_iterator m_itr; // ''' + TAG),
    ('D1d CvReachablePlotSet.h: the map member', 'CvReachablePlotSet.h',
     '''	stdext::hash_map<CvPlot*, CvReachablePlotInfo>* m_reachablePlots;''',
     '''	CvReachablePlotMap* m_reachablePlots; // ''' + TAG),
    ('D1e CvReachablePlotSet.cpp: the hash function', 'CvReachablePlotSet.cpp',
     '''CvReachablePlotSet::const_iterator::const_iterator(const CvReachablePlotSet* parent, stdext::hash_map<CvPlot*,CvReachablePlotInfo>::const_iterator& itr) : m_parent(parent)''',
     '''// ''' + TAG + ''': a mix of the coordinates (the bucket is taken from the low bits).
size_t CvReachablePlotHash::operator()(const CvPlot* pPlot) const
{
	unsigned int h = (unsigned int)pPlot->getX() * 73856093u ^ (unsigned int)pPlot->getY() * 19349663u;
	h ^= h >> 13;
	h *= 0x5bd1e995u;
	h ^= h >> 15;
	return (size_t)h;
}

CvReachablePlotSet::const_iterator::const_iterator(const CvReachablePlotSet* parent, CvReachablePlotMap::const_iterator& itr) : m_parent(parent)'''),
    ('D1f CvReachablePlotSet.cpp: cached set', 'CvReachablePlotSet.cpp',
     '''	pLRUEntry->plotSet->m_reachablePlots = new stdext::hash_map<CvPlot*,CvReachablePlotInfo>();''',
     '''	pLRUEntry->plotSet->m_reachablePlots = new CvReachablePlotMap(); // ''' + TAG),
    ('D1g CvReachablePlotSet.cpp: own set', 'CvReachablePlotSet.cpp',
     '''		m_reachablePlots = new stdext::hash_map<CvPlot*,CvReachablePlotInfo>();''',
     '''		m_reachablePlots = new CvReachablePlotMap(); // ''' + TAG),
    ('D1h CvReachablePlotSet.cpp: Populate', 'CvReachablePlotSet.cpp',
     '''		{
			stdext::hash_map<CvPlot*, CvReachablePlotInfo>* reachablePlots = (m_proxyTo == NULL ? m_reachablePlots : m_proxyTo->m_reachablePlots);''',
     '''		{
			CvReachablePlotMap* reachablePlots = (m_proxyTo == NULL ? m_reachablePlots : m_proxyTo->m_reachablePlots); // ''' + TAG),
    ('D1i CvReachablePlotSet.cpp: enumerate', 'CvReachablePlotSet.cpp',
     '''		std::vector<std::pair<CvPlot*,int> >	nextRing;

		stdext::hash_map<CvPlot*, CvReachablePlotInfo>* reachablePlots = (m_proxyTo == NULL ? m_reachablePlots : m_proxyTo->m_reachablePlots);''',
     '''		std::vector<std::pair<CvPlot*,int> >	nextRing;

		CvReachablePlotMap* reachablePlots = (m_proxyTo == NULL ? m_reachablePlots : m_proxyTo->m_reachablePlots); // ''' + TAG),
]


def run(patches, src, check):
    """Same semantics as engine\\apply_patches7.run: every before-text must occur exactly once, else nothing is
    written; an after-text already present counts as applied."""
    bad = 0
    texts = {}
    for name, path, before, after in patches:
        full = os.path.join(src, path)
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
        if check:
            print('applicable      : %s (%s)' % (name, path))
        else:
            texts[path][0] = t.replace(b, a)
            texts[path][2] = True
            print('applied         : %s (%s)' % (name, path))
    if bad:
        raise SystemExit('%d patch(es) not applicable - nothing written' % bad)
    if not check:
        for path, (t, nl, changed) in texts.items():
            if changed:
                io.open(os.path.join(src, path), 'w', encoding='latin-1', newline='').write(t)
    # nothing may still name the address-hashed type
    for path in ('CvReachablePlotSet.h', 'CvReachablePlotSet.cpp'):
        t = texts[path][0]
        if not check and ('hash_map<CvPlot*,CvReachablePlotInfo>' in t or 'hash_map<CvPlot*, CvReachablePlotInfo>' in t):
            raise SystemExit('!!! %s still names stdext::hash_map<CvPlot*, CvReachablePlotInfo>' % path)


def main():
    src = SRC
    for a in sys.argv[1:]:
        if a.startswith('--src='):
            src = a[6:]
    print('Sources: %s%s' % (src, '  (check only)' if CHECK else ''))
    run(PATCHES, src, CHECK)


if __name__ == '__main__':
    main()
