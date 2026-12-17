import json
import re
from pathlib import Path

ROOT = Path('/Users/christiankarldelhey/Documents/Middle Earth Map')
TOOLS = ROOT / 'docs/perfiles-regiones/tools'
OUT = ROOT / 'docs/perfiles-regiones/eothraim.md'
extract = json.load(open(TOOLS / 'extracts/eothraim_extract.json'))
narration_records = json.load(open(ROOT / 'database/seeds/data/json/narration.json'))['records']
narr_by_id = {r['id']: r for r in narration_records if r.get('id') in {
    'dep:reg:1', 'dep:loc:442', 'dep:loc:513', 'dep:loc:1140',
    'dep:biome:1:forest', 'dep:biome:1:plain', 'dep:biome:1:hills', 'dep:biome:1:road', 'dep:biome:1:trail'
}}
places = {p['id']: p for p in extract['places']}
interactions = extract['interactions']
inter_by_place = {}
for it in interactions:
    inter_by_place.setdefault(it.get('places_narration_id'), []).append(it)

reg = narr_by_id['dep:reg:1']

# Rotations alternate by construction: odd = the northern tall-grass prairie
# (old Éothraim), even = the dry southern steppe (absorbed Dor Rhunen).
rotation_es = [
    'Grandes llanuras de hierba alta donde el Aguascálidas y el Surubeki alimentan los pastos de un pueblo seminómada de caballos. El viento gobierna el paisaje y el horizonte siempre es ancho. Los Éothraim viven siguiendo a sus rebaños.',
    'Vastas estepas semiáridas al sur del mar de Rhûn, barridas por tribus nómadas orientales de fama brutal. Dagorlad cierra el sur y la sombra de Mordor ronda el horizonte del sudoeste. Una tierra sin ley ni piedad.',
    'Hierba más alta que la cruz de un caballo, doblada toda en una misma dirección por el viento del este. Los Éothraim leen la tierra por su movimiento —hacia dónde se fueron las manadas, de dónde viene la lluvia— y rara vez se equivocan.',
    'Estepa de hierba corta y desierto de matorral que corre hacia el sur, a la sombra de Dagorlad. Las tribus orientales la cruzan en columnas que levantan polvo visible a un día de camino; nadie se queda acá si no tiene que hacerlo.',
    'El centeno silvestre y la hierba dulce corren sin interrupción hasta el horizonte, con sauces marcando los cursos escondidos del Aguascálidas y el Surubeki. Se dice que las Entesas caminaron alguna vez por acá, y la riqueza del suelo todavía lo confirma.',
    'Hierba pluma y juncia áspera agachadas por el viento del este, la única vegetación del llano donde el suelo se adelgaza y asoma la roca. El agua es la única razón por la que alguien se detiene en cualquier punto de este paisaje.',
    'La llanura se aplana tan completamente que un jinete en la loma puede ver llegar el clima de mañana desde dos días de distancia. Ninguna colina interrumpe; el único abrigo es el valle del río, donde se juntan los álamos y el agua se vuelve lenta.',
    'El horizonte está siempre a la misma distancia. La meseta cae hacia Dagorlad en el sur sin transición visible: la tierra simplemente se vuelve más dura, más vacía y más hostil sin explicación.',
    'Los veranos son cálidos y bastante largos para engordar ganado; los inviernos, bastante fríos para matar al descuidado. Entre ambos, una primavera breve y furiosa en la que la llanura florece dorada y blanca antes de que la hierba lo reclame todo.',
    'Los veranos son ardientes y secos; los inviernos, bastante cortos para ser crueles. Los orientales que cruzan esta tierra en cualquier estación lo hacen deprisa, con el agua calculada hasta el último odre.',
    'Un pueblo seminómada de caballos que posee la tierra moviéndose sobre ella. Sus campamentos no dejan marca; sólo la hierba comida y las rodadas de los carros dicen que alguien pasó.',
    'Saqueadores y comerciantes nómadas que no pertenecen a ningún reino. Sus lealtades cambian con el viento y con quien haga la mejor oferta. La sombra de Mordor en el horizonte del sudoeste les dio forma a toda su política.',
]

biome_es = {
    'dep:biome:1:forest': [
        'Rodales dispersos y bosques de galería de roble y sauce a lo largo de los arroyos de las grandes praderas del sur: islas de sombra entre los pastos de caballos de los Éothraim.',
        'Abierto, soleado y ruidoso de viento sobre la hierba.'
    ],
    'dep:biome:1:plain': [
        'Amplias praderas del norte extendidas, planas, hasta el cielo; pasto rico en verano y barro en el deshielo de primavera, siempre sonoras de viento sobre la hierba.',
        'Hierba pluma y juncia áspera dobladas bajo el viento del este, con el suelo adelgazándose hacia la roca desnuda: la estepa seca del sur, donde el agua decide cada alto.'
    ],
    'dep:biome:1:hills': [
        'Cordones bajos y pelados que se levantan de la estepa, la única altura en un día de cabalgata: hierba rala sobre roca, barrida por el viento, con la llanura extendida abajo como un mapa.',
        'Colinas de pasto seco y afloramiento donde los rebaños de los clanes se abrigan en invierno; desde arriba un jinete lee la estepa entera, incluido cualquier polvo que se mueva sobre ella.'
    ],
    'dep:biome:1:road': [
        'Un camino de caballos gastado en la hierba a través de la llanura abierta, tenue pero seguro para quien lo cabalga, siguiendo los arroyos y las manadas antes que cualquier línea de agrimensor.'
    ],
    'dep:biome:1:trail': [
        'Un hilo de jinete sobre la hierba, apenas visible, que sigue el pastoreo de las manadas y la línea de los arroyos.'
    ]
}

section_key_en = {
    'Lo que eso significa': 'What that means',
    'Lo que se consigue': 'What can be got',
    'Lo que hacen': 'What they do',
    'Lo que se oye acá': 'What is heard here',
    'Cómo funciona': 'How it works',
    'Lo que hay adentro del salón': 'What is inside the hall',
    'Lo que el viajero va a entender': 'What the traveller will understand',
    'Los Anthar': 'The Anthar',
    'Los Eoadar': 'The Eoadar',
    'Los Beorill': 'The Beorill',
    'Lo que el viajero va a necesitar saber': 'What the traveller will need to know',
    'Y al atardecer, al revés': 'And at dusk, in reverse',
    'Lo que la gente dice': 'What people say',
    'Lo que cuelga': 'What hangs there',
    'Lo que significa': 'What it means',
    'La piedra': 'The stone',
    'Lo que hacen los Éothraim': 'What the Éothraim do',
    'El poste': 'The post',
    'En temporada': 'In season',
    'Lo que el viajero debería hacer': 'What the traveller should do',
    'Lo que va en los dos sentidos': 'What runs both ways',
    'Lo que no hay': 'What there is not',
    'Lo que pasa cuando el viajero llega': 'What happens when the traveller arrives',
    'De quién es': 'Whose it is',
    'La gente': 'The people',
    'Lo que decide todo': 'What decides everything',
    'Lo que el viajero tiene que saber': 'What the traveller has to know',
    'Lo que el viajero va a ver': 'What the traveller will see',
    'Lo que hay al pie': 'What lies at its foot',
    'Lo que hay en cada orilla': 'What is on each bank',
    'Lo que vale': 'What it is worth',
}

entity_es_title = {
'Grain Fields':'Campos de grano','Horse Herds':'Manadas de caballos','Easterlings':'Hombres del Este','Eothraim':'Éothraim','Foxes':'Zorros','Merisc Tyka':'Merisc Tyka','Wolves':'Lobos','Birds':'Aves','Waterfowl':'Aves acuáticas','Culcarnix':'Culcarnix','Deer':'Ciervos','Dúnedain':'Dúnedain','Fintónarki':'Fintónarki','Fish':'Peces','Hares':'Liebres','Rabbits':'Conejos','Undarlaif':'Undarlaif','Owls':'Búhos','Undead':'No-muertos','Crows':'Cuervos','Egils Vipers':'Víboras egil','Green Asps':'Áspides verdes','Hornets':'Avispones','Nethairin':'Nethairin','Wild Bees':'Abejas silvestres','Boars':'Jabalíes','Common Orcs':'Orcos comunes','Goats':'Cabras','Grazing Animals':'Animales de pastoreo','Kine Of Araw':'Vacunos de Araw','Land Drakes':'Dracos terrestres','Marsh Mastiffs':'Mastines de las ciénagas','Sheep':'Ovejas','White Foxes':'Zorros blancos','Gorcrows':'Gorcrows','Ravens':'Cuervos grandes','Thrushes':'Zorzales','Fell Beasts':'Bestias aladas caídas','Natural Hazards':'Peligros naturales','Wild Goats':'Cabras monteses','Wild Horses':'Caballos salvajes','Black Swans':'Cisnes negros','Bears':'Osos','Grey Wolves':'Lobos grises','Rural Men':'Gente rural','Bats':'Murciélagos','Aurych':'Aurych','Caru':'Caru','Angusaiweli':'Angusaiweli','Dwarves':'Enanos','Solitary Dwarf':'Enano solitario','Urban Men':'Gente urbana',
'Asdriags':'Asdriags','Fishing Cats':'Gatos pescadores','Wandering Eothraim':'Éothraim errantes','Rárorassi':'Rárorassi','Flying Foxes':'Zorros voladores','Red Eagles':'Águilas rojas','The Wagon Village':'La Aldea de los Carros','The columns':'Las columnas','Asdriag & Sagath Soldiers':'Soldados asdriags y sagath','Variags':'Variags','The wanderers':'Los errantes','Those who belong to nobody':'Los que no son de nadie','The Dale cart':'El carro de Dale','The caravan':'La caravana'
}

entity_es = {
'Grain Fields':'Campos labrados de trigo, cebada, centeno y avena; en estación forman un damero verde y dorado salpicado de granjas y graneros. Para el viajero son señal de país asentado y alimentado, aunque después de la cosecha también se vuelven un blanco tentador para salteadores.',
'Horse Herds':'Manadas criadas y pastoreadas en la hierba abierta, valiosas para monta, guerra y comercio, y vigiladas por pastores montados. Acercarse sin permiso a los mejores animales despierta sospecha inmediata.',
'Easterlings':'Pueblos nómadas del este del mar de Rhûn, confederaciones inquietas que buscan tierra y botín y a menudo presionan o invaden a sus vecinos. Para el viajero son gente de guerra: peligrosa en su propio terreno, más aún en campaña.',
'Eothraim':'Gente de caballo seminómada: jinetes soberbios, pastores y cazadores que siguen los pastos estacionales. Orgullosos y gobernados por el honor, aunque divididos en grupos independientes. Recelan del extraño, pero pueden hospedarlo si muestra respeto; el insulto y la invasión se pagan rápido.',
'Foxes':'Zorros solitarios y astutos de bosque, colina y campo, cazadores de conejos, aves y ratones y ladrones de corral. No amenazan al viajero: se los conoce más por rastros y gallineros vacíos que por vista directa.',
'Merisc Tyka':'Perros salvajes de las vegas y páramos orientales, en pequeñas manadas que pescan, carroñean y cazan animales menores; pueden atacar a personas débiles, perdidas o enfermas. Son un peligro sobre todo para quien está solo, pero el fuego los ahuyenta.',
'Wolves':'Lobos que cazan en manada por bosques fríos, colinas y campo abierto, tras ciervos, ganado y algún viajero incauto. En inviernos duros se vuelven audaces; en número son peligrosos, aunque temen el fuego y a los hombres armados.',
'Birds':'Las muchas aves de la Tierra Media —canoras, acuáticas, zancudas y rapaces— llenan bosque, ciénaga, orilla y cielo. Casi todas son inofensivas, pero sus alarmas y vuelos súbitos delatan a quien se mueve debajo.',
'Waterfowl':'Patos, gansos, cisnes y otras aves de río, lago y orilla, reunidas en bandadas para comer y anidar. Son caza inofensiva y también una alarma ruidosa contra cualquiera que se acerque por el agua.',
'Culcarnix':'Un roedor grande, sin cola y de hocico romo, propio de las llanuras del sur de Mirkwood. Inofensivo aunque capaz de arruinar un campo, vive en madrigueras y a veces se yergue sobre el montículo olfateando el aire: una visión cautelosa y casi cómica de la estepa.',
'Deer':'Ciervos de bosque, borde arbolado y pradera: veloces, recelosos, siempre listos para huir. Son pieza central de cazadores y depredadores, y una señal de tierra verde y viva.',
'Dúnedain':'Los descendientes altos y longevos de los hombres de Númenor, herederos de reinos perdidos y de una dignidad antigua. En esta región aparecen como extraños lejanos, no como parte natural del paisaje social.',
'Fintónarki':'Cabras salvajes extrañas de las llanuras del sur de Mirkwood, casi imposibles de domar; a veces pastan mezcladas con caballos salvajes. Su resistencia a venenos naturales les permite comer plantas que matarían a otros animales.',
'Fish':'Peces de río, lago y mar, desde pequeños a grandes lucios y salmones: alimento confiable para personas y bestias. Para el viajero son una fuente segura de comida donde haya agua.',
'Hares':'Liebres de campo abierto y altura, más rápidas y recelosas que los conejos. Pasan el día echadas en formas someras, comen al atardecer y huyen en grandes saltos cuando son levantadas.',
'Rabbits':'Conejos y liebres de campo y borde de bosque: rápidos, abundantes y siempre alerta. Para el viajero son inofensivos y valen sobre todo como presa menor.',
'Undarlaif':'Grandes chacales negros de orejas rojizas y ojos azules inquietantes, de aspecto inocente y costumbres crueles. Cazan de noche en manadas coordinadas que cercan a la presa y la desgarran.',
'Owls':'Búhos de bosque, ruina y granero que cazan en silencio ratones y aves pequeñas. Sus llamadas cruzan lejos en la oscuridad y la gente de campo las lee como suerte o mal augurio.',
'Undead':'Los muertos inquietos en muchas formas —espectros, fantasmas, criaturas de tumba o peores— animados por maldiciones antiguas, voluntad maligna o la malicia del Enemigo. Fríos, incansables y enemigos de los vivos.',
'Crows':'Aves negras de carroña que se juntan donde hay muerte y batalla; inteligentes, vigilantes y a veces al servicio de poderes oscuros. Su círculo sobre la llanura se lee como mal signo.',
'Egils Vipers':'Una víbora predadora enorme de las llanuras del sur de Mirkwood, amarillo-parda como el suelo. Caza al atardecer roedores, crías de animales y, en los ejemplares mayores, incluso personas y ganado.',
'Green Asps':'Serpiente venenosa verde apagada de Rohan y las Montañas Blancas del norte, inusualmente sociable: se refugia por docenas en viejas madrigueras y toma el sol en grupo. Gorda, lenta y peligrosa si se la molesta.',
'Hornets':'Insectos grandes y aguijoneadores que construyen nidos de papel en árboles y aleros y los defienden con furia. Un nido disturbado puede espantar un caballo o hacer retroceder incluso a un oso.',
'Nethairin':'Serpiente de llanura de unos dos metros, cabeza triangular y dibujo oscuro de diamantes sobre crema. Caza roedores y aves al acecho en la hierba alta; irascible, se yergue cuando se la acorrala.',
'Wild Bees':'Abejas melíferas y abejorros de pradera, brezal y bosque, anidando en huecos de árboles y ribazos. Sus nidos prometen miel y cera al audaz, pero defenderlos cuesta aguijones.',
'Boars':'Cerdos salvajes, fieros y fuertes, ancestros de los cerdos domésticos, propios de bosques y campos templados. Principalmente nocturnos y muy peligrosos cuando se los alarma: el jabalí cargado no elige mucho.',
'Common Orcs':'El orco de tropa común: bajo, pesado, de piel gruesa, piernas cortas, brazos largos y cara colmilluda. Incansable, cruel y servil a la vez, peligroso en grupo y sobre todo cuando actúa bajo mando.',
'Goats':'Cabras salvajes o semisalvajes, duras y seguras de pie, que ramonean colinas, riscos y matorral donde el buen pasto falta. La gente de las alturas las cría por leche, pelo y carne.',
'Grazing Animals':'Manadas mixtas de herbívoros —ciervos, ganado salvaje, antílopes y afines— que se mueven juntas por pradera y vega. Recelosas y difíciles de acercar, forman el fondo animal del país abierto.',
'Kine Of Araw':'Los mayores bovinos de la Tierra Media: grandes bueyes blancos que la tradición atribuye al don de Oromë, propios del mar de Rhûn y las llanuras orientales. Venerados por algunos pueblos y codiciados como carne, cuero y prestigio.',
'Land Drakes':'Dragones terrestres sin alas, criaturas de tierra fría que se mantienen en altiplanos y llanuras del norte. Para el viajero son monstruos acorazados de una escala distinta: un encuentro casi siempre mortal.',
'Marsh Mastiffs':'Perros altos y de patas largas asociados a tierras dunedain, de pelaje rojizo áspero, buenos nadadores, de nariz fina y lealtad feroz. Sirven a pastores, guardias y cazadores.',
'Sheep':'Ovejas domésticas o asilvestradas, criadas por lana, leche y carne en tierras asentadas. Inofensivas y gregarias, marcan pastoreo estable y también son una presa fácil para lobos y salteadores.',
'White Foxes':'Zorro de altura codiciado como pieza de caza: gris plateado durante la mayor parte del año y blanco sólo en invierno. Vive en madrigueras someras y en campo abierto quebrado.',
'Gorcrows':'Primos torpes de los malvados crebain: no exactamente malignos, sólo indiferentes y siempre hambrientos, con gusto de urraca por los objetos brillantes. Sus nidos comunales son sucios y ruidosos.',
'Ravens':'Aves grandes, inteligentes y longevas, tradicionalmente aliadas del bien y asociadas con mensajes, destino y previsión. En algunos lugares han aconsejado durante generaciones a pueblos y reyes.',
'Thrushes':'Zorzales grandes y astutos, casi tan sabios como los cuervos grandes; curiosos, observadores y usados como mensajeros por gente sabia, especialmente en torno a Erebor y Dale.',
'Fell Beasts':'Monstruos alados criados a partir de linajes de dragones para servir como monturas del terror. Para el viajero no son fauna sino catástrofe en el cielo: su sombra significa guerra, persecución o muerte.',
'Natural Hazards':'Los peligros cotidianos del campo salvaje: suelo traidor, caídas ocultas, hielo podrido, ramas muertas y accidentes sin intención. Amenazan al descuidado tan seguramente como cualquier bestia.',
'Wild Goats':'Cabras negras y lanudas descendidas de animales domésticos escapados, extendidas por buena parte de la Tierra Media. Trepan bien y nadan fuerte, aunque sufren en suelos encharcados.',
'Wild Horses':'Caballos salvajes de las llanuras: buenas monturas, difíciles de domar, usados por los Hombres del Este y también aprovechados en Rohan. Algunos viven cerca de los pantanos sin temer el agua.',
'Black Swans':'Grandes cisnes negros de valles fluviales entre Wilderland y el borde de Mordor, comunes a lo largo del Anduin. Defienden sus nidos en masa y pueden incluso volcar embarcaciones que se acercan demasiado.',
'Bears':'Osos grandes de bosque y montaña, solitarios y normalmente lentos para la ira, pero inmensamente fuertes cuando se los provoca. Evitan a la gente; sorprendidos, acorralados o con crías son catastróficos.',
'Grey Wolves':'El lobo común de la Tierra Media, casi negro en tierras cálidas y casi blanco en el norte. Vive en familias o manadas que cazan cooperativamente; evita a los armados, pero es peligroso para quien anda solo o débil.',
'Rural Men':'Etiqueta amplia para la gente campesina de Eriador y Gondor: sangre mezclada, ropa sencilla, trabajo de granja, pastura y trueque. Su acogida del extraño oscila entre amabilidad y recelo según los tiempos.',
'Bats':'Murciélagos de cueva, ruina y árbol hueco que salen al atardecer a cazar insectos sobre agua y bosque. Solos no amenazan; en colonias profundas forman techos vivos e inquietantes.',
'Aurych':'Ganado domesticado de Wilderland, de cuerpo castaño oscuro, patas y frente más claras, y grandes cuernos curvos en los toros. Migra con las estaciones y puede recorrer territorios amplios.',
'Caru':'Un gran ciervo marrón del norte, una de las pocas especies en las que ambos sexos llevan asta. Se mueve en manadas inmensas por campo abierto y bosque quebrado; verlo migrar es un espectáculo de las tierras grandes.',
'Angusaiweli':'Los “pájaros no-pájaros de hierro”: reptiles de sangre caliente emparentados con aves no voladoras, grises o negros y de ojos rojos. Extraños, resistentes y veloces; su rareza inquieta aunque no todos sean una amenaza directa.',
'Dwarves':'Un encuentro fortuito con Enanos de viaje: normalmente una partida pequeña entre fortalezas montañosas y mercados de los Hombres. Directos, vigilantes y sensibles al agravio; duros, pero honestos en el trato justo.',
'Solitary Dwarf':'Un solo Enano lejos de cualquier fortaleza: errante, exiliado, artesano en busca de trabajo o portador de una misión o afrenta privada. Callado y receloso, pero firme y valioso cuando se gana su confianza.',
'Urban Men':'Etiqueta amplia para la gente de ciudades de Eriador y Gondor —Bree, Tharbad, Pelargir, Minas Tirith y otras— de sangre y oficios mezclados. Acostumbrada al tránsito y a los extraños, oscila entre indiferencia ocupada, amabilidad y sospecha.',
'Asdriags':'Un pueblo oriental salvaje que viaja en carros y recorre las praderas en busca de botín. Para el viajero son saqueadores y depredadores: caen sobre el desprevenido antes que parlamentar.',
'Fishing Cats':'Gatos amantes del agua de las ciénagas orientales, de patas semipalmeadas: nadan bien, sacan peces del agua de un manotazo y también cazan aves, moluscos y ranas, escondidos entre los juncos con su pelaje moteado. Las crías se pueden domesticar, pero sólo se apegan a una persona. Tímidos y atados al agua, no amenazan a nadie.',
'Wandering Eothraim':'Pastores seminómadas y maestros de caballos que recorren los pastos y chocan con las tribus orientales por la tierra de pastoreo. Gente de caballo orgullosa: recelosa pero hospitalaria con quien la respeta, y dura con el que invade.',
'Rárorassi':'La mayor y más poderosa de las ovejas: una bestia robusta, negra y plateada, de metro y medio a la cruz, con el pelo plateado de la cabeza trepándole por los cuernos curvos que apuntan hacia adelante y que usa sin dudar. Difícil de domar; inofensiva si se la deja en paz, letal si se la acorrala.',
'Flying Foxes':'Un murciélago grande que vuela de día por humedales y ciénagas del este, de buena vista y hocico largo, cazador de roedores y comedor de bayas. Mucha gente lo tiene por presagio de magia maligna: inofensivo en sí, pero temido y mal mirado dondequiera que aparece.',
'Red Eagles':'Águilas audaces de plumaje dorado con las puntas rojas que dominan los cielos del este: parientes menores de las Grandes Águilas, pero numerosas. Suelen cazar cabras, ovejas y caballos salvajes, y en sus montañas pueden lanzarse sobre el viajero.',
'The Wagon Village':'Un círculo de carros, de ochenta o cien, con las lanzas hacia adentro y las ruedas calzadas, formando un recinto cerrado. Adentro, el ganado. Y alrededor del círculo, por fuera, las tiendas de fieltro y los fuegos.',
'The columns':'Polvo primero, durante horas. Después, una columna: carros, jinetes, ganado, gente a pie, moviéndose en orden, kilómetros de larga. Cruzan la estepa deprisa, con el agua calculada hasta el último odre, y no paran salvo donde hay que parar.',
'Asdriag & Sagath Soldiers':'Guerreros orientales de las tierras más allá del Rhûn que cabalgan bajo los estandartes de Sauron como auxiliares: a caballo, con armas ligeras, peleando por botín y por las promesas de señores oscuros. Para los pueblos libres son saqueadores hostiles de las marcas del este.',
'Variags':'Un pueblo brutal y seminómada de Khand, al sudeste de Mordor: jinetes incansables, curtidos por la guerra constante y largamente inclinados hacia Mordor. Hostiles y belicosos, aliados del Enemigo.',
'The wanderers':'Hay alguien sentado junto al fuego cuando el viajero llega, o alguien llega cuando él ya está ahí. Comparten lo que tienen sin discutirlo. Hablan de lo que hay alrededor: el estado del camino, un árbol, la lluvia, un pájaro que pasó.',
'Those who belong to nobody':'Un campamento mal hecho en un rodal: sin corral, sin orden, basura alrededor. Son cinco o seis, mal armados y peor comidos. Y lo primero que el viajero nota es que no hablan la misma lengua entre ellos, y que el que manda no manda del todo.',
'The Dale cart':'Un carro bien hecho, pintado, con toldo, tirado por dos buenos animales, con dos personas adelante conversando. Llevan cosas increíbles: herramientas enanas, campanas, juguetes mecánicos, telas teñidas. Y van solos, por el camino, con eso a bordo, hacia el sudeste.',
'The caravan':'Polvo primero. Después el ruido, de ruedas y animales, distinto de cualquier otro de la región. Si el viajero pide viajar con ellos, el maestro lo va a mirar de arriba abajo y va a decidir en diez segundos.',
}

groups_es = [
    ('La riqueza visible de la llanura', ['Grain Fields','Horse Herds']),
    ('La gente de la tierra: el oeste del gradiente', ['Eothraim','Wandering Eothraim','The Wagon Village']),
    ('El este que avanza', ['Asdriags','Easterlings','The columns','Asdriag & Sagath Soldiers','Variags','Common Orcs']),
    ('Los que pasan: vecinos, comerciantes y extraños', ['The caravan','The Dale cart','Those who belong to nobody','The wanderers','Dúnedain','Rural Men','Urban Men','Dwarves','Solitary Dwarf']),
    ('Ganado, presas y animales de pastoreo', ['Deer','Grazing Animals','Wild Horses','Aurych','Kine Of Araw','Sheep','Goats','Wild Goats','Fintónarki','Rárorassi','Caru','Culcarnix','Rabbits','Hares']),
    ('Cazadores, carroñeros y animales peligrosos', ['Wolves','Grey Wolves','Merisc Tyka','Undarlaif','Foxes','White Foxes','Fishing Cats','Bears','Boars','Marsh Mastiffs','Natural Hazards']),
    ('Aves de la hierba, el agua y el cielo', ['Birds','Waterfowl','Crows','Ravens','Thrushes','Gorcrows','Red Eagles','Black Swans','Owls','Bats','Flying Foxes']),
    ('Vida menor, reptiles e insectos', ['Fish','Egils Vipers','Green Asps','Nethairin','Wild Bees','Hornets','Angusaiweli']),
    ('Presencias extraordinarias', ['Undead','Land Drakes','Fell Beasts'])
]
groups_en = [
    ('The visible wealth of the plain', ['Grain Fields','Horse Herds']),
    ('The people of the land: the western side of the gradient', ['Eothraim','Wandering Eothraim','The Wagon Village']),
    ('The advancing east', ['Asdriags','Easterlings','The columns','Asdriag & Sagath Soldiers','Variags','Common Orcs']),
    ('Those who pass: neighbours, traders and strangers', ['The caravan','The Dale cart','Those who belong to nobody','The wanderers','Dúnedain','Rural Men','Urban Men','Dwarves','Solitary Dwarf']),
    ('Herd-beasts, prey, and grazing animals', ['Deer','Grazing Animals','Wild Horses','Aurych','Kine Of Araw','Sheep','Goats','Wild Goats','Fintónarki','Rárorassi','Caru','Culcarnix','Rabbits','Hares']),
    ('Hunters, scavengers, and dangerous animals', ['Wolves','Grey Wolves','Merisc Tyka','Undarlaif','Foxes','White Foxes','Fishing Cats','Bears','Boars','Marsh Mastiffs','Natural Hazards']),
    ('Birds of grass, water, and sky', ['Birds','Waterfowl','Crows','Ravens','Thrushes','Gorcrows','Red Eagles','Black Swans','Owls','Bats','Flying Foxes']),
    ('Small life, reptiles, and insects', ['Fish','Egils Vipers','Green Asps','Nethairin','Wild Bees','Hornets','Angusaiweli']),
    ('Extraordinary presences', ['Undead','Land Drakes','Fell Beasts'])
]

FREQ = {
    7: ('una de las presencias más constantes y probables de la región', 'one of the region’s most constant and likely presences'),
    6: ('parte del fondo ordinario del viaje', 'part of the ordinary background of travel'),
    5: ('un encuentro habitual sin llegar a dominar la jornada', 'a habitual encounter without dominating the day'),
    4: ('un encuentro ocasional', 'an occasional encounter'),
    3: ('una presencia infrecuente', 'an infrequent presence'),
    2: ('una posibilidad rara pero real', 'a rare but real possibility'),
    1: ('una excepción, más propia del asombro o de la mala fortuna que de la rutina', 'an exception, belonging more to wonder or ill luck than to routine'),
}

def freq_phrase(d, lang='es'):
    lvl = max(1, min(7, max(d['raw_levels'])))
    base = FREQ[lvl][0 if lang == 'es' else 1]
    active = d['active']
    phases = d['phases']
    daymax = max(phases['morning']['conditional'], phases['afternoon']['conditional'])
    night = phases['night']['conditional']
    if active == 'day':
        rhythm = ('sobre todo de día y mucho menos de noche' if lang=='es' else 'chiefly by day and much less after dark')
    elif active == 'nocturnal':
        rhythm = ('sobre todo de noche' if lang=='es' else 'chiefly by night')
    elif night > daymax * 1.5:
        rhythm = ('posible a cualquier hora, pero marcadamente más de noche' if lang=='es' else 'possible at any hour, but markedly more so at night')
    elif daymax > night * 1.5:
        rhythm = ('posible a cualquier hora, aunque más de día que de noche' if lang=='es' else 'possible at any hour, though more by day than by night')
    else:
        rhythm = ('posible a cualquier hora' if lang=='es' else 'possible at any hour')
    return f'{base}, {rhythm}'

def text(record, field, lang):
    v = record.get(field)
    if isinstance(v, dict):
        return v.get(lang) or v.get('en') or v.get('es') or ''
    return v or ''

def md_paragraphs(txt):
    if not txt:
        return ''
    return '\n\n'.join(p.strip() for p in str(txt).split('\n') if p.strip())

def clean_lore(txt):
    if not txt:
        return ''
    kept=[]
    for line in str(txt).split('\n'):
        s=line.strip()
        low=s.lower()
        if s.startswith('*') and ('canal:' in low or 'channel:' in low):
            continue
        kept.append(line)
    return '\n'.join(kept).strip()

def interaction_lines(place_id, lang):
    out=[]
    for it in inter_by_place.get(place_id, []):
        success=(it.get('outcomes') or {}).get('success') or {}
        t=(success.get('text') or {}).get(lang) or (success.get('text') or {}).get('en') or ''
        if t and t != '—':
            out.append(f'- {t}')
    return '\n'.join(out)

def place_block(pid, lang, merged=None):
    p=places[pid]
    name=(p.get('name') or {}).get(lang) or (p.get('name') or {}).get('en') or pid
    ids = pid if not merged else f'{pid} · {merged}'
    lines=[f'#### {name}\n`{ids}`\n']
    pres=md_paragraphs(text(p,'presence',lang))
    lore=md_paragraphs(clean_lore(text(p,'lore',lang)))
    if pres: lines.append(pres)
    if lore: lines.append(lore)
    if merged:
        dep=narr_by_id.get(merged)
        if dep:
            aspect=md_paragraphs(text(dep,'aspect',lang))
            if aspect:
                label = 'La descripción de la location conserva otra versión (sólo en inglés en la seed; acá, traducción editorial):' if lang=='es' else 'The location description preserves another version:'
                if lang == 'es':
                    aspect = location_es.get(merged, aspect)
                lines.append(f'*{label}*\n\n{aspect}')
    sections=p.get('sections') or []
    for s in sections:
        body=s.get(lang) or s.get('en') or ''
        if body:
            key=s.get('key') or ''
            if lang=='en': key=section_key_en.get(key,key)
            lines.append(f'**{key}.** {body}')
    ilines=interaction_lines(pid,lang)
    if pid == 'ET-08':
        if lang == 'es':
            ilines = '- Entrar y mirar está permitido: nadie lo impide.\n- Colgar algo de un caballo propio es lo correcto, y la gente lo registra como un gesto justo.\n- Cortar una rama sería una muy mala idea: el bosquecillo entero existe porque nadie lo hizo nunca.\n- Si el viajero pregunta cuál fue el primer caballo, señalan el cráneo más grande; no saben cuándo ocurrió.'
        else:
            ilines = '- Entering and looking. It is allowed. Nobody stops him.\n- Hanging something. If he has something of a horse of his, it is the right thing.\n- Cutting a branch would be a very bad idea: the whole copse exists because nobody ever did it.\n- If the traveller asks which horse was the first: They point to the biggest. They do not know when.'
    if ilines:
        intro = 'La convivencia puede producir escenas como éstas:' if lang=='es' else 'Life among them can produce scenes such as these:'
        if pid == 'ET-08':
            intro = 'Las posibilidades narrativas cargadas son claras:' if lang=='es' else 'The loaded narrative possibilities are clear:'
        lines.append(f'*{intro}*\n\n{ilines}')
    secret=p.get('secret')
    if secret and isinstance(secret,dict):
        st=(secret.get('text') or {}).get(lang) or (secret.get('text') or {}).get('en') or ''
        if st:
            label='Lo secreto' if lang=='es' else 'The hidden thing'
            lines.append(f'**{label}.**\n\n{md_paragraphs(st)}')
    return '\n\n'.join(lines)

location_es = {
    'dep:loc:442': 'Buhr Ailgra es una de las pocas colonias permanentes de los Éothraim, que siguen los movimientos migratorios de sus rebaños por las llanuras de Rhovanion. El pueblo es una comunidad sencilla de casas de paja y turba, rodeada por un cerco de tierra sólido.',
    'dep:loc:513': 'Buhr Widu, junto al pequeño Lago del Bosque, conservó algo del esplendor real de los días de Vidugavia. Los príncipes gramuz que la gobernaron después de la Peste no tuvieron fuerza para devolverle su gloria anterior. Como la mayoría de los pueblos de los Hombres del Norte en las llanuras, consistía en casas largas de madera y techo de paja defendidas por un muro de tierra y sólidas torres de madera.',
}

def entity_note_extra(name, lang):
    if name == 'Eothraim':
        if lang=='es':
            return 'Un contacto cargado muestra el tono exacto de la hospitalidad: una familia junto a una línea de caballos pone un cuenco en la mano del viajero antes de saber su nombre. “Sentate, comé; contanos cómo está la hierba.” Están por mover la manada y quieren saber, río por río, el estado del pasto y del agua en el camino por el que vino.'
        return "One loaded contact gives the exact tone of the hospitality: horse-folk at a picket-line put a bowl in the traveller’s hand before they have his name. “Sit, eat — tell us the grass.” They are moving the herd within the week and want the state of grazing and water on the road he came by, exact, river by river."
    if name == 'Wandering Eothraim':
        if lang=='es':
            return 'Es la entidad que le pone nombre al gradiente: su ficha dice, sin adornos, que estos pastores *chocan con las tribus orientales por la tierra de pastoreo*. La paridad con los Asdriags en la tabla es la frontera hecha número.'
        return 'This is the entity that names the gradient: its record says plainly that these herders *clash with the Easterling tribes over pasture lands*. Its parity with the Asdriags in the table is the frontier turned into a number.'
    if name == 'The Wagon Village':
        if lang=='es':
            return 'Es la pieza `ET-05` del máster, cargada como encuentro y no como lugar: la decisión correcta, porque la aldea se mueve. Pero la ficha conserva sólo el primer cuadro; la mitad que define a esta gente —la hospitalidad, la pregunta por cuánto vale el viajero— quedó afuera (ver diagnóstico).'
        return 'This is the master’s `ET-05`, loaded as an encounter rather than a place: the right call, because the village moves. But the record keeps only the first picture; the half that defines these people — the hospitality, the question of what the traveller is worth — was left out (see diagnosis).'
    if name == 'The columns':
        if lang=='es':
            return 'Es la pieza `DR-03` del máster, también cargada como encuentro. Le falta lo que la vuelve trama: qué hacen si ven al viajero —lo más probable es que lo ignoren, lo segundo es que manden a tres a ver qué tiene— y el secreto de la temporada: todas van en la misma dirección, y no es la dirección de los pastos.'
        return 'This is the master’s `DR-03`, also loaded as an encounter. It lacks what turns it into plot: what they do if they see the traveller — most likely ignore him, second most likely send three men to see what he has — and the secret of the season: they all go in the same direction, and it is not the direction of the pastures.'
    if name == 'Easterlings':
        if lang=='es':
            return 'Los contactos cargados incluyen dos presiones muy distintas: una columna disciplinada cuyo oficial traduce preguntas y escribe las respuestas en un registro desconocido —lo escrito resulta peor que cualquier grito—; y un grupo pequeño oculto tras unos abedules, cuya única pregunta organizadora es quién controla el camino, quién lo patrulla y a qué autoridad responde.'
        return 'The loaded contacts include two very different pressures: a disciplined column whose officer asks through a translator and writes the answers in an unknown ledger — the writing is worse than shouting would be — and a small hidden group behind birch trees whose whole camp is organized around one question: who holds this road, who patrols it, whose authority does it answer to?'
    if name == 'Variags':
        if lang=='es':
            return 'Dos de sus contactos son exactos para esta estepa: gente de carros pintados que cobra peaje en el vado con la fórmula de un escribano —un arma, una bestia o un día de trabajo—, y dos variags junto al fuego de una posada que mencionan, sin que nadie pregunte, que el camino del este está cerrado a tres días. El tercero describe un troll acorazado plantado en el camino: buen texto, entidad equivocada.'
        return 'Two of its contacts are exact for this steppe: chariot-folk taking road-tribute at the ford with a clerk’s formula — a weapon, a beast, or a day of labour — and two Variags at a wayhouse fire who mention, unprompted, that the eastern road is closed three days out. The third describes an armoured troll standing in the road: good writing, wrong entity.'
    if name == 'Dúnedain':
        if lang=='es':
            return 'Entre los contactos cargados aparece un ranger en las Weather Hills, con patrullas, referencias a Minhiriath y formas de trato hacia una dama élfica. Son escenas fuertes, pero pertenecen a Eriador; la limpieza ya los dejó como presencia rara, y el anclaje de esos contactos sigue siendo ajeno.'
        return 'Among the loaded contacts appears a ranger in the Weather Hills, with patrols, references to Minhiriath and forms of address toward an elven lady. They are strong scenes, but they belong to Eriador; the cleanup already made them a rare presence, and the anchoring of those contacts remains foreign.'
    if name == 'Common Orcs':
        if lang=='es':
            return 'El contacto cargado los presenta como una chusma que sale al camino, grita amenazas para cubrir su vacilación y ya empieza a discutir por las botas del viajero antes de haberlo vencido. En esta estepa sólo tienen sentido como bandas que se mueven entre las tribus al servicio de la sombra.'
        return 'The loaded contact presents them as a rabble spilling onto the road, shouting threats to cover its hesitation and already arguing over the traveller’s boots before it has beaten him. On this steppe they only make sense as bands moving among the tribes in the service of the shadow.'
    return ''

def encounter_entries(lang):
    chunks=[]
    groups = groups_es if lang=='es' else groups_en
    for group_title,names in groups:
        chunks.append(f'#### {"Grupo narrativo" if lang=="es" else "Narrative grouping"}: {group_title}')
        for name in names:
            d=extract['encounters'][name]
            ent=d['entity_narration'] or {}
            eid=ent.get('id') or 'ent:?'
            title = entity_es_title.get(name,name) if lang=='es' else name
            freq = freq_phrase(d,lang)
            if lang=='es':
                body=entity_es[name]
            else:
                aspect=(ent.get('aspect') or {}).get('en') or (d.get('entity_csv') or {}).get('description_summary') or ''
                lore=(ent.get('lore') or {}).get('en') or (d.get('entity_csv') or {}).get('description') or ''
                body=aspect
                if lore and lore != aspect:
                    lore = re.sub(r'\s*\([^)]*(?:%|\blvl\b|\bbonus\b|\bRR\b)[^)]*\)', '', lore)
                    body += '\n\n*The longer lore record says:*\n\n' + lore
            extra=entity_note_extra(name,lang)
            chunks.append(f'##### {title}\n`{eid}`\n\n*{freq[0].upper() + freq[1:]}.*\n\n{body}' + (f'\n\n{extra}' if extra else ''))
    return '\n\n'.join(chunks)

rotation_en = reg.get('rotation') or []
assert len(rotation_en) == len(rotation_es), (len(rotation_en), len(rotation_es))
aspect_en = text(reg,'aspect','en')
aspect_es = 'La hierba ancha al este del bosque, que corre desde la pradera de hierba alta del Aguascálidas y el Surubeki en el norte —donde un pueblo seminómada de caballos posee la tierra moviéndose sobre ella— hasta la estepa semiárida de hierba corta hacia la sombra de Dagorlad, cruzada por tribus orientales en columnas que levantan polvo. El viento lo gobierna todo; el horizonte está siempre a la misma distancia.'

land_fact_es = 'Las llanuras del sur de Rhûn son praderas fértiles y onduladas, regadas por el turbio Aguascálidas y por el claro Surubeki de piedras rodadas. La ficha factual habla de unos ocho mil Éothraim y tres mil Gramuz, con la fuerza de ochocientos jinetes éothraim, mil doscientos jinetes de leva, setenta y cinco guerreros gramuz y ciento cincuenta de leva; los productos son grano, caballos y mercenarios. El signo éothraim es un caballo blanco sobre campo verde; el gramuz, una gavilla dorada sobre campo pardo.'
land_fact_en = 'The Southern Rhûn plains are fertile rolling grasslands watered by the turbid Warwater and the clear, pebble-strewn Surubeki. The factual record speaks of about eight thousand Éothraim and three thousand Gramuz, with eight hundred Éothraim cavalry, twelve hundred levy cavalry, seventy-five Gramuz warriors and one hundred and fifty levy warriors; its products are grain, horses and mercenaries. The Éothraim sign is a white horse on a green field; the Gramuz sign, a golden sheaf of grain on an umber field.'

BIOMES = ['dep:biome:1:plain','dep:biome:1:hills','dep:biome:1:forest','dep:biome:1:road','dep:biome:1:trail']
biome_names_es={'dep:biome:1:forest':'Bosque','dep:biome:1:plain':'Llanura','dep:biome:1:hills':'Colinas','dep:biome:1:road':'Camino','dep:biome:1:trail':'Senda'}
biome_names_en={'dep:biome:1:forest':'Forest','dep:biome:1:plain':'Plain','dep:biome:1:hills':'Hills','dep:biome:1:road':'Road','dep:biome:1:trail':'Trail'}

def rotations_block(lang):
    lines=[]
    for i,txt in enumerate(rotation_en,1):
        body=rotation_es[i-1] if lang=='es' else txt
        label='rotación' if lang=='es' else 'rotation'
        lines.append(f'**`dep:reg:1 · {label} {i}`**\n\n{body}')
    return '\n\n'.join(lines)

def biome_block(lang):
    lines=[]
    for bid in BIOMES:
        rec=narr_by_id[bid]
        phrases=(rec.get('variants') or [{}])[0].get('phrases') or []
        nm=(biome_names_es if lang=='es' else biome_names_en)[bid]
        translated=biome_es.get(bid,[])
        assert len(translated) == len(phrases), (bid, len(translated), len(phrases))
        lines.append(f'##### {nm}\n`{bid}`')
        for i,ph in enumerate(phrases,1):
            body=(translated[i-1] if lang=='es' else ph)
            lines.append(f'**`{bid} · {"frase" if lang=="es" else "phrase"} {i}`**\n\n{body}')
    return '\n\n'.join(lines)

def demote(block):
    return block.replace('#### ', '##### ', 1)

SHARED = ['ET-A1','ET-A2','ET-A3','RO-A1','RO-A2']
NORTH = [('ET-01',None),('ET-02','dep:loc:442'),('ET-03',None),('ET-04','dep:loc:513'),('ET-06',None),('ET-07',None),('ET-08',None),('ET-09',None),('ET-10',None)]
SOUTH = [('DR-01',None),('DR-02','dep:loc:1140'),('DR-04',None),('DR-05',None)]
location_es['dep:loc:1140'] = 'El asiento del clan Berilas junto al Men Rómen, en las colinas de Duil Rewinion: el asentamiento de los Hombres del Norte más adelantado hacia el este.'

def block_list(items, lang):
    return '\n\n'.join(demote(place_block(pid, lang, m)) for pid, m in items)

entry_es = demote(place_block('ET-00','es'))
entry_en = demote(place_block('ET-00','en'))
shared_es = block_list([(p, None) for p in SHARED], 'es')
shared_en = block_list([(p, None) for p in SHARED], 'en')

enc_es = encounter_entries('es')
enc_en = encounter_entries('en')

doc = f'''# Éothraim — Perfil narrativo regional
`region: 1 · depiction: dep:reg:1 · absorbió: Dor Rhunen (6)`

> **Nota de lectura.** Este documento junta en una sola lectura la interpretación editorial, el inventario narrativo cargado en seeds/DB y el diagnóstico crítico. Los IDs se muestran porque son la costura de trazabilidad; no se muestran JSON ni etiquetas mecánicas. Cuando un registro existe sólo en inglés, la versión española es una traducción editorial y el original literal aparece en la mitad inglesa. Las probabilidades de encuentro se expresan sólo en lenguaje relativo y horario, sin números. Los originales literales conservan incluso el lenguaje mecánico heredado cuando existe, porque una de las funciones de este documento es hacer visible esa contaminación.
>
> **Reading note.** This document joins in one reading the editorial interpretation, the narrative inventory loaded in seeds/DB, and the critical diagnosis. IDs are shown because they are the traceability seam; no JSON or mechanical tags are shown. When a record exists only in English, the Spanish version is an editorial translation and the literal original appears in the English half. Encounter probabilities are expressed only in relative and time-of-day language, without numbers. The literal originals preserve even inherited mechanical language where it exists, because one purpose of this document is to make that contamination visible.

## Español

### I. Apertura editorial

**Mood: lo que perdieron — un pueblo de caballos viviendo en la tierra que se le va.**

Éothraim es una región de horizonte antes que de monumentos, y su gente es un resto. Cuando los reinos de Rhovanion cayeron bajo los carros de guerra del este, hace más de mil años, la mayoría de los Hombres del Norte huyó, murió o fue vendida: los que cruzaron el bosque y el río llegaron a ser los Éothéod y después los Rohirrim; los que subieron al norte llegaron a ser los Bardings del lago. **Los Éothraim son los que no se fueron nunca**: los clanes que se replegaron a los pastos pobres donde nadie quería vivir, que aprendieron a agacharse bajo la ocupación y a abrir los corrales cuando colapsó, y que siguen acá mil años después, menos de lo que fueron, sin reyes desde Vidugavia, más viejos y más rústicos que todos sus primos. Rohan es lo que pudo haber sido este pueblo con cinco siglos de ciudades y juramentos de Gondor encima; Éothraim es lo que era: la casa larga en vez del salón dorado, el clan en vez del rey, el precio de cabeza en vez de la ley escrita. Son menos refinados que los Rohirrim y lo saben, y no se les ocurre que sea una desventaja.

Son unas ocho mil almas en siete clanes —la misma cuenta que las tribus de la antigua estepa magiar— repartidos en pastos de verano que se mueven con las manadas. Al oeste, contra el bosque, viven los Gramuz, leñadores y criadores de caballos más sedentarios, que gobernaron Buhr Widu después de la Peste: una frontera que es más vecindad que guerra. Los Éothraim viven de dos cosas por encima de todas, **el grano y el caballo**, y el viajero lo va a ver antes que cualquier otra cosa: campos de centeno robados a la pradera y tropas de yeguas que son riqueza, moneda y medida de todo. Comen carne de vaca y de caza, pescado de los dos ríos y miel de las abejas silvestres; toman leche de yegua; pagan las afrentas en caballos a dos por cabeza y en vacas a seis por una. Casi no usan moneda: la riqueza **se lleva puesta**, en broches de plata y rubíes del este cosidos al uso diario. Cuando se mueven, la aldea entera cabe en carros y no deja más marca que la hierba comida; cuando paran, construyen siempre lo mismo de un extremo al otro de su mundo: empalizada sobre terraplén, casas largas de madera y el fuego en el medio. Es lo mismo que construyen sus primos de Rohan, porque era la casa de su pueblo desde antes de que existiera Rohan.

La tierra es dos tierras que son una sola historia. Al norte, la pradera de hierba alta del Aguascálidas y el Surubeki: hierba más alta que la cruz de un caballo, sauces y álamos en rodales donde el agua sube, los pastos de verano de los clanes. Es lo que todavía tienen. Al sur, la meseta cae sin transición hacia la sombra de Dagorlad: hierba pluma y juncia, lagos salados, el suelo que se adelgaza hasta la roca, el agua como única razón para parar en cualquier parte. Es lo que se les va. Y en el este no hay frontera: hay **un gradiente de guerra**. Cuanto más al este, más columnas de polvo de las tribus —variags, nuriags, asdriags— y menos aldeas de carros; cuanto más al oeste, al revés. En el medio se cruzan las razias en las dos direcciones: el ganado robado de noche, la aldea quemada que el año pasado era de los unos y este año de los otros, el precio de cabeza cobrado entre enemigos tanto como entre clanes. Los orientales no son un ejército: son confederaciones vendibles, compradas y recompradas por la sombra del sudoeste, que les dio forma a toda su política, y algunos ya cabalgan bajo los estandartes del Enemigo. Por eso la pérdida acá no es metáfora ni pasado: es **la dirección del viento**. Los Beorill, el clan más al este, llevan generaciones en el punto más expuesto de su pueblo, en un burgo con la empalizada doble del lado de oriente y un pozo adentro, que es la diferencia entre aguantar un asedio y no aguantarlo. Y no se han movido. Ser Beorill es el destino del pueblo entero en miniatura.

Encima de todo esto, el cielo miente. Una hora antes del amanecer el este se enciende en un rojo violáceo sucio que no es el sol: es la luz atravesando el humo que sube del sur. Al atardecer, la luz tarda una eternidad antinatural en irse. La gente dice que siempre fue así. Los viejos dicen que no, que antes no. Y los kurganes de la llanura —más viejos que los Éothraim, levantados por un pueblo anterior que también se fue, con sus figuras de piedra mirando al este— dicen quién ganó esa discusión.

El máster no asigna autores; define un registro: **vikingo, anglosajón y magiar mezclados**. Como propuesta editorial —no como canon— la lente se triangula con cuatro autores, cada uno por una razón:

**Las elegías anglosajonas —*The Wanderer*, *The Ruin*, el *Beowulf* de los funerales— son la voz de la memoria de esta tierra**: la literatura exacta de un pueblo contando lo que fue. *Dónde quedó el caballo, dónde el jinete, dónde el tesoro del salón* es una pregunta que los Éothraim pueden hacerse mirando cualquier kurgán, y la respuesta —se lo llevó el este— es la historia entera de su pueblo.

**Sholójov es la espina dramática**: *El Don apacible* no trata de la vida cosaca sino de un pueblo viendo cómo su mundo se termina y negándose a creerlo: la negación cotidiana, el honor funcionando como moneda mientras el suelo se mueve, la gente bruta y buena sin palabras para lo que le pasa. Es la textura exacta de una noche al fuego con los Anthar: nadie explica la pérdida, pero está en cómo se sirve la leche.

**Taras Bulba da la ética violenta**: el wuirprik, la razia, la aldea quemada y vengada necesitan la crueldad leal de la estepa de Gógol, un mundo donde la violencia no es el fracaso del orden sino su forma, y donde la hospitalidad y la venganza son el mismo músculo.

**Y Willa Cather escribe la supervivencia**: nadie escribió mejor la frontera de viabilidad de la llanura, la sequía como destino, las familias que aguantan por pura tozudez, la casa como acto de obstinación contra el horizonte. Es el registro de Burh Beorills y de cada carro que vuelve a los pastos del sur un año más.

La firma sensorial es horizontalidad, viento, humo, leche de yegua, hierba dulce, cuero trabajado, metal escaso y precioso; y hacia el este, polvo, sal, el rojo violáceo del falso amanecer y el crepúsculo que no termina. El paisaje emocional es libertad orgullosa y vulnerabilidad constante: un pueblo que no se arrodilla, viviendo en la tierra que se le va, y que responde como responde su casa: cerrando mejor la empalizada del lado del este.

Las historias que esta región invita a escribir: una razia recuperada o perdida, y el precio de cabeza que cuelga de ella; un matrimonio cerrado en la asamblea de verano que rearregla los pastos de dos clanes; un joven de los Anthar que vuelve del este con la barba recién ganada y una historia que no cuenta entera; una columna de polvo en el horizonte y dos horas para decidir; un anciano de Burh Beorills que sabe distinguir los estandartes de las tribus y vende caro ese saber; el bosquecillo sagrado donde cuelgan los cabestros de los caballos buenos, y lo que significa llevar uno.

### II. La tierra tal como está escrita

#### Aspecto general
`dep:reg:1`

*Traducción editorial; el original de la seed está sólo en inglés.*

{aspect_es}

{land_fact_es}

#### Descripciones rotativas

Las doce rotaciones alternan por construcción: las impares son la pradera de hierba alta del norte (el Éothraim original) y las pares la estepa seca del sur (el Dor Rhunen absorbido). Leídas en secuencia, oscilan entre hierba dulce y polvo: el mood convertido en ritmo. *Traducción editorial; los originales están en la mitad inglesa.*

{rotations_block('es')}

#### Terreno y modos de paso

*Traducción editorial; los originales están en la mitad inglesa.*

{biome_block('es')}

#### Entrada a la región

{entry_es}

### III. Lugares y presencias

#### Patrimonio ambiental común de los Hombres del Norte

Estas piezas no pertenecen sólo a Éothraim: atraviesan el patrimonio compartido con Rohan. Se incluyen completas porque forman el aire social que respira el viajero en esta región.

{shared_es}

#### La pradera del norte: lo que todavía tienen

{block_list(NORTH, 'es')}

#### La estepa del sur: lo que se les va

{block_list(SOUTH, 'es')}

### IV. Encuentros y habitantes

La matriz dibuja la primera verdad de la región sin que nadie se lo pida: lo más probable no es un monstruo ni una maravilla, sino **campo sembrado y manadas de caballos**. Inmediatamente después, a la par, la gente de la tierra y la gente del este: los Éothraim y los Éothraim errantes en el mismo escalón que los Asdriags. Es la frontera hecha número. Detrás vienen los orientales genéricos, las columnas, los soldados de la sombra y, raros y duros, los Variags. La lectura siguiente usa la frecuencia relativa dentro de Éothraim y su ritmo horario; no reproduce porcentajes ni niveles. Casi todas las entidades pueden aparecer en grados distintos —rastro, humo, huellas, figuras lejanas, actividad observada o contacto directo—; esas formas no se repiten una por una salvo cuando cambian el sentido del encuentro.

{enc_es}

### V. Diagnóstico editorial

#### Lo que encaja

La fusión con Dor Rhunen es la más coherente de toda la consolidación, porque el máster ya la había hecho antes que nosotros: trata a Rohan, Wold, Éothraim y Dor Rhunen como *la misma gente en cuatro momentos*, y define a Dor Rhunen como *lo que perdieron*. El aspecto reescrito y las doce rotaciones alternadas cuentan la región como dos tierras y una sola historia, y la apertura le da la causa que faltaba: la presión viene del sudeste, de Mordor a través de sus clientes orientales.

La matriz cuenta la guerra del gradiente sola. Éothraim y Éothraim errantes quedan arriba, a la par de los Asdriags; detrás, los orientales genéricos, las columnas en marcha, los auxiliares asdriags y sagath bajo los estandartes de Sauron y, como excepción dura, los Variags de Khand. Grano y caballos dominan todo, que es como debe ser en una tierra donde la economía se ve antes que la sociedad.

Los lugares escritos sostienen un sistema completo de honor, memoria, culto y arqueología de la estepa: los burgos, el bosquecillo de los cabestros, el kurgán de la figura, el poste de los clavos, Burh Beorills con su doble empalizada, el último balbal que mira al sudoeste, la salina de las cuadrículas. Es lo mejor de la región, y con la fusión ganó su mitad oscura.

La Aldea de los Carros y Las columnas son encuentros (`ent:wagon_village`, `ent:rhunen_columns`), no lugares —la decisión correcta: son gente que se mueve— y en esta pasada sus fichas recuperaron el material completo del máster que se había perdido al cargar: que la mayoría de los Éothraim no vive en burgos, la hospitalidad de la tienda con su pregunta por cuánto vale el viajero *porque necesitan saber dónde sentarlo*, el cálculo de una columna cuando ve a un hombre solo, y el secreto de la temporada: *todas van en la misma dirección, y no es la dirección de los pastos*.

Los no-muertos nocturnos, que en otra estepa serían ruido, acá tienen domicilio: a pocas jornadas de Dagorlad, el campo de la Última Alianza respira. Conviene atarlos a Dagorlad y a la regla de los kurganes —nadie toca lo enterrado— y no usarlos como aparición genérica.

#### Tensiones productivas

El gradiente oeste/este existe sólo en la prosa. La matriz da la misma probabilidad de cruzar Asdriags junto a Buhr Widu que junto a Burh Beorills. La rebaja de niveles es la mitigación acordada; el arreglo de verdad es espacial (issue #251, y la retícula de hexágonos que quedó pensada para después de los perfiles).

La fusión trajo vecinos de borde en niveles mínimos: la caravana, los que no son de nadie y el carro de Dale vienen de las piezas de los Gramuz, y los errantes del fuego vienen de un paquete élfico. Como excepciones de frontera funcionan; si subieran, diluirían la identidad.

La fauna oriental nueva amplía el registro con gatos pescadores, zorros voladores, águilas rojas y rárorassi. Los gatos pescadores tienen sentido en las orillas del Men Rómen, no en la pradera del norte; las águilas rojas son de las Montañas Rojas y del Viento, y acá sólo pueden ser cazadoras que bajan de lejos. Los dracos terrestres y las bestias aladas sólo tienen sentido como catástrofe, borde de mapa o noticia, jamás como fauna.

#### Posibles desajustes

`DR-06 · Los vados del norte` era en realidad la pieza `WO-03` del Wold cargada con el prefijo equivocado —la familia WO del máster tenía el hueco exacto en WO-03— y con la location georreferenciada junto al Anduin en vez de en el cruce de la ruta 3045 con el Onodlo, donde el máster la ubica. En esta pasada volvió a Rohan con su nombre correcto: la location 171 quedó en el vado real (norte del Wold) y la pieza es `WO-03`, region 62. Esperaba en la frontera equivocada; ahora espera en la correcta.

`RO-A1` y `RO-A2` siguen asignadas a Éothraim. Lo verdaderamente común —el viento, que todo el mundo monte— sirve; las menciones al Entaguas y a las Montañas Blancas son de Rohan. `RO-A3`, que hablaba de fueros gondorianos y de la Peste en Calenardhon, ya fue sacada de la región en esta pasada.

Uno de los contactos de los Variags describe un troll acorazado plantado en el camino: buen texto, entidad equivocada. Los contactos de los Dúnedain siguen anclados en las Weather Hills y Minhiriath; la limpieza los dejó raros, pero el anclaje sigue siendo ajeno.

“Gente rural” y “gente urbana” son categorías genéricas de Eriador/Gondor. Los “mastines de las ciénagas” están anclados a tierras dunedain; si se quieren perros de pastoreo, deberían ser perros de los Hombres del Norte. Los angusaiweli traen un registro de bestiario pulp. Varias fichas largas siguen contaminadas por estadísticas de juego (la de los Variags conserva pesos promedio y “carácter físico”) y necesitan una pasada literaria.

Hay duplicaciones conceptuales que decidir: “Lobos” y “Lobos grises”; “Cabras” y “Cabras monteses”; “Manadas de caballos” y “Caballos salvajes”; “Éothraim” y “Éothraim errantes”, dos entidades para un mismo pueblo, que sólo se justifican si una es el pueblo en su tierra y la otra el pueblo en movimiento y en disputa; “Asdriags” y “Soldados asdriags y sagath”, que sí se justifican: la tribu y su brazo vendido a la sombra.

#### Material literario no cargado, movido o transformado

**Correcciones aplicadas en esta pasada.** `RO-A3` fue sacada de la región. El bioma de colinas, que describía estribaciones de las Montañas Blancas con vid y olivo, se reescribió como los cordones pelados de la estepa. El bioma de llanura ganó la frase seca del sur. Las locations `442` y `513` pasaron de Eolburg y Vidusbaurg a **Buhr Ailgra** y **Buhr Widu**, y los nombres viejos quedaron en el lore de cada lugar como la forma de los mapas del oeste y de las crónicas. En la matriz se conectaron los soldados asdriags y sagath y los Variags, se rebajaron los orientales genéricos y los orcos comunes, y se sacaron los crebain, que son los cuervos espías de Dunland e Isengard.

**`ET-05` y `DR-03` fueron transformados en encuentros**, no perdidos. La versión anterior de este perfil hablaba de una “zona gris de carga”; era un snapshot desactualizado del mundo de 87 regiones. Lo que sí falta es el resto de sus fichas (ver *Tensiones productivas*).

**`ctx_los_hombres_del_norte_paquete_de_cuatro`** no es un registro cargado, pero su idea —el mismo pueblo en cuatro momentos— es ahora la columna de la apertura.

**`et08_grove` fue transformado correctamente**: sus posibilidades viven en las interacciones del bosquecillo.

**`DR-04` y `DR-05` se enriquecieron al cargarse.** El balbal del máster pasó a ser *el último balbal*, el más meridional, el que mira al sudoeste; los lagos salados pasaron a ser una salina con economía, cuadrículas y reclamos tribales respetados *mientras no haya motivo para no hacerlo*. Las versiones cargadas son mejores que el máster.

#### Inconsistencias internas detectadas

La ficha factual habla de seis tribus; `ET-06` habla de siete clanes, y llama a los Anthar “los cinco clanes del oeste”. Hay que decidir si Anthar es un clan, una confederación o una fracción política.

El río se llama *Warwater* en la región y las rotaciones, *Running Water* en las fichas de lugares y *Aguascálidas* en la traducción.

El clan del este aparece como Beorill, Berilas y Berilabaurg. La regla adoptada es que la forma nativa es **Beorill** y las otras son formas rohírricas o de crónica; pero el lore de `DR-02` todavía dice “clan Berilas” en su voz principal.

Persisten duplicados de locations sin geometría (1188, 1173, 1195), y Buhr Waldmarh y Buhr Mahrling no tienen geometría, lo que limita su uso real en el mapa.

No hay variantes estacionales o climáticas, y esta región las pide más que ninguna: la prosa ya habla de primavera furiosa, veranos ardientes en el sur, inviernos mortales, barro de deshielo y luz contaminada.

#### Qué falta

Falta la ficha completa de la vida móvil y de las columnas: la pieza existe, pero su mitad narrativa no. Falta la frontera este como trama: puestos de observación, señales, la información que Burh Beorills vende cara, trueque con Dorwinion. Y falta la microgeografía del agua: el Aguascálidas turbio, el Surubeki claro, el Lago del Bosque, los arroyos escondidos de los rodales, los pozos que deciden la estepa.

La fusión resolvió la primera división de la región: ya no está escrita en dos geografías, porque Éothraim y Dor Rhunen son una sola historia. Sigue escrita en dos registros: la voz de autoría, concreta y culturalmente precisa, y la voz de bestiario genérico heredado. El trabajo pendiente no es agregar cosas, sino reconciliar esas dos voces.

## English

### I. Editorial opening

**Mood: what they lost — a horse-people living on the land that is slipping away from them.**

Éothraim is a region of horizon before monuments, and its people are a remnant. When the kingdoms of Rhovanion fell beneath the war-wains of the east, more than a thousand years ago, most of the Northmen fled, died or were sold: those who crossed the forest and the river became the Éothéod and then the Rohirrim; those who went north became the Bardings of the lake. **The Éothraim are the ones who never left**: the clans that fell back to the poor pastures where nobody wanted to live, that learned to stoop under the occupation and to open the corrals when it collapsed, and that are still here a thousand years later, fewer than they were, without kings since Vidugavia, older and rougher than all their cousins. Rohan is what this people might have become with five centuries of Gondor’s cities and oaths on top of it; Éothraim is what it was: the longhouse instead of the golden hall, the clan instead of the king, the head-price instead of written law. They are less refined than the Rohirrim and they know it, and it does not occur to them that this is a disadvantage.

They are some eight thousand souls in seven clans — the same count as the tribes of the old Magyar steppe — spread over summer pastures that move with the herds. To the west, against the forest, live the Gramuz, more settled foresters and horse-breeders who ruled Buhr Widu after the Plague: a border that is more neighbourhood than war. The Éothraim live on two things above all, **grain and the horse**, and the traveller will see it before anything else: rye fields stolen from the prairie and droves of mares that are wealth, currency and the measure of everything. They eat beef and game, fish from the two rivers, honey from the wild bees; they drink mare’s milk; they pay for insults in horses at two to a head and in cows at six to one. They hardly use coin: wealth **is worn**, in silver brooches and eastern rubies sewn onto everyday things. When they move, the whole village fits in wagons and leaves no mark but cropped grass; when they halt, they always build the same thing from one end of their world to the other: palisade on earthwork, wooden longhouses, the fire in the middle. It is what their Rohan cousins build, because it was their people’s house before Rohan existed.

The land is two lands that are one story. To the north, the tall-grass prairie of the Warwater and the Surubeki: grass taller than a horse’s withers, willows and poplars in stands where the water rises, the clans’ summer pastures. It is what they still have. To the south, the plateau drops without transition toward the shadow of Dagorlad: feathergrass and sedge, salt lakes, soil thinning to rock, water as the only reason to stop anywhere. It is what they are losing. And in the east there is no border: there is **a gradient of war**. The farther east, the more dust-columns of the tribes — Variags, Nuriags, Asdriags — and the fewer wagon villages; the farther west, the reverse. In between, raids cross in both directions: cattle stolen at night, the burned village that belonged to one side last year and to the other this year, the head-price collected between enemies as much as between clans. The Easterlings are not an army: they are saleable confederations, bought and rebought by the shadow to the southwest, which has shaped all their politics, and some already ride under the Enemy’s banners. That is why loss here is neither metaphor nor past: it is **the direction of the wind**. The Beorill, the easternmost clan, have spent generations at their people’s most exposed point, in a burgh with a double palisade on the eastern side and a well inside, which is the difference between withstanding a siege and not. And they have not moved. To be Beorill is the whole people’s fate in miniature.

Above all this, the sky lies. An hour before dawn the east kindles in a dirty violet-red that is not the sun: it is light passing through the smoke rising from the south. At dusk, the light takes an unnatural age to leave. People say it was always so. The old say no, not before. And the kurgans of the plain — older than the Éothraim, raised by an earlier people who also left, their stone figures looking east — say who won that argument.

The master assigns no authors; it defines a register: **Viking, Anglo-Saxon and Magyar mixed**. As an editorial proposal — not as canon — the lens is triangulated with four authors, each for a reason:

**The Anglo-Saxon elegies — *The Wanderer*, *The Ruin*, the funerals of *Beowulf* — are the voice of this land’s memory**: the exact literature of a people telling what it was. *Where has the horse gone, where the rider, where the hall’s treasure* is a question the Éothraim can ask looking at any kurgan, and the answer — the east took it — is the whole history of their people.

**Sholokhov is the dramatic spine**: *And Quiet Flows the Don* is not about Cossack life but about a people watching its world end and refusing to believe it: everyday denial, honour working as currency while the ground shifts, rough good people without words for what is happening to them. It is the exact texture of a night at the fire with the Anthar: nobody explains the loss, but it is in how the milk is served.

***Taras Bulba* gives the violent ethic**: the wuirprik, the raid, the burned and avenged village need the loyal cruelty of Gogol’s steppe, a world where violence is not the failure of order but its form, and where hospitality and vengeance are the same muscle.

**And Willa Cather writes survival**: nobody wrote better the viability frontier of the plain, drought as destiny, families holding on out of sheer stubbornness, the house as an act of obstinacy against the horizon. It is the register of Burh Beorills and of every wagon that goes back to the southern pastures one more year.

The sensory signature is horizontality, wind, smoke, mare’s milk, sweet grass, worked leather, scarce and precious metal; and toward the east, dust, salt, the violet-red of the false dawn and the dusk that never ends. The emotional landscape is proud freedom and constant vulnerability: a people that does not kneel, living on the land that is slipping away from it, and answering the way its house answers: by closing the eastern palisade better.

The stories this region invites: a raid recovered or lost, and the head-price hanging from it; a marriage closed at the summer assembly that rearranges two clans’ pastures; a young Anthar back from the east with a newly earned beard and a story he does not tell in full; a dust-column on the horizon and two hours to decide; an old man in Burh Beorills who can tell the tribes’ banners apart and sells that knowledge dear; the sacred copse where the halters of good horses hang, and what it means to bring one.

### II. The land as written

#### General aspect
`dep:reg:1`

{aspect_en}

{land_fact_en}

#### Rotating descriptions

The twelve rotations alternate by construction: odd ones are the northern tall-grass prairie (the original Éothraim), even ones the dry southern steppe (the absorbed Dor Rhunen). Read in sequence they swing between sweet grass and dust: the mood turned into rhythm.

{rotations_block('en')}

#### Terrain and modes of passage

{biome_block('en')}

#### Entering the region

{entry_en}

### III. Places and presences

#### Shared ambient heritage of the Northmen

These pieces do not belong only to Éothraim: they cross the heritage shared with Rohan. They are included in full because they form the social air the traveller breathes in this region.

{shared_en}

#### The northern prairie: what they still have

{block_list(NORTH, 'en')}

#### The southern steppe: what they are losing

{block_list(SOUTH, 'en')}

### IV. Encounters and inhabitants

The matrix draws the region’s first truth unprompted: the likeliest thing is neither monster nor marvel, but **sown field and horse herds**. Right after, on the same step, the people of the land and the people of the east: the Éothraim and the wandering Éothraim level with the Asdriags. It is the frontier turned into a number. Behind them come the generic Easterlings, the columns, the soldiers of the shadow and, rare and hard, the Variags. The reading below uses frequency relative to Éothraim itself and its time-of-day rhythm; it does not reproduce percentages or levels. Almost every entity can appear in different degrees — sign, smoke, tracks, distant figures, observed activity or direct contact —; those forms are not repeated one by one unless they change the meaning of the encounter.

{enc_en}

### V. Editorial diagnosis

#### What fits

The merge with Dor Rhunen is the most coherent of the whole consolidation, because the master had made it before we did: it treats Rohan, Wold, Éothraim and Dor Rhunen as *the same people at four moments*, and defines Dor Rhunen as *what they lost*. The rewritten aspect and the twelve alternating rotations tell the region as two lands and one story, and the opening supplies the missing cause: the pressure comes from the southeast, from Mordor through its eastern clients.

The matrix tells the war of the gradient on its own. The Éothraim and wandering Éothraim stand at the top, level with the Asdriags; behind them, the generic Easterlings, the moving columns, the Asdriag and Sagath auxiliaries under Sauron’s banners and, as a hard exception, the Variags of Khand. Grain and horses dominate everything, as they should in a land where economy is seen before society.

The authored places sustain a complete system of honour, memory, worship and steppe archaeology: the burghs, the copse of halters, the kurgan of the figure, the post of nails, Burh Beorills with its double palisade, the last balbal looking southwest, the gridded salt pan. It is the region’s best material, and the merge gave it its dark half.

The Wagon Village and The columns are encounters (`ent:wagon_village`, `ent:rhunen_columns`), not places — the right call: they are people who move — and in this pass their records recovered the master material that had been lost in loading: that most Éothraim do not live in burghs, the hospitality of the tent with its question of what the traveller is worth *because they need to know where to seat him*, a column’s calculation when it sees a lone man, and the secret of the season: *they all go in the same direction, and it is not the direction of the pastures*.

Nocturnal undead, which would be noise on another steppe, have an address here: a few days from Dagorlad, the field of the Last Alliance breathes. They should be tied to Dagorlad and to the rule of the kurgans — nobody touches what is buried — and not used as a generic apparition.

#### Productive tensions

The west/east gradient exists only in prose. The matrix gives the same probability of meeting Asdriags beside Buhr Widu as beside Burh Beorills. Lowered levels are the agreed mitigation; the real fix is spatial (issue #251, and the hex grid left for after the profiles).

The merge brought border neighbours at minimal levels: the caravan, those who belong to nobody and the Dale cart come from the Gramuz pieces, and the fireside wanderers from an elven package. As frontier exceptions they work; if raised, they would dilute the identity.

The new eastern fauna widens the register with fishing cats, flying foxes, red eagles and rárorassi. Fishing cats make sense on the shores of the Men Rómen, not on the northern prairie; red eagles belong to the Red Mountains and the Mountains of the Wind, and here can only be hunters coming down from afar. Land drakes and fell beasts only make sense as catastrophe, map-edge or news, never as fauna.

#### Possible mismatches

`DR-06 · The northern fords` was actually the Wold piece `WO-03` loaded under the wrong prefix — the master’s WO family had its exact gap at WO-03 — and with its location georeferenced beside the Anduin instead of at the road 3045 crossing of the Onodlo, where the master places it. In this pass it went back to Rohan under its correct name: location 171 now stands at the real ford (northern Wold) and the piece is `WO-03`, region 62. It used to wait at the wrong border; now it waits at the right one.

`RO-A1` and `RO-A2` remain assigned to Éothraim. What is truly common — the wind, everyone riding — serves; the mentions of the Entwash and the White Mountains are Rohan’s. `RO-A3`, which spoke of Gondorian charters and the Plague in Calenardhon, was removed from the region in this pass.

One of the Variags’ contacts describes an armoured troll standing in the road: good writing, wrong entity. The Dúnedain contacts are still anchored in the Weather Hills and Minhiriath; the cleanup made them rare, but the anchoring remains foreign.

“Rural Men” and “Urban Men” are generic Eriador/Gondor categories. “Marsh Mastiffs” are anchored in Dúnedain lands; if herding dogs are wanted, they should be dogs of the Northmen. The angusaiweli bring a pulp-bestiary register. Several long records are still contaminated by game statistics (the Variags’ keeps average weights and “physical character”) and need a literary pass.

There are conceptual duplications to decide: “Wolves” and “Grey Wolves”; “Goats” and “Wild Goats”; “Horse Herds” and “Wild Horses”; “Eothraim” and “Wandering Eothraim”, two entities for one people, justified only if one is the people on its land and the other the people in motion and in dispute; “Asdriags” and “Asdriag & Sagath Soldiers”, which are justified: the tribe and its arm sold to the shadow.

#### Literary material not loaded, moved, or transformed

**Corrections applied in this pass.** `RO-A3` was removed from the region. The hills biome, which described White Mountains foothills with vine and olive, was rewritten as the bare ridges of the steppe. The plain biome gained the dry southern phrase. Locations `442` and `513` went from Eolburg and Vidusbaurg to **Buhr Ailgra** and **Buhr Widu**, with the old names kept in each place’s lore as the form used by western maps and chronicles. In the matrix, the Asdriag and Sagath soldiers and the Variags were connected, generic Easterlings and common orcs were lowered, and the crebain — the spy-crows of Dunland and Isengard — were removed.

**`ET-05` and `DR-03` were transformed into encounters**, not lost. The previous version of this profile spoke of a “loading grey zone”; it was a stale snapshot from the 87-region world. What is missing is the rest of their records (see *Productive tensions*).

**`ctx_los_hombres_del_norte_paquete_de_cuatro`** is not a loaded record, but its idea — the same people at four moments — is now the backbone of the opening.

**`et08_grove` was transformed correctly**: its possibilities live in the copse interactions.

**`DR-04` and `DR-05` were enriched when loaded.** The master’s balbal became *the last balbal*, the southernmost, the one looking southwest; the salt lakes became a salt pan with an economy, grids and tribal claims respected *as long as there is no reason not to*. The loaded versions are better than the master.

#### Internal inconsistencies detected

The factual record speaks of six tribes; `ET-06` speaks of seven clans, and calls the Anthar “the five western clans”. It must be decided whether Anthar is a clan, a confederation or a political faction.

The river is *Warwater* in the region and rotations, *Running Water* in the place records and *Aguascálidas* in the Spanish translation.

The eastern clan appears as Beorill, Berilas and Berilabaurg. The adopted rule is that the native form is **Beorill** and the others are Rohirric or chronicle forms; but the lore of `DR-02` still says “Berilas clan” in its main voice.

Geometry-less duplicate locations persist (1188, 1173, 1195), and Buhr Waldmarh and Buhr Mahrling have no geometry, which limits their real use on the map.

There are no seasonal or weather variants, and this region asks for them more than any: its prose already speaks of furious spring, burning southern summers, deadly winters, thaw-mire and tainted light.

#### What is missing

The full record of mobile life and of the columns is missing: the piece exists, its narrative half does not. The eastern frontier as plot is missing: watch posts, signals, the information Burh Beorills sells dear, trade with Dorwinion. And the microgeography of water is missing: the turbid Warwater, the clear Surubeki, the Forest Lake, the hidden streams of the tree stands, the wells that decide the steppe.

The merge resolved the region’s first division: it is no longer written in two geographies, because Éothraim and Dor Rhunen are one story. It is still written in two registers: the authored voice, concrete and culturally precise, and the inherited generic-bestiary voice. The work ahead is not to add things but to reconcile those two voices.
'''

OUT.write_text(doc, encoding='utf-8')
print(OUT)
print('lines', len(doc.splitlines()), 'chars', len(doc))
