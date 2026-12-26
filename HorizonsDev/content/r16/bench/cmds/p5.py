import SystemPaths
say(SystemPaths.userDir)
say(logsDir())
say(os.path.isfile(os.path.join(logsDir(), 'Xml_MissingTypes.log')))
