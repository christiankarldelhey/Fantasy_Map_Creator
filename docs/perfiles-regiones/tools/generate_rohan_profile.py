import sys
sys.path.insert(0, str((__import__('pathlib').Path(__file__).parent)))
from profile_batch_lib import write_region

phrase_es = {
"The Riddermark — a sea of grass between the Entwash and the White Mountains, where the wind never rests and the horse-lords' green ways run under a huge sky.":"La Riddermark — un mar de hierba entre el Entaguas y las Montañas Blancas, donde el viento nunca descansa y las veredas verdes de los señores de caballos corren bajo un cielo enorme.",
"The Wold — the high empty grasslands of the north Mark, rolling uplands where the herds graze far from any hall and the sky is the largest thing in the world.":"El Wold — los altos pastizales vacíos del norte de la Marca, tierras onduladas donde los rebaños pastan lejos de cualquier salón y el cielo es la cosa más grande del mundo.",
"Green foothills climb to the white southern wall; Edoras stands on its hill in the vale of Harrowdale, and the Golden Hall shines when the sun is on it.":"Las estribaciones verdes suben hasta la muralla blanca del sur; Edoras se alza sobre su colina en el valle de Harrowdale, y el Salón Dorado reluce cuando le da el sol.",
"No roads, only grass-tracks; the Riders' ways run north over the downs to the Entwash fords, and the going is all open sky and long wind.":"No hay caminos, sólo rodadas de hierba; las vías de los Jinetes corren al norte por las lomas hacia los vados del Entaguas, y el viaje es todo cielo abierto y viento largo.",
"The mountains behind the Mark hold the deep refuges — the gorge of Harrowdale, the high green Firienfeld, and the Dwimorberg's dark door where the Paths of the Dead begin.":"Las montañas detrás de la Marca guardan los refugios profundos — la garganta de Harrowdale, el alto Firienfeld verde y la puerta oscura del Dwimorberg donde empiezan las Sendas de los Muertos.",
"Lonelier than the fields of the south — thorn-brakes and birch on the slopes, and the dark eaves of Fangorn closing the eastern horizon like a wall.":"Más solitario que los campos del sur — matorrales de espino y abedules en las laderas, y la oscura linde de Fangorn cerrando el horizonte oriental como una muralla.",
"Streams thread the dales — the Snowbourn loud over its stones, the Entwash slow and green along the edge of Fangorn, and the Isen running cold out of the Gap.":"Arroyos cruzan los valles — el Snowbourn ruidoso sobre sus piedras, el Entaguas lento y verde junto al borde de Fangorn, y el Isen bajando frío del Paso.",
"The northern herds winter here and the wolf and the winter are both hungry; the Wold is the Mark's far edge and feels it.":"Los rebaños del norte invernan acá y tanto el lobo como el invierno tienen hambre; el Wold es el borde lejano de la Marca y se siente.",
"Hot summers of high grass and hard winters of sere plain; the wind comes off the northern snows without a hill to stop it, and the rain sweeps the open Mark in grey veils.":"Veranos calurosos de hierba alta e inviernos duros de llanura reseca; el viento baja de las nieves del norte sin una colina que lo detenga, y la lluvia barre la Marca abierta en velos grises.",
"Mist comes up off the Entwash valley at dusk and the forest to the east is a black line under the stars; the nights here are enormous.":"La niebla sube del valle del Entaguas al atardecer y el bosque del este es una línea negra bajo las estrellas; las noches acá son enormes.",
"Horse-country through and through — the mounds of the kings stand green on the road to Edoras, and the heralds' horns echo off the mountain wall at dawn.":"País de caballos de arriba abajo — los túmulos de los reyes están verdes en el camino a Edoras, y los cuernos de los heraldos resuenan contra la muralla de montaña al amanecer.",
"A country for riders and weather — cold, wind, and the smell of distance; there is no shelter on the Wold, only the sky.":"Un país para jinetes y clima — frío, viento y olor a distancia; no hay abrigo en el Wold, sólo el cielo.",
"Rohan in high summer is a green sea of grass and wind; the larks are up, the horses are sleek, and the mountains stand blue and far.":"Rohan en pleno verano es un mar verde de hierba y viento; las alondras están en alto, los caballos lustrosos, y las montañas se ven azules y lejanas.",
"Cold on the Mark is a wind-cold, endless and searching; it has the whole width of the plain to gather in, and it comes like a spear.":"El frío en la Marca es un frío de viento, interminable y buscador; tiene todo el ancho de la llanura para juntar fuerza y llega como una lanza.",
"Cold on the Wold is a northern cold; it comes down the vale of the Anduin and across the empty downs, and there is no hill to hide behind.":"El frío en el Wold es un frío del norte; baja por el valle del Anduin y cruza las lomas vacías, y no hay colina detrás de la cual esconderse.",
"The Mark under winter is a sea of grey grass under a white wall; the wind is the lord of it, and the land rings hollow under the hooves.":"La Marca bajo el invierno es un mar de hierba gris bajo una muralla blanca; el viento es su señor, y la tierra suena hueca bajo los cascos.",
"The Wold in winter is the loneliest part of the Mark — white downs, black thorn-brakes, and the far dark of Fangorn like a wall between worlds.":"El Wold en invierno es la parte más solitaria de la Marca — lomas blancas, espinos negros y la oscuridad lejana de Fangorn como una muralla entre mundos.",
"The woodlands of the Mark are the eaves of Fangorn's skirts on the north and dark fir in the mountain dales; the Westfold's groves are windbreaks of beech on the farms.":"Los bosques de la Marca son las faldas de Fangorn al norte y el abeto oscuro en los valles de montaña; las arboledas del Westfold son cortavientos de hayas en las granjas.",
"The fir-woods of the dales stand black under snow; the wind seethes in them, and the green eaves of Fangorn's edge are dark and still.":"Los abetos de los valles se ven negros bajo la nieve; el viento hierve dentro de ellos, y la linde verde del borde de Fangorn está oscura y quieta.",
"The high snows stand over the Mark like a second sky — Starkhorn and Irensaga and the Dwimorberg, the haunted peak where the Dark Door waits in the mountain's root.":"Las nieves altas se alzan sobre la Marca como un segundo cielo — Starkhorn e Irensaga y el Dwimorberg, la cumbre embrujada donde la Puerta Oscura espera en la raíz de la montaña.",
"The foothills of the White Mountains rise steep and green behind Edoras — long grass slopes where the horse-herds graze beneath the high white wall.":"Las estribaciones de las Montañas Blancas suben empinadas y verdes detrás de Edoras — largas laderas de hierba donde pastan las manadas de caballos bajo la alta muralla blanca.",
"Snow lies on the green foothills and the dales are white between black fir-woods; the Snowbourn runs dark and loud under icy banks.":"La nieve cubre las estribaciones verdes y los valles quedan blancos entre bosques negros de abetos; el Snowbourn corre oscuro y ruidoso bajo orillas heladas.",
"The Ered Nimrais make the southern wall of the Mark — a white rampart from Dunharrow to the Isen, with the deep green gorge of Harrowdale cleft into their feet.":"Las Ered Nimrais forman la muralla sur de la Marca — una muralla blanca desde Dunharrow hasta el Isen, con la profunda garganta verde de Harrowdale abierta en sus pies.",
"The White Mountains stand to their waists in snow; the high pastures are buried, and the wind off the peaks brings ice-dust down to the dales.":"Las Montañas Blancas están enterradas hasta la cintura en nieve; los pastos altos desaparecen, y el viento de las cumbres baja polvo de hielo a los valles.",
"The Riddermark — a sea of grass from the Entwash to the mountain wall, empty and wide under a huge sky.":"La Riddermark — un mar de hierba desde el Entaguas hasta la muralla de montaña, vacío y ancho bajo un cielo enorme.",
"The wind never rests on it, and the distant riders are small as dust.":"El viento nunca descansa en ella, y los jinetes distantes son pequeños como polvo.",
"The plains lie pale and sere under the winter sky; a thin searching wind comes down off the northern snows, and the grass is grey as the manes of horses.":"Las llanuras yacen pálidas y secas bajo el cielo invernal; un viento fino y buscador baja de las nieves del norte, y la hierba es gris como las crines de los caballos.",
"The grassland stands high and green-gold; the wind moves through it like a tide, and larks sing invisible in the warm blue air.":"El pastizal está alto y verde-dorado; el viento lo atraviesa como una marea, y las alondras cantan invisibles en el aire azul y cálido.",
"Rain sweeps the open Mark in long grey veils; the grass lies flat and shining, and the horizon is a wall of moving water.":"La lluvia barre la Marca abierta en largos velos grises; la hierba queda plana y brillante, y el horizonte es una pared de agua en movimiento.",
"A keen cold rides the plains; the wind out of the north comes unhindered across a hundred miles of frozen grass.":"Un frío afilado cabalga las llanuras; el viento del norte llega sin obstáculo a través de cien millas de hierba helada.",
"The roads of the Mark are green ways beaten by hooves — the road to Edoras under its green hill, and the west road running along the mountain wall toward the Fords of Isen.":"Los caminos de la Marca son vías verdes batidas por cascos — el camino a Edoras bajo su colina verde, y el camino del oeste corriendo junto a la muralla de montaña hacia los Vados del Isen.",
"The road to Edoras lies pale and hard under frost; the green hill of Meduseld stands grey above it, and the Golden Hall's thatch is dull under the cold sky.":"El camino a Edoras yace pálido y duro bajo la escarcha; la colina verde de Meduseld se alza gris sobre él, y la paja del Salón Dorado está apagada bajo el cielo frío.",
"Horse-paths cross the open grass in every direction; in the dales the tracks climb beside rushing streams to the high pastures and the hidden refuges.":"Senderos de caballos cruzan la hierba abierta en todas direcciones; en los valles las huellas suben junto a arroyos rápidos hacia los pastos altos y los refugios ocultos.",
"The hill-tracks are white lines in the sere grass; the dale-streams are rimed at their edges, and the high refuges are cold and empty.":"Las huellas de las colinas son líneas blancas en la hierba reseca; los arroyos de los valles tienen escarcha en los bordes, y los refugios altos están fríos y vacíos.",
"Rain drives over the open downs; the grass-tracks run with water and the mist hides the dark eaves of the forest to the east.":"La lluvia azota las lomas abiertas; las rodadas de hierba corren con agua y la niebla esconde la oscura linde del bosque al este.",
"A night on the Rohan grass is open and clean: the wind combs the turf, the stars wheel vast overhead, and a small fire of dung or gathered wood holds off the dark. The horse-country feels free and wide, and rest comes easy for those the Riders count as friends.":"Una noche en la hierba de Rohan es abierta y limpia: el viento peina el césped, las estrellas giran inmensas arriba, y una fogata chica de estiércol seco o leña juntada contiene la oscuridad. El país de los caballos se siente libre y ancho, y el descanso llega fácil para quien los Jinetes cuentan como amigo.",
"A Rohirrim village of the plains, timber halls and horse-paddocks under the wide sky. The Riders give rough, warm hospitality — mead, meat and a place by the fire — to any they do not count an enemy. Rest is easy on the open grass-land.":"Un pueblo rohirrim de las llanuras, salones de madera y corrales de caballos bajo el cielo ancho. Los Jinetes dan hospitalidad áspera y cálida — hidromiel, carne y un lugar junto al fuego — a cualquiera que no consideren enemigo. Descansar es fácil en la pradera abierta."
}

cfg = {
'slug':'rohan','region_id':62,'title_es':'Rohan','output_relpath':'finales/rohan.md','absorbed':'Wold (63)',
'phrase_es':phrase_es,
'aspect_es':"""Rohan es la Marca de los Jinetes: una tierra ancha de pastos ondulados y valles hondos entre el Entaguas, el Isen y la muralla blanca de las Ered Nimrais. En 3016 no es una joya de la corona gondoriana sino un reino joven de Hombres del Norte asentado sobre la provincia vacía de Calenardhon. El paisaje combina pradera abierta, caminos verdes, granjas expuestas, refugios de montaña y el borde vacío del Wold; la piedra administrativa gondoriana permanece como herencia material, no como población viva.""",
'aspect_en':"""Rohan is the Mark of the Riders: a broad land of rolling pasture and deep valleys between the Entwash, the Isen and the white wall of the Ered Nimrais. In 3016 it is not a jewel of the Gondorian crown but a young kingdom of Northmen settled over the emptied province of Calenardhon. The landscape joins open grassland, green ways, exposed farms, mountain refuges and the empty edge of the Wold; Gondorian administrative stone survives as material inheritance, not as a living people.""",
'land_fact_es':"""La ficha factual heredada habla desde el estrato de Calenardhon —«una de las joyas de la corona gondoriana»— y sigue siendo útil para el físico del país, pero no para su pertenencia política ni para su demografía en 3016. En esta lectura esa frase queda como evidencia del palimpsesto: Rohan está encima; Gondor debajo.""",
'land_fact_en':"""The inherited factual record speaks from the Calenardhon stratum — “one of the jewels of the Gondorian crown” — and remains useful for the physical country, but not for its political belonging or demography in 3016. In this reading that sentence remains as evidence of the palimpsest: Rohan on top; Gondor underneath.""",
'entry_ids':['RO-00','WO-00'],
'ambient_ids':['ET-A2','ET-A3','RO-A1','RO-A2','RO-A3'],
'ambient_intro_es':"""Estas piezas no son lugares: son el aire compartido del país de los caballos. Dos pertenecen al patrimonio ancho de los Hombres del Norte —la riqueza llevada encima y la casa larga—; tres pertenecen específicamente a la lectura de Rohan: el viento como experiencia corporal, el escándalo social de ir a pie y la presencia silenciosa de lo que estaba antes.""",
'ambient_intro_en':"""These pieces are not places: they are the shared air of horse-country. Two belong to the wider inheritance of the Northmen — wealth worn on the body and the longhouse — while three belong specifically to the reading of Rohan: wind as bodily experience, the social scandal of travelling on foot, and the silent presence of what was here before.""",
'place_entries':[
 {'ids':['RO-01'],'locs':['dep:loc:485']},
 {'ids':['RO-02'],'locs':['dep:loc:1117']},
 {'ids':['RO-03'],'locs':['dep:loc:569']},
 {'ids':['RO-04'],'locs':['dep:loc:571']},
 {'ids':['RO-05'],'locs':['dep:loc:618']},
 {'ids':['RO-06'],'locs':['dep:loc:636']},
 {'ids':['RO-07']},
 {'ids':['RO-08'],'locs':['dep:loc:1116']},
 {'ids':['RO-09']},
 {'ids':['RO-10']},
 {'ids':['RO-11']},
 {'ids':['RO-12']},
 {'ids':['RO-13']},
 {'ids':['RO-14']},
 {'ids':['RO-15'],'title_es':'El Argonath — la puerta liminar','title_en':'The Argonath — the liminal gate'},
 {'ids':['RO-16'],'title_es':'Nen Hithoel — la calma antes de la decisión','title_en':'Nen Hithoel — the calm before the decision'},
 {'ids':['RO-17'],'title_es':'Rauros — el fin del agua navegable','title_en':'Rauros — the end of navigable water'},
 {'ids':['WO-01']},
 {'ids':['WO-02']},
 {'ids':['WO-03']},
 {'ids':['WO-04']},
 {'ids':['WO-05']},
 {'ids':['WO-06']}
],
'opening_es':"""**Mood: el mar verde de la hierba — libertad a caballo, viento, y la sombra que baja del norte.**

Rohan es horizonte. Todo lo que importa aquí se mide en distancia recorrida y en viento: la hierba que se mueve como agua, los caseríos que son apenas pausas en la llanura, los hombres que se entienden a sí mismos como jinetes antes que como cualquier otra cosa. La región fusionada junta la tierra habitada del sur con la estepa desatendida del Wold, y esa suma no diluye la identidad — la extiende: Rohan es una sola pradera inmensa donde la civilización es una costra delgada sobre el pasto.

Los Rohirrim no son un pueblo del suelo sino un pueblo encima del suelo. La distancia se mide en lo que hace un caballo, no en lo que hace un hombre; la riqueza verdadera pasta, relincha y puede morirse en invierno. La moneda circula —hay mercados, peajes, graneros, aduanas— pero no manda en la imaginación de la gente. Un hombre importante no es el que guarda monedas: es el que tiene caballos, armas buenas, seguidores y la capacidad de regalar sin empobrecerse. La economía del salón usa la máquina del mercado heredada sin convertirse en ella.

Tampoco es ya la sociedad arcaica de sus primos del norte. El parentesco importa, la venganza existe, la multa puede comprar la sangre; pero el centro de la vida pública no es la cuenta exacta de lo que vale una cabeza. Es el juramento. Los Rohirrim no tienen templos: tienen salones. No guardan la memoria en libros: la cantan. El rey no es un jefe entre jefes sino el punto donde las lealtades se atan, y romper la palabra dada es una herida más grave que perder una pelea. **Acá la cabeza ya no tiene precio: la palabra tiene peso.**

Y sin embargo Rohan es joven. Tiene quinientos seis años. Cirion cedió Calenardhon a Eorl porque la provincia estaba vacía: la Peste había pasado dos veces por encima y Gondor nunca volvió a llenarla. **Los Rohirrim no conquistaron nada: se mudaron a una casa vacía.** Edoras es más nueva que muchas posadas de Arthedain. La piedra de la región es más vieja que el pueblo que la usa: graneros construidos para más grano del que la Marca necesita, una fortaleza pensada para soldados de otra disciplina, cartas de fuero todavía legibles en muros donde ya no existe un pueblo gondoriano que las reivindique. Gondor queda como materia, no como población: sillería, medida, administración, capacidad sobrante. Rohan está encima.

Esa herencia alcanza su escala máxima en el límite oriental. El Anduin no es un río interior de la Marca: es una costura. Allí el Argonath sigue levantando las manos sobre una frontera que ya no existe, Nen Hithoel guarda la calma antes de la caída y Rauros truena como el final de una idea política. No son monumentos rohirrim ni pertenecen al corazón de la llanura. Son la última piedra de la casa vieja, mirando hacia ambas orillas.

El norte, en cambio, no tiene rostro. El Wold queda dentro del reino pero no fue llenado: no hay pueblos, no hay cercos, no hay caminos, apenas rodadas de hierba y agua conocida por nombre. Los rebaños invernan allí porque alguien decidió hace siglos que podían hacerlo, y cada invierno la decisión vuelve a ponerse a prueba contra el lobo y el frío. Ese hueco es la medida exacta de la Marca: cinco siglos de caballos y riqueza no bastaron para ocupar el propio norte. Por ahí entra el viento. Por ahí pueden entrar las bandas. La sombra de Rohan no es una muralla enemiga: es la ausencia de muralla.

Al oeste la amenaza tiene una textura más humana: los hombres de las colinas, la memoria de agravios, el ganado robado en las dos direcciones, la frontera que cambia de dueño según quién monta esa temporada. Pero el oeste es una enemistad conocida. El norte es otra cosa: vacío, distancia, intemperie. La pradera habitada mira hacia un lado con resentimiento y hacia el otro con superstición.

El máster no asigna autores; define un registro: **vikingo, anglosajón y magiar mezclados**. Como propuesta editorial —no como canon— la lente se triangula con cuatro voces:

**El *Beowulf* es la columna.** Meduseld es Heorot: el salón dorado, el rey dadivoso, la economía del regalo, el canto como memoria. Y debajo de la plenitud corre la misma certeza elegíaca del poema: toda grandeza sabe que puede convertirse en funeral.

**La *Njáls saga* da la gramática social.** Juramento, parentesco, fuero, multa, destierro: una sociedad donde la ley no es una abstracción sino un músculo unido a la lealtad. El verdadero sacrilegio rohírrimo no es profanar un altar; es romper la palabra.

**Las baladas de la frontera anglo-escocesa escriben la violencia cotidiana.** Razias nocturnas, ganado cambiando de mano, lealtades locales, hombres que cabalgan de un lado y del otro hasta que la frontera deja de ser una línea y se vuelve una condición permanente.

**Y el *Martín Fierro* da el hombre del caballo y la llanura.** La distancia medida en jornadas de montura, el extraño que puede ser amigo o espía, la canción como única biblioteca, el hombre honrado convertido en outlaw por una máquina que no entiende su honor. No es una voz de vocabulario sino de postura: la pampa europea mirada desde adentro.

La firma sensorial es viento constante, hierba alta contra las piernas, sudor de caballo, cuero, grano, cerveza en salones de madera, humo de estiércol seco, relinchos lejanos, cielo enorme. Y en algunos días, bandadas de aves negras que cruzan demasiado juntas y demasiado derecho para ser sólo aves.

Las historias naturales de esta región son de persecución y frontera: una éored que pasa como un trueno; un caserío quemado en el norte; un extraño a caballo que puede ser amigo o espía; la manada de mearas que se deja ver una vez en una vida; un juramento hecho en público que obliga a un hombre contra su propia casa; un invierno en el Wold donde el lobo y el frío comen antes que nadie; una fortaleza de piedra heredada donde los jinetes duermen mal en camas construidas para otros.""",
'opening_en':"""**Mood: the green sea of grass — freedom on horseback, wind, and the shadow coming down from the north.**

Rohan is horizon. Everything that matters here is measured in distance ridden and in wind: grass moving like water, hamlets that are hardly pauses in the plain, men who understand themselves as riders before anything else. The merged region joins the inhabited southern land with the untended steppe of the Wold, and that sum does not dilute the identity — it extends it: Rohan is one immense prairie where civilisation is a thin crust over grass.

The Rohirrim are not a people of the ground but a people on top of the ground. Distance is measured by what a horse can do, not what a man can do; true wealth grazes, neighs and may die in winter. Coin circulates — there are markets, tolls, granaries, customs houses — but it does not rule the people's imagination. An important man is not the one who hoards coins: he is the one who has horses, good weapons, followers and the capacity to give without becoming poor. The economy of the hall uses the inherited machine of the market without becoming it.

Nor is this any longer the archaic society of its northern cousins. Kinship matters, vengeance exists, compensation may buy blood; but the centre of public life is not the exact reckoning of what a head is worth. It is the oath. The Rohirrim have no temples: they have halls. They do not keep memory in books: they sing it. The king is not a chief among chiefs but the point where loyalties are tied, and breaking one's given word is a graver wound than losing a fight. **Here the head no longer has a price: the word has weight.**

And yet Rohan is young. It is five hundred and six years old. Cirion granted Calenardhon to Eorl because the province was empty: the Plague had passed over it twice and Gondor never filled it again. **The Rohirrim conquered nothing: they moved into an empty house.** Edoras is newer than many inns of Arthedain. The region's stone is older than the people using it: granaries built for more grain than the Mark needs, a fortress designed for soldiers of another discipline, charters still legible on walls where no living Gondorian people remains to claim them. Gondor remains as matter, not population: ashlar, measure, administration, surplus capacity. Rohan is on top.

That inheritance reaches its greatest scale at the eastern edge. The Anduin is not an interior river of the Mark: it is a seam. There the Argonath still raises its hands over a frontier that no longer exists, Nen Hithoel keeps the calm before the fall and Rauros thunders like the end of a political idea. They are not rohirric monuments and do not belong to the heart of the plain. They are the old house's last stone, looking toward both banks.

The north, by contrast, has no face. The Wold lies within the kingdom but was never filled: no villages, no fences, no roads, only grass-tracks and water known by name. The herds winter there because somebody decided centuries ago that they could, and every winter the decision is tested again against wolf and cold. That emptiness is the exact measure of the Mark: five centuries of horses and wealth were not enough to occupy its own north. The wind enters through there. Bands may enter through there. Rohan's shadow is not an enemy wall: it is the absence of one.

To the west the threat has a more human texture: the hill-men, the memory of injuries, cattle stolen in both directions, a frontier that changes owner according to who rides that season. But the west is a known enmity. The north is something else: emptiness, distance, exposure. The inhabited prairie looks one way with resentment and the other with superstition.

The master assigns no authors; it defines a register: **Viking, Anglo-Saxon and Magyar mixed**. As an editorial proposal — not as canon — the lens is triangulated through four voices:

***Beowulf* is the backbone.** Meduseld is Heorot: the golden hall, the gift-giving king, the economy of the gift, song as memory. And beneath the fullness runs the poem's same elegiac certainty: all greatness knows it may become a funeral.

***Njáls saga* supplies the social grammar.** Oath, kinship, charter, fine, outlawry: a society where law is not an abstraction but a muscle joined to loyalty. The true rohirric sacrilege is not to profane an altar; it is to break one's word.

**The Anglo-Scottish border ballads write the everyday violence.** Night raids, cattle changing hands, local loyalties, men riding back and forth until the frontier ceases to be a line and becomes a permanent condition.

**And *Martín Fierro* supplies the man of horse and plain.** Distance measured in days of riding, the stranger who may be friend or spy, song as the only library, the honest man made outlaw by a machine that does not understand his honour. It is not a vocabulary but a posture: the European pampa seen from within.

The sensory signature is constant wind, high grass against the legs, horse-sweat, leather, grain, beer in wooden halls, dried-dung smoke, distant neighing, enormous sky. And on some days, flocks of black birds crossing too closely together and too straight to be only birds.

The natural stories of this region are stories of pursuit and frontier: an éored passing like thunder; a burned hamlet in the north; a stranger on horseback who may be friend or spy; the herd of mearas seen once in a lifetime; an oath sworn in public that binds a man against his own house; a winter in the Wold where wolf and cold eat before anyone else; an inherited stone fortress where riders sleep badly in beds built for other men.""",
'encounter_intro_es':"""La matriz ya no cuenta una reserva de carnívoros ni una sociedad compuesta: el centro del viaje es la pradera habitada. Lo más constante deberían ser caballos, gente de la Marca, campamentos, asentamientos, humo, perros y movimiento de rebaños; la éored aparece como patrulla visible, los crebain como vigilancia insistente en el cielo, y los peligros entran por bordes legibles: orcos y vacío al norte, dunlendinos y ladrones de caballos al oeste, lobos e intemperie en el Wold. La lectura siguiente conserva lo configurado usando frecuencia relativa y ritmo horario, sin números. Casi todas las entidades pueden aparecer como rastro, huella, humo, figura lejana, actividad observada o contacto directo; esas formas no se repiten salvo cuando cambian el sentido del encuentro.""",
'encounter_intro_en':"""The matrix no longer describes a carnivore reserve or a composite society: the centre of travel is the inhabited prairie. The most constant things should be horses, folk of the Mark, camps, settlements, smoke, dogs and moving herds; the éored appears as visible patrol, the crebain as insistent surveillance in the sky, and danger enters through legible edges: orcs and emptiness from the north, Dunlendings and horse-thieves from the west, wolves and exposure in the Wold. The reading below preserves what is configured through relative frequency and time-of-day rhythm, without numbers. Almost every entity may appear as track, footprint, smoke, distant figure, observed activity or direct contact; those forms are not repeated unless they change the meaning of the encounter.""",
'groups_es':[
 ('La tierra tiene dueño',['Horses of Rohan','Rohirrim','Settlement Camp','Horsefolk Éored','Common Folk','Merchant Caravan']),
 ('Gente de paso y parentesco',['Eothraim','Common Men','Foreigners','The wanderers','Solitary Dwarf','Dwarves','Elves']),
 ('La frontera humana',['Dunlendings','Brigands & Outlaws','Orc Scouts','Orc Patrol','Orc Warband']),
 ('El cielo vigilado',['Crebain','Crows','Gorcrows','Ravens','Great Eagles']),
 ('Caballos, caza y prodigio',['Mearas','Wild Horses','Nimfiara','Great Green Pheasants','Grass Grouses']),
 ('Rebaños y presas de la pradera',['Deer','Elk','Boars','Hares','Rabbits','Goats','Sheep','Wild Goats','Grazing Animals','Wild Animals']),
 ('Aguas y vida menor',['Fish','Pike','Waterfowl','Birds','Thrushes','Bats','Owls','Short-Eared Owls','Squirrels','Hornets','Wild Bees','Ground Bees','Rats']),
 ('Perros, zorros y carnívoros de la hierba',['Hounds','Sheep Hounds','Cats','Foxes','Red Foxes Of Calenardhon','White Foxes','Grass Cats','Giant Martens','Bears','Green Asps','Snakes','King Spiders']),
 ('Lobos y perros sueltos',['Wolves','Grey Wolves','Wild Dogs']),
 ('La intemperie y el sitio peligroso',['Grass Fire','Flash Flood','Ruins','Burial Sites','Cavern','Mine Quarry','General Trap']),
 ('Lo viejo, lo raro y el borde de Fangorn',['Ents','Woses','Undead','Angusaiweli'])
],
'groups_en':[
 ('The land has an owner',['Horses of Rohan','Rohirrim','Settlement Camp','Horsefolk Éored','Common Folk','Merchant Caravan']),
 ('People of passage and kinship',['Eothraim','Common Men','Foreigners','The wanderers','Solitary Dwarf','Dwarves','Elves']),
 ('The human frontier',['Dunlendings','Brigands & Outlaws','Orc Scouts','Orc Patrol','Orc Warband']),
 ('The watched sky',['Crebain','Crows','Gorcrows','Ravens','Great Eagles']),
 ('Horses, game, and wonder',['Mearas','Wild Horses','Nimfiara','Great Green Pheasants','Grass Grouses']),
 ('Herds and prey of the prairie',['Deer','Elk','Boars','Hares','Rabbits','Goats','Sheep','Wild Goats','Grazing Animals','Wild Animals']),
 ('Waters and small life',['Fish','Pike','Waterfowl','Birds','Thrushes','Bats','Owls','Short-Eared Owls','Squirrels','Hornets','Wild Bees','Ground Bees','Rats']),
 ('Dogs, foxes, and carnivores of the grass',['Hounds','Sheep Hounds','Cats','Foxes','Red Foxes Of Calenardhon','White Foxes','Grass Cats','Giant Martens','Bears','Green Asps','Snakes','King Spiders']),
 ('Wolves and loose dogs',['Wolves','Grey Wolves','Wild Dogs']),
 ('Exposure and the dangerous site',['Grass Fire','Flash Flood','Ruins','Burial Sites','Cavern','Mine Quarry','General Trap']),
 ('The old, the rare, and the edge of Fangorn',['Ents','Woses','Undead','Angusaiweli'])
],
'contact_sample_names':['Rohirrim','Common Folk','Merchant Caravan','Eothraim','Dunlendings','Brigands & Outlaws','Orc Scouts','Orc Patrol','Orc Warband','Ents','Woses','Solitary Dwarf','Dwarves','Elves'],
'overnight_ids':['ovn:11','ovn:35','ovn:36'],
'overnight_titles':{
 'ovn:11':{'es':'En campo abierto','en':'In the open grass'},
 'ovn:35':{'es':'Un pueblo de la Marca','en':'A village of the Mark'},
 'ovn:36':{'es':'Una villa o puesto habitado','en':'A town or inhabited post'}
},
'legacy_notes':{
 'ET-A1':{'es':'Queda fuera de Rohan por decisión editorial: pertenece a la gramática de clan de Éothraim y Dor Rhunen, no a la Marca del juramento.','en':'It remains outside Rohan by editorial decision: it belongs to the clan grammar of Éothraim and Dor Rhunen, not to the Mark of the oath.'},
 'ctx_los_hombres_del_norte_paquete_de_cuatro':{'es':'No es una pieza de escena sino el manifiesto de las cuatro regiones. Se usa como marco interpretativo, no se instancia como lugar.','en':'It is not a scene piece but the manifesto of the four regions. It is used as an interpretive frame, not instantiated as a place.'},
 'ro11_ethir':{'es':'La oferta vieja fue sustituida por las opciones cargadas de `RO-11` —canal dragado, barquero local, entrar por cuenta propia o rodear por tierra—; el rastro legacy queda como residuo de extracción, no como ausencia narrativa.','en':'The old offer was superseded by the loaded options of `RO-11` — dredged channel, local boatman, entering on one’s own, or going around by land; the legacy trace remains as an extraction residue, not as a narrative absence.'}
},
'diagnosis_es':"""#### Lo que encaja

Encaja con fuerza la identidad de palimpsesto. Edoras, el pueblo del fuero, el granero, Cuernavilla y el prado alto no son una lista de atracciones: son la misma contradicción vista desde escalas distintas. Un pueblo nuevo y montado usa formas más viejas que él —sillería, fuero, granero, fortaleza, camino tallado— sin convertirse en el pueblo que las hizo. Esa tensión es más interesante que una Rohan homogénea de caballos y más canon plausible que una Rohan todavía poblada por gondorianos.

También encaja la geografía moral. El sur es tierra habitada y vigilada; el oeste es frontera humana; el norte es hueco. El Wold funciona como contraste interior porque no exige inventar una segunda Rohan: es la misma Marca vista por su parte no cumplida. El delta del Entaguas aporta otra textura necesaria —agua, peaje, contrabando, ciénaga, decisión— sin dejar de ser borde.

#### Correcciones aplicadas en esta pasada

La demografía fue corregida en seeds y locations: Rohan está habitada por Rohirrim. La herencia gondoriana queda como piedra, administración y capacidad sobrante, no como una población estructural viva. `RO-02` conserva la rareza del fuero y del mercado, pero ya no describe una mayoría gondoriana en 3016.

`RO-18 / Calost` fue rehogada en Anórien. El propio texto la llamaba aldea de Anórien; sus coordenadas la habían metido en Rohan por error. La location fue reanclada sobre el camino al oeste de Min-Rimmon y las capas `place`/`depiction` quedaron asignadas a la región 7. Por eso no aparece en este perfil.

`ET-A1 · El wuirprik` fue retirado de Rohan. Puede seguir operando en Éothraim y Dor Rhunen, donde la cabeza tiene precio; no debe operar en la Rohan del juramento, donde la palabra pesa más que la cuenta de sangre.

`RO-15`, `RO-16` y `RO-17` quedaron compartidas entre Rohan y Northern Anduin. No son territorio interior de nadie: son el cauce-frontera. En este perfil se leen como el este extremo de la Marca; cuando se trabaje Northern Anduin deberán aparecer también como el corredor monumental del río.

#### Tensiones productivas

La tensión económica debe mantenerse fina: moneda real en mercados, peajes y aduanas; prestigio real en caballos, armas, seguidores y capacidad de regalo. Si la moneda desaparece, el delta y los fueros se vuelven absurdos. Si la moneda manda demasiado, Rohan se vuelve una provincia medieval tardía cualquiera.

La misma finura vale para la violencia. El oeste tiene rencor, robo de ganado y dunlendinos; el norte tiene vacío, lobos, intemperie y exploradores. No conviene convertir cada jornada en la guerra abierta de 3019: la fuerza del perfil está en una Marca que todavía funciona mientras la presión aumenta.

#### Desajustes restantes

La matriz quedó corregida en lo estructural, pero aún conserva residuos. **Green Asps**, **Squirrels** y **Waterfowl** siguen llegando por agregación al nivel máximo ajustado, un resultado editorialmente absurdo frente a caballos, campamentos y Rohirrim. No fueron corregidas porque el paquete aprobado se limitó a las filas acordadas; deberían revisarse en una pasada futura junto con aves, insectos y fauna menor.

También quedan categorías demasiado genéricas: `Birds`, `Wild Animals`, `Grazing Animals`, `Common Men`, `Foreigners`, `Ruins`, `Cavern`, `General Trap`. Pueden servir como mecanismo de relleno, pero no deberían tener el mismo peso narrativo que filas con identidad local. `The wanderers`, además, es engañosa: no es una categoría social genérica sino la pieza autoral de errantes/elfos junto al fuego, y merece nombre propio o reetiquetado.

Hay dos desajustes de datos más concretos. La ficha larga de `Cats` parece traer el lore del **Grass Cat** en vez del lore de gatos comunes, aunque su aspecto sí describe gatos de granja y ruina. Y `Horsefolk Éored` conserva en su lore una referencia a los «Éothraim horse-folk» aunque en Rohan debería leerse como tropa montada de la Marca; la traducción editorial suaviza eso, pero la seed sigue mal rotulada.

La ficha de `King Spiders` está además contaminada por material de otra criatura: después del texto de la araña aparece pegado un pasaje sobre el **Hummerhorn**, con restos de OCR (`K i n g`, `biles`) y lenguaje mecánico. En la versión inglesa se recorta ese material ajeno y se suavizan las estadísticas; la seed debería separarse o corregirse en origen.

Las piezas ambientales compartidas tienen otra inconsistencia de propagación. `ET-A2`, `ET-A3` y `RO-A2` se declaran «de las cuatro», y `RO-A1` se declara de Rohan y Wold, pero en el inventario actual aparecen solamente vinculadas a Éothraim y Rohan. Habrá que decidir si esa etiqueta literaria es aspiracional o si faltan asignaciones a Wold y Dor Rhunen.

#### Material literario no escrito o todavía no aprovechado

Del material MERP mencionado por el máster quedaron fuera los **tres clanes** y el **falso amanecer de los Eoadar**: aparecen como material nombrado, pero no hay piezas desarrolladas en el inventario. No se inventaron para este perfil. Si se escriben, deberían reforzar la gramática de juramento, parentesco y salón sin resucitar la esclavitud contable del `wuirprik`.

La interacción legacy `ro11_ethir` no representa una ausencia real: las opciones del delta sí están cargadas bajo `RO-11`. Queda como residuo de extracción y se documenta abajo para que una futura limpieza no la confunda con contenido perdido.""",
'diagnosis_en':"""#### What fits

The palimpsest identity fits strongly. Edoras, the charter town, the granary, the Hornburg and the high meadow are not a list of attractions: they are the same contradiction seen at different scales. A young mounted people uses forms older than itself — ashlar, charter, granary, fortress, carved road — without becoming the people who made them. That tension is more interesting than a homogeneous Rohan of horses and more plausible to canon than a Rohan still populated by Gondorians.

The moral geography also fits. The south is inhabited and watched land; the west is human frontier; the north is a hollow. The Wold works as an interior contrast because it does not require inventing a second Rohan: it is the same Mark seen in its unfulfilled part. The Entwash delta adds another necessary texture — water, toll, smuggling, marsh, decision — without ceasing to be edge.

#### Corrections applied in this pass

Demography was corrected in seeds and locations: Rohan is inhabited by Rohirrim. The Gondorian inheritance remains as stone, administration and surplus capacity, not as a living structural population. `RO-02` keeps the strangeness of charter and market, but no longer describes a Gondorian majority in 3016.

`RO-18 / Calost` was rehomed to Anórien. Its own text called it a village of Anórien; its coordinates had pulled it into Rohan by mistake. The location was re-anchored on the road west of Min-Rimmon and the `place`/`depiction` layers were assigned to region 7. That is why it does not appear in this profile.

`ET-A1 · The wuirprik` was removed from Rohan. It may still operate in Éothraim and Dor Rhunen, where the head has a price; it should not operate in the Rohan of the oath, where the word weighs more than the reckoning of blood.

`RO-15`, `RO-16` and `RO-17` were made shared between Rohan and Northern Anduin. They are nobody’s interior territory: they are the river-frontier. In this profile they read as the Mark’s extreme east; when Northern Anduin is worked they should also appear as the monumental river corridor.

#### Productive tensions

The economic tension must remain fine: real coin in markets, tolls and customs; real prestige in horses, weapons, followers and the capacity to give. If coin disappears, the delta and the charters become absurd. If coin rules too much, Rohan becomes just another late-medieval province.

The same fineness applies to violence. The west has resentment, cattle theft and Dunlendings; the north has emptiness, wolves, exposure and scouts. Not every day should become the open war of 3019: the strength of the profile is a Mark still functioning while pressure rises.

#### Remaining mismatches

The matrix was structurally corrected, but residues remain. **Green Asps**, **Squirrels** and **Waterfowl** still aggregate up to the maximum adjusted level, an editorially absurd result beside horses, camps and Rohirrim. They were not corrected because the approved package was limited to the agreed rows; they should be revisited in a future pass together with birds, insects and minor fauna.

Over-generic categories also remain: `Birds`, `Wild Animals`, `Grazing Animals`, `Common Men`, `Foreigners`, `Ruins`, `Cavern`, `General Trap`. They may serve as mechanical filler, but they should not carry the same narrative weight as rows with local identity. `The wanderers`, moreover, is misleading: it is not a generic social category but the authored fireside piece of errants/Elves, and it deserves a proper name or relabelling.

There are two more concrete data mismatches. The long record for `Cats` appears to carry **Grass Cat** lore rather than common-cat lore, although its aspect does describe farm and ruin cats. And `Horsefolk Éored` retains lore referring to “Éothraim horse-folk” although in Rohan it should read as a mounted troop of the Mark; the editorial translation softens this, but the seed remains mislabelled.

The `King Spiders` record is further contaminated by material from another creature: after the spider text, a passage about the **Hummerhorn** is pasted in, together with OCR residue (`K i n g`, `biles`) and mechanical language. The English version trims that foreign material and smooths the statistics; the seed should be split or corrected at source.

The shared ambient pieces have another propagation inconsistency. `ET-A2`, `ET-A3` and `RO-A2` declare themselves “of the four”, and `RO-A1` declares itself Rohan-and-Wold ambient, but in the current inventory they are linked only to Éothraim and Rohan. It remains to decide whether that literary label is aspirational or whether assignments to the Wold and Dor Rhunen are missing.

#### Literary material unwritten or not yet used

Of the MERP material named by the master, the **three clans** and the **false dawn of the Eoadar** remain outside: they appear as named material, but no developed pieces exist in the inventory. They were not invented for this profile. If written, they should reinforce the grammar of oath, kinship and hall without resurrecting the wuirprik’s accounting slavery.

The legacy interaction `ro11_ethir` does not represent a real absence: the delta options are loaded under `RO-11`. It remains as an extraction residue and is documented below so that a future cleanup does not mistake it for lost content."""
}

if __name__ == '__main__':
    write_region('/tmp/rohan_extract.json', cfg)
