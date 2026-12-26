# -*- coding: utf-8 -*-
"""Round 7 tool proofs: STAND-IN round-7 batches inside a working copy of HorizonsDev (never in the real one).

    python tools/proofs_r7/standin_batches.py <clone>\\HorizonsDev [--keep-real] [--no-masters] [--drop-model]

In the clone's staging it
  * removes the round-7 batch folders that real authors are still writing (everything of round 7 except TX, TV, TI),
    unless --keep-real is given;
  * writes three small batches that carry every KIND of file the round-7 tools must handle:
      TL  a thread: two buildings on new technologies (one World Wonder with a splash), their texts, the texts of the
          thread's own seven technologies, art_TL.tsv with an icon row for ALL 141 technologies (so that a full
          assembly finds every button the tech file names);
      TR  map resources: three bonuses, the schema-shaped bonus art defines (two new glyph cells 233 and 234, one
          resource sharing the live fish cell 15), an improvement merge entry, one 3D model (a verified round-6
          model under a new name; --drop-model leaves the second resource's model out), art_TR.tsv with icon rows
          and one `glyph` row;
      ZA  a story event with its own picture;
  * paints plain stand-in masters into the clone's art\\prod for every picture the round-7 tables request and nobody
    has painted (unless --no-masters): icon 64 x 64, splash 720 x 480, event 256 x 256, glyph 80 x 80 RGBA.
Nothing here is game content; none of it passes (or needs to pass) the content validator.
"""
import csv, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
KEEP = ('TX', 'TV', 'TI')
R7 = ('TX', 'TL', 'TH', 'TN', 'TC', 'TK', 'TQ', 'TM', 'TS', 'TJ', 'TP', 'TA', 'TF', 'TG', 'TW', 'TU', 'TB', 'TE', 'TO', 'TD',
      'TV', 'TI', 'TR', 'ZA', 'ZB', 'ZC', 'TY')
TEXT_HEAD = ('<?xml version=\'1.0\' encoding=\'UTF-8\'?>\n<Civ4GameText xmlns="http://www.firaxis.com" '
             'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com '
             '../../../Schema/Civ4Gametext.xsd">\n')


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write(text)


def texts(pairs):
    return TEXT_HEAD + ''.join('\t<TEXT>\n\t\t<Tag>%s</Tag>\n\t\t<English>%s</English>\n\t</TEXT>\n' % p for p in pairs) + '</Civ4GameText>\n'


def plan(clone):
    rows = []
    with open(os.path.join(clone, 'content', 'r7', 'TECH_PLAN_R7.tsv'), encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r.get('type'):
                rows.append(r)
    return rows


def batch_tl(clone):
    b = os.path.join(clone, 'staging', 'TL')
    techs = plan(clone)
    mine = [r for r in techs if r['thread'] == 'TL']
    bld = ('<?xml version=\'1.0\' encoding=\'UTF-8\'?>\n<!-- STAND-IN thread batch for tool proofs (tools/proofs_r7/standin_batches.py) -->\n'
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">\n\t<BuildingInfos>\n')
    for name, tech, wonder in (('PROOF_SPINNERS_YARD', 'TECH_HZ_SPINNING', False), ('PROOF_TAPESTRY_HALL', 'TECH_HZ_DYEING', True)):
        bld += ('\t\t<BuildingInfo>\n\t\t\t<Type>BUILDING_HZ_%s</Type>\n%s\t\t\t<Description>TXT_KEY_BUILDING_HZ_%s</Description>\n'
                '\t\t\t<Civilopedia>TXT_KEY_BUILDING_HZ_%s_PEDIA</Civilopedia>\n\t\t\t<Strategy>TXT_KEY_BUILDING_HZ_%s_STRATEGY</Strategy>\n'
                '\t\t\t<Advisor>ADVISOR_ECONOMY</Advisor>\n\t\t\t<ArtDefineTag>ART_DEF_BUILDING_HZ_%s</ArtDefineTag>\n%s'
                '\t\t\t<PrereqTech>%s</PrereqTech>\n\t\t\t<iCost>100</iCost>\n\t\t</BuildingInfo>\n'
                % (name, '\t\t\t<iMaxGlobalInstances>1</iMaxGlobalInstances>\n' if wonder else '', name, name, name, name,
                   ('\t\t\t<MovieDefineTag>ART_DEF_MOVIE_HZ_%s</MovieDefineTag>\n' % name) if wonder else '', tech))
    bld += '\t</BuildingInfos>\n</Civ4BuildingInfos>\n'
    put(os.path.join(b, 'Modules', 'Horizons', 'Horizons_TL_CIV4BuildingInfos.xml'), bld)
    pairs = []
    for name in ('PROOF_SPINNERS_YARD', 'PROOF_TAPESTRY_HALL'):
        pairs += [('TXT_KEY_BUILDING_HZ_' + name, name.replace('_', ' ').title()), ('TXT_KEY_BUILDING_HZ_%s_PEDIA' % name, 'Stand-in.'),
                  ('TXT_KEY_BUILDING_HZ_%s_STRATEGY' % name, 'Stand-in.')]
    for r in mine:
        pairs += [('TXT_KEY_' + r['type'], r['name']), ('TXT_KEY_%s_PEDIA' % r['type'], 'Stand-in text of the thread batch.'),
                  ('TXT_KEY_%s_QUOTE' % r['type'], 'Stand-in quote of the thread batch.'),
                  ('TXT_KEY_%s_STRATEGY' % r['type'], 'Stand-in strategy of the thread batch.')]
    put(os.path.join(b, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TL_CIV4GameText.xml'), texts(pairs))
    art = 'id\tkind\tsubject\tbrief\n'
    for r in techs:
        art += 'hz_tech_%s\ticon\t%s\tStand-in.\n' % (r['type'][len('TECH_HZ_'):].lower(), r['name'])
    art += ('hz_proof_spinners_yard\ticon\tSpinners\' Yard\tStand-in.\nhz_proof_tapestry_hall\ticon\tTapestry Hall\tStand-in.\n'
            'hz_proof_tapestry_hall\tsplash\tTapestry Hall\tStand-in.\n')
    put(os.path.join(b, 'art_TL.tsv'), art)
    return 'TL: 2 buildings (1 wonder), texts of %d technologies, %d picture rows' % (len(mine), art.count('\n') - 1)


def batch_tr(clone, drop_model):
    b = os.path.join(clone, 'staging', 'TR')
    res = (('PROOF_SAFFRON', 233), ('PROOF_OPALS', 234), ('PROOF_COD', 15))
    x = ('<?xml version="1.0"?>\n<!-- STAND-IN map resources for tool proofs -->\n'
         '<Civ4BonusInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">\n\t<BonusInfos>\n')
    for name, idx in res:
        x += ('\t\t<BonusInfo>\n\t\t\t<Type>BONUS_HZ_%s</Type>\n\t\t\t<Description>TXT_KEY_BONUS_HZ_%s</Description>\n'
              '\t\t\t<Civilopedia>TXT_KEY_BONUS_HZ_%s_PEDIA</Civilopedia>\n\t\t\t<BonusClassType>BONUSCLASS_MISC</BonusClassType>\n'
              '\t\t\t<ArtDefineTag>ART_DEF_BONUS_HZ_%s</ArtDefineTag>\n\t\t\t<TechReveal>TECH_GATHERING</TechReveal>\n'
              '\t\t\t<TechCityTrade>TECH_HZ_CARAVAN_TRADE</TechCityTrade>\n\t\t\t<iPlacementOrder>9</iPlacementOrder>\n'
              '\t\t\t<iConstAppearance>100</iConstAppearance>\n\t\t</BonusInfo>\n' % (name, name, name, name))
    x += '\t</BonusInfos>\n</Civ4BonusInfos>\n'
    put(os.path.join(b, 'Modules', 'Horizons', 'Horizons_TR_CIV4BonusInfos.xml'), x)
    x = ('<?xml version="1.0"?>\n<!-- STAND-IN resource art defines for tool proofs -->\n<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">\n\t<BonusArtInfos>\n')
    for name, idx in res:
        low = name.lower()
        nif = 'Art/Terrain/Horizons/hz_bn_%s/hz_bn_%s.nif' % (low, low) if idx != 15 else 'Art/Empty.nif'
        x += ('\t\t<BonusArtInfo>\n\t\t\t<Type>ART_DEF_BONUS_HZ_%s</Type>\n\t\t\t<fScale>1.0</fScale>\n\t\t\t<fInterfaceScale>1.0</fInterfaceScale>\n'
              '\t\t\t<NIF>%s</NIF>\n\t\t\t<KFM/>\n\t\t\t<Button>Art/Interface/Buttons/Horizons/hz_bonus_%s.dds</Button>\n'
              '\t\t\t<FontButtonIndex>%d</FontButtonIndex>\n\t\t</BonusArtInfo>\n' % (name, nif, low, idx))
    x += '\t</BonusArtInfos>\n</Civ4ArtDefines>\n'
    put(os.path.join(b, 'Modules', 'Horizons', 'Horizons_TR_CIV4ArtDefines_Bonus.xml'), x)
    put(os.path.join(b, 'Modules', 'Horizons', 'Horizons_TR_CIV4ImprovementInfos.xml'),
        '<?xml version="1.0"?>\n<!-- STAND-IN improvement merge entry for tool proofs -->\n'
        '<Civ4ImprovementInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">\n\t<ImprovementInfos>\n\t\t<ImprovementInfo>\n'
        '\t\t\t<Type>IMPROVEMENT_FARM</Type>\n\t\t\t<BonusTypeStructs>\n\t\t\t\t<BonusTypeStruct>\n\t\t\t\t\t<BonusType>BONUS_HZ_PROOF_SAFFRON</BonusType>\n'
        '\t\t\t\t\t<bBonusMakesValid>1</bBonusMakesValid>\n\t\t\t\t\t<bBonusTrade>1</bBonusTrade>\n\t\t\t\t</BonusTypeStruct>\n\t\t\t</BonusTypeStructs>\n'
        '\t\t</ImprovementInfo>\n\t</ImprovementInfos>\n</Civ4ImprovementInfos>\n')
    pairs = []
    for name, idx in res:
        pairs += [('TXT_KEY_BONUS_HZ_' + name, name.replace('_', ' ').title()), ('TXT_KEY_BONUS_HZ_%s_PEDIA' % name, 'Stand-in.')]
    put(os.path.join(b, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TR_CIV4GameText.xml'), texts(pairs))
    # one verified round-6 model under a new name (its textures keep their names: a model looks beside itself)
    donor = os.path.join(clone, 'staging', 'AN', 'Assets', 'art', 'Terrain', 'Horizons', 'hz_nw_sossusvlei')
    n_models = 0
    for name, idx in res:
        if idx == 15 or (drop_model and name == 'PROOF_OPALS'):
            continue
        d = os.path.join(b, 'Assets', 'art', 'Terrain', 'Horizons', 'hz_bn_' + name.lower())
        os.makedirs(d, exist_ok=True)
        for f in os.listdir(donor):
            shutil.copy2(os.path.join(donor, f), os.path.join(d, ('hz_bn_%s.nif' % name.lower()) if f.lower().endswith('.nif') else f))
        n_models += 1
    put(os.path.join(b, 'art_TR.tsv'), 'id\tkind\tsubject\tbrief\n'
        'hz_bonus_proof_saffron\ticon\tSaffron\tStand-in.\n'
        'hz_bonus_proof_opals\ticon\tOpals\tStand-in.\n'
        'hz_bonus_proof_opals\tglyph\tOpals\tStand-in: a painted glyph instead of the reduced icon.\n'
        'hz_bonus_proof_cod\ticon\tCod\tStand-in.\n')
    return 'TR: 3 resources (glyph cells 233, 234; one shares cell 15), %d model folders, 1 improvement merge entry' % n_models


def batch_za(clone):
    b = os.path.join(clone, 'staging', 'ZA')
    put(os.path.join(b, 'Modules', 'Horizons', 'Horizons_ZA_CIV4EventTriggerInfos.xml'),
        '<?xml version=\'1.0\' encoding=\'UTF-8\'?>\n<!-- STAND-IN story event for tool proofs -->\n'
        '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">\n\t<EventTriggerInfos>\n\t\t<EventTriggerInfo>\n'
        '\t\t\t<Type>EVENTTRIGGER_HZ_PROOF_STORY</Type>\n\t\t\t<TriggerTexts>\n\t\t\t\t<TriggerText>\n\t\t\t\t\t<Text>TXT_KEY_EVENT_TRIGGER_HZ_PROOF_STORY_1</Text>\n'
        '\t\t\t\t\t<Era>NONE</Era>\n\t\t\t\t</TriggerText>\n\t\t\t</TriggerTexts>\n\t\t\t<EventArt>Art/Event_Images/Horizons/hz_proof_story.dds</EventArt>\n'
        '\t\t\t<iPercentGamesActive>100</iPercentGamesActive>\n\t\t\t<iWeight>-1</iWeight>\n\t\t\t<Events>\n\t\t\t\t<Event>EVENT_HZ_PROOF_STORY_1</Event>\n\t\t\t</Events>\n'
        '\t\t\t<PrereqTechs>\n\t\t\t\t<PrereqTech>TECH_HZ_SPINNING</PrereqTech>\n\t\t\t</PrereqTechs>\n'
        '\t\t</EventTriggerInfo>\n\t</EventTriggerInfos>\n</Civ4EventTriggerInfos>\n')
    put(os.path.join(b, 'Modules', 'Horizons', 'Horizons_ZA_CIV4EventInfos.xml'),
        '<?xml version=\'1.0\' encoding=\'UTF-8\'?>\n<!-- STAND-IN story event for tool proofs -->\n'
        '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">\n\t<EventInfos>\n\t\t<EventInfo>\n'
        '\t\t\t<Type>EVENT_HZ_PROOF_STORY_1</Type>\n\t\t\t<Description>TXT_KEY_EVENT_HZ_PROOF_STORY_1</Description>\n\t\t</EventInfo>\n'
        '\t</EventInfos>\n</Civ4EventInfos>\n')
    put(os.path.join(b, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_ZA_CIV4GameText.xml'),
        texts([('TXT_KEY_EVENT_TRIGGER_HZ_PROOF_STORY_1', 'Stand-in story.'), ('TXT_KEY_EVENT_HZ_PROOF_STORY_1', 'Stand-in choice.')]))
    put(os.path.join(b, 'art_ZA.tsv'), 'id\tkind\tsubject\tbrief\nhz_proof_story\tevent\tA story\tStand-in.\n')
    return 'ZA: 1 story trigger + event with its own picture'


def masters(clone):
    """A plain picture for every round-7 request without a master (clone's art/prod only)."""
    from PIL import Image, ImageDraw
    import colorsys
    prod = os.path.join(clone, 'art', 'prod')
    size = {'icon': (64, 64), 'splash': (720, 480), 'event': (256, 256), 'glyph': (80, 80)}
    n = 0
    for b in R7:
        p = os.path.join(clone, 'staging', b, 'art_%s.tsv' % b)
        if not os.path.isfile(p):
            continue
        with open(p, encoding='utf-8-sig', newline='') as f:
            for r in csv.DictReader(f, delimiter='\t'):
                k, kind = (r.get('id') or '').strip().lower(), (r.get('kind') or '').strip().lower()
                if not k or kind not in size or (r.get('subject') or '').startswith('=') or (r.get('brief') or '').startswith('='):
                    continue
                out = os.path.join(prod, kind, k + '.png')
                if os.path.exists(out):
                    continue
                os.makedirs(os.path.dirname(out), exist_ok=True)
                h = (hash(k) % 360) / 360.0
                c = tuple(int(255 * v) for v in colorsys.hsv_to_rgb(h, 0.55, 0.85))
                if kind == 'glyph':
                    im = Image.new('RGBA', size[kind], (0, 0, 0, 0))
                    d = ImageDraw.Draw(im)
                    d.polygon([(40, 4), (76, 40), (40, 76), (4, 40)], fill=(20, 20, 30, 255))
                    d.polygon([(40, 12), (68, 40), (40, 68), (12, 40)], fill=c + (255,))
                else:
                    im = Image.new('RGBA' if kind == 'icon' else 'RGB', size[kind], c + ((255,) if kind == 'icon' else ()))
                    d = ImageDraw.Draw(im)
                    w, hh = size[kind]
                    d.rectangle((0, 0, w - 1, hh - 1), outline=(40, 30, 20))
                    d.ellipse((w * 0.25, hh * 0.25, w * 0.75, hh * 0.75), fill=tuple(int(v * 0.6) for v in c))
                im.save(out)
                n += 1
    return n


def main(argv):
    args = [a for a in argv if not a.startswith('--')]
    if len(args) != 1:
        raise SystemExit(__doc__)
    clone = os.path.abspath(args[0])
    if os.path.isfile(os.path.join(os.path.dirname(clone), 'Assets', 'CvGameCoreDLL.dll')) or not os.path.isdir(os.path.join(clone, 'staging')):
        raise SystemExit('give the HorizonsDev folder of a CLONE (tools/proofs_r7/devclone.py), never the real one')
    if '--keep-real' not in argv:
        for b in R7:
            d = os.path.join(clone, 'staging', b)
            if b not in KEEP and os.path.isdir(d):
                shutil.rmtree(d)
                print('  removed the clone\'s copy of staging/%s (a batch still being written)' % b)
    print('  ' + batch_tl(clone))
    print('  ' + batch_tr(clone, '--drop-model' in argv))
    print('  ' + batch_za(clone))
    if '--no-masters' not in argv:
        print('  %d stand-in masters painted into the clone\'s art/prod' % masters(clone))


if __name__ == '__main__':
    main(sys.argv[1:])
