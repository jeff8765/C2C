say('MSG API %s' % [m for m in dir(CyInterface()) if m.lower().find('message') >= 0 or m.lower().find('clear') >= 0])
