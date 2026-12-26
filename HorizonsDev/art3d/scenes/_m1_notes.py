# -*- coding: utf-8 -*-
"""Writes out/hz_nw_<name>/notes.txt for modeller M1's ten landmarks (three lines each)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _m1_common as cm  # noqa: E402

NOTES = {
    'grand_canyon': (
        'gorge depth (rim 38 units over the river, rim-to-rim ~75 = 0.4 plot) and the contrast of the bands (Redwall '
        'brick red, Coconino cream, near-black schist); a crisp pale lip on the rim',
        'only one main gorge + two side canyons + two temples fit 5,610 triangles (grid warped towards the river for '
        'crisp walls); after the in-game pictures of 2026-11-13 (a square slab) the plateau is an elongated, rounded '
        'massif along the gorge whose escarpment and talus apron run below the ground, with no floor or skirt and a '
        'soft dust decal at its foot; the camera sees the north-west wall only',
        'whether the gorge floor reads at the real camera angle, and whether the wooded plateau flank meets the '
        'bumpy terrain without a visible lip on rocky / desert ground'),
    'monument_valley': (
        'verticality of the cliffs (palms 72 / 66 high on talus a third of their height), the thumb gap (7.5 units) '
        'and the dark caprock; the red sand is deeper red than the brief so it differs from the orange desert terrain',
        'palms are rounded rectangles (36-vertex outline), not sharp-cornered blocks; the red sand is a blended decal '
        'gathered around the buttes and streaming downwind, not a whole-plot plain; the Three Sisters added for scale',
        'how the blended sand decal sorts against units, roads and rivers, and whether its alpha edge looks soft on '
        'the real (bumpy) scrub and badland terrain'),
    'bear_lodge': (
        'height (100, about 1.7 x the tower width; real roughly 1:1) and the 30 column grooves (60-vertex fluted ring, '
        'flat-shaded so alternate facets catch the sun)',
        'columns are facets of one ring, not separate prisms; ponderosa pines are 2-cone low-poly trees; the hill is '
        'a round lofted cone whose foot sinks below the ground',
        'whether the hill foot (olive between plains and grassland) blends with the real terrain blend, and whether '
        'the flutes still read once fog of war and the terrain lightmap darken the scene'),
    'cappadocia': (
        'the dark basalt caps (2.7 x the neck radius, nearly black) on pale tuff cones; cave doors and a dovecote row '
        'painted large',
        'cones are smooth 10-sided stacks (no rock texture in the geometry); the back cliff is a heightfield ridge of '
        'rounded hummocks; vineyards dropped (they read as mats at game zoom), poplars kept',
        'whether the pale tuff glows too much on the dark rocky / barren ground under the game lighting, and whether '
        'the thin dust decal is visible at all'),
    'tsingy': (
        'density and sharpness: ~240 five-sided needles up to 47 high, packed into rows so each row reads as a '
        'serrated knife-edge with a dark crack beside it',
        'needles are simple pyramids (15 triangles each); texture density is low (about 1 texel per unit) because '
        'every facet gets its own atlas chart; the rope bridge is only visible close up',
        'whether the many thin spikes shimmer (aliasing) at the real zoom and in motion'),
    'zhangjiajie': (
        'height-to-width (pillars 6.5-8 x as tall as wide, up to 95 high) and separation (Poisson disc, 27 units apart) '
        'so each pillar reads as a column; dark pine crowns on every top',
        'the round base mound of the sample is gone: pillars and a scatter of tree crowns stand straight in the '
        'terrain over a faint forest-floor decal; mist is two round blended sheets, static',
        'how the blended mist sorts against units and other blended features, and how it looks under fog of war'),
    'zhangye_danxia': (
        'stripe width (2.9-4.2 units, about 12 bands on the tallest ridge instead of 20+) and saturation; the strata '
        'dip 28 degrees so the stripes run as diagonals across every flank',
        'four ridges in one 50x50 heightfield; rills are shallow (a deeper cut makes saw-teeth on a grid); after the '
        'in-game pictures of 2026-11-13 (a square with cut edges) the range dies out into the ground along a rounded, '
        'ragged outline, triangles under the ground are deleted and a soft clay-wash decal covers the contact line',
        'whether the rainbow reads as rock or as a painted rug under the terrain lighting'),
    'bungle_bungle': (
        'the orange / charcoal bands (4.4 units each, continuous from dome to dome) and the beehive shape (as tall as '
        'wide, steep sides)',
        '14 domes on 14-vertex rings (faceting visible close up); palms and gums are small tufts in the swatch strip; '
        'the red sand is a blended decal gathered around the cluster',
        'whether the orange sand halo looks natural on dark barren ground, and the decal sorting'),
    'chocolate_hills': (
        'the evenness of spacing (Poisson disc, 29 units) and the brown-on-green contrast (dry-season colours); hills '
        'a little taller than the brief (up to ~26)',
        '19 hills (the real field has 1,200+); paddies are a half-transparent decal; palms tiny',
        'whether the paddy decal reads as fields or as a darker smudge on lush ground'),
    'richat': (
        'colour contrast of the rings (near-black cuestas against cream and orange sand) over height (highest ridge 10, '
        'under a hill)',
        'three rings instead of the real five-plus; built on a polar grid (72 spokes) so the rings stay round; the dune '
        'tongue is a simple rippled sector',
        'whether a structure this flat is visible at all among real desert / dunes terrain bumps (it sits only 1 unit '
        'above the ground between the rings)'),
}


def main():
    for n, (e, c, g) in NOTES.items():
        if os.path.isdir(os.path.join(cm.OUT, 'hz_nw_' + n)):
            cm.write_notes('hz_nw_' + n, e, c, g)
            print('notes', n)


if __name__ == '__main__':
    main()
