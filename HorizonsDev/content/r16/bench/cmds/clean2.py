def clean():
    hideGP()
    try:
        CyInterface().clearQueuedPopups()
    except:
        pass
    try:
        CyInterface().clearSelectionList()
    except:
        pass

