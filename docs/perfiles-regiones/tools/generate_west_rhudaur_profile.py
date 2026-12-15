import sys
sys.path.insert(0, str((__import__('pathlib').Path(__file__).parent)))
from profile_batch_lib import write_region

phrase_es = {
'Western Rhudaur, where dry-stone farms and working mills survive as remnants of Dúnedain prosperity. Now held by Hillmen allied to the Witch-king; black-pine hills, cold torrents and hollows where darkness falls quickly.':'El oeste de Rhudaur, donde granjas de piedra seca y molinos en funcionamiento sobreviven como restos de la prosperidad dúnadan. Ahora está en manos de Hombres de las Colinas aliados al Rey Brujo: colinas de pinos negros, torrentes fríos y hondonadas donde la oscuridad cae rápido.',
'Dark-pine hills and cold torrents where Dúnedain prosperity used to live. Hillmen allied to the Witch-king now hold the dry-stone farms; hollows where darkness falls fast and the paths lead where they are directed to lead.':'Colinas de pinos oscuros y torrentes fríos donde antes vivía la prosperidad dúnadan. Los Hombres de las Colinas aliados al Rey Brujo ocupan ahora las granjas de piedra seca; hay hondonadas donde la oscuridad cae rápido y senderos que llevan adonde se quiere que lleven.',
'Evergreen Pinefells on the ridges — dense, dark and sinister in the way ancient conifers get when nothing has cleared them for a century. The old Dúnedain farms in the valley-bottoms are occupied now by people with different loyalties.':'Pinares siempreverdes en las lomas —densos, oscuros y siniestros como sólo se vuelven las coníferas antiguas cuando nada las aclara durante un siglo—. Las viejas granjas dúnedain de los fondos de valle están ocupadas ahora por gente de otras lealtades.',
"Boulder-strewn fells on the high ground; better valley-floor farming below it. The geology hasn't changed; the population has changed twice, and the second change brought it into Angmar's orbit.":'Fells sembrados de cantos en lo alto; mejor labranza en el fondo de los valles. La geología no cambió; la población cambió dos veces, y el segundo cambio la metió en la órbita de Angmar.',
'Cold and wet from the east wind that comes off the Misty Mountains without much warmth. The Pinefells catch the cloud and release it as slow drizzle; the valleys are permanently damp.':'Frío y humedad traídos por el viento del este que baja de las Montañas Nubladas sin mucha tibieza. Los pinares atrapan la nube y la devuelven en llovizna lenta; los valles están permanentemente húmedos.',
"Hillmen under Angmar's direction, which means watchers on the roads and information flowing north. The valley-farms are productive; their produce feeds the Witch-king's army rather than Arnor's people.":'Hombres de las Colinas bajo la dirección de Angmar, lo que significa vigías en los caminos e información fluyendo al norte. Las granjas de los valles son productivas; su cosecha alimenta al ejército del Rey Brujo antes que a la gente de Arnor.',
'Grim, broken upland woods of stunted oak, pine and thorn strewn with mossy boulders, cold and ill-tended.':'Bosques altos sombríos y rotos, de roble achaparrado, pino y espino entre cantos musgosos, fríos y mal cuidados.',
'In the Trollshaws and Ettenmoors the trees shelter trolls and worse among the tumbled grey stones.':'En las Trollshaws y los Ettenmoors los árboles cobijan trolls y cosas peores entre las piedras grises caídas.',
'Bleak boulder-strewn moor-hills of grey rock and coarse grass, cold and trackless, where trolls den among the tumbled stones and the wind moans across empty heights.':'Colinas de páramo desoladas, sembradas de cantos, de roca gris y hierba dura, frías y sin huella, donde los trolls hacen guarida entre las piedras caídas y el viento gime sobre alturas vacías.',
'A broken remnant of an old Dunadan road, its stones heaved apart by frost and root, half-reclaimed by heather; a grim and little-mended way where travellers are watched from the hills.':'Resto quebrado de un viejo camino dúnadan, con las piedras levantadas por helada y raíz, medio recuperado por el brezo: una vía sombría y poco reparada donde vigilan al viajero desde las colinas.',
'Barely a trail at all, a lost thread through the black-pine hollows, marked only by old blazes cut in the bark and half healed over by time.':'Apenas una senda, un hilo perdido por las hondonadas de pino negro, marcado sólo por viejas señales cortadas en la corteza y medio cerradas por el tiempo.'
}

cfg = {
'slug':'west-rhudaur','region_id':41,'title_es':'Oeste de Rhudaur — el páramo habitado',
'phrase_es':phrase_es,
'aspect_es':"""Rhudaur es el reino sucesor oriental de Arnor, una tierra áspera y escasamente poblada entre los Ettenmoors, las Trollshaws y el Ángulo. Se extiende desde los Ettenmoors y Ettendales del norte hasta los pinares y las Trollshaws, y luego hacia las tierras bajas onduladas entre el Mitheithel y el Bruinen: una frontera dura de colinas quebradas, bosques de coníferas, valles turbosos y bosques acechados por predadores.""",
'aspect_en':"""Rhudaur is the eastern successor state of Arnor, a rugged, sparsely settled land between the Ettenmoors, the Trollshaws and the Angle. It stretches from the Ettenmoors and Ettendales in the north down through the Pinefells and Trollshaws to the rolling lowlands between the rivers Mitheithel and Bruinen, forming a harsh frontier of jagged hills, evergreen forests, boggy vales and predator-haunted woodlands.""",
'land_fact_es':"""La ficha factual cargada pertenece a Rhudaur entera, no sólo a su mitad occidental. Para esta región importa sobre todo el borde del Mitheithel, los pinares continentales y el paso entre páramo y valle; los Ettenmoors y las Trollshaws aparecen como horizonte ecológico y político, no como paisaje uniforme. Hay que leer la ficha como marco del reino roto, no como descripción exacta de cada legua del oeste.""",
'land_fact_en':"""The factual record loaded here belongs to Rhudaur as a whole, not only to its western half. For this region what matters most is the Mitheithel edge, the continental pinewoods and the passage from moor to valley; the Ettenmoors and Trollshaws are ecological and political horizons, not a uniform local landscape. Read the record as the frame of the broken kingdom, not as an exact description of every league of the west.""",
'entry_ids':['WRH-00'],
'ambient_ids':['RH-A1','RH-A2','RH-A3'],
'place_entries':[
 {'ids':['RH-20'],'title_es':'El vado del puente roto','title_en':'The ford of the broken bridge'},
 {'ids':['RH-21'],'title_es':'El vado neutral','title_en':'The neutral ford'},
 {'ids':['RH-01']}, {'ids':['RH-02']}, {'ids':['RH-04']}, {'ids':['RH-05']},
 {'ids':['RH-08']}, {'ids':['RH-11']}, {'ids':['RH-12']}, {'ids':['RH-15']},
 {'ids':['RH-W1'],'locs':['dep:loc:587']}, {'ids':['RH-W2']}, {'ids':['RH-W4']},
 {'ids':['RH-19'],'title_es':'El llano de la feria','title_en':'The fair field'},
 {'ids':['RH-W5']}
],
'opening_es':"""El oeste de Rhudaur es páramo inglés llevado a la Tierra Media: Brontë, Machen y el perro de los Baskerville, pero con una diferencia decisiva. El tema no es el brezo sino un reino que todavía se reconoce. Las ruinas no son élficas ni remotas: son casas de postas, molinos, torres, aldeas y puentes hechos por Hombres hace mil años. El viajero entiende para qué servía cada cosa, y eso es peor que no entenderlo. Una torre élfica es misterio; una casa de postas vacía es sólo una casa de postas vacía.

Aquí el paquete de Rhudaur se vuelve continental. La nieve cuaja, el invierno cierra el páramo y Nothva Rhaglaw es lo más parecido a una capital que queda. No es una región vacía como Minhiriath ni una región bien como el sur de Arthedain: es una tierra habitada por tres clases de gente que se evitan —Hombres de las Colinas en aldeas empalizadas, bandidos pobres y asustados bajo los techos que quedan, y muy pocos montaraces en los sitios que nadie usa—.

La firma sensorial es peatonal y corporal: turba negra a la altura del pecho, viento en las alturas, ovejas sin pastor, pinos viejos, piedra seca, humo de turba o leña, agua rápida y fría en el vado. El miedo no debería ser óptico ni grandilocuente: es la sensación de ser observado desde una loma, la conversación que se corta, el sendero que inexplicablemente conduce al sitio correcto para emboscar. Y sin embargo hay hospitalidad real: un asiento junto al fuego, comida escasa compartida, un anciano que recita genealogías, una feria una vez al año donde el país entero parece volver a existir.""",
'opening_en':"""Western Rhudaur is the English moor carried into Middle-earth: Brontë, Machen and the Hound of the Baskervilles, but with one decisive difference. The subject is not the heather but a kingdom that can still be recognised. The ruins are neither Elvish nor remote: they are posting-houses, mills, towers, villages and bridges made by Men a thousand years ago. The traveller understands what each thing was for, and that is worse than not understanding. An Elvish tower is mystery; an empty posting-house is merely an empty posting-house.

Here the Rhudaur package becomes continental. Snow settles, winter closes the moor and Nothva Rhaglaw is the nearest thing to a capital that remains. This is not an empty region like Minhiriath nor a healthy one like South Arthedain: it is inhabited by three kinds of people who avoid one another — Hillmen in palisaded villages, poor frightened bandits beneath the surviving roofs, and very few Rangers in the places nobody uses.

The sensory signature is pedestrian and bodily: black peat at chest height, wind on the heights, shepherdless sheep, old pines, dry stone, peat- or wood-smoke, fast cold water at the ford. Fear should not be optical or grandiloquent: it is the sense of being watched from a hillside, a conversation cutting short, a path inexplicably leading to the right place for an ambush. And yet there is real hospitality: a seat by the fire, scarce food shared, an elder reciting genealogies, and once a year a fair where the whole country seems briefly to exist again.""",
'ambient_intro_es':"""Las tres piezas compartidas no pertenecen sólo al oeste: son el suelo elemental de todo Rhudaur. La turba gobierna los pies, preserva lo caído y convierte las ovejas sueltas en una compañía engañosa.""",
'ambient_intro_en':"""The three shared pieces do not belong only to the west: they are the elemental ground of all Rhudaur. Peat governs the feet, preserves whatever falls, and turns loose sheep into deceptive company.""",
'encounter_intro_es':"""La matriz combina una base plausible —Hombres de las Colinas, bandidos, lobos, trolls, ganado y fauna de páramo— con varias filas que levantan preguntas fuertes: minas como presencia estructural, colonos gondorianos casi tan presentes como la gente local, Dúnedain demasiado uniformes y demasiadas clases de no-muertos para una región cuyo horror editorial debería ser social antes que sobrenatural. La lectura siguiente conserva lo configurado usando frecuencia relativa y ritmo horario, sin números. Casi todas las entidades pueden aparecer como rastro, humo, huellas, figura lejana, actividad observada o contacto directo; esas formas no se repiten salvo cuando cambian el sentido del encuentro.""",
'encounter_intro_en':"""The matrix combines a plausible base — Hillmen, bandits, wolves, trolls, livestock and moorland fauna — with several rows that raise hard questions: mines as a structural presence, Gondorian settlers almost as present as the local people, Dúnedain flattened into the same frequency as everything else, and too many kinds of undead for a region whose editorial horror should be social before supernatural. The reading below preserves what is configured through relative frequency and time-of-day rhythm, without numbers. Almost every entity may appear as track, smoke, footprints, distant figure, observed activity or direct contact; those forms are not repeated unless they change the meaning of the encounter.""",
'groups_es':[
 ('Trabajo, piedra y ruina funcional',['Mines & Diggings','Cultirith Patrol','General Trap']),
 ('Los pueblos de la colina',['Hillmen of Rhudaur','Hillmen','Stoors (River Hobbits)','Hobbits']),
 ('Poderes, paso y noticias',['Dúnedain','Rangers of the North','Gondorian settlers','Northmen','Dunlendings','Merchants & Traders','Dwarves','Scout Elves','Spies']),
 ('La sombra del camino',['Brigands & Outlaws','Thieves & Smugglers','Common Orcs']),
 ('Depredadores de páramo y pinar',['Dire Wolves','Wolves','Grey Wolves','Foxes','Black Bears','Bears','Boars','Gích','Shaking Asps','Snakes']),
 ('Ganado, presas y vida de pastizal',['Deer','Losrandír','Elk','Goats','Sheep','Grazing Animals','Rabbits','Hares','Wild Animals','Fish']),
 ('Aves, insectos y vida menor',['Birds','Waterfowl','Squirrels','Crows','Hornets','Wild Bees','Serganka','Rats','Bats','Owls']),
 ('Trolls, fantasmas y lo que no debería dominar',['Forest-trolls','Hill-trolls','Stone-trolls','Ghosts','Undead','Natural Hazards'])
],
'groups_en':[
 ('Work, stone, and functional ruin',['Mines & Diggings','Cultirith Patrol','General Trap']),
 ('The peoples of the hills',['Hillmen of Rhudaur','Hillmen','Stoors (River Hobbits)','Hobbits']),
 ('Powers, passage, and news',['Dúnedain','Rangers of the North','Gondorian settlers','Northmen','Dunlendings','Merchants & Traders','Dwarves','Scout Elves','Spies']),
 ('The shadow of the road',['Brigands & Outlaws','Thieves & Smugglers','Common Orcs']),
 ('Predators of moor and pinewood',['Dire Wolves','Wolves','Grey Wolves','Foxes','Black Bears','Bears','Boars','Gích','Shaking Asps','Snakes']),
 ('Livestock, prey, and grassland life',['Deer','Losrandír','Elk','Goats','Sheep','Grazing Animals','Rabbits','Hares','Wild Animals','Fish']),
 ('Birds, insects, and small life',['Birds','Waterfowl','Squirrels','Crows','Hornets','Wild Bees','Serganka','Rats','Bats','Owls']),
 ('Trolls, ghosts, and what should not dominate',['Forest-trolls','Hill-trolls','Stone-trolls','Ghosts','Undead','Natural Hazards'])
],
'contact_sample_names':['Hillmen of Rhudaur','Hillmen','Dúnedain','Rangers of the North','Gondorian settlers','Brigands & Outlaws','Merchants & Traders','Scout Elves','Stoors (River Hobbits)'],
'diagnosis_es':"""#### Lo que encaja

Encaja con fuerza el páramo reconocible. El molino que sigue girando, el puente sin camino, la torre ocupada por una familia, la bield, la aldea sin nombre y el vado con estribos rotos forman una sola lógica: ruina humana, práctica y melancólica. No son decorados góticos; son infraestructura de un reino cuyo mantenimiento desapareció. También encaja el invierno como destino social: cerrar el país durante meses convierte la hospitalidad en una obligación moral y no en una cortesía.

Nothva Rhaglaw es la pieza que distingue al oeste del resto de Rhudaur. Da precios, mercado, herrería, reposición y una regla social legible: se puede comerciar, pero no se puede hablar bien de Arthedain ni de los montaraces. Los dos vados nuevos completan muy bien esa economía: uno es infraestructura rota, el otro neutralidad deliberada.

#### Tensiones productivas

La tensión más útil es la triple ocupación. Hombres de las Colinas, bandidos y montaraces deberían leerse como geometría social antes que como tabla de combate: quién tiene techo, quién tiene fuego, quién tiene información, quién evita a quién. Los bandidos del máster no son villanos; son gente pobre y asustada que ocupa edificios. La matriz sí reconoce bandidos, pero corre el riesgo de volverlos abstractamente hostiles si se usa sin contexto.

Los trolls y los lobos pueden funcionar como rumor de altura y borde, sobre todo porque las Trollshaws están cerca. Pero no deberían borrar el miedo cotidiano: vigilancia de caminos, silencio político, peaje, invierno, aislamiento.

#### Posibles desajustes

El mayor desajuste es la presencia estructural de **minas y excavaciones**. El máster de Rhudaur no construye una economía minera del oeste; si existen, deberían ser hushes, canteras pequeñas o excavaciones puntuales, no el rasgo más constante del viaje. Los **colonos gondorianos** también son sospechosos: en 3018 su presencia tan visible en Rhudaur occidental exige explicación de frontera, guarnición o error de herencia. Lo mismo ocurre con los Dúnedain configurados como fondo ordinario: los montaraces existen, pero deberían ser raros, parcos y prácticamente invisibles.

Los fantasmas y no-muertos están cargados con demasiada fuerza para una región cuyo uncanny debería venir de turba, ruina humana y vigilancia. Pueden existir, pero como excepción localizada, no como clima general. Por último, la distinción entre `Dúnedain` y `Rangers of the North` necesita claridad conceptual: si los dos significan lo mismo aquí, hay duplicación; si no, hay que explicar qué significa cada fila.

También hay una contradicción temporal en el centro de las rotaciones. Hablan como si el gobierno y la cadena de suministro del Rey Brujo siguieran activos —Hombres de las Colinas aliados a él, vigías mandando información al norte, cosechas alimentando a su ejército— mientras el paquete de Rhudaur describe la realidad posterior a Angmar, mil años después: los Hombres de las Colinas se quedaron porque esta siempre fue su tierra, y de Angmar no hablan. La región no debería borrar esa historia, pero tampoco comportarse como si Carn Dûm siguiera siendo la capital operativa.

#### Material literario no cargado, movido o transformado

La mayor ausencia es la dimensión cultural de los Hombres de las Colinas: el cuentapalabras, el robo reglado de ganado, los montaraces como presencia específica y el ganado suelto quedaron fuera de la carga actual. El pinar `RH-W3` también falta como pieza propia, aunque parte de su materia quedó absorbida por el bosque/bioma. Las ofertas viejas del molino, la torre, la recitación, el robo, el ermitaño y la feria aparecen como material legacy no cargado; conviene decidir si deben convertirse en interactions nuevas o si fueron sustituidas deliberadamente.""",
'diagnosis_en':"""#### What fits

The recognisable moor fits strongly. The mill still turning, the bridge without a road, the tower occupied by a family, the bield, the nameless village and the ford with broken abutments form one logic: human, practical and melancholy ruin. They are not Gothic decorations; they are the infrastructure of a kingdom whose maintenance disappeared. Winter as social destiny also fits: closing the country for months turns hospitality into a moral obligation rather than a courtesy.

Nothva Rhaglaw is the piece that distinguishes the west from the rest of Rhudaur. It provides prices, market, smithy, resupply and a legible social rule: one may trade, but one may not speak well of Arthedain or the Rangers. The two new fords complete that economy very well: one is broken infrastructure, the other deliberate neutrality.

#### Productive tensions

The most useful tension is the triple occupation. Hillmen, bandits and Rangers should read as social geometry before combat table: who has a roof, who has fire, who has information, who avoids whom. The master’s bandits are not villains; they are poor frightened people occupying buildings. The matrix does recognise bandits, but it risks making them abstractly hostile if used without context.

Trolls and wolves can work as rumour of height and edge, especially because the Trollshaws are near. But they should not erase everyday fear: watched roads, political silence, tolls, winter and isolation.

#### Possible mismatches

The largest mismatch is the structural presence of **mines and diggings**. The Rhudaur master does not build a western mining economy; if they exist, they should be hushes, small quarries or isolated workings, not the most constant feature of travel. **Gondorian settlers** are also suspicious: in 3018 such visible presence in western Rhudaur requires a frontier, garrison or inheritance explanation. The same is true of Dúnedain configured as ordinary background: Rangers exist, but they should be rare, laconic and practically invisible.

Ghosts and undead are loaded too strongly for a region whose uncanniness should come from peat, human ruin and surveillance. They can exist, but as localised exceptions rather than general climate. Finally, the distinction between `Dúnedain` and `Rangers of the North` needs conceptual clarity: if both mean the same thing here, they duplicate one another; if not, each row must be explained.

There is also a temporal contradiction at the centre of the rotations. They speak as though the Witch-king’s rule and supply-chain were still active — Hillmen allied to him, watchers sending information north, produce feeding his army — while the Rhudaur package describes the post-Angmar reality a millennium later: the Hillmen remained because this was always their land, and they do not speak of Angmar. The region should not erase that history, but neither should it behave as though Carn Dûm were still the operational capital.

#### Literary material not loaded, moved, or transformed

The largest absence is the cultural dimension of the Hillmen: the word-counter, the regulated cattle raid, Rangers as a specific presence and loose cattle are all outside the current load. The pinewood `RH-W3` is also missing as a piece of its own, though part of its matter was absorbed into the forest/biome record. The old offers of the mill, tower, reciter, raid, hermit and fair appear as unloaded legacy material; it remains to decide whether they should become new interactions or were deliberately superseded."""
}

if __name__ == '__main__':
    write_region('/tmp/west_rhudaur_extract.json', cfg)
