# -*- coding: utf-8 -*-
"""Batches GL / GW / GO: the English texts that are not in CONTENT_R10.tsv (the table holds name + pedia first line).

USE[key]   second paragraph of the Civilopedia text: what the Type does on the map and what it shares with
           (improvements show no Help / Strategy text anywhere: HANDBACK section 2). Plain game rules only.
FACT[key]  replaces the table's pedia line where that line made a claim I could not stand behind, with a real
           practice under its real name (HANDBACK section 3 lists each change and why). None -> the table's line.
Rules: ASCII only, no & < > % (gen_lwo.esc refuses them); [NEWLINE] is the game's line break.
"""

FACT = {
    'HEDGEROWS': 'Hawthorn, blackthorn and hazel planted along the field edge and laid into a living fence: it holds '
                 'stock, feeds birds, breaks the wind, and in the Normandy bocage of 1944 it held up whole armies.',
    'SHELTERBELT': 'Belts of trees planted across the prevailing wind hold the soil, the snow and the moisture on the '
                   'fields behind them. After the Dust Bowl the United States planted more than two hundred million '
                   'trees in shelterbelts across the Great Plains between 1935 and 1942.',
    'QANAT': 'A gently sloping tunnel, dug from shaft to shaft, brings the groundwater of the hill foot out under the '
             'desert and loses little of it to the sun. Some of the qanats of Iran are more than two thousand years old '
             'and still flowing.',
    'TERRACES': 'Walls of fitted stone turn a slope into a stair of level fields and lead the water down from step to '
                'step, as on the rice terraces of the Philippine Cordilleras and the andenes of the Inca.',
    'CENTRE_PIVOT': 'A quarter-mile of pipe on wheeled towers walks round a well and paints a green disc on the dry '
                    'plain. Frank Zybach of Nebraska patented the machine in 1952.',
    'SEISMIC_SURVEY': 'Vibrator trucks shake the ground and a line of geophones listens to the echoes from the rock '
                      'layers far below; the method was worked out by the oil industry in the 1950s.',
    'ARTIFICIAL_REEF': 'Stone, old hulls and cast concrete reef balls sunk on bare sand to make an artificial reef: '
                       'within a few years they are crusted with life and crowded with fish. Sea charts mark such a '
                       'place "Fish Haven".',
    'APIARY': 'Hives set where the forage is: honey, wax, and fuller orchards for a day\'s walk around. Beekeepers '
              'call such a place a bee yard.',
    'OFFSHORE_WIND_FARM': 'Out at sea the wind is stronger and steadier than on land: towers on monopiles in the '
                          'shallow shelf, the largest with blades longer than a football pitch.',
    'WAVE_CONVERTER': 'Hinged steel tubes ride the long ocean swell and pump the motion of their joints into current, '
                      'as the Pelamis machines did off the coast of Portugal in 2008.',
    'PROPELLANT_DEPOT': 'Tanks of propellant kept cold behind a sunshade: a ship that can refuel in orbit need not lift '
                        'all of its fuel from the ground at once.',
    'LASER_RELAY': 'Two telescopes on a truss pass messages along as beams of light. NASA flew the first laser relay, '
                   'the Laser Communications Relay Demonstration, to geostationary orbit in 2021.',
}

USE = {
    # GL
    'APIARY': 'Stands beside a farm, orchard, pasture or forest improvement, even beside solar panels; not beside a '
              'mine or industry. No other bee yard on the next tile.',
    'WAYSIDE_SHRINE': 'Every turn it spreads a little culture onto the tiles around it, enough to claim unowned ground '
                      'long before a town would. Not beside a mine or industry; no other shrine within two tiles.',
    'TERRACES': 'Hills only. Feeds the city and carries irrigation across the ridge, so that farms beyond it can be '
                'watered. A terraced hill is cropland: it cannot also be mined, and solar panels will not be laid on '
                'it. A Windmill can stand beside it.',
    'QANAT': 'Gives no yield of its own. It carries irrigation through dry ground and hills, and through tiles whose '
             'main improvement carries no water, such as a town, a mine or a plantation.',
    'HEDGEROWS': 'Food, a little health, and defence for your units on the tile in your own territory. Grows into a '
                 'Shelterbelt. A hedged tile counts as woodland: solar panels and rectenna fields will not be built '
                 'there, and no hedge stands beside a mine, industry or a settlement.',
    'SHELTERBELT': 'Cleans the air of its tile and the tiles around it, adds health and defence. It cannot share a '
                   'tile with a Windmill or Wind Turbine, so Hedgerows under a Windmill wait and do not grow into '
                   'one. Counts as woodland, like the hedge.',
    'WAYSIDE_INN': 'Pays by the route on its tile: a little commerce off the road, more on a road, more again on paved '
                   'roads and railways, most on highways and everything after them. No other inn within two tiles.',
    'PUMPJACK': 'Only on oil or natural gas. It connects the resource without removing the farm, town or solar field '
                'on the tile; on free ground the Hydrocarbon Well gives more. Fouls the water nearby.',
    'BROADCAST_MAST': 'Hills only. Spreads culture two tiles out every turn, enough to move a disputed border. No '
                      'other mast within three tiles, and no airborne wind station on the same tile.',
    'CENTRE_PIVOT': 'Needs irrigation from a neighbouring tile and no river or lake beside the tile itself: it is the '
                    'dry far end of an irrigation chain, and it carries the water on. The tile becomes cropland, so '
                    'solar panels are refused there.',
    'SEISMIC_SURVEY': 'The tile can strike oil, natural gas, coal or geothermal energy of its own. When oil or gas is '
                      'found and the tile is worked, the station turns into a Pumpjack by itself. No other station or '
                      'Pumpjack within two tiles.',
    'RECTENNA_FIELD': 'Can only be built where Beamed Power from orbit reaches a trade network next to the tile. It is '
                      'the energy layer of land that refuses solar panels - cropland, pasture, pivot circles, the green '
                      'fields of Mars - because the crop keeps growing under the mesh. Flat ground only; never beside '
                      'solar panels, woodland, a nature preserve, a settlement or an airborne wind station.',
    'CARBON_CAPTURE': 'Takes air pollution out of its tile and the tiles around it and adds half a point of health. '
                      'Its fans cost production on its own ground, never more than the ground itself yields.',
    # GW
    'NAVIGATION_BUOY': 'A ship on the tile sees one tile farther. No other buoy within two tiles.',
    'ARTIFICIAL_REEF': 'Adds food, cleans the water nearby, and the tile can grow a fish, shellfish or coral resource '
                       'of its own. Cannot share a tile with an offshore platform, an extraction facility or a '
                       'submerged town.',
    'OFFSHORE_WIND_FARM': 'Coast and shelf seas only. A Sea Mill on a worked shelf tile grows into one by itself; it '
                          'gives a water tile more production than the Tide Mill or the Tidal Harness.',
    'FLOATING_SOLAR': 'Lakes only. A lake holds fishing boats or panels, not both.',
    'WAVE_CONVERTER': 'The only energy improvement for the open ocean, the deep sea and the trenches.',
    # GO
    'PROPELLANT_DEPOT': 'Pays most on a tile that carries an orbital or solar trajectory, a hop network, a tether relay '
                        'or a depot lane: a reason to join your orbital cities by routes. No two depots side by side.',
    'LASER_RELAY': 'Spreads culture two tiles out into open space every turn: relays at the edge of your space pull '
                   'unclaimed resources inside the border. No other relay within two tiles.',
}
