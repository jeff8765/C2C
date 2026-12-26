pr = HzSunward._peek()['p'][0]
say('DIAL %s mk %s capital markers %s' % (pr['d'], pr['mk'], [m for m in markers(capital()) if m.startswith('BEAM')]))
