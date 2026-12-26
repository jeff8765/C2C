pp = GC.getActivePlayer()
lines = []
try:
    n = 0
    if hasattr(pp, 'getNumMessages'):
        n = pp.getNumMessages()
    for i in range(n):
        lines.append(asc(pp.getMessage(i)))
except:
    lines.append('ERR ' + traceback.format_exc().split('\n')[-2])
say('messages %d' % len(lines))
for l in lines[-8:]:
    say('MSG ' + l[:300])
