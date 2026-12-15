import sys
sys.path.insert(0, str((__import__('pathlib').Path(__file__).parent)))
from profile_batch_lib import write_region
from new_batch_place_translations import place_translations_evendim_hills

phrase_es = {
'Hills encircling Lake Nenuial in western Arthedain, with the marble ruins of Annúminas on the southern shore. Silver mist on full-moon nights wrapping the ruins in ghostly light; great beauty and greater melancholy.':'Colinas que rodean el lago Nenuial en el oeste de Arthedain, con las ruinas de mármol de Annúminas en la orilla sur. Neblina plateada en las noches de luna llena envolviendo las ruinas en luz fantasmal; gran belleza y mayor melancolía.',
'Hills around Lake Nenuial, with the marble ruins of Annúminas on the southern shore. The lake is large enough to generate its own mist; on full-moon nights the ruins emerge from it and submerge again as the light shifts.':'Colinas alrededor del lago Nenuial, con las ruinas de mármol de Annúminas en la orilla sur. El lago es lo bastante grande para generar su propia neblina; en las noches de luna llena las ruinas emergen de ella y vuelven a hundirse cuando cambia la luz.',
'Gorse and heather on the exposed upper slopes; the lakeside has been allowed to naturalise into meadow and alder-wood over the generations since Annúminas was abandoned. The ruins make sense as part of the landscape now.':'Aulaga y brezo en las laderas altas expuestas; la orilla del lago pudo naturalizarse en pradera y aliseda durante las generaciones transcurridas desde que Annúminas fue abandonada. Las ruinas ya tienen sentido como parte del paisaje.',
"Lake Nenuial fills a glacial basin with no obvious outflow; the Nenuial has its own weather, its own mist, its own quality of reflection. The hills around it are incidental to the lake's dominant presence.":'El lago Nenuial llena una cubeta glacial sin desagüe evidente; el Nenuial tiene su propio clima, su propia neblina, su propia calidad de reflejo. Las colinas que lo rodean son incidentales frente a la presencia dominante del lago.',
'Cool and damp, moderated by the lake. The hills get more snow than the lakeside; the lake rarely freezes completely. Annúminas stands in water-mist through most of the year.':'Fresco y húmedo, moderado por el lago. Las colinas reciben más nieve que la orilla; el lago rara vez se congela por completo. Annúminas permanece en neblina de agua durante la mayor parte del año.',
'Almost no one lives here permanently except the rangers who visit the ruins and the lake-fishermen who work the Nenuial from small boats. The beauty is real and the melancholy is real and neither cancels the other.':'Casi nadie vive acá permanentemente, salvo los montaraces que visitan las ruinas y los pescadores del lago que trabajan el Nenuial desde botes pequeños. La belleza es real y la melancolía es real, y ninguna cancela a la otra.',
'Birch and rowan over thin stony soil, alder along the streams that run down to the lake.':'Abedul y serbal sobre suelo pedregoso y fino, aliso a lo largo de los arroyos que bajan al lago.',
'Quiet groves, light-dappled, where the shepherds cut their winter fodder.':'Bosquecillos quietos, moteados de luz, donde los pastores cortaban el forraje del invierno.',
'The woods hold the lake-mist till mid-morning.':'Los bosques retienen la neblina del lago hasta media mañana.',
'Rain drips through the birch and rowan; the alder along the lake-streams stands dark and wet, and the mist does not lift.':'La lluvia gotea entre abedules y serbales; el aliso junto a los arroyos del lago queda oscuro y mojado, y la neblina no se levanta.',
'The Hills of Twilight — long rolling heights of green-grey turf, stone-walled fields running up the easy slopes.':'Las Colinas del Crepúsculo: largas alturas onduladas de césped verde grisáceo, campos cerrados por muros de piedra subiendo por las laderas suaves.',
'Below, Lake Nenuial lies silver and wide, and on its shore Annúminas stands empty in the light.':'Abajo, el lago Nenuial yace plateado y amplio, y en su orilla Annúminas permanece vacía a la luz.',
'The barrows of the first kings look down on all of it.':'Los túmulos de los primeros reyes miran todo desde arriba.',
'The Hills of Twilight stand white above a white shore; Annúminas shows its grey walls against the snow, and the shepherds keep to the lower vales.':'Las Colinas del Crepúsculo se alzan blancas sobre una orilla blanca; Annúminas muestra sus muros grises contra la nieve y los pastores se quedan en los valles bajos.',
"Lake-margin fens where Nenuial's waters meet the reed — waterfowl in thousands, mist standing over the flats at dawn.":'Ciénagas de margen lacustre donde las aguas del Nenuial encuentran el carrizo: aves acuáticas por miles, neblina detenida sobre los bajos al amanecer.',
'The drowned quiet of a shore that once held a city of kings.':'La quietud anegada de una orilla que alguna vez sostuvo una ciudad de reyes.',
'The old royal way west toward Annúminas runs grass-grown but true beneath the turf, built when the seat of kings was here.':'El viejo camino real hacia Annúminas corre cubierto de hierba pero recto bajo el césped, construido cuando la sede de los reyes estaba acá.',
'Sheep use it now, and travellers who know a pavement when they feel it underfoot.':'Ahora lo usan las ovejas y los viajeros que reconocen un empedrado cuando lo sienten bajo los pies.',
"Shepherd-paths between stone-walled fields, worn thin over stony soil, running down to the lake's grey margin.":'Senderos de pastor entre campos cerrados por muros, gastados hasta lo fino sobre suelo pedregoso, bajando hacia la margen gris del lago.',
'Long easy miles under a wide sky.':'Millas largas y fáciles bajo un cielo amplio.',
'The mist finds these paths first and leaves them last.':'La neblina encuentra estos senderos primero y los abandona últimos.',
'Rain comes down off the heights into the stone-walled fields; the lake-mist thickens, the shepherd-paths run wet, and Nenuial disappears into grey.':'La lluvia baja de las alturas hacia los campos cerrados de piedra; la neblina del lago espesa, los senderos de pastor corren mojados y el Nenuial desaparece en el gris.',
'Frost sparkles on the stone walls; the sheep are folded low, and below the hills the lake lies steel-coloured and still.':'La helada brilla en los muros de piedra; las ovejas están encerradas abajo, y bajo las colinas el lago yace color acero e inmóvil.'
}

cfg = {
'slug':'evendim-hills','region_id':56,'title_es':'Colinas de Evendim — el lago que retiene la luz',
'phrase_es':phrase_es,
'place_translations':place_translations_evendim_hills,
'aspect_es':"""Las Colinas de Evendim (sindarin Emyn Uial, «Colinas del Crepúsculo») son la región alta alrededor del valle del Cornalas y de la orilla norte del lago Evendim —Nenuial— en el oeste de Arthedain. Durante una estación quedan pardas y pálidas bajo neblinas frías constantes recogidas en el valle; durante otra yacen suaves y blancas bajo la nieve; y en el Despertar y el Poema el valle se vuelve un tapiz cambiante de verdes intensos. Aunque improductivas para los estándares del sur —las laderas empinadas fatigan las rodillas de los pastores y los valles angostos tienen suelo fino—, las colinas fueron durante mucho tiempo el corazón de Arthedain, con sus aguas rizadas y sus nieblas inspirando poetas y músicos.""",
'aspect_en':"""The Evendim Hills (Sindarin Emyn Uial, 'Hills of Twilight') are the upland region around the valley of the Cornalas and the northern shore of Lake Evendim (Nenuial) in western Arthedain. For one season they are pale brown under constant cool mists cupped in the valley, for another they lie soft and white under snow, and in the Awakening and the Poem the valley becomes a shifting tapestry of lush greens. Though unproductive by southern standards—steep hillsides strain shepherds’ knees and narrow vales have thin soil—the hills have long been the heart of Arthedain, their rippling waters and mists inspiring poets and musicians.""",
'land_fact_es':"""La ficha factual conserva una memoria de cuando Evendim era el corazón de Arthedain; las rotaciones ya la leen después de la caída. Hay que sostener las dos capas: fue comarca de recreo y memoria real de Annúminas, y ahora es un paisaje de belleza intacta donde la ausencia humana es la estructura principal. La escala temporal importa: mil seiscientos años sin la ciudad, más de mil sin el reino.""",
'land_fact_en':"""The factual record preserves a memory of Evendim as the heart of Arthedain; the rotations already read it after the fall. Both layers must be held together: this was Annúminas’ country of recreation and living memory, and it is now a landscape of intact beauty structured by human absence. The temporal scale matters: sixteen hundred years without the city, more than a thousand without the kingdom.""",
'entry_ids':['EV-00'],
'ambient_ids':['EV-A1','EV-A2','EV-A3'],
'place_entries':[
 {'ids':['EV-01'],'locs':['dep:loc:453']}, {'ids':['EV-02']}, {'ids':['EV-03']}, {'ids':['EV-04']}, {'ids':['EV-05']}, {'ids':['EV-06']}, {'ids':['EV-07']}, {'ids':['EV-08']}, {'ids':['EV-09']}, {'ids':['EV-10']}, {'ids':['EV-11']},
 {'ids':['EV-12'],'locs':['dep:loc:440']}, {'ids':['EV-13'],'locs':['dep:loc:474']}, {'ids':['EV-14'],'locs':['dep:loc:486']}, {'ids':['EV-15'],'locs':['dep:loc:515']}, {'ids':['EV-16'],'locs':['dep:loc:522']}, {'ids':['EV-17'],'locs':['dep:loc:528']}, {'ids':['EV-18'],'locs':['dep:loc:551']}, {'ids':['EV-19'],'locs':['dep:loc:563']}, {'ids':['EV-20'],'locs':['dep:loc:590']}, {'ids':['EV-21'],'locs':['dep:loc:631']}, {'ids':['EV-22'],'locs':['dep:loc:632']}, {'ids':['EV-23'],'locs':['dep:loc:911']}, {'ids':['EV-24']}, {'ids':['EV-25']}, {'ids':['EV-26']}, {'ids':['EV-27']}, {'ids':['EV-28']}, {'ids':['EV-29'],'locs':['dep:loc:930']}, {'ids':['EV-30']}, {'ids':['EV-31']}, {'ids':['EV-32'],'locs':['dep:loc:935']}, {'ids':['EV-33']}, {'ids':['EV-34']}, {'ids':['EV-35']}, {'ids':['EV-36']}, {'ids':['EV-37']}, {'ids':['EV-38'],'locs':['dep:loc:1090']}
],
'opening_es':"""Evendim es la belleza después de la pérdida. No una belleza trágica en sentido teatral, sino algo más incómodo: el lago sigue siendo hermoso, las colinas siguen siendo suaves, las casas de campo siguen en línea de vista con la ciudad blanca, y todo eso no se enteró de que la historia terminó. La lente natural es la elegía pastoril cruzada con la literatura de ruinas: más que Machen, una mezcla de Virgilio tardío, Sebald y el Kostromá de las crónicas rusas —el paisaje como archivo de una civilización ausente—. El máster no asigna autores; esa es una propuesta editorial derivada del tono.

La cuenta temporal es la región. Annúminas fue arrasada en 1409 y Arthedain cayó en 1974; en 3018 son cuarenta generaciones sin ciudad y sin reino. Las ruinas no son excepción: son el tejido normal. El viajero compara manors devorados por el bosque, habitados por montaraces, saqueados hasta los herrajes o extrañamente enteros. La belleza no redime el vacío; lo hace visible.

La firma sensorial debe ser agua, luz y corte: el lago reteniendo claridad después del cielo, la neblina plateada, la hierba afilada que abre la palma, espadañas inmóviles, mármol gris blanco, mosaicos bajo raíces, viento entrando por casas abiertas. El peligro no debería ser constante. Evendim funciona mejor cuando el mundo se aquieta demasiado, no cuando ataca.""",
'opening_en':"""Evendim is beauty after loss. Not tragic beauty in the theatrical sense, but something more uncomfortable: the lake is still beautiful, the hills are still soft, the country houses still stand within sight of the white city, and none of it has understood that history ended. The natural lens is pastoral elegy crossed with ruin literature: rather than Machen, a mixture of late Virgil, Sebald and the Kostroma of Russian chronicles — landscape as the archive of an absent civilisation. The master assigns no authors; that is an editorial proposal derived from the tone.

The temporal reckoning is the region. Annúminas was sacked in 1409 and Arthedain fell in 1974; in 3018 that is forty generations without city or kingdom. Ruins are not the exception: they are the normal fabric. The traveller compares manors devoured by forest, inhabited by Rangers, stripped to the hinges or strangely intact. Beauty does not redeem the emptiness; it makes it visible.

The sensory signature should be water, light and cutting: the lake retaining brightness after the sky, silver mist, sharp grass opening the palm, motionless reeds, grey-white marble, mosaics beneath roots, wind entering open houses. Danger should not be constant. Evendim works best when the world becomes too quiet, not when it attacks.""",
'ambient_intro_es':"""Las tres piezas compartidas forman el clima elemental de Evendim: el lago que retiene luz, el silencio de un lugar que estuvo lleno y la hierba hermosa que corta la mano. Nada de eso ataca; todo modifica el ánimo.""",
'ambient_intro_en':"""The three shared pieces form Evendim’s elemental weather: the lake retaining light, the silence of a place that was once full, and beautiful grass that cuts the hand. None of it attacks; all of it alters the mood.""",
'encounter_intro_es':"""La matriz tiene una base social coherente —poca gente, pastores rurales, hojalateros, montaraces, algún enano solitario— y una fauna lacustre y de colina que encaja muy bien: aves acuáticas, peces, madratines, zorros, ciervos, cabras. Pero también arrastra filas de plantilla que contradicen la escala editorial: el Rey Brujo como posibilidad nocturna real, osos blancos del norte, trolls de nieve y demasiadas clases de ruina genérica en una región donde cada ruina concreta ya está escrita. La lectura siguiente conserva lo configurado en prosa relativa y horaria, sin números.""",
'encounter_intro_en':"""The matrix has a coherent social base — few people, rural herdsmen, tinkers, Rangers, the occasional solitary Dwarf — and lake-and-hill fauna that fits very well: waterfowl, fish, madratines, foxes, deer and goats. But it also drags template rows that contradict the editorial scale: the Witch-king as a real nocturnal possibility, white northern bears, snow-trolls and too many generic ruin types in a region where each important ruin is already written. The reading below preserves what is configured through relative frequency and time-of-day rhythm, without numbers.""",
'groups_es':[
 ('La poca gente del lago',['Common Folk','Rural Men','Tinkers and travellers','Dúnedain','Scouts','Solitary Dwarf']),
 ('Paso armado y sombra del norte',['Armed Patrol','Military Unit','Brigands & Outlaws','Orc Patrol','Common Orcs','The Witch king']),
 ('Las ruinas como encuentro',['Arthedain Site','Eriadorian Site','Edain Ruin','Elven Site','Burial Sites']),
 ('Depredadores y trolls',['Foxes','Madratines','Wolves','Bears','North Bears','Boars','Forest-trolls','Hill-trolls','Cave-trolls','Snow-trolls']),
 ('Ciervos, cabras y vida de pastura',['Deer','Elk','Goats','Sheep','Grazing Animals','Hares','Rabbits','Losrandír','Rats']),
 ('Aves, agua e insectos',['Birds','Waterfowl','Fish','Crows','Owls','Gorcrows','Bats','Hornets','Wild Bees','Dumbledoors','Neekerbreekers']),
 ('Accidente, guarida y fauna indeterminada',['Lair','General Trap','Wild Animals'])
],
'groups_en':[
 ('The few people of the lake',['Common Folk','Rural Men','Tinkers and travellers','Dúnedain','Scouts','Solitary Dwarf']),
 ('Armed passage and the shadow of the north',['Armed Patrol','Military Unit','Brigands & Outlaws','Orc Patrol','Common Orcs','The Witch king']),
 ('Ruins as encounter',['Arthedain Site','Eriadorian Site','Edain Ruin','Elven Site','Burial Sites']),
 ('Predators and trolls',['Foxes','Madratines','Wolves','Bears','North Bears','Boars','Forest-trolls','Hill-trolls','Cave-trolls','Snow-trolls']),
 ('Deer, goats, and pasture life',['Deer','Elk','Goats','Sheep','Grazing Animals','Hares','Rabbits','Losrandír','Rats']),
 ('Birds, water, and insects',['Birds','Waterfowl','Fish','Crows','Owls','Gorcrows','Bats','Hornets','Wild Bees','Dumbledoors','Neekerbreekers']),
 ('Accident, lair, and indeterminate fauna',['Lair','General Trap','Wild Animals'])
],
'contact_sample_names':['Common Folk','Dúnedain','Rural Men','Tinkers and travellers','Armed Patrol','Brigands & Outlaws','Orc Patrol','Solitary Dwarf'],
'diagnosis_es':"""#### Lo que encaja

Encaja con fuerza la estructura comparativa de las casas. Los cuatro estados de los manors —devorado por el bosque, habitado por montaraces, saqueado hasta los herrajes, entero sin explicación— convierten la ruina en una escala, no en una repetición. Annúminas funciona porque es blanca, geométrica y limpiamente incomprensible: una capital que debería estar viva y no lo está. La destilería y la Esquina de Ralt son igual de importantes que los grandes monumentos porque demuestran que la región no está completamente vacía: queda trabajo, fuego y memoria práctica.

También encaja la densidad de ruinas menores si se lee como geografía histórica. Barad Garan, Minas Ongoth, Bodroth, Caras Celairnen, Rond Morvin y Bareketta no deberían competir entre sí: cada uno conserva una función distinta del reino —fortaleza, vista, ciudad lacustre, mercado, control de vado, belleza aristocrática—.

#### Tensiones productivas

La tensión central es que la belleza no murió. Un páramo arrasado sería más fácil; acá el viajero puede disfrutar el lago, dormir bien bajo una torre rota y encontrar un mosaico hermoso, y eso no contradice el desastre sino que lo profundiza. Los montaraces deberían funcionar como custodios de esa tensión: no son población local ni guarnición visible, sino lectores del archivo.

La segunda tensión es social. La matriz trata a gente común, rurales, tinkers y Dúnedain como fondo igualmente disponible. Narrativamente no deberían tener el mismo estatuto: un tinker es compañía visible, un pastor es presencia estacional, un montaraz es una excepción deliberada.

#### Posibles desajustes

El Rey Brujo no debería aparecer como presencia nocturna real. En Evendim puede ser memoria, rumor, miedo heredado o sombra histórica sobre Annúminas, no un encuentro ambulante. Los osos blancos del norte y los trolls de nieve contradicen la ecología y el tono del lago; si aparecen, deben ser excepción de borde o error de herencia. Lo mismo ocurre con los orcos: una patrulla perdida puede contarse, pero no deberían disputar el paisaje a la ausencia.

Hay además un problema de redundancia: la matriz incluye sitios genéricos de Arthedain, Eriador, Edain y Elfos, mientras el inventario de places ya contiene decenas de ruinas específicas. Esas filas genéricas deberían funcionar como hallazgos menores —un mojón, una cista, una entrada de bodega— nunca competir con Annúminas, Bodroth o Bareketta.

#### Material literario no cargado, movido o transformado

La principal pieza no cargada es la oferta vieja de Amon Ethir, el cerro del vigilante. Eso importa porque la región necesita no sólo ruinas contempladas sino lugares desde los que mirar el sistema completo. La capa nueva de ruinas MERP enriquece muchísimo el inventario, pero también aplana la jerarquía si todas se presentan con el mismo peso. Conviene distinguir ruinas capitales —Annúminas, Bodroth, Caras Celairnen, Bareketta— de hitos menores que funcionan como techo, orientación o evidencia del despoblamiento.""",
'diagnosis_en':"""#### What fits

The comparative structure of the houses fits strongly. The four states of the manors — devoured by forest, inhabited by Rangers, stripped to the hinges, intact without explanation — turn ruin into a scale rather than a repetition. Annúminas works because it is white, geometrical and cleanly incomprehensible: a capital that ought to be alive and is not. The distillery and Ralt’s Corner are as important as the great monuments because they prove the region is not entirely empty: work, fire and practical memory remain.

The density of lesser ruins also fits when read as historical geography. Barad Garan, Minas Ongoth, Bodroth, Caras Celairnen, Rond Morvin and Bareketta should not compete with one another: each preserves a different function of the kingdom — fortress, view, lake city, market, ford-control, aristocratic beauty.

#### Productive tensions

The central tension is that beauty did not die. A ravaged moor would be easier; here the traveller can enjoy the lake, sleep well beneath a broken tower and find a beautiful mosaic, and that does not contradict the disaster but deepens it. Rangers should function as custodians of that tension: neither local population nor visible garrison, but readers of the archive.

The second tension is social. The matrix treats common folk, rural people, tinkers and Dúnedain as equally available background. Narratively they should not have the same status: a tinker is visible company, a shepherd is seasonal presence, a Ranger is a deliberate exception.

#### Possible mismatches

The Witch-king should not appear as a real nocturnal presence. In Evendim he can be memory, rumour, inherited fear or historical shadow over Annúminas, not a wandering encounter. Northern white bears and snow-trolls contradict the ecology and tone of the lake; if they appear, they should be edge exceptions or inherited errors. The same applies to orcs: a lost patrol can be narrated, but they should not contest the landscape with absence.

There is also a redundancy problem: the matrix includes generic Arthedain, Eriadorian, Edain and Elven sites while the place inventory already contains dozens of specific ruins. Those generic rows should function as minor finds — a milestone, a cist, a cellar entrance — never competing with Annúminas, Bodroth or Bareketta.

#### Literary material not loaded, moved, or transformed

The main unloaded piece is the old offer of Amon Ethir, the watchman’s hill. That matters because the region needs not only contemplated ruins but places from which the whole system can be viewed. The new layer of MERP ruins greatly enriches the inventory, but it also flattens hierarchy if all are presented with the same weight. Capital ruins — Annúminas, Bodroth, Caras Celairnen, Bareketta — should be distinguished from minor landmarks whose function is shelter, orientation or evidence of depopulation."""
}

if __name__ == '__main__':
    write_region('/tmp/evendim_hills_extract.json', cfg)
