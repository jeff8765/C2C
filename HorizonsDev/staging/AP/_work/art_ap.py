# -*- coding: utf-8 -*-
# Art requests for batch AP: one portrait per leader, one flag per civilization (ASCII, no tabs).
# (subject, brief). Written into art_AP.tsv by gen_ap.py.

PORTRAIT = {
    'TRUNG_TRAC': (
        "Trung Trac on her war elephant",
        "No authentic likeness of Trung Trac exists; paint her as Vietnamese folk art shows her, in the manner "
        "of a Dong Ho woodblock print (the village prints sold for Tet; Dong Ho has a well-known print of the Two Trung "
        "Ladies riding elephants). Materials and palette: printed on do-bark paper coated with crushed seashell (diep), "
        "which gives a warm white ground with a faint shimmer; flat natural colours printed block by block - red-orange "
        "from red earth and sappanwood, warm yellow from sophora flowers, deep green, indigo, and black from burnt bamboo "
        "leaves; thick even black outlines, no shading, no perspective. Pose: three-quarter figure riding a "
        "grey elephant seen from the side, the queen upright and frontal from the waist, sword raised in her right "
        "hand, a long red war banner on a pole behind her. She wears a yellow headcloth wound high over a hair bun, a "
        "red tunic over a green skirt, a short armoured collar and a yellow sash flying back. Border: a plain red "
        "band with a narrow black rule, as on Dong Ho prints. 352x452 opaque; button = her head and shoulders."),
    'LE_LOI': (
        "Le Loi returning the sword",
        "There is no portrait of Le Loi from his lifetime (temple statues at Lam Kinh are later). Paint him in the manner "
        "of a Hang Trong print, the Hanoi city woodblock tradition: a printed black outline that is then hand-painted in "
        "bright, smoothly graded colours on white paper. Palette: imperial yellow, vermilion, rose pink, turquoise "
        "green, ink black, with gold details. Scene: the legend of the Lake of the Returned Sword - Le Loi stands in "
        "a small dragon-prowed boat, three-quarter view, holding out a long straight sword in both hands toward a great "
        "golden turtle rising from green water. He wears a yellow imperial robe with a round dragon badge on the chest, "
        "a jade belt, and a black gauze court hat with two stiff side wings; a short black beard. Background: willows "
        "and a small tower on an islet in pale mist. Border: a red frame with a thin gold scroll. 352x452 opaque; button "
        "= his head and hat."),
    'GAJAH_MADA': (
        "Gajah Mada in East Javanese relief style",
        "No authentic portrait exists. The round-faced terracotta head often called Gajah Mada was found at Trowulan and "
        "named so in the twentieth century without evidence - do NOT copy it. Paint him instead in the style of the East "
        "Javanese temple reliefs of the Majapahit age (Candi Penataran, Candi Jago), the flat, wayang-like figure style "
        "from which the wayang kulit puppets descend: strict profile facing left, elongated body, long pointed nose, "
        "slanting eye, curling cloud and leaf scrolls filling the space around the figure. Medium: carved andesite relief "
        "painted in Majapahit terracotta colours - brick red-orange, warm buff, dark brown outline - with gold on the "
        "jewellery. He wears the headdress of a high minister (a tall rounded cap with a jewelled band), ear "
        "ornaments, armlets, a bare chest with a sash, a patterned kain wrapped to the ankles, and a kris with a "
        "winged hilt at his waist; he holds a long spear upright. Background: the eight-pointed Surya Majapahit sun "
        "carved above him, and a split gate (candi bentar) of red brick. 352x452 opaque; button = head and cap."),
    'RAJARAJA': (
        "Rajaraja I as in the Chola temple frescoes",
        "A near-contemporary likeness exists: a Chola fresco in the inner ambulatory of the Brihadisvara temple at "
        "Thanjavur, usually identified as Rajaraja with his guru Karuvur Devar, and the bronze identified as Rajaraja and "
        "his queen (an identification that is contested). Paint him in that Chola fresco style: lime plaster ground in pale ochre, figures drawn with a fluent "
        "dark red-brown line, flat earth colours - red ochre, yellow ochre, terre-verte green, lamp black, white - large "
        "long-lidded eyes and gently swelling forms. Pose: standing three-quarter figure, slightly turned, hands joined "
        "before his chest in worship as in the bronze. He has a short beard and moustache, hair gathered in a high "
        "jewelled knot (or a tall conical crown), heavy ear ornaments, necklaces, armlets and the sacred thread across a "
        "bare chest, a short striped dhoti and a sash. Background: the stepped granite tower of the Brihadisvara temple "
        "rising to its domed top, in pale grey against a deep red ground. Border: a band of lotus petals. 352x452 "
        "opaque; button = head and jewelled hair knot."),
    'AMANIRENAS': (
        "Amanirenas as a Meroitic kandake",
        "No image is securely identified as Amanirenas, but the reliefs of the Meroitic kandakes (Amanitore on the Lion "
        "Temple at Naqa, the queens on the pyramid chapels at Meroe) give her exact look. Paint her as a sandstone relief "
        "of Meroe with traces of its original paint: warm sandstone pink and buff, shallow carved outlines, accents of "
        "red ochre, Egyptian blue and gold. Strict profile facing right, Egyptian-derived but Meroitic in body: a "
        "broad, full-figured queen. She wears a close-fitting skullcap crown with a double uraeus (two cobras) at the "
        "brow and long ribbons falling behind, heavy gold earrings and collar, a long robe with a fringed sash and a "
        "tasselled cord over one shoulder; she holds a long spear and a bundle of arrows in her raised hand. Since Strabo's "
        "Candace, usually identified with her, was blind in one eye, the profile view (showing the far side of the face) keeps the image honest - "
        "do not invent an eye patch. Background: the lion god Apedemak as a small carved figure, and the steep pyramids "
        "of Meroe. 352x452 opaque; button = head and crown."),
    'AL_HASAN': (
        "Al-Hasan ibn Sulaiman, Father of Gifts",
        "No portrait exists, and Swahili Islamic art of his age did not paint people. Paint him in the manner of the "
        "Arabic manuscript painting of his own world - the Baghdad Maqamat of al-Hariri illustrated by al-Wasiti in 1237, "
        "whose pictures include Indian Ocean ships and merchants: flat opaque colours, firm dark outlines, "
        "stylised drapery folds, a gold halo-disc behind the head (a sign of rank, not holiness), red, lapis blue, green "
        "and gold on a cream ground. Three-quarter standing figure: a bearded man in a white robe and a striped cloak, "
        "a large white turban, holding out a small gold coin in one hand (Kilwa's gold coins bear his name) and a "
        "book in the other. Frame him in a pointed coral-stone niche of the Great Mosque of Kilwa, its plaster edge set "
        "with inset green celadon and blue-and-white bowls, with the sea and a sewn-plank ship with a square mat sail "
        "beyond. 352x452 opaque; button = head and turban."),
    'MVEMBA_A_NZINGA': (
        "Mvemba a Nzinga, Christian king of Kongo",
        "No authentic portrait exists (the European engravings of later centuries are imaginary). Paint him as a Kongo "
        "prestige sculpture: the seated chief figures in stone (mintadi) and wood of the lower Congo, combined with the "
        "cast-brass Kongo crucifix. Medium: polished dark wood or soapstone, carved forms with a calm, frontal face, "
        "almond eyes, a straight nose and closed lips; accents in brass yellow, red camwood and white kaolin. Pose: "
        "seated cross-legged, frontal, chin slightly raised. He wears the mpu, the knitted raffia cap of Kongo kings, "
        "with its raised woven pattern, a necklace of leopard teeth, armlets, and a raffia-cloth wrapper; he holds a "
        "brass crucifix against his chest in one hand and an open letter in the other. Background: a panel of Kongo "
        "raffia-cloth interlace (knotted, plaited bands in natural straw, black and red). 352x452 opaque; button = head "
        "and mpu cap."),
    'HIRAM': (
        "Hiram I enthroned, Phoenician style",
        "No portrait of Hiram exists. Paint him as a Phoenician king of the early Iron Age is shown on the sarcophagus of "
        "Ahiram of Byblos (its inscription about 1000 BC) and in Phoenician carved ivories: strict profile facing right, enthroned on a "
        "throne whose sides are winged sphinxes, holding a drooping lotus flower in one hand and a cup in the other, "
        "his feet on a footstool. He wears a long robe to the ankles with a fringed hem, a tall rounded cap, a full "
        "beard. Medium: carved ivory in the Phoenician manner - creamy ivory surfaces with fine incised lines, gold leaf, "
        "and inlays of blue and red glass - with Egyptian touches (a winged sun disc above). Palette: ivory, gold, "
        "lapis blue, and Tyrian purple for his robe. Background: cedar trees of Lebanon behind and a round-hulled "
        "ship with a horse-head prow on blue sea. Border: a guilloche (twisted rope) band. 352x452 opaque; button = head "
        "and cap."),
    'TIGRANES': (
        "Tigranes the Great after his coins",
        "An authentic likeness exists: his silver tetradrachms, struck at Antioch while he ruled Syria. Follow the coin "
        "exactly for the head: profile facing right, the tall Armenian tiara with a row of five points on its crest, an "
        "eight-pointed star on its side between two eagles (copy a museum specimen such as Fitzwilliam CM.1294-1963 "
        "for their pose; keep the ordinary eight-rayed star), long earflaps, the royal diadem ribbon "
        "tied round the tiara and hanging behind the neck; a strong nose and a firm, set face. Paint the head as a large "
        "Hellenistic coin brought to colour: high relief, crisp die-cut edges, cool silver and grey modelling with a "
        "dotted border running round the edge. Below the head, extend the bust into a purple cloak with a gold "
        "brooch on the shoulder, painted in the Hellenistic manner (soft modelling, natural light). Background: deep "
        "pomegranate red, the arc of the dotted coin border framing the portrait. 352x452 opaque; button = the tiara "
        "and face."),
}

FLAG = {
    'VIETNAM': (
        "Dong Son drum star",
        "Emblem: the star at the centre of a Dong Son bronze drum - a solid disc with twelve to fourteen pointed rays, "
        "inside one thin ring. Authentic: the star sits on the tympanum of Heger type I drums (Ngoc Lu, the classic, has "
        "fourteen rays); it is the best-known image of Vietnam's Bronze Age and a modern national symbol. Must read at 32 pixels: rays bold and few. Colours: bronze-patina "
        "jade-teal (RGB 0.08 0.55 0.43) with yellow (COLOR_PLAYER_DARK_YELLOW). Flag decal white on transparent; button: "
        "yellow star on jade-teal."),
    'MAJAPAHIT': (
        "Surya Majapahit sun",
        "Emblem: the Surya Majapahit - an eight-pointed sun: a central disc ringed by eight broad straight rays, with "
        "short wavy rays between them. Authentic: the royal sun emblem carved on ceilings and steles of Majapahit-period "
        "tombs and temples around Trowulan. Simplify to the disc and sixteen rays for 32 pixels. Colours: terracotta "
        "(RGB 0.62 0.27 0.20) with white (by Indonesian tradition the Majapahit banner was red and white). Flag decal white on transparent; button: white "
        "sun on terracotta."),
    'CHOLA': (
        "Chola seated tiger",
        "Emblem: a seated tiger in profile, tail raised - the royal emblem of the Cholas, shown on "
        "their flag (puli kodi) and on the seals of their copper-plate grants. One bold silhouette; stripes as cut-out "
        "notches only if they read at 32 pixels. Colours: paddy green (RGB 0.55 0.65 0.25) - the rice country of the Kaveri delta - with tiger orange "
        "(COLOR_PLAYER_ORANGE). Flag decal white on transparent; button: orange tiger on green."),
    'NUBIA': (
        "ram head of Amun",
        "Emblem: the head of a ram in profile with a tightly curled horn, a sun disc above it - the ram of Amun of "
        "Jebel Barkal, the god of Kushite kingship, shown on Kushite reliefs, amulets and the ram sphinxes of Kawa and "
        "Naqa. One bold silhouette; the horn as a spiral cut-out. Colours: Meroe brown (RGB 0.47 0.32 0.22) with gold "
        "(COLOR_GOLDENROD_1). Flag decal white on transparent; button: gold ram on brown."),
    'SWAHILI': (
        "siwa side-blown horn",
        "Emblem: a siwa, the great side-blown ceremonial horn of the Swahili towns - a long curved horn with a flared "
        "mouth, a raised mouthpiece on its side and carved bands. Authentic: the siwa was the regalia of a Swahili "
        "town and its ruler; the carved ivory siwa of Pate and the bronze siwa of Lamu survive. Draw it as one broad "
        "crescent-shaped horn with two bands, mouth to the right, so it reads at 32 pixels. Colours: Indian Ocean teal "
        "(RGB 0.00 0.35 0.40) with coral-stone white (COLOR_PLAYER_WHITE). Flag decal white on transparent; button: "
        "white horn on teal."),
    'KONGO': (
        "Kongo cross",
        "Emblem: a cross with broad arms ending in rounded trefoil knobs, as on the cast-brass crucifixes (nkangi "
        "kiditu) of Christian Kongo, with a small ring at the crossing. Authentic: the cross was the sign of the Kongo "
        "kings from Afonso I on - Afonso wrote that a cross appeared in the sky at his victory - and it is often linked "
        "with the Kongo crossroads sign. Colours: rust red (RGB 0.68 "
        "0.30 0.00) with white (COLOR_PLAYER_WHITE). Flag decal white on transparent; button: white cross on rust red."),
    'PHOENICIA': (
        "murex shell",
        "Emblem: a murex shell (the spiny dye-snail of Tyrian purple) seen from the side, spire up, with three rows of "
        "short spines and a long siphon canal. Authentic: the source of the purple that probably named the Phoenicians, and a "
        "type on the coins of Tyre. Bold silhouette; spines as a toothed edge. Colours: Tyrian purple (RGB 0.50 0.12 "
        "0.37) with gold (COLOR_GOLDENROD_1). Flag decal white on transparent; button: gold shell on purple."),
    'ARMENIA': (
        "star between two eagles",
        "Emblem: an eight-pointed star with two eagles standing below it on either side, facing away from each other - the "
        "device on the tiara of Tigranes the Great on his coins (copy a museum specimen for the pose). Simplify the eagles "
        "to bold standing silhouettes so the group reads at 32 pixels. Colours: apricot (RGB 0.97 0.85 0.68) with "
        "Armenian red (COLOR_PLAYER_DARK_RED). Flag decal white on transparent; button: red emblem on apricot."),
}
