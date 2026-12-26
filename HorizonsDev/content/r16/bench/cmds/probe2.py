bi = GC.getBuildingInfo(T('BUILDING_DYSON_SWARM_COORDINATOR'))
v = bi.getPrereqAndTechs()
m = bi.getUnitProductionModifiers()
say([n for n in dir(v) if not n.startswith('__')])
say([n for n in dir(m) if not n.startswith('__')])
say([n for n in dir(bi.getProperties()) if not n.startswith('__')])
say([n for n in dir(bi.getPropertyManipulators()) if not n.startswith('__')])
try:
    say(list(v))
except:
    say('vector not iterable')
try:
    say(list(m))
except:
    say('map not iterable')
