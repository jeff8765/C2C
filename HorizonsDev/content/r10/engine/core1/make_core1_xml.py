# -*- coding: ascii -*-
"""Round 10 "Strata", step E1: the XML that travels with rebuilt8-e1.  READS the live files under <mod>\\Assets
(never writes there) and writes, into core1\\xml\\ next to this script:

    CIV4GameOptionInfos.xml        + .diff   ->  <mod>\\Assets\\XML\\GameInfo\\CIV4GameOptionInfos.xml
    C2C_CIV4TerrainSchema.xml      + .diff   ->  <mod>\\Assets\\XML\\Schema\\C2C_CIV4TerrainSchema.xml
    Horizons_GE_CIV4GameText.xml   (new)     ->  <mod>\\Assets\\XML\\GameText\\Modules\\Horizons\\

    python make_core1_xml.py            (re-run before installing if the live files changed since)

Every edit is an anchored insertion that must match exactly once, as in the engine patch scripts.
"""
import difflib, io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
ASSETS = os.path.join(MOD, 'Assets')
OUT = os.path.join(HERE, 'xml')

OPTION_ENTRY = '''		<GameOptionInfo>
			<Type>GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS</Type>
			<Description>TXT_KEY_GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS</Description>
			<Help>TXT_KEY_GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS_HELP</Help>
			<bDefault>1</bDefault>
			<bVisible>1</bVisible>
		</GameOptionInfo>
'''

EDITS = [
    ('XML/GameInfo/CIV4GameOptionInfos.xml', [
        # the LAST entry (enum GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS = index 95 = the 96th GameOptionInfo)
        ('''			<Type>GAMEOPTION_UNSUPPORTED_REVOLUTION</Type>
			<Description>TXT_KEY_GAMEOPTION_UNSUPPORTED_REVOLUTION</Description>
			<Help>TXT_KEY_GAMEOPTION_UNSUPPORTED_REVOLUTION_HELP</Help>
			<bDefault>0</bDefault>
			<bVisible>1</bVisible>
		</GameOptionInfo>
''', 'after', '''		<!-- Horizons round 10 "Strata" (DLL rebuilt8): must stay the LAST GameOptionInfo (enum order, CvEnums.h) -->
''' + OPTION_ENTRY),
    ]),
    ('XML/Schema/C2C_CIV4TerrainSchema.xml', [
        ('''	<ElementType name="ImprovementInfo" content="eltOnly">
''', 'before', '''	<!-- Horizons round 10 "Strata" (DLL rebuilt8): improvement layers -->
	<ElementType name="bSecondaryLayer" content="textOnly" dt:type="boolean"/>
	<ElementType name="LandUseMark" content="textOnly"/>
	<ElementType name="LandUseMarks" content="eltOnly">
		<element type="LandUseMark" minOccurs="0" maxOccurs="*"/>
	</ElementType>
	<ElementType name="RefusedLandUseMarks" content="eltOnly">
		<element type="LandUseMark" minOccurs="0" maxOccurs="*"/>
	</ElementType>
'''),
        ('''		<element type="bGlobal" minOccurs="0"/>
	</ElementType>
	<ElementType name="ImprovementInfos" content="eltOnly">
''', 'replace', '''		<element type="bGlobal" minOccurs="0"/>
		<!-- Horizons round 10 "Strata" (DLL rebuilt8): at the END, so a module merge entry can append them -->
		<element type="bSecondaryLayer" minOccurs="0"/>
		<element type="LandUseMarks" minOccurs="0"/>
		<element type="RefusedLandUseMarks" minOccurs="0"/>
	</ElementType>
	<ElementType name="ImprovementInfos" content="eltOnly">
'''),
    ]),
]

TEXT_FILE = '''<?xml version='1.0' encoding='UTF-8'?>
<!-- Horizons round 10 "Strata" (DLL rebuilt8): texts of the game option. First version by the engine step E1;
     batch GU owns the wording (decision 11 Q3: say what "leave old improvements" does). -->
<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">
	<TEXT>
		<Tag>TXT_KEY_GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS</Tag>
		<English>Map - Several Improvements per Tile</English>
	</TEXT>
	<TEXT>
		<Tag>TXT_KEY_GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS_HELP</Tag>
		<English>A tile holds one primary improvement (a farm, a mine, a pasture ...) and up to two complementary ones beside it, such as a wind turbine, a watermill, a solar park or a watchtower. The two complementary improvements must belong to different families; a better member of the same family replaces the old one in its place.[NEWLINE]Some uses of the land exclude each other: a solar park cannot share a tile with crops, pasture, woodland or a preserve. A complementary improvement that does not fit is refused; a primary improvement built over complementary ones that refuse it removes them.[NEWLINE]Automated workers set to leave old improvements still fill an empty complementary place, but never replace a family member.[NEWLINE]A game saved before this option existed continues with it off.</English>
	</TEXT>
	<TEXT>
		<Tag>TXT_KEY_STRATA_UPGRADE_WAITS</Tag>
		<English>[COLOR_WARNING_TEXT]The upgrade to the %s1_ImpName waits: it cannot share the tile with the %s2_ImpName[COLOR_REVERT]</English>
	</TEXT>
</Civ4GameText>
'''


def apply_edits(text, edits, path):
    for anchor, how, new in edits:
        n = text.count(anchor)
        if n != 1:
            raise SystemExit('%s: anchor found %d times:\n%s' % (path, n, anchor))
        if how == 'after':
            text = text.replace(anchor, anchor + new)
        elif how == 'before':
            text = text.replace(anchor, new + anchor)
        else:
            text = text.replace(anchor, new)
    return text


def main():
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    for rel, edits in EDITS:
        src = os.path.join(ASSETS, *rel.split('/'))
        raw = io.open(src, encoding='utf-8', newline='').read()
        nl = '\r\n' if '\r\n' in raw else '\n'
        lf = raw.replace('\r\n', '\n')
        new = apply_edits(lf, edits, rel)
        name = rel.split('/')[-1]
        io.open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='').write(new.replace('\n', nl))
        diff = difflib.unified_diff(lf.splitlines(True), new.splitlines(True), 'a/Assets/' + rel, 'b/Assets/' + rel)
        io.open(os.path.join(OUT, name + '.diff'), 'w', encoding='utf-8', newline='\n').write(''.join(diff))
        print('wrote %s (+ .diff) for Assets/%s' % (name, rel))
    io.open(os.path.join(OUT, 'Horizons_GE_CIV4GameText.xml'), 'w', encoding='utf-8', newline='\n').write(TEXT_FILE)
    print('wrote Horizons_GE_CIV4GameText.xml for Assets/XML/GameText/Modules/Horizons/')


if __name__ == '__main__':
    main()
