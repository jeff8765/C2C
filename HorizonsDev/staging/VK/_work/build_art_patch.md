# build_art.py patch for Act II wonder models (batch VK and later VL / VM)

For the tools agent (r12-model-probe does NOT edit `art\build_art.py`). Written 2026-12-01 against `art\build_art.py`
of that day (1,642 lines; the art define template at lines 1361-1367).

## What it does

* New function `skyline_models()` (module level, just before `cmd_pack`): for every batch named by the command-line
  option `--skyline=VK,VL,...` (or the environment variable `HZ_SKYLINE=VK,VL`) it reads
  `staging\<B>\_work\models_<B>.tsv` (header `building_type art_define nif lsystem fscale finterfacescale`, tab
  separated). A row is used only if: `art_define == ART_DEF_<building_type>`, the lot is `LSYSTEM_2x2 / 3x3 / 4x4`,
  `fscale > 0`, the path is `Art/...nif`, and the NIF **and** the DDS beside it exist in `staging\<B>\Assets\...`
  (so an art define can never point at a model that is not shipped - ENGINE_MAP_SKYLINE U7). Anything refused, a
  missing table, a duplicate, or a table row for a building the manifest does not have goes into `bad` (named at the
  end, exit code 1), and that building keeps the empty template.
* In `cmd_pack` the building art define gets `<LSystem>`, `<fScale>`, `<fInterfaceScale>`, `<NIF>` from the row;
  `bAnimated 0` and an empty `<KFM/>` stay (static models; round 10 decision 40). Every other building is written
  exactly as before.
* **No batch named = byte-identical output to today.** The option is opt-in so that a pack run before VK is installed
  cannot reference models that are not in `Assets`.

## How to use it after applying

    python art\build_art.py pack ... --skyline=VK        (whatever pack command the installer uses, plus the option)

Then `Assets\Modules\Horizons\Horizons_CIV4ArtDefines_Building.xml` holds, e.g.:

    <Type>ART_DEF_BUILDING_HZ_STEP_PYRAMID</Type>
    <LSystem>LSYSTEM_4x4</LSystem> <bAnimated>0</bAnimated> <fScale>4.0</fScale> <fInterfaceScale>0.70</fInterfaceScale>
    <NIF>Art/Terrain/Horizons/hz_wm_step_pyramid/hz_wm_step_pyramid.nif</NIF> <KFM/>

Also needed outside this file (not part of the diff): the batch's `Assets\art\Terrain\Horizons\hz_wm_*` folders must
travel with the art define - `tools\integrate.py` / `tools\test_stage.py` must know batch VK (round 12's batch list),
as round 10's improvement models did. `integrate.py uninstall` already removes `Assets\art\Terrain\Horizons` whole.

## Checked

* `_work\make_build_art_patch.py` builds the diff from the live file in memory (asserts the old block is still
  there exactly once), and the patched copy compiles: 36 lines added, 3 removed.
* `_work\test_skyline_models.py` runs the function as it stands in the diff against the staged VK table: three rows
  accepted (Step Pyramid 4x4, Stelae 2x2, Pantheon 3x3, fScale 4.0), a non-existent batch named as a problem, nothing
  returned when no batch is named.

## The diff

```diff
--- a/art/build_art.py
+++ b/art/build_art.py
@@ -1207,6 +1207,32 @@
     a = im.getchannel('A')
     g = im.convert('L').point(lambda v: int(v * 0.6))
     return Image.merge('RGBA', (g, g, g, a))
+
+
+def skyline_models():
+    """Round 12 Act II: buildings drawn as a 3D model in their city. For every batch named by --skyline=VK,VL (or
+    HZ_SKYLINE=VK,VL) read staging/<B>/_work/models_<B>.tsv (building_type, art_define, nif, lsystem, fscale,
+    finterfacescale); a row is used only when its NIF and the DDS beside it are staged in that batch. Returns
+    ({building type: row}, [problems]). No batch named: no model, the generated file is unchanged."""
+    arg = [a.split('=', 1)[1] for a in sys.argv if a.startswith('--skyline=')]
+    names = [x.strip() for x in (arg[-1] if arg else os.environ.get('HZ_SKYLINE', '')).split(',') if x.strip()]
+    out, bad = {}, []
+    for bt in names:
+        p = os.path.join(S, 'staging', bt, '_work', 'models_%s.tsv' % bt)
+        if not os.path.isfile(p):
+            bad.append('skyline %s: no table %s' % (bt, p))
+            continue
+        for r in csv.DictReader(open(p, encoding='ascii', newline=''), delimiter='\t'):
+            t, nif = r['building_type'], r['nif']
+            f = os.path.join(S, 'staging', bt, 'Assets', *nif.split('/'))
+            ok = (r['art_define'] == 'ART_DEF_' + t and r['lsystem'] in ('LSYSTEM_2x2', 'LSYSTEM_3x3', 'LSYSTEM_4x4')
+                  and float(r['fscale']) > 0 and nif.startswith('Art/') and nif.endswith('.nif')
+                  and os.path.isfile(f) and os.path.isfile(f[:-4] + '.dds'))
+            if not ok or t in out:
+                bad.append('skyline %s: row %s refused (art define, lot, scale, path, staged nif + dds, duplicate)' % (bt, t))
+            else:
+                out[t] = r
+    return out, bad
 
 
 def cmd_pack(out_assets):
@@ -1358,12 +1384,19 @@
             except (AssertionError, OSError, ValueError, SyntaxError) as e:
                 bad.append('%s, %s alias (%s: %s)' % (k, mode, type(e).__name__, str(e)[:120]))
     # ---- art define xml
+    models, sky_bad = skyline_models()          # round 12 Act II: wonder models (staging/<B>/_work/models_<B>.tsv)
+    bad += sky_bad
     b = [ART_HEAD % 'building buttons', '\t<BuildingArtInfos>\n']
     for it in items:
         if it['kind'] == 'building':
-            b.append('\t\t<BuildingArtInfo>\n\t\t\t<Type>ART_DEF_%s</Type>\n\t\t\t<LSystem/>\n\t\t\t<bAnimated>0</bAnimated>\n\t\t\t<fScale>0</fScale>\n'
-                     '\t\t\t<fInterfaceScale>0</fInterfaceScale>\n\t\t\t<NIF/>\n\t\t\t<KFM/>\n\t\t\t<Button>%s</Button>\n\t\t</BuildingArtInfo>\n'
-                     % (it['type'], btn_path.get(it['id'], 'Art/Interface/Buttons/Horizons/%s.dds' % (out_stem(it, 'icon') or it['id']))))
+            mo = models.pop(it['type'], None)
+            art = (('<LSystem>%s</LSystem>' % mo['lsystem'], mo['fscale'], mo['finterfacescale'], '<NIF>%s</NIF>' % mo['nif'])
+                   if mo else ('<LSystem/>', '0', '0', '<NIF/>'))
+            b.append('\t\t<BuildingArtInfo>\n\t\t\t<Type>ART_DEF_%s</Type>\n\t\t\t%s\n\t\t\t<bAnimated>0</bAnimated>\n\t\t\t<fScale>%s</fScale>\n'
+                     '\t\t\t<fInterfaceScale>%s</fInterfaceScale>\n\t\t\t%s\n\t\t\t<KFM/>\n\t\t\t<Button>%s</Button>\n\t\t</BuildingArtInfo>\n'
+                     % ((it['type'],) + art + (btn_path.get(it['id'], 'Art/Interface/Buttons/Horizons/%s.dds' % (out_stem(it, 'icon') or it['id'])),)))
+    for t in sorted(models):
+        bad.append('skyline model for %s: no such building in the manifest' % t)
     b.append('\t</BuildingArtInfos>\n</Civ4ArtDefines>\n')
     open(os.path.join(mod_dir, 'Horizons_CIV4ArtDefines_Building.xml'), 'w', encoding='ascii', newline='\n').write(''.join(b))
     m = [ART_HEAD % 'wonder splash screens', '\t<MovieArtInfos>\n']
```
