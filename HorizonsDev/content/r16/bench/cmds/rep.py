say('REPORT %s' % ' || '.join(HzSunward.report()))
r = HzSunward._peek()
say('REC ring %d sun %d n %d sd %s seed %s scan %s stT %s fieldLog %s' % (len(r['ring']), len(r['sun']), r['n'], r['sd'], r['seed'], r['scan'], r['stT'], HzSunward.fieldLog[:3]))
