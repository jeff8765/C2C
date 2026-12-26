"""Self-test: XSD-validate existing core/module files that the game is known to load, with lxml."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hz_validate as V
A = V.ASSETS
tests = [
    (r'XML\Art\CIV4ArtDefines_Movie.xml', 'Caveman2Cosmos.xsd'),
    (r'XML\Art\CIV4ArtDefines_Building.xml', 'Caveman2Cosmos.xsd'),
    (r'XML\Art\Manufactured_CIV4ArtDefines_Bonus.xml', 'Caveman2Cosmos.xsd'),
    (r'Modules\FutureBuildings\FutureBuildings_CIV4ArtDefines_Building.xml', 'Caveman2Cosmos.xsd'),
    (r'Modules\Pepper2000\P2K_CIV4ArtDefines_Bonus.xml', 'Caveman2Cosmos.xsd'),
    (r'Modules\MLF_CIV4ModularLoadingControls.xml', 'Caveman2Cosmos.xsd'),
    (r'XML\BasicInfos\CIV4NewConceptInfos.xml', 'Caveman2Cosmos.xsd'),
    (r'XML\GameText\Buildings_CIV4GameText.xml', 'Civ4GameText.xsd'),
    (r'XML\GameText\Modules\FutureBuildings\FutureBuildings10_CIV4GameText.xml', 'Civ4GameText.xsd'),
    (r'XML\GameText\Modules\FutureBuildings\FutureBuildings_CIV4GameText.xml', 'Civ4GameText.xsd'),
    (r'XML\GameText\Modules\Pepper2000\P2K_CIV4GameText.xml', 'Civ4GameText.xsd'),
]
for rel, sch in tests:
    rep = V.Report()
    V.xsd_validate(os.path.join(A, rel), sch, rep, rel)
    print('%-80s %s' % (rel, 'OK' if not rep.items else 'FAIL x%d' % len(rep.items)))
    for it in rep.items[:4]:
        print('      ', it[2], it[3][:200])
