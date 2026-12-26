# -*- coding: utf-8 -*-
"""T2 check (FIXLIST_R16): a copy of staging/MF under tools/_proof/t2 with TWO unit art defines (the Cohort's and a
second one). Expect exactly one R16-KIND cap error and no other new error. Writes only inside content/r16/tools/_proof.

    python -B _make/t2_probe.py make | clean
"""
import io
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
T16 = os.path.dirname(HERE)
R16 = os.path.dirname(T16)
SRC = os.path.join(R16, 'staging', 'MF')
ROOT = os.path.join(T16, '_proof', 't2')
DST = os.path.join(ROOT, 'MF')

ENTRY = '''		<UnitArtInfo>
			<Type>%s</Type>
			<Button>Art/Interface/Buttons/Horizons/hz_sw_collector_cohort.dds</Button>
			<fScale>0.4</fScale>
			<fInterfaceScale>1.0</fInterfaceScale>
			<NIF>Art/Units/FinalFrontier_Scout/Scout.nif</NIF>
			<KFM>Art/Units/FinalFrontier_Scout/Scout.kfm</KFM>
			<SHADERNIF>Art/Units/FinalFrontier_Scout/Scout_FX.nif</SHADERNIF>
			<ShadowDef>
				<ShadowNIF>Art/Units/01_UnitShadows/FighterShadow.nif</ShadowNIF>
				<ShadowAttachNode>BIP Pelvis</ShadowAttachNode>
				<fShadowScale>0</fShadowScale>
			</ShadowDef>
			<fBattleDistance>0.35</fBattleDistance>
			<fRangedDeathTime>0.31</fRangedDeathTime>
			<bSmoothMove>1</bSmoothMove>
			<fAngleInterpRate>720.0</fAngleInterpRate>
			<fBankRate>0.2</fBankRate>
			<bActAsRanged>1</bActAsRanged>
			<TrainSound>AS2D_UNIT_BUILD_UNIT</TrainSound>
			<SelectionSound>AS3D_UN_SPACESHIP_FORTIFY</SelectionSound>
			<ActionSound>AS3D_UN_SPACESHIP_FORTIFY</ActionSound>
		</UnitArtInfo>
'''


def main():
    if os.path.isdir(ROOT):
        shutil.rmtree(ROOT)
    if sys.argv[1:] == ['clean']:
        return 0
    shutil.copytree(SRC, DST, ignore=shutil.ignore_patterns('_work', '__pycache__'))
    p = os.path.join(DST, 'Modules', 'Horizons', 'Horizons_MF_CIV4ArtDefines_Unit.xml')
    if os.path.isfile(p):
        raise SystemExit('MF already stages a unit art define file - adapt the probe')
    body = ''.join(ENTRY % t for t in ('ART_DEF_UNIT_HZ_SW_COLLECTOR_COHORT', 'ART_DEF_UNIT_HZ_SW_SECOND_PROBE'))
    io.open(p, 'w', encoding='utf-8', newline='\n').write(
        '<?xml version="1.0"?>\n<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
        'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">\n\t<UnitArtInfos>\n' + body +
        '\t</UnitArtInfos>\n</Civ4ArtDefines>\n')
    print(DST)
    return 0


if __name__ == '__main__':
    sys.exit(main())
