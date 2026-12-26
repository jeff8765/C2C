execfile(os.path.join(os.path.dirname(cfg['scenario']), 'cmds', 'wlib.py'), globals())
say('lib reloaded; EV %d' % len(EV))
