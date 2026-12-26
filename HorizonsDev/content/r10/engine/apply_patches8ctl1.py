# -*- coding: ascii -*-
"""Round 10 control build C1 (2026-11-17, agent r10-eng-core1, decision 28): rebuilt7g + ONE unused int member at the
END of class CvPlot, initialised in the constructor, never read, never saved.  Only sizeof(CvPlot) changes (+4).
If C1 plays another det1 game than rebuilt7g / C0, the game depends on plot addresses (reading B of decision 28).
NOT for any release.  Apply to canonical + engine\\apply_patches7g.py only:
    python apply_patches8ctl1.py --src=<copy>\\Sources
"""
import io, os, sys

CHECK = '--check' in sys.argv
TAG = 'Horizons round 10 control C1 (layout only)'

PATCHES = [
    ('C1a CvPlot.h: one unused int at the end of the class', 'CvPlot.h',
     '''		DECLARE_MAP_FUNCTOR_CONST_2(CvPlot, bool, isPlotGroupConnectedBonus, PlayerTypes, BonusTypes);
	};
};''', '''		DECLARE_MAP_FUNCTOR_CONST_2(CvPlot, bool, isPlotGroupConnectedBonus, PlayerTypes, BonusTypes);
	};
private:
	int m_iHzControlPad; // ''' + TAG + ''': never read
};'''),
    ('C1b CvPlot ctor: initialise it', 'CvPlot.cpp',
     '''	m_aeRevealedRouteType = NULL;
''', '''	m_aeRevealedRouteType = NULL;
	m_iHzControlPad = 0; // ''' + TAG + '''
'''),
]


def run(patches, src, check):
    bad = 0
    texts = {}
    for name, path, before, after in patches:
        if path not in texts:
            raw = io.open(os.path.join(src, path), encoding='latin-1', newline='').read()
            texts[path] = [raw, '\r\n' if '\r\n' in raw else '\n', False]
        t, nl, _ = texts[path]
        b, a = before.replace('\n', nl), after.replace('\n', nl)
        if a in t:
            print('applied already : %s (%s)' % (name, path))
            continue
        n = t.count(b)
        if n != 1:
            print('!!! NOT APPLICABLE: %s (%s): before-text found %d times' % (name, path, n))
            bad += 1
            continue
        if not check:
            texts[path][0] = t.replace(b, a)
            texts[path][2] = True
        print('%s: %s (%s)' % ('applicable      ' if check else 'applied         ', name, path))
    if bad:
        raise SystemExit('%d patch(es) not applicable - nothing written' % bad)
    if not check:
        for path, (t, nl, changed) in texts.items():
            if changed:
                io.open(os.path.join(src, path), 'w', encoding='latin-1', newline='').write(t)


def main():
    src = None
    for a in sys.argv[1:]:
        if a.startswith('--src='):
            src = a[6:]
    if not src:
        raise SystemExit('--src=<copy>\\Sources is required (never the canonical tree)')
    run(PATCHES, src, CHECK)


if __name__ == '__main__':
    main()
