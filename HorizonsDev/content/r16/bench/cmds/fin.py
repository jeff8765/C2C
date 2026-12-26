say('STATS %s' % dict([(k, (v[0], round(v[2] * 1000, 1))) for k, v in HzSunward.STATS.items()]))
say('fired %s' % W5['fired'])
say('events %s' % W5['ev'])
then_finish('w5b done')
