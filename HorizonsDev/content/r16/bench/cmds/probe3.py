say([n for n in dir(u) if n.lower().find('build') >= 0 or n.lower().find('move') >= 0 or n.lower().find('can') == 0])
say([n for n in dir(P(1,1)) if n.lower().find('build') >= 0 or n.lower().find('move') >= 0 or n.lower().find('impass') >= 0])
say([n for n in dir(u.getGroup()) if n.lower().find('build') >= 0 or n.lower().find('can') == 0 or n.lower().find('mission') >= 0])
