import HzSunward
r = HzSunward._peek()
say('F sample %s n %d q %s bad %s; counts %s' % (r['f'].items()[:4], len(r['f']), r['q'], r.has_key('bad'), HzSunward._counts(r)))
