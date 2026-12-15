import sys
sys.path.insert(0, str((__import__('pathlib').Path(__file__).parent)))
from profile_batch_lib import write_region
from new_batch_place_translations import place_translations_south_arthedain

phrase_es = {
'The most gentle and inhabited part of Arthedain, with rolling hills, green hedgerows and the Shire of the Hobbits to the south. The Brandywine to the east and the Great East Road connect this fertile land to the wider world.':'La parte más amable y habitada de Arthedain, con colinas onduladas, setos verdes y la Comarca de los hobbits al sur. El Brandivino al este y el Gran Camino del Este conectan esta tierra fértil con el mundo exterior.',
'Rolling hills and green hedgerows, the most ordered and comfortable part of what remains of Arthedain. The Shire begins at the Brandywine and the Hobbits have kept their portion tidy in ways the wider world has not.':'Colinas onduladas y setos verdes: la parte más ordenada y cómoda de lo que queda de Arthedain. La Comarca empieza en el Brandivino y los hobbits han mantenido su porción cuidada de un modo que el mundo exterior no supo mantener.',
'The vegetation here is the domesticated version of what Eriador once was: hedgerow elms, pasture grasses, kitchen gardens. The wildness has been gardened out of the south, which is either comforting or melancholy depending on who you are.':'La vegetación de acá es la versión domesticada de lo que Eriador fue alguna vez: olmos de seto, hierbas de pastura, huertas. Lo salvaje fue jardinado fuera del sur, y eso resulta reconfortante o melancólico según quién seas.',
"The Brandywine forms the Shire's eastern edge and the Great East Road divides the land cleanly — north toward Bree, south toward nothing much. The crossroads make this the most travelled part of the north.":'El Brandivino forma el borde oriental de la Comarca y el Gran Camino del Este divide la tierra con limpieza —al norte hacia Bree, al sur hacia no mucho—. El cruce convierte esta zona en la parte más transitada del norte.',
'Milder than northern Arthedain, wet enough for good grass and cold enough to keep the summers honest. Snow rarely lasts more than a week on the low ground.':'Más suave que el norte de Arthedain, lo bastante húmedo para buena hierba y lo bastante frío para que los veranos sean honestos. La nieve rara vez dura más de una semana en el llano.',
'Hobbits in the Shire and Dúnedain passing through; both groups have learned to be invisible in their own ways, for entirely different reasons.':'Hobbits en la Comarca y Dúnedain de paso; ambos grupos aprendieron a ser invisibles a su manera, por razones completamente distintas.',
'Oak and ash in the sheltered vales, coppice-managed by generations of smallholders, hazel and holly along the wood-edges.':'Roble y fresno en los valles abrigados, cortados en monte bajo por generaciones de pequeños propietarios; avellano y acebo en los bordes del bosque.',
'The trees here are worked, not wild — timber and firewood for the barns of the heartland.':'Los árboles de acá están trabajados, no son salvajes: madera y leña para los graneros del corazón de la región.',
'In the deeper coverts the wood thickens into old broadleaf, green shade over leaf-mould.':'En las partes más espesas el bosque se cierra en frondosa vieja, sombra verde sobre mantillo.',
'Rain settles through the oak and ash; the rides run wet and the leaf-mould is dark and heavy.':'La lluvia se instala entre robles y fresnos; las trochas corren mojadas y el mantillo queda oscuro y pesado.',
'The coppice-smoke of the smallholders hangs low under the eaves.':'El humo de los cortes de monte bajo de los pequeños propietarios queda bajo bajo el alero del bosque.',
'The White Downs roll south in long pale swells of chalk and turf, rich and settled.':'Las Quebradas Blancas ruedan hacia el sur en largas ondas pálidas de caliza y césped, ricas y pobladas.',
'Sheep-cropped slopes between hedged fields, mill-ponds bright in the folds, waymarks and stone walls along every ridge.':'Laderas comidas por ovejas entre campos cercados, represas de molino brillando en los pliegues, hitos y muros de piedra a lo largo de cada loma.',
'The busiest land in all Arthedain.':'La tierra más ocupada de toda Arthedain.',
'The White Downs stand pale under frost, the turf stiff and the mill-ponds skinned with ice.':'Las Quebradas Blancas quedan pálidas bajo la escarcha, el césped tieso y las represas de molino cubiertas por una película de hielo.',
'From the ridges the smoke of every farmstead stands straight in the still air.':'Desde las lomas, el humo de cada granja sube recto en el aire quieto.',
'Rushy bottoms and sedge-flats along the streams that feed the Baranduin — wet ground claimed from the field and left to the heron and the snipe.':'Fondos juncosos y planicies de ciperáceas a lo largo de los arroyos que alimentan el Brandivino: tierra húmeda retirada del cultivo y entregada a la garza y la becacina.',
'Mill-leats run straight and dark between the reeds.':'Los caces de molino corren rectos y oscuros entre los juncos.',
'In the wet years the flats go under and the mills stand idle.':'En los años húmedos las planicies quedan bajo el agua y los molinos se detienen.',
'A busy farm-road of the heartland, wheel-rutted and hedge-lined, running between market villages that are never more than an hour apart.':'Un camino rural concurrido del corazón de la región, marcado por ruedas y bordeado de setos, uniendo aldeas de mercado que nunca están a más de una hora una de otra.',
'Drove-lanes join it from the sheep-walks; on market days the carts of wool and grain keep it loud.':'Los caminos de trashumancia bajan a él desde los pastos; los días de mercado, los carros de lana y grano lo mantienen ruidoso.',
'A field-path over stiles and through gaps in the hedge, worn by farmhands and wandering folk.':'Un sendero de campo que cruza escaleras de paso y aberturas en el seto, gastado por peones y caminantes.',
'Cottages and byres show beyond every rise, and a chimney is never far off.':'Cabañas y establos aparecen detrás de cada lomada, y una chimenea nunca está lejos.',
'Blackberries thicken the hedges in season.':'Las zarzamoras espesan los setos en temporada.',
'The safest walking in the north-kingdom.':'El caminar más seguro del reino del norte.',
'Frost holds the ruts hard underfoot; the stiles are white-rimmed and the breath smokes.':'La escarcha mantiene duras las rodadas bajo los pies; las escaleras de paso tienen bordes blancos y el aliento humea.',
'The downs go pale and silent under a low sun.':'Las quebradas quedan pálidas y silenciosas bajo un sol bajo.',
'Rain sits soft on the heartland; the field-paths run with brown water, the hedges drip, and every farm chimney smokes into the wet.':'La lluvia se posa suave sobre el corazón de la región; los senderos de campo corren con agua parda, los setos gotean y cada chimenea de granja humea dentro de la humedad.'
}

cfg = {
'slug':'south-arthedain','region_id':15,'title_es':'Sur de Arthedain — lo que rodea a la Comarca',
'phrase_es':phrase_es,
'place_translations':place_translations_south_arthedain,
'aspect_es':"""Arthedain es el reino septentrional de los Dúnedain en Eriador, acunado entre las Montañas Azules y las Montañas Nubladas y limitado por los ríos Lhûn y Baranduin: un reino fresco y escasamente poblado de colinas rocosas, downs, ciénagas y la Comarca, gobernado desde Fornost como el último reino númenóreano del Norte en la T.E. 1640.""",
'aspect_en':"""Arthedain is the northern Dúnedain kingdom in Eriador, cradled between the Blue Mountains and the Misty Mountains and bounded by the rivers Lhûn and Baranduin, a cool, sparsely populated realm of rocky hills, downs, marshes, and the Shire, ruled from Fornost as the last Númenórean realm in the North in T.A. 1640.""",
'land_fact_es':"""La ficha factual cargada pertenece a Arthedain entera, no al sur solamente. Lo verdaderamente regional está en las rotaciones y en las fichas: la parte más habitada, ordenada y fértil del reino, abrazando la Comarca sin ser la Comarca. Fornost, Evendim, el norte y las marcas lejanas importan como horizonte político; el sur se entiende mejor como paisaje doméstico, jurisdicción heredada y escudo invisible de la Comarca.""",
'land_fact_en':"""The factual record loaded here belongs to Arthedain as a whole, not to the south alone. What is truly regional is in the rotations and the place records: the most inhabited, ordered and fertile part of the kingdom, embracing the Shire without being the Shire. Fornost, Evendim, the north and the far marches matter as political horizon; the south is better understood as domestic landscape, inherited jurisdiction and the Shire’s invisible shield.""",
'entry_ids':['SA-00'],
'ambient_ids':['SA-A1','SA-A2','SA-A3'],
'place_entries':[
 {'ids':['SA-01']}, {'ids':['SA-02'],'locs':['dep:loc:907']},
 {'ids':['SA-04'],'locs':['dep:loc:896']}, {'ids':['SA-05'],'locs':['dep:loc:458']},
 {'ids':['SA-06'],'locs':['dep:loc:897']}, {'ids':['SA-07']},
 {'ids':['SA-08'],'locs':['dep:loc:439']},
 {'ids':['SA-09','SA-13'],'locs':['dep:loc:639'],'title_es':'Iach Sarn · el vado del sur y la aldea mixta','title_en':'Iach Sarn · the southern ford and the mixed village'},
 {'ids':['SA-10'],'locs':['dep:loc:900']}, {'ids':['SA-11'],'locs':['dep:loc:555']},
 {'ids':['SA-12','SA-18'],'locs':['dep:loc:499','dep:loc:1086'],'title_es':'El Castillo Silencioso','title_en':'The Silent Castle'},
 {'ids':['SA-14']}, {'ids':['SA-15'],'locs':['dep:loc:459']}, {'ids':['SA-16'],'locs':['dep:loc:540']},
 {'ids':['SA-17'],'title_es':'El pueblo de Aran Nov','title_en':'The village of Aran Nov'},
 {'ids':['SA-19'],'locs':['dep:loc:1087']}, {'ids':['SA-20'],'locs':['dep:loc:1088']}, {'ids':['SA-21'],'locs':['dep:loc:957']}
],
'opening_es':"""El sur de Arthedain es la excepción de Eriador: la única región que está bien. No se vació, no la quemaron, no la están invadiendo. Su peor problema cotidiano es una disputa de lindes. La lente editorial propuesta es rural y doméstica —Gaskell o Trollope en versión más silenciosa, con el verde trabajado de los Cotswolds— pero el punto no es la dulzura: es la continuidad. Aquí lo salvaje de Eriador fue jardinado, no destruido; quedó convertido en setos, pastos, huertas, molinos, cuerdas, puentes y caminos.

Lo que abraza sin serlo es la Comarca. En 1601 Argeleb cedió la tierra a los hobbits y pidió tres cosas: reconocer su señorío, mantener puentes y caminos, ayudar a sus mensajeros. El reino terminó en 1974 y los hobbits siguieron cumpliendo. Ese gesto —mantener infraestructura para un rey que no existe— es el centro moral de la región. No es nostalgia declamada: es mortero fresco, piedra pintada de blanco, cancelas colgadas, material apilado para la próxima reparación.

También es el escudo. La Introducción dice que los hobbits viven en paz porque los Montaraces guardan sus fronteras sin que ellos lo sepan. En el sur de Arthedain esa frase puede verse trabajar: hombres callados en posadas, gente que no bebe, gente que sale de a uno, lugares desde los cuales se vigila el camino. Y los hobbits los llaman vagabundos. La ironía no debería subrayarse demasiado; funciona mejor como una condición del aire.

La firma sensorial es de tierra buena: cáñamo enriado, pan, queso, humo de leña, hierba mojada, moras en setos, piedra caliza, agua de molino, cuero y asta en los mercados del norte. Las historias naturales son de escala humana: reparar un puente, comprar un paño, preguntar por un bosque que tiene mala fama, entender que alguien está trabajando sin que nadie se lo haya pedido.""",
'opening_en':"""South Arthedain is the exception of Eriador: the one region that is well. It was not emptied, burned or invaded. Its worst everyday problem is a boundary dispute. The proposed editorial lens is rural and domestic — a quieter Gaskell or Trollope, with the worked green of the Cotswolds — but the point is not sweetness: it is continuity. Here the wildness of Eriador was gardened rather than destroyed; it became hedges, pasture, kitchen gardens, mills, ropes, bridges and roads.

What it embraces without being is the Shire. In 1601 Argeleb granted this land to the hobbits and asked three things: that they acknowledge his lordship, maintain the bridges and roads, and aid his messengers. The kingdom ended in 1974 and the hobbits went on honouring it. That gesture — maintaining infrastructure for a king who no longer exists — is the moral centre of the region. It is not declaimed nostalgia: it is fresh mortar, milestones painted white, gates properly hung and stone stacked for the next repair.

It is also the shield. The Introduction says the hobbits live in peace because the Rangers guard their borders without their knowing it. In South Arthedain that sentence can be seen at work: quiet men in inns, people who do not drink, people who leave one at a time, places from which the road is watched. And the hobbits call them vagabonds. The irony should not be underlined too heavily; it works better as a condition of the air.

The sensory signature is good land: retted hemp, bread, cheese, woodsmoke, wet grass, blackberries in hedges, limestone, mill-water, leather and antler in the northern markets. Its natural stories are human in scale: repairing a bridge, buying cloth, asking about a wood with a bad name, understanding that somebody is working although nobody asked them to.""",
'ambient_intro_es':"""Los tres ambientes son la gramática cotidiana del sur: setos que convierten los campos en pasillos, una escala social sin prisa y una convivencia hobbit-humana que nadie considera notable. Todo lo demás de la región depende de esas tres reglas.""",
'ambient_intro_en':"""The three ambient pieces are the everyday grammar of the south: hedges turning fields into corridors, a social scale without hurry, and hobbit-human coexistence nobody considers remarkable. Everything else in the region depends on those three rules.""",
'encounter_intro_es':"""La matriz empieza correctamente por la riqueza visible —campos de grano, pastos de ovejas— pero después nivela casi todo en un fondo uniforme: gente de Bree, hombres comunes, Dúnedain, ruinas y mastines comparten una presencia que debería diferir por escala y función. También incluye filas difíciles de reconciliar con la única región sana del norte: trolls, orcos, easterlings, dunlendinos y espías. La lectura siguiente conserva lo configurado en frecuencia relativa y ritmo horario, sin números. Casi todas las entidades pueden aparecer como rastro, humo, huellas, figura lejana, actividad observada o contacto directo; esas formas no se repiten salvo cuando cambian el sentido del encuentro.""",
'encounter_intro_en':"""The matrix correctly begins with visible wealth — grain fields and sheep pastures — but then flattens almost everything into a uniform background: Bree-landers, common Men, Dúnedain, ruins and mastiffs share a presence that ought to differ by scale and function. It also includes rows difficult to reconcile with the one healthy region of the north: trolls, orcs, Easterlings, Dunlendings and spies. The reading below preserves what is configured in relative frequency and time-of-day rhythm, without numbers. Almost every entity may appear as track, smoke, footprints, distant figure, observed activity or direct contact; those forms are not repeated unless they change the meaning of the encounter.""",
'groups_es':[
 ('La riqueza visible de la tierra',['Grain Fields','Sheep Pastures','Mines & Diggings']),
 ('La gente ordinaria del sur',['Bree-landers','Common Men','Common Folk','Wild Hobbits','Travellers','Merchants','Rivermen']),
 ('La frontera invisible',['Dúnedain','Nobles & Leaders','Armed Patrol','Military Unit','Spies']),
 ('El tránsito del mundo exterior',['Dwarves','Elves','Wandering Company','Northmen','Dunlendings','Easterlings','Southerners']),
 ('Sombras que no deberían ser paisaje',['Brigands & Outlaws','Thieves & Smugglers','Common Orcs','Trolls']),
 ('Ganado, presas y animales de campo',['Sheep','Goats','Grazing Animals','Deer','Elk','Rabbits','Hares','Boars','Bears','Foxes','Wolves','Marsh Mastiffs','Small Animals']),
 ('Aves, agua e insectos',['Birds','Waterfowl','Crows','Owls','Bats','Squirrels','Rats','Fish','Snakes','Wild Bees','Hornets']),
 ('Ruinas y accidente',['Ruins','Natural Hazards'])
],
'groups_en':[
 ('The visible wealth of the land',['Grain Fields','Sheep Pastures','Mines & Diggings']),
 ('The ordinary people of the south',['Bree-landers','Common Men','Common Folk','Wild Hobbits','Travellers','Merchants','Rivermen']),
 ('The invisible frontier',['Dúnedain','Nobles & Leaders','Armed Patrol','Military Unit','Spies']),
 ('The passage of the outer world',['Dwarves','Elves','Wandering Company','Northmen','Dunlendings','Easterlings','Southerners']),
 ('Shadows that should not be landscape',['Brigands & Outlaws','Thieves & Smugglers','Common Orcs','Trolls']),
 ('Livestock, prey, and field animals',['Sheep','Goats','Grazing Animals','Deer','Elk','Rabbits','Hares','Boars','Bears','Foxes','Wolves','Marsh Mastiffs','Small Animals']),
 ('Birds, water, and insects',['Birds','Waterfowl','Crows','Owls','Bats','Squirrels','Rats','Fish','Snakes','Wild Bees','Hornets']),
 ('Ruins and accident',['Ruins','Natural Hazards'])
],
'contact_sample_names':['Dúnedain','Bree-landers','Common Folk','Common Men','Travellers','Merchants','Rivermen','Wild Hobbits','Dwarves','Elves'],
'diagnosis_es':"""#### Lo que encaja

Encaja con mucha fuerza la continuidad material. La raya, el puente reparado, los mojones pintados, la cordelería, los mercados del norte y los puentes mantenidos sin rey forman un sistema editorial completo: una tierra donde la civilización no sobrevive como discurso sino como mantenimiento. También encaja que los lugares sean funcionales antes que maravillosos: vados, mercados, torres de camino, cordelerías, pueblos menguantes.

La convivencia hobbit-Hombre es la segunda gran fortaleza. A diferencia de Bree, aquí no es curiosidad de cruce sino costumbre compartida: puertas de dos alturas, taburetes de dos alturas, explicaciones ridículas sobre cómo amarrar una balsa. La nueva aldea del vado `SA-13` da una fricción social mínima y perfecta para esta región: conflicto sin tragedia.

También encaja el contraste de ruinas. Enerond, Fanduin, Endrist y Cor Wilishar no niegan la salud del sur: muestran que la salud no es uniforme ni eterna. La región está bien ahora, pero sabe que las cosas se apagan.

#### Tensiones productivas

La tensión central es la invisibilidad elegida. Hobbits y Dúnedain son invisibles por razones opuestas: unos por pequeñez doméstica, otros por disciplina protectora. La literatura de la región debería mantener esa diferencia. Si los montaraces se vuelven demasiado visibles o demasiado románticos, se rompe la ironía de los hobbits que los desprecian.

La otra tensión útil es la línea administrativa desbordada. La raya separa la Comarca y no separa la vida. Hobbits fuera, granjas de Hombres dentro, puentes mantenidos por una obligación medieval. Eso permite escenas de derecho sin abogados: memoria materializada en caminos.

#### Posibles desajustes

`SA-03`, la pieza que hacía visible a los montaraces en la posada, quedó fuera de la carga actual. Es una pérdida grave porque el máster convierte a esta región en el lugar donde la protección de la Comarca puede entenderse. Sin ella, la frase fundacional queda afirmada editorialmente pero poco implementada.

Las filas de trolls, orcos, easterlings y dunlendinos deberían ser extremadamente excepcionales o eliminadas. En una región cuya premisa es que no pasa nada desde hace cuatrocientos años, un orco no es color local: es un evento de campaña. Los espías sí pueden existir si se narran como medida de la vigilancia de los montaraces, no como fauna independiente. Las minas tampoco deberían competir con los campos y pastos: alguna excavación puede existir, pero no como tercera constante del viaje.

Hay además una duplicación conceptual alrededor del Castillo Silencioso: `SA-12` y `SA-18` escriben el mismo lugar desde dos generaciones de material, y las fichas `dep:loc:499`/`dep:loc:1086` duplican el mismo objeto con nombres levemente distintos. Conviene conservar una sola identidad editorial y auditar el resto. Algo parecido ocurre en Iach Sarn, donde `SA-09` y `SA-13` son compatibles pero no idénticos: la aldea del vado debería quedar integrada como versión social del mismo cruce.

Hay dos costuras de datos menores pero importantes. La ficha nueva de Enerond habla del **Lhûn**, mientras la ficha de location dice **Lune**; conviene normalizar la hidronimia. Y `SA-17`, Aran Nov, está anclado conceptualmente a una location que no llegó como `dep:loc` al inventario: hoy queda como pieza poblada nueva sin contraparte factual visible.

#### Material literario no cargado, movido o transformado

Faltan los montaraces de la posada, el contexto general del paquete y la interaction vieja del Castillo Silencioso. La nueva capa `SA-13`–`SA-21` agrega material valioso pero crea solapamientos que necesitan reconciliación, no simple acumulación.""",
'diagnosis_en':"""#### What fits

Material continuity fits strongly. The Bounds, the repaired bridge, the painted milestones, the ropewalk, the northern markets and bridges maintained without a king form one complete editorial system: a land where civilisation survives not as discourse but as maintenance. It also fits that the places are functional before marvellous: fords, markets, road-towers, ropewalks, shrinking towns.

Hobbit-Man coexistence is the second major strength. Unlike Bree, here it is not the curiosity of a crossroads but shared custom: doors of two heights, stools of two heights, absurd explanations about how rafts should be tied. The new ford-village `SA-13` provides exactly the right minimal social friction for this region: conflict without tragedy.

The contrast of ruins also fits. Enerond, Fanduin, Endrist and Cor Wilishar do not deny the south’s health: they show that health is neither uniform nor eternal. The region is well now, but it knows that things fade.

#### Productive tensions

The central tension is chosen invisibility. Hobbits and Dúnedain are invisible for opposite reasons: one through domestic smallness, the other through protective discipline. The region’s writing should preserve that difference. If Rangers become too visible or too romantic, the irony of hobbits despising them breaks.

The other useful tension is the administrative line overflowed. The Bounds separate the Shire but do not separate life. Hobbits outside, farms of Men inside, bridges maintained through medieval obligation. That permits scenes of law without lawyers: memory materialised as roads.

#### Possible mismatches

`SA-03`, the piece that made Rangers visible at the inn, is outside the current load. This is a serious loss because the master makes this region the place where the protection of the Shire can be understood. Without it, the foundational sentence is editorially asserted but weakly implemented.

The rows for trolls, orcs, Easterlings and Dunlendings should be extremely exceptional or removed. In a region whose premise is that nothing has happened for four hundred years, an orc is not local colour: it is a campaign event. Spies can exist if narrated as evidence of Ranger vigilance, not as independent fauna. Mines should not compete with fields and pastures either: some diggings may exist, but not as the third constant feature of travel.

There is also conceptual duplication around the Silent Castle: `SA-12` and `SA-18` write the same place from two generations of material, while `dep:loc:499`/`dep:loc:1086` duplicate the same object with slightly different names. One editorial identity should be retained and the rest audited. Something similar occurs at Iach Sarn, where `SA-09` and `SA-13` are compatible but not identical: the ford village should be integrated as the social version of the same crossing.

There are two smaller but important data seams. The newer Enerond record speaks of the **Lhûn**, while the location record says **Lune**; the hydronymy should be normalised. And `SA-17`, Aran Nov, is conceptually anchored to a location that did not reach the inventory as a `dep:loc`: today it remains a new populated piece without a visible factual counterpart.

#### Literary material not loaded, moved, or transformed

Missing are the Rangers at the inn, the package-level context and the old Silent Castle interaction. The new layer `SA-13`–`SA-21` adds valuable material but creates overlaps that need reconciliation rather than simple accumulation."""
}

if __name__ == '__main__':
    write_region('/tmp/south_arthedain_extract.json', cfg)
