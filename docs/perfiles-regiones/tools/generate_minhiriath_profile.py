import sys
sys.path.insert(0, str((__import__('pathlib').Path(__file__).parent)))
from profile_batch_lib import write_region
from new_batch_place_translations import place_translations_minhiriath

phrase_es = {
'Deforested plain between the Baranduin and the Gwathló, once dense woodland felled by the Númenóreans for their shipyards. Depopulated since the Great Plague, with abandoned villages in the scrub and Dúnedain barrows across the open land.':'Llanura desforestada entre el Brandivino y el Gwathló, antes bosque denso talado por los númenóreanos para sus astilleros. Despoblada desde la Gran Plaga, con aldeas abandonadas entre el matorral y túmulos dúnedain dispersos por el campo abierto.',
'The plain between the two great rivers, once dense woodland that the Númenóreans felled for their shipyards. Abandoned since the Great Plague, with scrub growing back through the ruins of villages and the mounds of Dúnedain graves.':'La llanura entre los dos grandes ríos, antes bosque denso que los númenóreanos talaron para sus astilleros. Abandonada desde la Gran Plaga, con el matorral creciendo de nuevo entre las ruinas de las aldeas y los montículos de las tumbas dúnedain.',
'Birch and bracken on the old field-systems, bramble over the village foundations. The land is slowly making its own decisions about what comes next, with no one watching closely enough to object.':'Abedul y helecho sobre los viejos sistemas de campos, zarza sobre los cimientos de las aldeas. La tierra está decidiendo despacio qué viene después, sin nadie que la mire lo bastante de cerca para objetar.',
'Flat, broad and waterlogged in the wet seasons, when the Gwathló and Baranduin both push their floodplains outward. In summer it dries to a country of pale grass and old earthworks.':'Plana, amplia y anegada en las estaciones húmedas, cuando el Gwathló y el Brandivino empujan sus llanuras de inundación hacia afuera. En verano se seca hasta volverse un país de hierba pálida y viejos terraplenes.',
"Atlantic weather from the west meets nothing to stop it on this plain. Rain arrives in long grey curtains; the winters are damp rather than severe, which doesn't mean they're easy.":'El clima atlántico del oeste no encuentra nada que lo detenga en esta llanura. La lluvia llega en largas cortinas grises; los inviernos son húmedos más que severos, lo que no significa que sean fáciles.',
'Wandering Gwathuirim tribes and the occasional Dúnedain Ranger who comes through quickly and tells no one why. No permanent settlements; the last ones died with the Great Plague.':'Tribus gwathuirim errantes y algún ocasional montaraz dúnadan que pasa rápido y no le dice a nadie por qué. Sin asentamientos permanentes; los últimos murieron con la Gran Plaga.',
'Coastal marshland where the Baranduin and Gwathló combine their flood-plains before meeting the sea. Shifting sandbars, tidal fords only the Gwathuirim can read, and the smell of estuary mud at every tide.':'Marisma costera donde el Brandivino y el Gwathló juntan sus llanuras de inundación antes de encontrarse con el mar. Bancos de arena movedizos, vados de marea que sólo saben leer los gwathuirim y olor a barro de estuario en cada marea.',
'A mixed land more than a wood: fertile lowland plains and pasture broken by ragged copses of oak and birch, the thinned remnant of older forest.':'Más una tierra mixta que un bosque: llanuras bajas fértiles y pastura cortadas por bosquecillos irregulares de roble y abedul, resto raleado del bosque antiguo.',
'Harsh winds scour the uplands while the river-vales lie green and tilled, dotted with the heath and bracken reclaiming abandoned ground.':'Vientos duros azotan las alturas mientras los valles fluviales quedan verdes y labrados, salpicados por el brezo y el helecho que recuperan la tierra abandonada.',
'Low chalk-and-turf downs rolling to the horizon, dotted with ancient barrows and crowned here and there by weathered stone.':'Quebradas bajas de caliza y césped rodando hasta el horizonte, sembradas de túmulos antiguos y coronadas aquí y allá por piedra erosionada.',
'Open, windswept, and brooding over the old graves.':'Abiertas, batidas por el viento y cerniéndose sobre las tumbas viejas.',
'Wide degraded lowlands of heath and rough pasture, the felled and half-empty plain where great forest once stood, rolling flat toward the sea.':'Amplias tierras bajas degradadas de brezal y pastura ruda: la llanura talada y medio vacía donde antes hubo un gran bosque, rodando plana hacia el mar.',
'A weathered stretch of the Great North Road, once proud and now patched and rutted, its milestones toppled; still used by merchant caravans that move in numbers, wary of the empty leagues between towns.':'Un tramo erosionado del Gran Camino del Norte, antes orgulloso y ahora remendado y surcado de rodadas, con los mojones caídos; todavía lo usan caravanas de mercaderes que se mueven en número, recelosas de las leguas vacías entre pueblos.',
'A faint field-path through heath and old pasture, easy to lose where the bracken has swallowed it, threading between grass-grown barrows.':'Un sendero de campo tenue a través de brezal y pastura vieja, fácil de perder donde el helecho se lo tragó, serpenteando entre túmulos cubiertos de hierba.'
}

cfg = {
'slug':'minhiriath','region_id':16,'title_es':'Minhiriath — la pradera de la deuda',
'phrase_es':phrase_es,
'place_translations':place_translations_minhiriath,
'aspect_es':"""Cardolan, la Tierra de las Colinas Rojas, es el reino sucesor meridional de Arnor entre el Brandivino y el Gwathló–Mitheithel: una tierra batida por el viento, de llanuras sin árboles, downs rojos, cuencas fluviales pantanosas y colinas de túmulos, cuyo quebrado reino dúnadan nunca se recuperó del todo de la guerra, la lucha civil y la peste.""",
'aspect_en':"""Cardolan, the Land of Red Hills, is the southern successor-kingdom of Arnor between the Baranduin and the Gwathló–Mitheithel, a windswept land of treeless plains, red downs, marshy river basins and the barrow‑haunted hills whose shattered Dúnedain realm never fully recovered from war, civil strife and plague.""",
'land_fact_es':"""La ficha factual cargada pertenece a Cardolan entera, no sólo a Minhiriath. Para esta mitad sudoccidental importan sobre todo la pradera desforestada, las bocas del Gwathló, la costa de tocones, el brezal y las ciudades fluviales muertas o menguadas. Las colinas rojas, Tharbad y las Quebradas de los Túmulos pertenecen al mismo reino histórico, pero no deben absorber el perfil específico de Minhiriath.""",
'land_fact_en':"""The factual record loaded here belongs to Cardolan as a whole, not only to Minhiriath. For this south-western half what matters most is the deforested prairie, the mouths of the Gwathló, the stump coast, the heath and the dead or diminished river cities. The red hills, Tharbad and the Barrow-downs belong to the same historical kingdom, but they must not absorb Minhiriath’s specific profile.""",
'entry_ids':['MH-00'],
'ambient_ids':['MN-A1','MN-A2','MN-A3'],
'place_entries':[
 {'ids':['MH-01']}, {'ids':['MH-02'],'locs':['dep:loc:488']}, {'ids':['MH-03']}, {'ids':['MH-04']}, {'ids':['MH-05']}, {'ids':['MH-06']},
 {'ids':['MH-7'],'locs':['dep:loc:441']}, {'ids':['MH-8'],'locs':['dep:loc:446']}, {'ids':['MH-9'],'locs':['dep:loc:454']},
 {'ids':['MH-10'],'locs':['dep:loc:478']}, {'ids':['MH-11'],'locs':['dep:loc:504']}, {'ids':['MH-12'],'locs':['dep:loc:521']},
 {'ids':['MH-13'],'locs':['dep:loc:529']}, {'ids':['MH-14'],'locs':['dep:loc:564']}, {'ids':['MH-15'],'locs':['dep:loc:600']},
 {'ids':['MH-16'],'locs':['dep:loc:609']}, {'ids':['MH-17'],'locs':['dep:loc:913']}, {'ids':['MH-18'],'title_es':'El pueblo de Linnuis','title_en':'The village of Linnuis'},
 {'ids':['MH-19'],'locs':['dep:loc:954']}, {'ids':['MH-20'],'locs':['dep:loc:955']}, {'ids':['MH-21'],'title_es':'El pueblo de Carathel','title_en':'The village of Carathel'},
 {'ids':['MH-22'],'locs':['dep:loc:960']}, {'ids':['MH-23'],'locs':['dep:loc:962']}, {'ids':['MH-24'],'locs':['dep:loc:963']},
 {'ids':['MH-25'],'title_es':'El pueblo sin nombre propio','title_en':'The village without a name of its own'}, {'ids':['MH-26'],'locs':['dep:loc:1085']}, {'ids':['MH-27'],'title_es':'La aldea del camino','title_en':'The village by the road'},
 {'ids':[],'locs':['dep:loc:533'],'title_es':'Talsir, según la ficha de location','title_en':'Talsir, as the location record'}
],
'opening_es':"""Minhiriath es una herida ecológica antes que una ruina política. Cardolan terminó como reino en 1409 y se vació del todo con la Gran Plaga de 1636, pero esta tierra ya estaba rota desde mucho antes: los númenóreanos talaron el bosque entero para construir barcos, el suelo se lavó, el río bajó cargado de limo y el bosque no volvió nunca. La región no debería escribirse como simple abandono medieval. Es una factura de cinco mil años que sigue pagándose.

La lente editorial propuesta es la de un Hardy desforestado y casi beckettiano: un horizonte repetido, una tierra que no ofrece referencias, pueblos que persisten por obstinación y restos de infraestructura demasiado grandes para la población actual. No es el páramo humano de Rhudaur ni la hospitalidad del sur de Arthedain. Es una pradera degradada donde la geometría de un imperio —calzadas rectas, muelles, ciudades— sobrevive como evidencia de una extracción terminada.

El máster insiste en que el paisaje dominante de Cardolan es pradera ondulada sin árboles. En Minhiriath eso se vuelve más severo: brezal sobre arena, tocones negros en hileras, caminos que se pierden, pozos de agua negra, costa baja, marisma, bancos de barro. Sin embargo no está absolutamente vacía. Hay tres o cuatro aldeas, un puerto de trabajo, clanes ocupando fortalezas, familias en la parte alta de un pueblo medio inundado, tribus eriadoranas viviendo sobre ciudades muertas. El contraste correcto no es vida/muerte sino escala: restos de veinte pueblos para una población que ya no necesita ciudades.

La firma sensorial es viento, brezo, agua negra, limo, pescado, brea, sal, musgo, cimientos bajo la hierba y ausencia de leña. Las historias naturales son navegación por una línea recta de calzada, cálculo de distancia sin referencias, hospitalidad pobre pero real, ruina habitada a medias y la pregunta incómoda de qué significa heredar una tierra rota antes de nacer.""",
'opening_en':"""Minhiriath is an ecological wound before it is a political ruin. Cardolan ended as a kingdom in 1409 and emptied completely with the Great Plague of 1636, but this land had been broken long before: the Númenóreans felled the whole forest to build ships, the soil washed away, the river came down loaded with silt and the forest never returned. The region should not be written as simple medieval abandonment. It is a five-thousand-year bill still being paid.

The proposed editorial lens is a deforested and almost Beckettian Hardy: repeated horizon, a land offering no landmarks, villages persisting through obstinacy, and pieces of infrastructure too large for the present population. It is neither Rhudaur’s human moor nor South Arthedain’s hospitality. It is degraded prairie where the geometry of empire — straight causeways, quays, cities — survives as evidence of a completed extraction.

The master insists that Cardolan’s dominant landscape is rolling treeless prairie. In Minhiriath that becomes harsher: heath over sand, black stumps in rows, paths that vanish, pools of black water, low coast, marsh and mudbanks. Yet it is not absolutely empty. There are three or four villages, one working port, clans occupying fortresses, families in the upper part of a half-drowned town, Eriadorian tribes living on top of dead cities. The right contrast is not life/death but scale: the remains of twenty towns for a population that no longer needs cities.

The sensory signature is wind, heather, black water, silt, fish, tar, salt, moss, foundations beneath grass and the absence of firewood. Its natural stories are navigation along a straight causeway, distance calculated without references, poor but real hospitality, half-inhabited ruins and the uncomfortable question of what it means to inherit land broken before one was born.""",
'ambient_intro_es':"""Las tres piezas compartidas son el fondo de Cardolan entero: la monotonía del pasto sin árboles, la memoria numérica de los veinte pueblos y la falta de una identidad política que la gente actual reconozca como propia. En Minhiriath se vuelven más extremas porque la herida forestal es más antigua que el reino.""",
'ambient_intro_en':"""The three shared pieces are the ground of all Cardolan: the monotony of treeless pasture, the numerical memory of the twenty towns and the absence of a political identity the present people recognise as their own. In Minhiriath they become more extreme because the forest wound is older than the kingdom.""",
'encounter_intro_es':"""La matriz tiene una firma correcta de pradera y humedal —pastos de ovejas, aves de agua, avetoros, mastines, luces de ciénaga, tribus— pero también varias filas sospechosas: Dúnedain demasiado ordinarios, una multiplicación redundante de lobos, leones y leones moteados, cocodrilos en clima equivocado y gente de Tharbad sin que Tharbad esté cargada como lugar regional. Las luces de cadáver y los no-muertos pueden ser poderosos aquí, pero deben pertenecer a ciénaga y túmulo, no convertir la pradera entera en horror genérico. La lectura siguiente conserva lo configurado usando frecuencia relativa y ritmo horario, sin números. Casi todas las entidades pueden aparecer como rastro, humo, huellas, figura lejana, actividad observada o contacto directo; esas formas no se repiten salvo cuando cambian el sentido del encuentro.""",
'encounter_intro_en':"""The matrix has a correct prairie-and-wetland signature — sheep pastures, waterfowl, bitterns, mastiffs, marsh lights, tribes — but also several suspicious rows: Dúnedain made too ordinary, redundant multiplication of wolves, lions and spotted lions, crocodiles in the wrong climate and Tharbad people without Tharbad being loaded as a regional place. Corpse candles and undead can be powerful here, but they must belong to marsh and barrow rather than turning the whole prairie into generic horror. The reading below preserves what is configured through relative frequency and time-of-day rhythm, without numbers. Almost every entity may appear as track, smoke, footprints, distant figure, observed activity or direct contact; those forms are not repeated unless they change the meaning of the encounter.""",
'groups_es':[
 ('La economía residual de la pradera',['Sheep Pastures','Sheep Hounds','Marsh Ponies','Grazing Animals','Merchants','Travellers']),
 ('Los pueblos que no son reino',['Saralainn','Tharbad people','Tribesmen','Common Folk','Common Men','Dúnedain','Dunlendings','Woses']),
 ('Paso, autoridad y borde sin ley',['Armed Patrol','Military Unit','Nobles & Leaders','Spies','Thieves & Smugglers','Brigands & Outlaws','Pirates','Sailors','Solitary Dwarf','Southerners']),
 ('La ciénaga que miente de noche',['Corpse Candles','Undead','Marsh Mastiffs','Bitterns','Waterfowl','Kingfishers','Fish','Crocodiles']),
 ('Depredadores de brezal y llanura',['Red Wolves','Wolves','Grey Wolves','Spotted Lions','Lions','Glutani','Foxes','Bears','Boars','Fen Boars','Snakes']),
 ('Presas, ganado y animales de tierra pobre',['Deer','Fiara','Elk','Goats','Sheep','Rabbits','Hares','Wild Animals','Land Tortoises','Cunara']),
 ('Aves, insectos y vida menor',['Birds','Crows','Hornets','Cliff Hornets','Wild Bees','Squirrels','Rats','Owls','Bats']),
 ('Accidente y clima',['Natural Hazards','Severe Weather'])
],
'groups_en':[
 ('The residual economy of the prairie',['Sheep Pastures','Sheep Hounds','Marsh Ponies','Grazing Animals','Merchants','Travellers']),
 ('Peoples who are not a kingdom',['Saralainn','Tharbad people','Tribesmen','Common Folk','Common Men','Dúnedain','Dunlendings','Woses']),
 ('Passage, authority, and the lawless edge',['Armed Patrol','Military Unit','Nobles & Leaders','Spies','Thieves & Smugglers','Brigands & Outlaws','Pirates','Sailors','Solitary Dwarf','Southerners']),
 ('The marsh that lies at night',['Corpse Candles','Undead','Marsh Mastiffs','Bitterns','Waterfowl','Kingfishers','Fish','Crocodiles']),
 ('Predators of heath and plain',['Red Wolves','Wolves','Grey Wolves','Spotted Lions','Lions','Glutani','Foxes','Bears','Boars','Fen Boars','Snakes']),
 ('Prey, livestock, and creatures of poor land',['Deer','Fiara','Elk','Goats','Sheep','Rabbits','Hares','Wild Animals','Land Tortoises','Cunara']),
 ('Birds, insects, and small life',['Birds','Crows','Hornets','Cliff Hornets','Wild Bees','Squirrels','Rats','Owls','Bats']),
 ('Accident and weather',['Natural Hazards','Severe Weather'])
],
'contact_sample_names':['Saralainn','Tharbad people','Tribesmen','Common Folk','Common Men','Dúnedain','Merchants','Travellers','Brigands & Outlaws','Pirates','Sailors'],
'diagnosis_es':"""#### Lo que encaja

Encaja con enorme fuerza la cadena causal paisaje–historia. Tocones en hileras, puerto cegado por su propio limo, calzada recta abandonada, brezal de suelo pobre, aldeas minúsculas y ciudades vacías no son motivos separados: son consecuencias de la misma extracción. El puerto que se cegó es probablemente la mejor pieza editorial de la región porque convierte una catástrofe ambiental en objeto visible y táctil.

También encaja la escala de supervivencia. Balost ocupado por un clan, Gwahilmoth reducido a menos de un centenar, Cuncan construido sobre Cithiel y las aldeas sin historia escrita son exactamente el tipo de vida que corresponde a Minhiriath: no restauración, no prosperidad, sino permanencia a escala menor. La falta de autoimagen política —la gente no se considera cardolandesa— diferencia esta región de Arthedain y hace que los montaraces parezcan aún más foráneos.

#### Tensiones productivas

La tensión central es entre vacío y presencia. Las rotaciones dicen que no hay asentamientos permanentes y que los últimos murieron con la Plaga, pero la nueva capa de places carga aldeas, un puerto y pueblos medio habitados. No conviene resolverla eligiendo una sola versión: hay que afinarla. Quizá la rotación significa que no hay asentamientos dúnedain continuos; las comunidades actuales son posteriores, reducidas, tribales o precarias. Esa aclaración salvaría ambas capas.

La otra tensión es la memoria sin nombre. Forondir perdió el nombre, Amrelor conserva sólo una mala fama, Cuncan vive sobre una ciudad cuyo nombre antiguo sigue existiendo en los registros. Minhiriath no necesita espectáculo: su uncanny es epistémico. La tierra contiene más historia de la que sus habitantes pueden narrar.

#### Posibles desajustes

El mayor desajuste es zoológico. Los cocodrilos no tienen sentido climático ni editorial en Minhiriath. La triplicación de lobos —`Wolves`, `Grey Wolves`, `Red Wolves`— debería reducirse o diferenciarse con precisión; igual ocurre con `Lions` y `Spotted Lions`. La frecuencia de los **corpse candles** es alta, pero narrativamente puede funcionar si se reserva a marisma y agua de noche; si aparecen en la pradera general, compiten con el melancólico realismo de la región.

`Tharbad people` es una fila conceptualmente útil pero incompleta: la gente de Tharbad importa porque Tharbad dominó la historia del Gwathló, pero la ciudad propiamente pertenece al paquete de Mindornath/Tharbad y no aparece como lugar propio de este perfil. Hay que tratar esos encuentros como tráfico, refugiados o memoria fluvial, no como si el viajero estuviera entrando en la ciudad. Los Dúnedain deberían ser escasos y con propósito específico; no deberían compartir nivel de fondo con la población local.

La geografía nueva también deja costuras de cobertura. **Talsir** existe como ficha `dep:loc` pero no tiene lugar authored propio dentro de la capa `MH-`; queda como ruina fluvial huérfana salvo que se le escriba una ficha. A la inversa, Linnuis, Carathel, el pueblo sin nombre propio y la aldea del camino tienen places nuevos anclados a locations cuyas fichas `dep:loc` no llegaron al inventario. Esa asimetría conviene resolverla antes de considerar completo el paquete.

#### Material literario no cargado, movido o transformado

El contexto general del paquete Cardolan/Minhiriath no está cargado como registro propio. La capa nueva `MH-7`–`MH-27` agregó una geografía completa de ruinas y supervivencia que el máster todavía no tenía, pero al hacerlo reveló una contradicción con las rotaciones demasiado absolutas. Además, Tyrn Gorthad queda correctamente fuera porque ya está escrita como `BD-`; no debe duplicarse aquí aunque los túmulos aparezcan en la matriz.""",
'diagnosis_en':"""#### What fits

The causal chain of landscape and history fits very strongly. Stumps in rows, a harbour choked by its own silt, an abandoned straight causeway, poor-soil heath, tiny villages and empty cities are not separate motifs: they are consequences of the same extraction. The silted harbour is probably the region’s best editorial piece because it turns environmental catastrophe into a visible, tactile object.

The scale of survival also fits. Balost occupied by a clan, Gwahilmoth reduced to fewer than a hundred people, Cuncan built over Cithiel and the villages without written history are exactly the kind of life appropriate to Minhiriath: not restoration, not prosperity, but persistence at a smaller scale. The lack of political self-image — the people do not consider themselves Cardolanic — distinguishes this region from Arthedain and makes Rangers seem even more foreign.

#### Productive tensions

The central tension is between emptiness and presence. The rotations say there are no permanent settlements and that the last ones died with the Plague, but the new layer of places loads villages, a port and half-inhabited towns. This should not be solved by choosing only one version: it must be refined. Perhaps the rotation means there are no continuous Dúnedain settlements; present communities are later, reduced, tribal or precarious. That clarification would save both layers.

The other tension is memory without names. Forondir lost its name, Amrelor keeps only a bad reputation, Cuncan lives over a city whose old name survives in records. Minhiriath does not need spectacle: its uncanniness is epistemic. The land contains more history than its inhabitants can narrate.

#### Possible mismatches

The greatest mismatch is zoological. Crocodiles make neither climatic nor editorial sense in Minhiriath. The triplication of wolves — `Wolves`, `Grey Wolves`, `Red Wolves` — should be reduced or precisely differentiated; the same applies to `Lions` and `Spotted Lions`. The frequency of **corpse candles** is high, but narratively it can work if reserved for marsh and water at night; if they appear across the general prairie, they compete with the region’s melancholy realism.

`Tharbad people` is a conceptually useful but incomplete row: Tharbad’s people matter because Tharbad dominated the history of the Gwathló, but the city itself belongs to the Mindornath/Tharbad package and does not appear as a place in this profile. Those encounters should be treated as traffic, refugees or river-memory, not as though the traveller were entering the city. Dúnedain should be scarce and purpose-specific; they should not share background level with the local population.

The new geography also leaves coverage seams. **Talsir** exists as a `dep:loc` record but has no authored place of its own within the `MH-` layer; it remains an orphaned river ruin unless a proper record is written for it. Conversely, Linnuis, Carathel, the village without a name of its own and the village by the road have new places anchored to locations whose `dep:loc` records did not reach the inventory. That asymmetry should be resolved before the package is considered complete.

#### Literary material not loaded, moved, or transformed

The general Cardolan/Minhiriath package context is not loaded as a record of its own. The new layer `MH-7`–`MH-27` added a complete geography of ruin and survival that the master did not yet have, but in doing so exposed a contradiction with the overly absolute rotations. Tyrn Gorthad is correctly absent because it has already been written as `BD-`; it must not be duplicated here even though barrows appear in the matrix."""
}

if __name__ == '__main__':
    write_region('/tmp/minhiriath_extract.json', cfg)
