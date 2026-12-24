import sys
sys.path.insert(0, str((__import__('pathlib').Path(__file__).parent)))
from profile_batch_lib import write_region

phrase_es = {
"Hollin — the empty land of the holly-trees west of Moria, where the Noldor once made a beautiful realm in exile and only the hollies and the buried stones remember it.":"Hollin — la tierra vacía de los acebos al oeste de Moria, donde los Noldor hicieron una vez un reino hermoso en el exilio y sólo los acebos y las piedras enterradas lo recuerdan.",
"Low ridges of broken stone crowned with dark holly; the three peaks of Moria close the eastern sky, and the old Elven road still runs beneath the heather toward the shut doors.":"Lomadas bajas de piedra rota coronadas de acebos oscuros; los tres picos de Moria cierran el cielo oriental, y el viejo camino élfico todavía corre bajo el brezal hacia las puertas cerradas.",
"The streams are thin or dry — the Sirannon's course is a thread of red-stained stones, and where its water was dammed long ago the land was changed and never healed.":"Los arroyos son finos o están secos — el cauce del Sirannon es un hilo de piedras manchadas de rojo, y donde su agua fue represada hace mucho la tierra cambió y nunca sanó.",
"A clean cold country under a wide sky; the wind comes off the mountains keen and clear, and the missing birds leave the air strangely bare.":"Un país limpio y frío bajo un cielo amplio; el viento baja afilado y claro de las montañas, y los pájaros que faltan dejan el aire extrañamente desnudo.",
"At Ost-in-Edhil the city is read in mounds, buried lines and one façade out of true; travellers camp where the jewel-smiths once worked.":"En Ost-in-Edhil la ciudad se lee en lomas, líneas enterradas y una fachada fuera de plomo; los viajeros acampan donde una vez trabajaron los herreros de joyas.",
"At dawn in winter the hollies are crowned with light and red berries, and the snowy peaks stand ahead like the doors of the world — the most beautiful hour in a sad land.":"En los amaneceres de invierno los acebos se coronan de luz y bayas rojas, y los picos nevados se alzan adelante como las puertas del mundo — la hora más hermosa de una tierra triste.",
"Eregion in winter is Hollin naked — holly dark against the snow, red berries like drops of blood, and the mountain wall closing the east.":"Eregion en invierno es Hollin desnuda — acebo oscuro contra la nieve, bayas rojas como gotas de sangre y la muralla de montaña cerrando el este.",
"Snow lies long in Eregion; it fills the hollows of the old road and crowns every ridge, and the high peaks burn white against the sky.":"La nieve dura mucho en Eregion; llena las hondonadas del viejo camino y corona cada cresta, y los picos altos arden blancos contra el cielo.",
"The cold of Eregion is a mountain cold, thin and bright; it comes down off the snows and the empty land rings with it.":"El frío de Eregion es un frío de montaña, fino y luminoso; baja de las nieves y la tierra vacía resuena con él.",
"A cold clear dawn reveals the holly-hills crowned with dark leaves and red berries, and the snowy mountain-peaks stand ahead beyond them.":"Un amanecer frío y claro revela las colinas de acebo coronadas de hojas oscuras y bayas rojas, y más allá se alzan los picos nevados de las montañas.",
"The wind drops and the land holds its breath.":"El viento cae y la tierra contiene la respiración.",
"Low holly-trees crown the stony hills — Hollin the Elves called this land, for the hollies that were its mark.":"Acebos bajos coronan las colinas pedregosas — Hollin la llamaban los Elfos, por los acebos que eran su marca.",
"Their dark leaves catch the sun and their berries glow red as drops of blood on a clear day.":"Sus hojas oscuras atrapan el sol y sus bayas brillan rojas como gotas de sangre en un día claro.",
"Bare ridges and long slopes of broken stone rise toward the mountain wall.":"Crestas desnudas y largas laderas de piedra rota suben hacia la muralla de las montañas.",
"From the high ground the three peaks of Moria stand ahead between the drifting clouds.":"Desde lo alto, los tres picos de Moria se ven adelante entre las nubes que pasan.",
"Snow lies on the high ridges of Eregion and clouds blow low across the passes.":"La nieve cubre las crestas altas de Eregion y las nubes pasan bajas por los puertos.",
"The holly shows black against the white slopes and the land is silent.":"El acebo se recorta negro contra las laderas blancas y la tierra está en silencio.",
"The wind drops and shifts at dawn and the cold is sharp and clear; every stone casts a blue shadow, and the air smells of the high snows.":"El viento cae y cambia al amanecer, y el frío es afilado y claro; cada piedra proyecta una sombra azul, y el aire huele a las nieves altas.",
"The old Elven road runs west of the mountains toward the buried doors — grass-grown and rutted now, but its line is still true under the heather, and it ends at the Walls of Moria.":"El viejo camino élfico corre al oeste de las montañas hacia las puertas enterradas — cubierto de hierba y rodadas ahora, pero su línea sigue siendo exacta bajo el brezal, y termina en los Muros de Moria.",
"The old road is a pale line under frost; the holly-berries are the only red thing in a white and silent land, and the mountains ahead are walls of winter.":"El viejo camino es una línea pálida bajo la escarcha; las bayas de acebo son lo único rojo en una tierra blanca y silenciosa, y las montañas de adelante son murallas de invierno.",
"Paths follow the old watercourses toward the mountain's feet; the Sirannon's bed is a thread of brown, red-stained stones, and no bird moves in the empty sky above it.":"Las sendas siguen los viejos cursos de agua hacia los pies de la montaña; el lecho del Sirannon es un hilo de piedras pardas, manchadas de rojo, y ningún pájaro se mueve en el cielo vacío que hay encima.",
"Rain sweeps over the bare ridges and runs in the dry courses of the streams; for an hour the dead land drinks, then is barren and silent again.":"La lluvia barre las crestas desnudas y corre por los cauces secos de los arroyos; durante una hora la tierra muerta bebe, y después vuelve a quedar yerma y silenciosa."
}

cfg = {
'slug':'eregion','region_id':70,'title_es':'Eregion','output_relpath':'finales/eregion.md',
'phrase_es':phrase_es,
'aspect_es':"""Hollin es el resto vacío de Eregion: pastizales ondulados, lomadas de piedra rota y acebos oscuros al oeste de Moria, cruzados por caminos cuyas piedras enterradas recuerdan un reino y no a un pueblo vivo. En la T.E. 3018 no queda aquí ningún reino noldorin. Ost-in-Edhil es ruina y memoria; la tierra conserva el trazado de quienes la hicieron hermosa, pero no su sociedad.""",
'aspect_en':"""Hollin is the empty remnant of Eregion: rolling grassland, broken ridges and dark hollies west of Moria, crossed by roads whose buried stones remember a kingdom rather than a living people. In TA 3018 no Noldorin realm endures here. Ost-in-Edhil is ruin and memory; the land keeps the plan of those who made it beautiful, but not their society.""",
'land_fact_es':"""La ficha factual fue reencuadrada en esta pasada. El material heredado describía el reino noldorin de la Segunda Edad como presente político y demográfico; ahora ese material queda como memoria, arqueología y causa del trazado visible. Eregion no está muerta como ecosistema —hay ciervos, liebres, zorros, insectos y agua viva en algunas hondonadas—, pero está vacía como sociedad.""",
'land_fact_en':"""The factual record was reframed in this pass. The inherited material described the Second-Age Noldorin realm as a political and demographic present; that material now remains as memory, archaeology and the cause of the visible plan. Eregion is not dead as an ecosystem — there are deer, hares, foxes, insects and living water in some hollows — but it is empty as a society.""",
'entry_ids':['E-00'],
'ambient_ids':['E-A1'],
'ambient_intro_es':"""Esta pieza no es un lugar: es la regla perceptiva de toda la región. Eregion sigue teniendo vida animal, pero una clase entera de voces fue retirada del aire. La ausencia de pájaros no convierte el país en un desierto zoológico; lo convierte en un paisaje donde el oído empieza a buscar y no encuentra.""",
'ambient_intro_en':"""This piece is not a place: it is the perceptual rule of the whole region. Eregion still has animal life, but one whole order of voices has been removed from the air. The absence of birds does not turn the country into a zoological desert; it turns it into a landscape where the ear begins to search and finds nothing.""",
'place_entries':[
 {'ids':['E-01']},
 {'ids':['E-02'],'title_es':'Los túmulos verdes — un barrio enterrado','title_en':'The green mounds — a buried quarter'},
 {'ids':['E-03']},
 {'ids':['E-04']},
 {'ids':['E-05']},
 {'ids':['E-06']},
 {'ids':['E-07'],'locs':['dep:loc:1098'],'title_es':'Ost-in-Edhil — la ciudad leída','title_en':'Ost-in-Edhil — the readable city'},
 {'ids':['E-08']},
 {'ids':['E-10']},
 {'ids':['E-11']}
],
'opening_es':"""**Mood: la elegía expuesta — una tierra abierta y hermosa donde la ausencia se vuelve presencia.**

Eregion no es una tierra muerta. Es peor y más fino que eso: una tierra hermosa que sigue funcionando sin la gente que la hizo. La hierba crece, los acebos maduran, el agua corre donde puede, los ciervos pastan y los insectos zumban en verano. A primera vista el viajero entra en un país aliviado después del terreno quebrado: suelo parejo, viento más alto que corporal, líneas verdes, montañas limpias al este. Tarda un día o dos en entender que la mejora tiene una falla. **No hay pájaros.** No es un mundo sin vida: es un mundo al que le falta una categoría entera de vida visible. El cielo está vacío de una manera que no se puede mirar directamente, y por eso se mira todo lo demás.

En 3018 Eregion no es un reino élfico en decadencia: es Hollin, el resto vacío de un reino terminado hace mil trescientos años. Ost-in-Edhil no tiene barrios ocultos ni artesanos sobrevivientes ni una comunidad reducida esperando ser encontrada. Tiene lomas con esquinas, bodegas selladas, hiedra, humedad, una fachada fuera de plomo y líneas enterradas que todavía ordenan el paso. La amistad con Khazad-dûm pertenece a la Segunda Edad; el camino hacia las puertas sigue existiendo porque la piedra y los acebos lo conservan, no porque haya tráfico que lo sostenga. **Lo que queda de Eregion no es su pueblo: es su medida.**

Por eso la región no debe escribirse como un cementerio gótico lleno de espectros. Su encantamiento es sobrio: residuo, percepción, imposibilidad sensorial nunca confirmada. La hondonada realmente descansa; el estanque quizá devuelve una cara equivocada; el patio de los tejos no muestra nada y sin embargo pesa más que muchos monstruos. Nada habla. Nada se presenta como prueba. La región actúa sobre quien la atraviesa porque fue hecha con demasiada precisión y abandonada con demasiada violencia para volver a ser sólo paisaje.

El máster asigna una lente gótica —**Poe, Machen, Blackwood**— y esta pasada la adopta como lente de diseño, no como cita dentro del mundo. **Poe** aporta la percepción que se vuelve obsesión: una ausencia pequeña que, una vez notada, desordena todo el campo sensorial. **Machen** aporta lo antiguo latente en la tierra, no como explicación ocultista sino como sospecha de que el paisaje conserva usos que el presente ya no entiende. **Blackwood** aporta la naturaleza vasta y aparentemente benigna que altera el ánimo sin mostrar un rostro. Sobre esa presión corre una superficie pastoral: hierba, brezo, bayas rojas, luz de invierno, agua buena donde la hondonada la guarda.

La firma sensorial es viento alejado, hierba contra las botas, insectos en el aire bajo, hojarasca de acebo, piedra húmeda, hiedra, polvo de mampostería, el sonido demasiado grande del propio cuerpo. Los murciélagos del atardecer importan porque no son pájaros: alas sin canto. Las abejas importan porque a veces están y a veces no, y esa ambigüedad vale más que una segunda ausencia declarada. La belleza no redime la pérdida; la expone.

Las historias naturales de esta región son de atención y de cruce: un viajero que tarda en entender qué falta; una liebre que rompe la hierba y por un instante parece un acontecimiento; un campamento demasiado bueno para abandonarlo; una ciudad que obliga a caminar por calles invisibles; un extranjero o un bandido cuya sola presencia parece una violación del silencio; un enano solitario midiendo nombres viejos contra una puerta que ya no responde; una noche en la que no pasa nada y precisamente por eso el viajero sale cambiado.""",
'opening_en':"""**Mood: the exposed elegy — an open and beautiful land where absence becomes presence.**

Eregion is not a dead land. It is worse and finer than that: a beautiful land still functioning without the people who made it. Grass grows, hollies ripen, water runs where it can, deer graze and insects hum in summer. At first sight the traveller enters a relieving country after broken ground: even footing, wind lifted away from the body, green lines, clean mountains to the east. It takes him a day or two to understand that the improvement has a flaw. **There are no birds.** This is not a world without life: it is a world missing one entire category of visible life. The sky is empty in a way that cannot be looked at directly, and therefore everything else is looked at instead.

In 3018 Eregion is not an Elvish realm in decline: it is Hollin, the empty remnant of a realm ended thirteen hundred years ago. Ost-in-Edhil has no hidden districts, no surviving craftsmen, no diminished community waiting to be found. It has mounds with corners, sealed cellars, ivy, damp, one façade out of true and buried lines still ordering the traveller’s step. The friendship with Khazad-dûm belongs to the Second Age; the road toward the doors still exists because stone and holly preserve it, not because any traffic sustains it. **What remains of Eregion is not its people: it is its measure.**

For that reason the region must not be written as a gothic cemetery crowded with spectres. Its enchantment is restrained: residue, perception, sensory impossibility never confirmed. The hollow genuinely gives rest; the pool perhaps returns the wrong face; the yew court shows nothing and yet weighs more than many monsters. Nothing speaks. Nothing presents itself as proof. The region acts upon the person crossing it because it was made with too much precision and abandoned with too much violence ever to become mere landscape again.

The master assigns a gothic lens — **Poe, Machen, Blackwood** — and this pass adopts it as a design lens, never as an in-world citation. **Poe** supplies perception turning into obsession: a small absence which, once noticed, disorders the whole sensory field. **Machen** supplies antiquity latent in the land, not as occult explanation but as the suspicion that the landscape preserves uses the present no longer understands. **Blackwood** supplies vast, apparently benign nature altering the mind without showing a face. Over that pressure runs a pastoral surface: grass, heather, red berries, winter light, good water where a hollow keeps it.

The sensory signature is distant wind, grass against the boots, insects in the lower air, holly leaf-litter, wet stone, ivy, masonry dust, the too-loud sound of one’s own body. The bats of dusk matter because they are not birds: wings without song. The bees matter because sometimes they are present and sometimes they are not, and that ambiguity is worth more than a second declared absence. Beauty does not redeem the loss; it exposes it.

The natural stories of this region are stories of attention and crossing: a traveller slow to understand what is missing; a hare breaking the grass and for an instant becoming an event; a camp too good to abandon; a city that makes him walk down invisible streets; a foreigner or brigand whose mere presence feels like a violation of the silence; a solitary dwarf measuring old names against a door that no longer answers; a night in which nothing happens and precisely for that reason the traveller comes out changed.""",
'encounter_intro_es':"""La matriz corregida debe leerse como parte del mood: Eregion no está vacía de animales, pero el vacío domina el ritmo. Los pájaros salieron por completo; los pueblos de la Segunda Edad salieron porque ya no existen como presente; trolls, leones moteados, arañas gigantes y fauna MERP exótica salieron porque convertían el silencio en zoológico. Lo que queda es vida ordinaria y contenida —presas, pequeños depredadores, insectos, alas nocturnas de murciélago— más unas pocas intrusiones humanas o enanas explicables. Nada de esto debería aparecer tan seguido como para convertir la región en un desfile. Cuando algo cruza la hierba, se nota porque el silencio llevaba horas siendo la norma.""",
'encounter_intro_en':"""The corrected matrix should be read as part of the mood: Eregion is not empty of animals, but emptiness dominates the rhythm. Birds were removed entirely; the peoples of the Second Age were removed because they no longer exist as a present; trolls, spotted lions, giant spiders and exotic MERP fauna were removed because they turned the silence into a zoo. What remains is ordinary contained life — prey, small predators, insects, the nocturnal wings of bats — plus a few explicable human or dwarven intrusions. None of this should appear often enough to turn the region into a parade. When something crosses the grass, it is noticed because silence has been the rule for hours.""",
'groups_es':[
 ('Presas y vida del pasto',['Hares','Rabbits','Deer','Dappled Deer','Elk','Boars','Goats']),
 ('Vida menor de acebos, agua y ruina',['Squirrels','Fish','Rats','Snakes','Wild Bees','Hornets','Cliff Hornets','Bats']),
 ('Depredadores reales pero raros',['Foxes','Madratines','Wolves','Red Wolves','Bears']),
 ('Paso contemporáneo excepcional',['Brigands & Outlaws','Foreigners','Dwarves','Solitary Dwarf','The wanderers'])
],
'groups_en':[
 ('Prey and life of the grass',['Hares','Rabbits','Deer','Dappled Deer','Elk','Boars','Goats']),
 ('Small life of hollies, water and ruin',['Squirrels','Fish','Rats','Snakes','Wild Bees','Hornets','Cliff Hornets','Bats']),
 ('Real but rare predators',['Foxes','Madratines','Wolves','Red Wolves','Bears']),
 ('Exceptional contemporary passage',['Brigands & Outlaws','Foreigners','Dwarves','Solitary Dwarf','The wanderers'])
],
'contact_sample_names':['Solitary Dwarf'],
'contact_interaction_ids':{
 'Solitary Dwarf':['cnt:d3eff0de-0457-40d7-8bb1-541ac33d5791:sit:sole']
},
'legacy_notes':{
 'e04_second_night':{'es':'La oferta legacy no se perdió: fue transformada en las opciones cargadas de `E-04`, donde la segunda noche obliga a elegir entre seguir viaje, descansar de verdad o mirar el reborde.','en':'The legacy offer was not lost: it was transformed into the loaded options of `E-04`, where the second night forces a choice between going on, truly resting, or looking at the rim.'},
 'e05_look_in':{'es':'La oferta legacy no se perdió: quedó convertida en la decisión de `E-05` entre apartar la vista y seguir mirando el agua.','en':'The legacy offer was not lost: it became the `E-05` decision between looking away and continuing to look into the water.'},
 'e08_stay':{'es':'La oferta legacy no se perdió: quedó convertida en la decisión de `E-08` entre salir del patio y sentarse contra el muro norte.','en':'The legacy offer was not lost: it became the `E-08` decision between leaving the court and sitting against the north wall.'}
},
'diagnosis_es':"""#### Lo que encaja

Encaja con fuerza la ausencia acotada. Eregion no es una tierra sin fauna: es una tierra sin pájaros. La diferencia importa. Si faltaran todos los animales, la región sería un yermo simple; faltando una sola clase de voces, el viajero tarda en notar el agujero y después no puede dejar de escucharlo. Ciervos, liebres, zorros, insectos y murciélagos sostienen la superficie viva. Esa vida es precisamente lo que permite que el silencio del aire se vuelva visible.

También encaja la escalera perceptiva de los lugares. Entrada, cinturón de acebos, túmulos, escalera, hondonada, estanque, acebar, ciudad y patio no son atracciones independientes: son grados de lectura. Primero el cuerpo descansa; después el pie reconoce firmeza; después la hierba muestra geometría; después la geometría empieza a parecer intención. Ost-in-Edhil concentra esa progresión sin necesidad de fantasmas.

La hondonada canónica funciona porque ofrece verdadero descanso. No toda la región debe ser una trampa. El estanque y el patio pesan más porque la hondonada no miente: Eregion puede consolar, y esa consolación hace más inquietantes los lugares donde la percepción se tuerce.

#### Correcciones aplicadas en esta pasada

`dep:reg:70` fue reencuadrado a la Tercera Edad. El reino noldorin, Celebrimbor, la Gwaith-i-Mírdain, los campos cultivados, la población élfica y el comercio vivo con Khazad-dûm quedaron como pasado material y causa de la forma del paisaje. La ficha ya no debe narrar una sociedad que no existe en 3018.

`E-A1` fue corregido: ya no dice que no haya fauna. La regla canónica es ornitológica. La vida animal ordinaria permanece, pero el aire perdió voces y vuelos. El detalle de las abejas quedó como ambigüedad local —a veces no se las ve trabajar las flores—, no como una segunda ley ecológica.

`E-02` dejó de ser «una ciudad entera» paralela a Ost-in-Edhil. Ahora es un conjunto habitado menor, un barrio o asentamiento dependiente convertido en lomas. Así la gran ciudad conserva su escala y la región no se llena de metrópolis enterradas.

`E-09` fue retirada como duplicado contaminado de `E-04`. Las dos fichas se llamaban igual y estaban ancladas al mismo punto, pero una era refugio verdadero y la otra refugio aparente con sueño demasiado profundo. La hondonada canónica es `E-04`; el descanso verdadero no debe degradarse en trampa explícita.

`E-10` y `E-11` fueron reescritas bilingüemente. Ya no son lemas abstractos sobre la piedra y la idea: tienen distancia, viento, liquen, vista, uso del viajero y una función dentro de la arqueología de la región.

Tres outcomes que decían «ver secreto» fueron reescritos como resultados narrativos. La ficha puede seguir teniendo secreto estructural, pero el texto que recibe el viajero ya no rompe el mundo con una instrucción editorial.

La región también estaba mecánicamente habitada aunque el texto la declarara vacía: `population_ratio` seguía en el punto medio y la densidad de encuentros era la de una provincia activa. En seeds quedó sin población regional y con una densidad baja. Con tres fases diarias eso hace que la mayoría de los días no tenga ningún encuentro visible; cuando algo aparece, rompe una norma sensorial en vez de completar una tabla.

La costura geográfica de Ost-in-Edhil también quedó cerrada. `E-07` quedó anclada a la location visible canónica `Ost-in-edhil` (`dep:loc:1098`); la location invisible 72 dejó de ser una segunda ciudad y fue reapropiada como `The green mounds`, el asentamiento menor de `E-02`, a unos dieciséis kilómetros. Así la gran ciudad tiene un solo punto canónico y los túmulos quedan cerca sin confundirse con ella. La fila huérfana de `E-09` fue eliminada después de verificar que no tenía interactions ni trip_days.

#### Matriz de encuentros

La matriz fue curada por completo y la base local ya quedó recargada: el snapshot derivado confirma las veinticinco entidades previstas y una densidad regional baja, sin filtraciones de aves, trolls ni pueblos de Segunda Edad. Salieron todas las aves —`Birds`, `Waterfowl`, `Vereut Eagles`, `Owls`, `Crows`, `Gorcrows`, `Ravens`— porque la ausencia canónica es total dentro de esa categoría. Salieron `Celebrimbor`, `Noldor (High Elves)`, `Silvan Elves (Wood-elves)`, `Sindar (Grey-elves)` y `Dwarves of Khazad-dum` porque en 3018 son pasado, no encuentros. También salieron `Common Folk` y `Merchants & Traders` porque no hay sociedad residente ni tráfico regular que los sostenga.

Salieron los trolls por decisión editorial fuerte: un troll le da al peligro de Eregion un cuerpo demasiado grosero. Salieron igualmente `Spotted Lions`, `Gelyngyl` y `Coireals` porque vuelven genérica y monstruosa una región cuya potencia está en la contención. `Sheep` y `Grazing Animals` salieron porque implican pastoreo o agregan fauna sin textura; ciervos, alces, cabras monteses y piezas menores bastan para la vida herbívora.

Las veinticinco entidades restantes quedaron bajadas o moderadas. La fauna ordinaria puede existir, pero no desfilar. Los encuentros inteligentes son todavía más raros: bandidos ocasionales, algún extranjero, una partida enana improbable, un enano solitario, y `The wanderers` como casi-milagro de compañía alrededor de un fuego.

#### Tensiones productivas

El encantamiento debe permanecer sin prueba. El estanque negro es el borde más peligroso de esta regla: la cara que se demora puede leerse como percepción obsesiva, fatiga o imposibilidad real, pero nunca debe convertirse en criatura explicable ni en mecanismo repetible. El patio de los tejos es el contrapeso exacto: ahí no pasa nada, y ese nada es la experiencia.

Los murciélagos son una tensión buena. No violan la ausencia de pájaros, pero complican el cielo: hay alas después del atardecer, sólo que no son las alas esperadas ni traen canto. Esa distinción debería conservarse porque impide que la regla se vuelva demasiado simple.

Los bandidos también son una tensión útil. Ruinas, caminos viejos y ausencia de autoridad atraen a alguien. Pero deben ser intrusos, nunca una población implícita. Si empiezan a tener campamentos estables, rehenes, rutas de saqueo o jefes locales, Eregion deja de estar vacía.

#### Desajustes restantes

Los contactos heredados de bandidos y enanos no fueron destacados salvo el enano solitario. Algunos son genéricos y presuponen granjas, humo o tráfico que no debería existir en Hollin. Si se usan, necesitan filtrado contextual o reescritura; la escena del enano con el mapa antiguo sí encaja porque la proximidad de Moria le da razón local.

`Red Wolves` conserva lore de tierras asentadas y ovejas. En Eregion debe funcionar sólo como incursión marginal de mala suerte; cualquier frecuencia mayor reconstruiría una ecología de pastoreo que la región ya no tiene.

#### Material literario no escrito o todavía no aprovechado

Las tres piezas legacy listadas abajo no son pérdidas reales: son esqueletos de oferta cuyas decisiones ya existen cargadas bajo `E-04`, `E-05` y `E-08`. Se documentan para que una futura limpieza no las restaure como contenido duplicado.

No se inventaron nuevos elfos, espíritus, tesoros ni cultos. La región queda deliberadamente sobria: su material fuerte ya está en la medida de la tierra, la ausencia de pájaros y la forma en que la memoria altera la atención del viajero.""",
'diagnosis_en':"""#### What fits

The bounded absence fits strongly. Eregion is not a land without fauna: it is a land without birds. The difference matters. If every animal were missing, the region would be a simple waste; with one order of voices missing, the traveller takes time to notice the hole and afterwards cannot stop listening to it. Deer, hares, foxes, insects and bats sustain the living surface. That life is precisely what allows the silence of the air to become visible.

The perceptual stairway of the places also fits. Entry, holly belt, mounds, stair, hollow, pool, thicket, city and court are not independent attractions: they are degrees of reading. First the body rests; then the foot recognises firmness; then the grass shows geometry; then the geometry begins to look like intention. Ost-in-Edhil concentrates that progression without needing ghosts.

The canonical hollow works because it offers true rest. Not everything in the region must be a trap. The pool and the court weigh more because the hollow does not lie: Eregion can console, and that consolation makes the places where perception warps more unsettling.

#### Corrections applied in this pass

`dep:reg:70` was reframed to the Third Age. The Noldorin realm, Celebrimbor, the Gwaith-i-Mírdain, cultivated fields, Elvish population and living trade with Khazad-dûm now remain as material past and as the cause of the landscape’s form. The record should no longer narrate a society that does not exist in 3018.

`E-A1` was corrected: it no longer says there is no fauna. The canonical rule is ornithological. Ordinary animal life remains, but the air lost voices and flights. The bee detail remains as local ambiguity — sometimes none seem to be working the flowers — not as a second ecological law.

`E-02` ceased to be “a whole city” parallel to Ost-in-Edhil. It is now a smaller inhabited cluster, a dependent quarter or settlement turned into mounds. Thus the great city keeps its scale and the region does not fill up with buried metropolises.

`E-09` was removed as a contaminated duplicate of `E-04`. Both records had the same name and the same anchor, but one was a true refuge and the other an apparent refuge with too-deep sleep. The canonical hollow is `E-04`; true rest should not be degraded into an explicit trap.

`E-10` and `E-11` were rewritten bilingually. They are no longer abstract mottoes about stone and idea: they now have distance, wind, lichen, view, traveller use and a function within the region’s archaeology.

Three outcomes that said “see secret” were rewritten as narrative results. The record may still have structural secrecy, but the text received by the traveller no longer breaks the world with an editorial instruction.

The region was also mechanically inhabited even though the text declared it empty: `population_ratio` remained at the midpoint and encounter density was that of an active province. The seeds now give it no regional population and a low encounter density. Across the three daily phases, most days should have no visible encounter at all; when something appears, it breaks a sensory norm rather than completing a table.

The geographical seam of Ost-in-Edhil was also closed. `E-07` is now anchored to the canonical visible location `Ost-in-edhil` (`dep:loc:1098`); the invisible location 72 ceased to be a second city and was repurposed as `The green mounds`, the lesser settlement of `E-02`, about sixteen kilometres away. Thus the great city has a single canonical point and the mounds remain near it without being confused with it. The orphaned `E-09` row was removed after verifying that no interactions or trip-days pointed to it.

#### Encounter matrix

The matrix was fully curated and the local database has now been reloaded: the derived snapshot confirms the intended twenty-five entities and a low regional density, with no leakage of birds, trolls or Second-Age peoples. All birds went out — `Birds`, `Waterfowl`, `Vereut Eagles`, `Owls`, `Crows`, `Gorcrows`, `Ravens` — because the canonical absence is total within that category. `Celebrimbor`, `Noldor (High Elves)`, `Silvan Elves (Wood-elves)`, `Sindar (Grey-elves)` and `Dwarves of Khazad-dum` went out because in 3018 they are the past, not encounters. `Common Folk` and `Merchants & Traders` also went out because no resident society or regular traffic remains to sustain them.

The trolls went out by strong editorial decision: a troll gives Eregion’s danger too coarse a body. `Spotted Lions`, `Gelyngyl` and `Coireals` went out as well because they make generic and monstrous a region whose power lies in restraint. `Sheep` and `Grazing Animals` went out because they imply herding or aggregate textureless fauna; deer, elk, hardy goats and minor pieces are enough for herbivorous life.

The twenty-five remaining entities were lowered or moderated. Ordinary fauna may exist, but not parade. Intelligent encounters are rarer still: occasional brigands, a foreigner, an improbable dwarf party, a solitary dwarf, and `The wanderers` as a near-miracle of company around a fire.

#### Productive tensions

The enchantment must remain unproven. The black pool is the most dangerous edge of this rule: the lagging face may be read as obsessive perception, exhaustion or real impossibility, but it must never become an explicable creature or repeatable mechanism. The yew court is the exact counterweight: nothing happens there, and that nothing is the experience.

The bats are a productive tension. They do not violate the absence of birds, but they complicate the sky: there are wings after dusk, only not the expected wings, and they bring no song. That distinction should be preserved because it prevents the rule from becoming too simple.

The brigands are also a useful tension. Ruins, old roads and the absence of authority attract somebody. But they must be intruders, never an implied population. If they acquire stable camps, captives, raiding routes or local chiefs, Eregion ceases to be empty.

#### Remaining mismatches

The inherited brigand and dwarf contacts were not highlighted except for the solitary dwarf. Some are generic and presuppose farms, smoke or traffic that should not exist in Hollin. If used, they need contextual filtering or rewriting; the dwarf-with-the-old-map scene does fit because the proximity of Moria gives it local reason.

`Red Wolves` retains lore of settled lands and sheep. In Eregion it should function only as a marginal ill-luck incursion; any greater frequency would rebuild a herding ecology the region no longer has.

#### Literary material unwritten or not yet used

The three legacy pieces listed below are not real losses: they are offer skeletons whose decisions are already loaded under `E-04`, `E-05` and `E-08`. They are documented so that a future cleanup does not restore them as duplicated content.

No new Elves, spirits, treasures or cults were invented. The region remains deliberately restrained: its strong material already lies in the measure of the land, the absence of birds and the way memory alters the traveller’s attention."""
}

if __name__ == '__main__':
    write_region('/tmp/eregion_extract.json', cfg)
