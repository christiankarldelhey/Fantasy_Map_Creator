import sys
sys.path.insert(0, str((__import__('pathlib').Path(__file__).parent)))
from profile_batch_lib import write_region
from new_batch_place_translations import place_translations_fornost

phrase_es = {
'Fortified capital of Arthedain on the North Downs, still the heart of the last Dúnedain kingdom of the north. Grey walls, maintained ramparts, the Royal Court and the Seers; but more empty houses with each generation and Angmar darkening the north.':'Capital fortificada de Arthedain en las Quebradas del Norte, todavía corazón del último reino dúnadan del norte. Muros grises, murallas mantenidas, la Corte Real y los Videntes; pero más casas vacías con cada generación y Angmar oscureciendo el norte.',
"Arthedain's grey-walled capital on the North Downs, still functioning but emptying slowly. Maintained ramparts, a working court and the northern palantír in the tower; more empty houses each generation as the population contract continues.":'La capital de muros grises de Arthedain en las Quebradas del Norte, todavía funcionando pero vaciándose despacio. Murallas mantenidas, una corte activa y el palantír del norte en la torre; más casas vacías cada generación mientras continúa la contracción de la población.',
'The town is built into the Down itself; the walls and the natural rock-face are difficult to separate at a distance. What was once a city now fits within a smaller perimeter that the garrison can actually defend.':'La ciudad está construida dentro de la propia quebrada; a distancia cuesta separar los muros de la roca natural. Lo que fue una ciudad ahora cabe dentro de un perímetro menor que la guarnición realmente puede defender.',
'The North Downs here are chalk and flint, with the escarpment dropping north toward the empty ground. Fornost sits at the highest defensible point; below it, the ground is farmed by whoever is left.':'Las Quebradas del Norte son aquí creta y pedernal, con el escarpe cayendo al norte hacia el terreno vacío. Fornost se instala en el punto defendible más alto; abajo, la tierra la labra quien queda.',
'Cold winters and grey springs that define northern Arthedain. The Down keeps the worst wind off the town; the town generates its own heat from density that it is slowly losing.':'Inviernos fríos y primaveras grises que definen el norte de Arthedain. La quebrada protege a la ciudad del peor viento; la ciudad genera su propio calor por una densidad que está perdiendo despacio.',
'Dúnedain who have decided to stay. Not from optimism — they know the numbers — but from the particular stubbornness of people who will not be the ones to lower the last flag.':'Dúnedain que decidieron quedarse. No por optimismo —conocen los números— sino por la terquedad particular de quienes no van a ser los que bajen la última bandera.',
'Copses of ash and rowan on the downs above the Nin Erain, kept once as royal hunting coverts.':'Bosquecillos de fresno y serbal en las quebradas sobre el Nin Erain, mantenidos antaño como cotos reales de caza.',
'Old mine-workings sleep beneath the roots, and gnarled hawthorn marks where the shafts were.':'Viejas labores mineras duermen bajo las raíces, y el espino retorcido marca dónde estaban los pozos.',
'The wood keeps its own counsel.':'El bosque guarda su propio consejo.',
"Fornost stands grey above a white country; the quarries and the old shafts are rimed, and Norland's Glower is bleak with driven snow.":'Fornost se alza gris sobre un país blanco; las canteras y los pozos viejos están escarchados, y Norland’s Glower queda desolado bajo la nieve traída por el viento.',
"The North Downs proper — and over all, Norland's Glower, where the grey walls of Fornost crown the highest crest.":'Las Quebradas del Norte propiamente dichas —y sobre todo Norland’s Glower, donde los muros grises de Fornost coronan la cresta más alta—.',
'Gorse and cropped turf below, quarries and tin-workings older than the kingdom.':'Aulaga y césped comido abajo; canteras y labores de estaño más viejas que el reino.',
'From the tops the land falls away on every side to a very great sky.':'Desde las cumbres la tierra cae a todos lados hacia un cielo enorme.',
'Peat-pools and bog in the high vales where the Nin Erain is young, black water cupped between the downs.':'Charcas de turba y ciénaga en los valles altos donde el Nin Erain es joven: agua negra contenida entre las quebradas.',
'Curlews cry over them.':'Los zarapitos gritan sobre ellas.',
'The cold sits in these hollows long after the hills are warm.':'El frío permanece en estas hondonadas mucho después de que las colinas se entibian.',
'The royal road to Fornost — broad fitted stone running up between the downs to the gates, mile-stones cut with the Seven Stars.':'El camino real a Fornost: piedra ancha y bien ajustada subiendo entre las quebradas hasta las puertas, con mojones labrados con las Siete Estrellas.',
'Tin and lead come down it, grain and soldiery go up.':'Por él bajan estaño y plomo; suben grano y soldados.',
'The busiest way north of the White Downs.':'La vía más transitada al norte de las Quebradas Blancas.',
'The royal road shines wet between the downs; the carts go slower, the mile-stones drip, and the gates of Fornost come blurred out of the rain.':'El camino real brilla mojado entre las quebradas; los carros van más despacio, los mojones gotean y las puertas de Fornost llegan borrosas entre la lluvia.',
"Paths between the downs' farms and the old mine-headings, sheep-worn and sure, climbing to the crests and the observatory ridge.":'Senderos entre las granjas de las quebradas y las viejas bocaminas, gastados por ovejas y seguros, subiendo a las crestas y al lomo del observatorio.',
'Waymarks at the forking.':'Señales en las bifurcaciones.',
'The wind at the top explains why they built high.':'El viento de arriba explica por qué construyeron en alto.',
'Rain runs off the downs in sheets; the mine-headings drip, the gorse is flattened dark, and the walls of Fornost blur into the weather.':'La lluvia corre por las quebradas en sábanas; las bocaminas gotean, la aulaga queda aplastada y oscura, y los muros de Fornost se borran dentro del tiempo.',
'A hard frost grips the North Downs; the peat-pools film, the turf rings underfoot, and smoke from the city hangs level in the still air.':'Una helada dura agarra las Quebradas del Norte; las charcas de turba se películan, el césped suena bajo los pies y el humo de la ciudad queda horizontal en el aire quieto.'
}

cfg = {
'slug':'fornost','region_id':57,'title_es':'Fornost — la llanura que sigue yendo a la capital',
'phrase_es':phrase_es,
'place_translations':place_translations_fornost,
'aspect_es':"""Fornost Erain, la «Norbury de los Reyes», fue la gran capital norteña fortificada del reino de Arthedain, situada en el extremo norte de las Quebradas del Norte. Ahora es una ruina silenciosa y masiva conocida como el Foso de los Muertos, habitada por fantasmas, espectros y memorias de los Dúnedain caídos. Las ruinas se caracterizan por murallas de piedra desmoronadas, salones colapsados y fosos cubiertos de hierba.""",
'aspect_en':"""Fornost Erain, the 'Norbury of the Kings', was once the grand, fortified northern capital of the kingdom of Arthedain, located at the northern end of the North Downs. Now a silent, massive ruin known as Deadmen's Dike, it is haunted by ghosts, wraiths, and the memories of the fallen Dúnedain. The ruins are characterized by crumbling stone ramparts, collapsed halls, and overgrown ditches.""",
'land_fact_es':"""La ficha factual lee correctamente el resultado de 3018: capital muerta, ciudad vasta, memoria dúnadan. Las rotaciones, en cambio, pertenecen a una escritura de 1640 con Fornost todavía vivo. No hay que ocultar esa contradicción: es la clave editorial de la región. Fornost no cayó desde la plenitud; llevaba generaciones vaciándose antes de caer.""",
'land_fact_en':"""The factual record correctly reads the result in 3018: dead capital, vast city, Dúnedain memory. The rotations, by contrast, belong to a 1640 writing with Fornost still alive. That contradiction should not be hidden: it is the region’s editorial key. Fornost did not fall from fullness; it had been emptying for generations before it fell.""",
'entry_ids':['AR-00'],
'ambient_ids':['AR-A1','AR-A2','AR-A3'],
'place_entries':[
 {'ids':['AR-01'],'locs':['dep:loc:462']}, {'ids':['AR-02'],'locs':['dep:loc:477']}, {'ids':['AR-03']}, {'ids':['AR-04']}, {'ids':['AR-05']}, {'ids':['AR-06']}, {'ids':['AR-07']}, {'ids':['AR-08']}, {'ids':['AR-09']}, {'ids':['AR-10']}, {'ids':['AR-11']}, {'ids':['AR-12']}, {'ids':['AR-13']}, {'ids':['AR-14']}, {'ids':['AR-15']}, {'ids':['AR-16'],'locs':['dep:loc:1115']}, {'ids':['AR-17']}, {'ids':['AR-18'],'locs':['dep:loc:1151']}
],
'opening_es':"""Fornost es el país después del imperio, pero no un país muerto. El análogo más claro es el norte de Inglaterra después de Roma: calzadas demasiado buenas, fortines convertidos en refugio de ovejas, muros reutilizados y una población escasa viviendo dentro de una infraestructura pensada para multiplicarla. El perfil curado propone dos lentes complementarias: **Thomas Hardy** para la economía rural que se contrae sin desaparecer, y **M. R. James** para la capital, la casa de los videntes y la ciénaga extraña. La región entera no debe escribirse como James; si todo es amenaza anticuaria, se pierde la mitad del hallazgo.

La unidad emocional está en la desproporción. Plazas para dos mil en pueblos de doscientos; cementerios más grandes que las aldeas; caminos impecables que convergen en una ciudad que no existe; una posada real en medio de una red de posadas muertas. Fornost no cayó desde la altura, sino por agotamiento: las descriptions heredadas ya hablan de casas vacías, contracción y gente que sabía los números antes de la caída militar.

La firma sensorial es piedra bien ajustada sin rodadas recientes, creta blanca, hayedo silencioso, agua clara saliendo del suelo, estrellas de hierro oxidada crujiendo de noche y viento en muralla curva. Lo sobrenatural existe, pero debe ser de filtración: una casa circular abierta al cielo, una ruina que no se nombra, el hecho socialmente aceptado de que dormir dentro del Foso es mala idea.""",
'opening_en':"""Fornost is the country after empire, but not a dead country. The clearest analogue is northern England after Rome: roads far too good for their traffic, fortlets turned into sheep-shelters, reused walls and a sparse population living inside infrastructure designed to multiply it. The curated profile proposes two complementary lenses: **Thomas Hardy** for the rural economy contracting without disappearing, and **M. R. James** for the capital, the seers’ houses and the strange marsh. The whole region must not be written as James; if everything is antiquarian menace, half the discovery is lost.

The emotional unit is disproportion. Squares built for two thousand in villages of two hundred; cemeteries larger than the living settlements; immaculate roads converging on a city that no longer exists; one real inn inside a network of dead inns. Fornost did not fall from its height but through exhaustion: the inherited descriptions already speak of empty houses, contraction and people who knew the numbers before the military fall.

The sensory signature is well-fitted stone without recent wheel-ruts, white chalk, silent beechwood, clear water rising out of the ground, rusted iron stars creaking at night and wind moving along curved curtain-wall. The uncanny exists, but it should be leakage: a circular house open to the sky, a ruin people do not name, the socially accepted fact that sleeping inside the Dike is a bad idea.""",
'ambient_intro_es':"""Las tres piezas compartidas son el sistema completo de la región: caminos que siguen yendo a una capital ausente, números construidos para una población que ya no existe y una ciudad cuyo nombre propio sólo conservan los Dúnedain.""",
'ambient_intro_en':"""The three shared pieces are the region’s complete system: roads still running toward an absent capital, numbers built for a population that no longer exists, and a city whose proper name only the Dúnedain still use.""",
'encounter_intro_es':"""La matriz contiene la base correcta —gente común, montaraces, perros, zorros, aves, animales de labor y ruinas— pero también una anomalía mayor: el Rey Brujo aparece como la fila más fuerte y más peligrosa del encuentro directo, aunque la región lo vincula históricamente con la caída, no con una presencia cotidiana de 3018. Trolls, Tumularios y Mewlips pueden existir como peligros puntuales, pero no deberían poblar cada camino. La lectura siguiente conserva lo configurado usando frecuencia relativa y ritmo horario, sin números.""",
'encounter_intro_en':"""The matrix contains the right base — common folk, Rangers, dogs, foxes, birds, working animals and ruins — but also one major anomaly: the Witch-king appears as the strongest and most dangerous direct-encounter row, although the region ties him historically to the fall rather than to any ordinary presence in 3018. Trolls, Barrow-wights and Mewlips may exist as isolated dangers, but they should not populate every road. The reading below preserves what is configured through relative frequency and time-of-day rhythm, without numbers.""",
'groups_es':[
 ('La llanura que todavía trabaja',['Common Folk','Rangers of the North','Scouts','Solitary Dwarf']),
 ('Paso armado y autoridad ausente',['Armed Patrol','Military Unit','Brigands & Outlaws','Orc Patrol','The Witch king']),
 ('Obras, tumbas y ruinas encontradas',['Arthedain Site','Eriadorian Site','Edain Ruin','Elven Site','Dunlending Site','Burial Sites']),
 ('Perros, zorros y depredadores',['Foxes','Hounds','Sheep Hounds','Wolves','Bears','North Bears','Boars']),
 ('Trolls y muertos que no descansan',['Forest-trolls','Hill-trolls','Cave-trolls','Snow-trolls','Barrow Wights','Mewlips']),
 ('Ganado, presas y animales de campo',['Deer','Elk','Goats','Sheep','Grazing Animals','Hares','Rabbits','Losrandír','Rats']),
 ('Aves, insectos y vida menor',['Birds','Crows','Owls','Gorcrows','Bats','Hornets','Wild Bees','Dumbledoors','Neekerbreekers','Wild Animals']),
 ('Accidente y guarida',['Lair','General Trap'])
],
'groups_en':[
 ('The plain that still works',['Common Folk','Rangers of the North','Scouts','Solitary Dwarf']),
 ('Armed passage and absent authority',['Armed Patrol','Military Unit','Brigands & Outlaws','Orc Patrol','The Witch king']),
 ('Works, tombs, and ruins found',['Arthedain Site','Eriadorian Site','Edain Ruin','Elven Site','Dunlending Site','Burial Sites']),
 ('Dogs, foxes, and predators',['Foxes','Hounds','Sheep Hounds','Wolves','Bears','North Bears','Boars']),
 ('Trolls and the restless dead',['Forest-trolls','Hill-trolls','Cave-trolls','Snow-trolls','Barrow Wights','Mewlips']),
 ('Livestock, prey, and field animals',['Deer','Elk','Goats','Sheep','Grazing Animals','Hares','Rabbits','Losrandír','Rats']),
 ('Birds, insects, and small life',['Birds','Crows','Owls','Gorcrows','Bats','Hornets','Wild Bees','Dumbledoors','Neekerbreekers','Wild Animals']),
 ('Accident and lair',['Lair','General Trap'])
],
'contact_sample_names':['Common Folk','Rangers of the North','Armed Patrol','Brigands & Outlaws','Orc Patrol','Solitary Dwarf'],
'diagnosis_es':"""#### Lo que encaja

Encaja la distinción entre capital caída y comarca viva. Rood, la aldea agrícola, la posada del cruce, el campamento del llano y la casa medio sellada demuestran que Fornost no es una ruina continua: es una tierra fértil subutilizada donde la escala social se contrajo. También encaja la geometría de las obras: las calzadas convergen, los diques forman anillos, el castillo del llano sigue cortando viento y la torre del norte todavía convierte la vista en información.

La casa de los videntes es la excepción perfecta: circular, pulida, incomprensible y reservada. M. R. James debería entrar por esa puerta, no por todas las granjas.

#### Tensiones productivas

La tensión más útil es el contraste entre nombre práctico y nombre heredado. Para la gente común es el Foso de los Muertos; para los Dúnedain sigue siendo Fornost Erain. Esa diferencia permite narrar memoria sin explicarla de más. También es productiva la tensión entre campo fértil y ausencia de manos: no hay maldición sobre la tierra; hay demografía rota.

La red de posadas es la otra tensión: una viva entre dos muertas. Esa economía de fuego intermitente debería ser más importante que la amenaza genérica.

#### Posibles desajustes

La matriz hace del Rey Brujo la presencia más constante y peligrosa de la región. Eso contradice el perfil histórico y el literario: puede ser memoria de la caída, miedo heredado o un evento absolutamente excepcional, pero no el encuentro ordinario de la llanura. Tampoco deberían dominar los trolls, Tumularios y Mewlips; pertenecen a bolsas concretas, tumbas o márgenes, no a la economía general.

Las rotations de `dep:reg:57` son de una era anterior a la caída: corte activa, murallas mantenidas, población contrayéndose. No deben narrarse como presente de 3018 sin marco. Pueden conservarse como memoria de escritura o material histórico, pero la región actual tiene que narrarse desde el resultado: la caída ya ocurrió.

Por último, la ficha `dep:loc:462` describe Fornost activa y ordenada, no la ruina posterior. Es evidentemente una capa de 1640. Lo mismo ocurre en menor medida con Rood: la location insinúa decadencia y guarida de ladrones, mientras la pieza literaria nueva lo muestra todavía funcionando como acopio fluvial.

#### Material literario no cargado, movido o transformado

La oferta vieja `ar01_fornost` no llegó como pieza narrativa, pero su esqueleto de posibilidades sí está cargado en las interacciones de `AR-01`: recorrerla lleva una jornada, acampar al pie del dique es permitido aunque nadie lo recomiende ni diga por qué, y buscar algo concreto sigue teniendo sentido porque nadie saqueó la ciudad a fondo. Lo más interesante es lo que falta: la opción de acampar adentro existe y su respuesta es literalmente silencio. Ese silencio es exactamente la reserva que el perfil pide conservar —no hay que explicarlo, hay que protegerlo. El desafío principal no es agregar más peligros sino ordenar la jerarquía: capital vasta, llanura fértil, pueblos pequeños, fuego intermitente, ruina excepcional.""",
'diagnosis_en':"""#### What fits

The distinction between fallen capital and living country fits. Rood, the farming village, the crossroads inn, the camp on the plain and the half-sealed house prove that Fornost is not continuous ruin: it is underworked fertile land whose social scale has contracted. The geometry of works also fits: roads converge, dikes form rings, the castle of the plain still breaks the wind and the northern tower still turns view into information.

The seers’ houses are the perfect exception: circular, polished, incomprehensible and reserved. M. R. James should enter through that door, not through every farm.

#### Productive tensions

The most useful tension is between practical name and inherited name. To ordinary people it is Deadmen’s Dike; to the Dúnedain it remains Fornost Erain. That difference allows memory to be narrated without overexplaining it. The tension between fertile land and absent hands is also productive: there is no curse on the soil; there is broken demography.

The inn network is the other tension: one living inn between two dead ones. That economy of intermittent fire should matter more than generic threat.

#### Possible mismatches

The matrix makes the Witch-king the most constant and dangerous presence in the region. That contradicts both the historical and literary profile: he may be memory of the fall, inherited fear or an absolutely exceptional event, but not the ordinary encounter of the plain. Nor should trolls, Barrow-wights and Mewlips dominate; they belong in particular pockets, tombs or margins, not in the general economy.

The rotations of `dep:reg:57` belong to an era before the fall: active court, maintained ramparts, population contracting. They must not be narrated as the present of 3018 without framing. They can be preserved as inherited writing or historical material, but the actual region has to be narrated from the outcome: the fall already happened.

Finally, `dep:loc:462` describes active, orderly Fornost rather than the later ruin. It is clearly a 1640 layer. The same occurs to a lesser degree with Rood: the location record suggests decline into a den of thieves, while the newer literary piece shows it still functioning as riverine collection point.

#### Literary material not loaded, moved, or transformed

The old offer `ar01_fornost` did not survive as a narrative piece, but its skeleton of possibilities is loaded in the interactions of `AR-01`: crossing it takes a day, camping at the foot of the dike is allowed though nobody recommends it or says why, and searching for something specific still makes sense because nobody looted the city thoroughly. Most interesting is what is missing: the option of camping inside exists and its answer is literally silence. That silence is exactly the reserve the profile asks to keep — it must not be explained, it must be protected. The main challenge is not to add more dangers but to order hierarchy: vast capital, fertile plain, small villages, intermittent fire, exceptional ruin."""
}

if __name__ == '__main__':
    write_region('/tmp/fornost_extract.json', cfg)
