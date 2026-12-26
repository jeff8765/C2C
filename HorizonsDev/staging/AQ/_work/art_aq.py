# -*- coding: utf-8 -*-
# Art requests of batch AQ -> art_AQ.tsv (written by gen_aq.py). Columns: id, kind, subject, brief.
# Portraits: 352x452 opaque DXT1 + a 64x64 button cropped from the head (art/LeaderHeads/Horizons/hz_<id>.dds, _btn.dds).
# Flags: 128x128 white emblem on transparent, DXT3 with alpha (hz_<civ>_flag.dds); button 64x64 = emblem in the
# secondary colour on the primary colour (hz_<civ>_btn.dds). Colours are listed in each flag brief.

ART = [
    ('hz_tamar', 'portrait', 'Queen Tamar of Georgia',
     "Tradition: Georgian medieval wall painting, after the donor portrait of Tamar beside her father George III in the "
     "church of the Dormition at Vardzia (painted about 1184-1186; other contemporary portraits survive at Betania, "
     "Kintsvisi and Bertubani). Paint her strictly frontal and upright, standing, a slender figure with a long oval face, "
     "large almond eyes under arched brows, a small mouth: the hieratic Byzantine-Georgian manner, not a naturalistic "
     "portrait. She wears a tall jewelled crown with pearl pendants hanging beside the cheeks, a long tunic of deep red "
     "and gold brocade with a wide jewelled collar and broad embroidered bands down the front and at the cuffs, and a "
     "loros-like jewelled stole; her right hand is raised before her chest, open, in a gesture of prayer, the left holds "
     "a small scroll. Background: a flat deep lapis-blue field with a narrow red border band and a column of Georgian "
     "Asomtavruli capital letters beside her head (as the name inscriptions of the frescoes). Palette: lapis blue, "
     "Venetian red, ochre gold, white highlights on the drapery, olive flesh tones; slightly worn fresco surface with "
     "fine cracks. Button: crowned head with pendants."),
    ('hz_matthias', 'portrait', 'King Matthias Corvinus of Hungary',
     "Tradition: Italian Renaissance court portraiture as practised for Matthias himself - the white marble profile "
     "reliefs made for him by Italian sculptors (the marble profile reliefs of Matthias and Beatrice in the Museum "
     "of Fine Arts, Budapest, now given to Benedetto da Maiano, earlier to Giovanni Dalmata) set inside an illuminated page border of a Corvina manuscript. "
     "Paint a strict profile facing left, head and shoulders: a strong, clean-shaven face, firm jutting chin, straight "
     "nose, shoulder-length wavy hair under a laurel wreath, wearing a plate cuirass with a cloak knotted on the "
     "shoulder - the king as a Roman emperor on a medallion. Profile in warm white marble modelled with soft grey "
     "shadows, set in a round medallion; around it, the Corvina border: gold-leaf frame, putti, acanthus and pearl "
     "garlands on a lapis and crimson ground, and at the foot the Hunyadi arms - a black raven holding a gold ring in "
     "its beak on a blue shield. Palette: marble white, gold leaf, ultramarine, crimson, green. Button: laurelled head "
     "in profile."),
    ('hz_dandolo', 'portrait', 'Doge Enrico Dandolo of Venice',
     "Tradition: Venetian-Byzantine mosaic as in the Basilica of San Marco, which was being decorated in Dandolo's "
     "lifetime. No authentic likeness exists (the doge portraits of the Doge's Palace frieze were painted in the "
     "sixteenth century); paint a type, not a likeness. Frontal three-quarter figure of a very old man with a long white "
     "beard and calm closed or clouded eyes (he was blind), wearing the ducal cap of his time (a soft conical cap of "
     "gold brocade, not the later horned corno) and a red-gold brocade mantle with a broad ermine-white collar and a "
     "row of gold buttons. He holds upright the gonfalon of Saint Mark: a crimson banner with a gold winged lion, its "
     "tails ending in streamers. Background: a field of gold tesserae, a narrow band of the lagoon below with the prow "
     "of a galley. Render everything as visible small square tesserae with dark outlines, flat gold ground, deep "
     "crimson, ultramarine, white and flesh pink. Button: bearded head with the cap."),
    ('hz_attila', 'portrait', 'Attila, king of the Huns',
     "No portrait of Attila was made in his lifetime; the only description, preserved by Jordanes from Priscus, who met him in 449: short, "
     "broad-chested, a large head, small deep-set eyes, a flat nose, a thin beard flecked with grey, a dark complexion, "
     "and plain clothes without ornament while his followers wore gold. Tradition to follow: Hunnic polychrome "
     "goldwork, the art the Huns themselves made - gold sheet set with rows of flat red garnet cabochons, as on the "
     "Hunnic diadems and bow and saddle mounts of the Carpathian basin - framing a figure engraved and drawn in the flat "
     "frontal manner of a late Roman silver plate (the court of Attila ate from such silver). Frontal bust, eyes "
     "level, in a plain dark wool caftan with a simple belt; he holds a short asymmetric composite bow with bone "
     "stiffeners at the ears. Frame: an arched border of gold cells filled with red garnets and small green glass "
     "stones; background dull silver with fine engraved lines. Palette: gold, garnet red, silver grey, dark brown wool. "
     "Do not caricature him. Button: face and shoulders."),
    ('hz_lautaro', 'portrait', 'Lautaro (Leftraru), Mapuche toqui',
     "No portrait of Lautaro exists (the 19th- and 20th-century pictures are imagined). Tradition: Mapuche textile and "
     "silverwork (the silverwork flourished in the 18th-19th centuries, after his time: use it only for the frame) - paint the figure flat and frontal with the clear geometric order of a Mapuche woven poncho (makun) "
     "and its nimin motifs: stepped lozenges, crosses and zigzags in indigo, red and white, and border the picture with "
     "the stepped and pierced shapes of a trapelacucha silver pectoral. A young man of about twenty, broad face, long "
     "straight black hair held by a red woven headband (trarilonko), a black and red striped poncho over the "
     "shoulders, holding upright a very long lance of colihue cane with an iron head; behind him the silhouette of a "
     "horse's head (he gave his people their cavalry). Background: indigo field with the four-armed cross of the "
     "kultrun drum faint behind his head, the snow cone of a volcano and araucaria trees at the foot. Palette: indigo, "
     "madder red, black, undyed white wool, silver. Button: head with headband."),
    ('hz_tecumseh', 'portrait', 'Tecumseh of the Shawnee',
     "No certain life portrait exists: the best known image (an engraving published by Benson Lossing in 1868 after a "
     "pencil sketch said to be by Pierre Le Dru, about 1808) is of doubtful authenticity - say so, paint a type in the art of his people. "
     "Tradition: Great Lakes and Ohio valley woodland art - silk ribbonwork applique and porcupine quill and bead "
     "embroidery on dark wool and smoked buckskin, bold symmetrical curvilinear and stepped motifs. Three-quarter "
     "figure, frontal, a man of about forty with a lean face and steady eyes, a cloth headwrap with a single feather, "
     "a calico shirt under a buckskin hunting coat, a large crescent silver gorget on the chest and silver armbands, a "
     "finger-woven sash across the body; he holds a pipe tomahawk. Background: dark navy wool panel with a border of "
     "ribbonwork in red, green and yellow, and above his head a shooting star (his name). Palette: navy, red, white, "
     "silver, buckskin tan, bead yellow and green. Button: head and gorget."),
    ('hz_toussaint', 'portrait', 'Toussaint Louverture',
     "No authenticated portrait from life exists; follow the type of the prints of 1802-1805 (Bonneville's print in "
     "Dubroca's life of 1802, the full-length figure in Marcus Rainsford's account of 1805), which agree on a slim man of about fifty-five with a "
     "long face, prominent jaw and attentive eyes, a madras kerchief under a bicorne hat with a red-white-blue "
     "plume, the dark blue French general's coat with gold-embroidered collar and cuffs, gold epaulettes, a "
     "tricolour sash, a sabre; one hand holds a folded paper, the constitution of 1801. Tradition for the painting: "
     "Haitian painting in the manner of the Centre d'Art masters - flat, bright, clear colours, firm outlines, dense "
     "decorative foliage: banana leaves, royal palms and red flamboyant blossoms around him, the green mountains of the "
     "north behind. Palette: deep blue, scarlet, gold, many greens, white. Dignified, not naive in proportion. Button: "
     "head with bicorne and kerchief."),
    ('hz_bolivar', 'portrait', 'Simon Bolivar, the Liberator',
     "Likeness and tradition: the portraits painted from life by Jose Gil de Castro in Lima in 1823-1825 - the South "
     "American colonial and republican portrait style: stiff upright pose, frontal three-quarter figure, meticulous "
     "flat rendering of uniform and embroidery, warm dark background, an inscription cartouche in a lower corner. Gil "
     "de Castro shows Bolivar lean, with a long oval face, high forehead, dark curly hair, long sideburns, dark eyes, "
     "olive skin and a firm mouth. He wears a dark blue tailcoat with a high red collar heavily embroidered in gold "
     "oak and laurel leaves, gold epaulettes, a white waistcoat, a red-gold-blue sash; one hand rests on the hilt of a "
     "sabre. Background: dark olive-brown wall, a curtain fold, a small cartouche with a few lines of plain capitals "
     "(no real text needed). Palette: navy, scarlet, gold, white, olive brown. Button: head and collar."),
    ('hz_georgia', 'flag', 'Bolnisi cross of Georgia',
     "Emblem: the Bolnisi cross - a cross with four equal arms that widen to the ends in curved flares, as carved on the "
     "Bolnisi Sioni basilica (beside the oldest dated Georgian inscription on Georgian soil, 493/494) and a form found "
     "throughout Georgian church art and on Georgian flags since. One bold solid silhouette, arms thick enough to read at 32 pixels. "
     "Colours: primary old-rose wine RGB 0.60 0.30 0.35 (COLOR_HZ_GEORGIA), secondary white (COLOR_PLAYER_WHITE). Flag "
     "decal: white emblem on transparent, 128x128 DXT3 with alpha (hz_georgia_flag.dds). Button: white cross on the "
     "wine ground (hz_georgia_btn.dds)."),
    ('hz_hungary', 'flag', 'Double cross of Hungary',
     "Emblem: the patriarchal double cross (two crossbars, the upper shorter) standing on a small triple mound - the "
     "royal sign of Hungary since King Bela III (1172-1196; the mound was added later), still on the Hungarian arms. Thick bars, solid triple "
     "mound; reads at 32 pixels. Colours: primary green RGB 0.36 0.70 0.45 (COLOR_HZ_HUNGARY), secondary white "
     "(COLOR_PLAYER_WHITE). Flag decal: white emblem on transparent, 128x128 DXT3 with alpha (hz_hungary_flag.dds). "
     "Button: white double cross on green (hz_hungary_btn.dds)."),
    ('hz_venice', 'flag', 'Lion of Saint Mark',
     "Emblem: the winged lion of Saint Mark, the sign of Venice since the Middle Ages (as a state emblem from the 13th century): a lion seen from the side, "
     "standing, one forepaw raised on an open book, wings raised behind, a halo disc behind the head. Simplify to one "
     "solid silhouette (book as a plain rectangle, halo as a ring) that reads at 32 pixels. Colours: primary "
     "crimson-rose RGB 0.85 0.30 0.45 (COLOR_HZ_VENICE), secondary gold (COLOR_GOLDENROD_1). Flag decal: white emblem "
     "on transparent, 128x128 DXT3 with alpha (hz_venice_flag.dds). Button: gold lion on crimson (hz_venice_btn.dds)."),
    ('hz_huns', 'flag', 'Hunnic composite bow',
     "Emblem: a strung Hunnic composite bow, seen flat - long and slightly asymmetric (upper limb longer), the tips "
     "bent forward into stiff ears, with an arrow nocked across it, point up. The Huns are known in archaeology by "
     "such bows: bone stiffener plates from them are found from the Volga to the Danube, and gold-sheathed bows were "
     "buried with Hunnic leaders as signs of rank. No banner of the Huns is recorded, so the bow stands for them. Thick "
     "lines, reads at 32 pixels. Colours: primary khaki RGB 0.65 0.60 0.40 (COLOR_HZ_HUNS), secondary black "
     "(COLOR_PLAYER_BLACK). Flag decal: white emblem on transparent, 128x128 DXT3 with alpha (hz_huns_flag.dds). "
     "Button: black bow on khaki (hz_huns_btn.dds)."),
    ('hz_mapuche', 'flag', 'Kultrun of the Mapuche',
     "Emblem: the face of the kultrun, the machi's ceremonial drum: a circle divided into four by a cross whose arms "
     "end in small stepped (forked) tips, with a small dot or crescent in each quarter - the Mapuche picture of the "
     "world and its four directions, and the central sign of the Mapuche flag Wenufoye (1992). Bold ring and cross, "
     "reads at 32 pixels. Colours: primary blue RGB 0.00 0.45 0.80 (COLOR_HZ_MAPUCHE; blue, kallfu, is the sacred "
     "colour), secondary white (COLOR_PLAYER_WHITE). Flag decal: white emblem on transparent, 128x128 DXT3 with alpha "
     "(hz_mapuche_flag.dds). Button: white kultrun on blue (hz_mapuche_btn.dds)."),
    ('hz_shawnee', 'flag', 'Shooting star of Tecumseh',
     "Emblem: a shooting star - a five-pointed star with a long tapering tail sweeping down to the left. Tecumseh's "
     "name refers to a shooting star (or the celestial panther that crosses the sky as one), and the great comet of "
     "1811 is said to have been taken as his sign. Not the modern seal of any Shawnee tribe. One solid star, a tail "
     "of three tapering strokes; reads at 32 pixels. Colours: primary sage green RGB 0.30 0.45 0.30 (COLOR_HZ_SHAWNEE), "
     "secondary pale orange (COLOR_PLAYER_PALE_ORANGE). Flag decal: white emblem on transparent, 128x128 DXT3 with "
     "alpha (hz_shawnee_flag.dds). Button: pale orange star on green (hz_shawnee_btn.dds)."),
    ('hz_haiti', 'flag', 'Palm and liberty cap of Haiti',
     "Emblem: a royal palm with a Phrygian liberty cap on its top, on a short strip of ground - the centre of the "
     "Haitian coat of arms since 1807, the palm for independence and the cap for freedom from slavery. Simplify to "
     "trunk, six fronds and the cap; reads at 32 pixels. Colours: primary indigo RGB 0.45 0.25 0.75 (COLOR_HZ_HAITI; "
     "indigo was one of Saint-Domingue's exports), secondary red (COLOR_PLAYER_RED, from the Haitian blue-red flag). "
     "Flag decal: white emblem on transparent, 128x128 DXT3 with alpha (hz_haiti_flag.dds). Button: red palm and cap "
     "on indigo (hz_haiti_btn.dds)."),
    ('hz_gran_colombia', 'flag', 'Fasces of Gran Colombia',
     "Emblem: the fasces of the arms of the Republic of Colombia of 1821 (Gran Colombia) - a bundle of upright lances "
     "with a few arrows among them, an axe blade at one side, tied at the foot with a tricolour ribbon, flanked low by two cornucopias pouring out fruit; the arms "
     "symbolise union of the provinces and plenty. Simplify: bundle of five lance shafts with spear heads, one ribbon "
     "band at the foot, one axe blade, two small curved horns at the base; reads at 32 pixels. Colours: primary pale gold RGB 0.88 "
     "0.80 0.44 (COLOR_HZ_GRAN_COLOMBIA, the yellow of the Gran Colombian flag), secondary dark blue "
     "(COLOR_PLAYER_DARK_BLUE). Flag decal: white emblem on transparent, 128x128 DXT3 with alpha "
     "(hz_gran_colombia_flag.dds). Button: blue fasces on gold (hz_gran_colombia_btn.dds)."),
]
