# -*- coding: ascii -*-
"""Engine rebuilt13: Realistic Culture Spread can be softened from XML (2026-11-20).

The user (2026-11-20), after seeing why Philadelphia (culture level 2) owned no tile and Washington (level 7) still
lacked a neighbouring tile in their Giant Sol game: "The realistic culture spead seems fun, but like it should
probably be softened.  Either by decreasing costs or by increasing the number of culture levels, probably the former."

CvCity::calculateCultureDistance (the game option "Realistic Culture Spread"): a tile belongs to a city when its
culture distance <= the city's culture level; the distance of a tile = the distance of its cheapest cardinal
neighbour + 1 + a terrain / river cost (divided by 3 next to the city tile itself).

Two global defines, read once per recalculation of a city's distances.  Without them (or with 100 / 0) the engine
behaves exactly as before:

  HZ_RCS_COST_PERCENT (default 100)  the terrain + river cost of every step is multiplied by this percentage
                                     (before the division by 3 next to the city).  50 = costs cut in half.
  HZ_RCS_CITY_RING    (default 0)    1 = the four DIAGONAL neighbours of the city tile are also reached straight from
                                     the city (1 + cost / 3, no river term), as the four cardinal ones always were;
                                     before, a diagonal neighbour had to be reached through a cardinal one at full
                                     cost.  A new city also gets its founding culture on diagonal neighbours of
                                     distance 1.

    python apply_patches13culture.py --src=<copy>\\Sources            apply to a build copy
    python apply_patches13culture.py --check --src=<copy>\\Sources    report only
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = '--check' in sys.argv
TAG = 'Horizons culture softening (rebuilt13)'

# (what, text to find exactly once, replacement)
EDITS = [
    ('statics + reading the defines',
     'void CvCity::recalculateCultureDistances(int iMaxDistance) const\n{\n',
     '// ' + TAG + ': see HorizonsDev\\engine\\apply_patches13culture.py\n'
     'static int s_iHzRcsCostPercent = 100;\t// HZ_RCS_COST_PERCENT\n'
     'static bool s_bHzRcsCityRing = false;\t// HZ_RCS_CITY_RING\n'
     '\n'
     'void CvCity::recalculateCultureDistances(int iMaxDistance) const\n{\n'
     '\ts_iHzRcsCostPercent = range(GC.getDefineINT("HZ_RCS_COST_PERCENT", 100), 0, 1000); // ' + TAG + '\n'
     '\ts_bHzRcsCityRing = GC.getDefineINT("HZ_RCS_CITY_RING", 0) > 0;\n'),

    ('diagonal neighbour of the city needs no calculated cardinal neighbour',
     '\tif (!bHasCalculatedNeighbors) return MAX_INT;\n',
     '\t// ' + TAG + ': a diagonal neighbour of the city tile can be reached straight from the city\n'
     '\tbool bHzCityDiagonal = false;\n'
     '\tif (s_bHzRcsCityRing && plotDistance(getX(), getY(), mainPlot->getX(), mainPlot->getY()) == 1)\n'
     '\t{\n'
     '\t\tbHzCityDiagonal = true;\n'
     '\t\tforeach_(const CvPlot* adjacentPlot, mainPlot->cardinalDirectionAdjacent())\n'
     '\t\t{\n'
     '\t\t\tif (adjacentPlot == plot())\n'
     '\t\t\t{\n'
     '\t\t\t\tbHzCityDiagonal = false;\n'
     '\t\t\t\tbreak;\n'
     '\t\t\t}\n'
     '\t\t}\n'
     '\t}\n'
     '\tif (!bHasCalculatedNeighbors && !bHzCityDiagonal) return MAX_INT;\n'),

    ('cost percentage next to the city',
     '\t\t\t\tnetDistanceModifier /= 3;\n',
     '\t\t\t\tnetDistanceModifier = netDistanceModifier * s_iHzRcsCostPercent / 100; // ' + TAG + '\n'
     '\t\t\t\tnetDistanceModifier /= 3;\n'),

    ('cost percentage elsewhere',
     '\t\t\t\tnetDistanceModifier += mainPlot->isRiverCrossing(directionXY(mainPlot, adjacentPlot)) * (1 + extraRiverPenalty) * 2;\n',
     '\t\t\t\tnetDistanceModifier += mainPlot->isRiverCrossing(directionXY(mainPlot, adjacentPlot)) * (1 + extraRiverPenalty) * 2;\n'
     '\t\t\t\tnetDistanceModifier = netDistanceModifier * s_iHzRcsCostPercent / 100; // ' + TAG + '\n'),

    ('diagonal neighbour of the city: the direct way',
     '\t\t\tneighborDist += 1 + std::max(0, netDistanceModifier);\n'
     '\t\t\tif (neighborDist < distance) distance = neighborDist;\n'
     '\t\t}\n'
     '\t}\n'
     '\treturn distance;\n',
     '\t\t\tneighborDist += 1 + std::max(0, netDistanceModifier);\n'
     '\t\t\tif (neighborDist < distance) distance = neighborDist;\n'
     '\t\t}\n'
     '\t}\n'
     '\tif (bHzCityDiagonal) // ' + TAG + '\n'
     '\t{\n'
     '\t\tconst int iHzDirect = 1 + std::max(0, terrainDistance * s_iHzRcsCostPercent / 100 / 3) / (1 + isCity);\n'
     '\t\tif (iHzDirect < distance) distance = iHzDirect;\n'
     '\t}\n'
     '\treturn distance;\n'),

    ('founding culture on diagonal neighbours',
     '\t\t\tforeach_(CvPlot* pAdjacentPlot, plot()->cardinalDirectionAdjacent())\n'
     '\t\t\t{\n'
     '\t\t\t\tif (cultureDistance(*pAdjacentPlot) == 1)\n',
     '\t\t\tif (GC.getDefineINT("HZ_RCS_CITY_RING", 0) > 0) // ' + TAG + '\n'
     '\t\t\t{\n'
     '\t\t\t\tforeach_(CvPlot* pHzDiagonalPlot, plot()->adjacent())\n'
     '\t\t\t\t{\n'
     '\t\t\t\t\tif (pHzDiagonalPlot->getX() != getX() && pHzDiagonalPlot->getY() != getY() && cultureDistance(*pHzDiagonalPlot) == 1)\n'
     '\t\t\t\t\t{\n'
     '\t\t\t\t\t\tpHzDiagonalPlot->changeCulture(getOwner(), iAdjCulture, bBumpUnits);\n'
     '\t\t\t\t\t\tpHzDiagonalPlot->updateCulture(bBumpUnits, false);\n'
     '\t\t\t\t\t}\n'
     '\t\t\t\t}\n'
     '\t\t\t}\n'
     '\t\t\tforeach_(CvPlot* pAdjacentPlot, plot()->cardinalDirectionAdjacent())\n'
     '\t\t\t{\n'
     '\t\t\t\tif (cultureDistance(*pAdjacentPlot) == 1)\n'),
]


def main():
    src = os.path.normpath(os.path.join(HERE, 'c2c', 'Sources'))
    for a in sys.argv[1:]:
        if a.startswith('--src='):
            src = a[6:]
    path = os.path.join(src, 'CvCity.cpp')
    raw = io.open(path, encoding='latin-1', newline='').read()
    nl = '\r\n' if '\r\n' in raw else '\n'
    if TAG in raw:
        print('applied already : CvCity.cpp')
        return
    new = raw
    for what, before, after in EDITS:
        b = before.replace('\n', nl)
        if new.count(b) != 1:
            raise SystemExit('!!! NOT APPLICABLE: "%s" found %d times - nothing written' % (what, new.count(b)))
        new = new.replace(b, after.replace('\n', nl))
    if CHECK:
        print('applicable      : CvCity.cpp (%d edits)' % len(EDITS))
        return
    io.open(path, 'w', encoding='latin-1', newline='').write(new)
    print('applied         : CvCity.cpp (%d edits)' % len(EDITS))


if __name__ == '__main__':
    main()
