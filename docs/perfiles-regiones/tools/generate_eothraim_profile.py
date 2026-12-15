import json
from pathlib import Path

ROOT = Path('/Users/christiankarldelhey/Documents/Middle Earth Map')
OUT = ROOT / 'docs/perfiles-regiones/eothraim.md'
extract = json.load(open('/tmp/eothraim_extract.json'))
narration_records = json.load(open(ROOT / 'database/seeds/data/json/narration.json'))['records']
narr_by_id = {r['id']: r for r in narration_records if r.get('id') in {
    'dep:reg:1','dep:loc:442','dep:loc:513','dep:biome:1:forest','dep:biome:1:plain','dep:biome:1:road','dep:biome:1:trail'
}}
places = {p['id']: p for p in extract['places']}
interactions = extract['interactions']
inter_by_place = {}
for it in interactions:
    inter_by_place.setdefault(it.get('places_narration_id'), []).append(it)

reg = narr_by_id['dep:reg:1']

rotation_es = [
    'Grandes llanuras de hierba alta donde el Aguascálidas y el Surubeki alimentan los pastos de un pueblo seminómada de caballos. El viento gobierna el paisaje y el horizonte siempre es ancho. Los Éothraim viven siguiendo a sus rebaños.',
    'Hierba más alta que la cruz de un caballo, doblada toda en una misma dirección por el viento del este. Los Éothraim leen la tierra por su movimiento —hacia dónde se fueron las manadas, de dónde viene la lluvia— y rara vez se equivocan.',
    'El centeno silvestre y la hierba dulce corren sin interrupción hasta el horizonte, con sauces marcando los cursos escondidos del Aguascálidas y el Surubeki. Se dice que las Entesas caminaron alguna vez por acá, y la riqueza del suelo todavía lo confirma.',
    'La llanura se aplana tan completamente que un jinete en la loma puede ver llegar el clima de mañana desde dos días de distancia. Ninguna colina interrumpe; el único abrigo es el valle del río, donde se juntan los álamos y el agua se vuelve lenta.',
    'Los veranos son cálidos y bastante largos para engordar ganado; los inviernos, bastante fríos para matar al descuidado. Entre ambos, una primavera breve y furiosa en la que la llanura florece dorada y blanca antes de que la hierba lo reclame todo.',
    'Un pueblo seminómada de caballos que posee la tierra moviéndose sobre ella. Sus campamentos no dejan marca; sólo la hierba comida y las rodadas de los carros dicen que alguien pasó.'
]

biome_es = {
    'dep:biome:1:forest': [
        'Rodales dispersos y bosques de galería de roble y sauce a lo largo de los arroyos de las grandes praderas del sur: islas de sombra entre los pastos de caballos de los Éothraim.',
        'Abierto, soleado y ruidoso de viento sobre la hierba.'
    ],
    'dep:biome:1:plain': [
        'Amplias praderas del norte extendidas, planas, hasta el cielo; pasto rico en verano y barro en el deshielo de primavera, siempre sonoras de viento sobre la hierba.'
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
}

entity_es_title = {
'Grain Fields':'Campos de grano','Horse Herds':'Manadas de caballos','Easterlings':'Hombres del Este','Eothraim':'Éothraim','Foxes':'Zorros','Merisc Tyka':'Merisc Tyka','Wolves':'Lobos','Birds':'Aves','Waterfowl':'Aves acuáticas','Culcarnix':'Culcarnix','Deer':'Ciervos','Dúnedain':'Dúnedain','Fintónarki':'Fintónarki','Fish':'Peces','Hares':'Liebres','Rabbits':'Conejos','Undarlaif':'Undarlaif','Owls':'Búhos','Undead':'No-muertos','Crows':'Cuervos','Egils Vipers':'Víboras egil','Green Asps':'Áspides verdes','Hornets':'Avispones','Nethairin':'Nethairin','Wild Bees':'Abejas silvestres','Boars':'Jabalíes','Common Orcs':'Orcos comunes','Goats':'Cabras','Grazing Animals':'Animales de pastoreo','Kine Of Araw':'Vacunos de Araw','Land Drakes':'Dracos terrestres','Marsh Mastiffs':'Mastines de las ciénagas','Sheep':'Ovejas','White Foxes':'Zorros blancos','Gorcrows':'Gorcrows','Ravens':'Cuervos grandes','Thrushes':'Zorzales','Fell Beasts':'Bestias aladas caídas','Natural Hazards':'Peligros naturales','Wild Goats':'Cabras monteses','Wild Horses':'Caballos salvajes','Black Swans':'Cisnes negros','Crebain':'Crebain','Bears':'Osos','Grey Wolves':'Lobos grises','Rural Men':'Gente rural','Bats':'Murciélagos','Aurych':'Aurych','Caru':'Caru','Angusaiweli':'Angusaiweli','Dwarves':'Enanos','Solitary Dwarf':'Enano solitario','Urban Men':'Gente urbana'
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
'Crebain':'Grandes cuervos negros de inclinación maligna, a menudo servidores de poderes oscuros. Comen carroña, hostigan a los heridos y pueden cazar a un viajero solitario por orden de un amo cruel.',
'Bears':'Osos grandes de bosque y montaña, solitarios y normalmente lentos para la ira, pero inmensamente fuertes cuando se los provoca. Evitan a la gente; sorprendidos, acorralados o con crías son catastróficos.',
'Grey Wolves':'El lobo común de la Tierra Media, casi negro en tierras cálidas y casi blanco en el norte. Vive en familias o manadas que cazan cooperativamente; evita a los armados, pero es peligroso para quien anda solo o débil.',
'Rural Men':'Etiqueta amplia para la gente campesina de Eriador y Gondor: sangre mezclada, ropa sencilla, trabajo de granja, pastura y trueque. Su acogida del extraño oscila entre amabilidad y recelo según los tiempos.',
'Bats':'Murciélagos de cueva, ruina y árbol hueco que salen al atardecer a cazar insectos sobre agua y bosque. Solos no amenazan; en colonias profundas forman techos vivos e inquietantes.',
'Aurych':'Ganado domesticado de Wilderland, de cuerpo castaño oscuro, patas y frente más claras, y grandes cuernos curvos en los toros. Migra con las estaciones y puede recorrer territorios amplios.',
'Caru':'Un gran ciervo marrón del norte, una de las pocas especies en las que ambos sexos llevan asta. Se mueve en manadas inmensas por campo abierto y bosque quebrado; verlo migrar es un espectáculo de las tierras grandes.',
'Angusaiweli':'Los “pájaros no-pájaros de hierro”: reptiles de sangre caliente emparentados con aves no voladoras, grises o negros y de ojos rojos. Extraños, resistentes y veloces; su rareza inquieta aunque no todos sean una amenaza directa.',
'Dwarves':'Un encuentro fortuito con Enanos de viaje: normalmente una partida pequeña entre fortalezas montañosas y mercados de los Hombres. Directos, vigilantes y sensibles al agravio; duros, pero honestos en el trato justo.',
'Solitary Dwarf':'Un solo Enano lejos de cualquier fortaleza: errante, exiliado, artesano en busca de trabajo o portador de una misión o afrenta privada. Callado y receloso, pero firme y valioso cuando se gana su confianza.',
'Urban Men':'Etiqueta amplia para la gente de ciudades de Eriador y Gondor —Bree, Tharbad, Pelargir, Minas Tirith y otras— de sangre y oficios mezclados. Acostumbrada al tránsito y a los extraños, oscila entre indiferencia ocupada, amabilidad y sospecha.'
}

groups_es = [
    ('La riqueza visible de la llanura', ['Grain Fields','Horse Herds']),
    ('La gente que define la región', ['Eothraim','Easterlings']),
    ('Forasteros, potencias y error de escala', ['Dúnedain','Rural Men','Urban Men','Dwarves','Solitary Dwarf','Common Orcs']),
    ('Ganado, presas y animales de pastoreo', ['Deer','Grazing Animals','Wild Horses','Aurych','Kine Of Araw','Sheep','Goats','Wild Goats','Fintónarki','Caru','Culcarnix','Rabbits','Hares']),
    ('Cazadores, carroñeros y animales peligrosos', ['Wolves','Grey Wolves','Merisc Tyka','Undarlaif','Foxes','White Foxes','Bears','Boars','Marsh Mastiffs','Natural Hazards']),
    ('Aves de la hierba, el agua y el cielo', ['Birds','Waterfowl','Crows','Ravens','Thrushes','Gorcrows','Crebain','Black Swans','Owls','Bats']),
    ('Vida menor, reptiles e insectos', ['Fish','Egils Vipers','Green Asps','Nethairin','Wild Bees','Hornets','Angusaiweli']),
    ('Presencias extraordinarias', ['Undead','Land Drakes','Fell Beasts'])
]
groups_en = [
    ('The visible wealth of the plain', ['Grain Fields','Horse Herds']),
    ('The people who define the region', ['Eothraim','Easterlings']),
    ('Outsiders, powers, and problems of scale', ['Dúnedain','Rural Men','Urban Men','Dwarves','Solitary Dwarf','Common Orcs']),
    ('Herd-beasts, prey, and grazing animals', ['Deer','Grazing Animals','Wild Horses','Aurych','Kine Of Araw','Sheep','Goats','Wild Goats','Fintónarki','Caru','Culcarnix','Rabbits','Hares']),
    ('Hunters, scavengers, and dangerous animals', ['Wolves','Grey Wolves','Merisc Tyka','Undarlaif','Foxes','White Foxes','Bears','Boars','Marsh Mastiffs','Natural Hazards']),
    ('Birds of grass, water, and sky', ['Birds','Waterfowl','Crows','Ravens','Thrushes','Gorcrows','Crebain','Black Swans','Owls','Bats']),
    ('Small life, reptiles, and insects', ['Fish','Egils Vipers','Green Asps','Nethairin','Wild Bees','Hornets','Angusaiweli']),
    ('Extraordinary presences', ['Undead','Land Drakes','Fell Beasts'])
]

def freq_phrase(d, lang='es'):
    m = d['max_abs']
    if m >= 4.0:
        base = ('una de las presencias más constantes y probables de la región' if lang=='es' else 'one of the region’s most constant and likely presences')
    elif m >= 2.4:
        base = ('parte del fondo ordinario del viaje' if lang=='es' else 'part of the ordinary background of travel')
    elif m >= 1.75:
        base = ('un encuentro habitual sin llegar a dominar la jornada' if lang=='es' else 'a habitual encounter without dominating the day')
    elif m >= 1.4:
        base = ('un encuentro ocasional' if lang=='es' else 'an occasional encounter')
    elif m >= 0.9:
        base = ('una presencia infrecuente' if lang=='es' else 'an infrequent presence')
    elif m >= 0.55:
        base = ('una posibilidad rara pero real' if lang=='es' else 'a rare but real possibility')
    else:
        base = ('una excepción, más propia del asombro o de la mala fortuna que de la rutina' if lang=='es' else 'an exception, belonging more to wonder or ill luck than to routine')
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
                label = 'La descripción de la location conserva otra versión:' if lang=='es' else 'The location description preserves another version:'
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

def entity_note_extra(name, lang):
    if name == 'Eothraim':
        if lang=='es':
            return 'Un contacto cargado muestra el tono exacto de la hospitalidad: una familia junto a una línea de caballos pone un cuenco en la mano del viajero antes de saber su nombre. “Sentate, comé; contanos cómo está la hierba.” Están por mover la manada y quieren saber, río por río, el estado del pasto y del agua en el camino por el que vino.'
        return "One loaded contact gives the exact tone of the hospitality: horse-folk at a picket-line put a bowl in the traveller’s hand before they have his name. “Sit, eat — tell us the grass.” They are moving the herd within the week and want the state of grazing and water on the road he came by, exact, river by river."
    if name == 'Easterlings':
        if lang=='es':
            return 'Los contactos cargados incluyen dos presiones muy distintas: una columna disciplinada cuyo oficial traduce preguntas y escribe las respuestas en un registro desconocido —lo escrito resulta peor que cualquier grito—; y un grupo pequeño oculto tras unos abedules, cuya única pregunta organizadora es quién controla el camino, quién lo patrulla y a qué autoridad responde.'
        return 'The loaded contacts include two very different pressures: a disciplined column whose officer asks through a translator and writes the answers in an unknown ledger — the writing is worse than shouting would be — and a small hidden group behind birch trees whose whole camp is organized around one question: who holds this road, who patrols it, whose authority does it answer to?'
    if name == 'Dúnedain':
        if lang=='es':
            return 'Entre los contactos cargados aparece, significativamente, un ranger en las Weather Hills, con patrullas, referencias a Minhiriath y formas de trato hacia una dama élfica. Son escenas fuertes, pero pertenecen visiblemente a Eriador y no a estas llanuras; el problema no es la calidad de la escritura sino su anclaje geográfico.'
        return 'Among the loaded contacts there appears, significantly, a ranger in the Weather Hills, with patrols, references to Minhiriath and forms of address toward an elven lady. They are strong scenes, but they visibly belong to Eriador and not to these plains; the problem is not the quality of the writing but its geographical anchoring.'
    if name == 'Common Orcs':
        if lang=='es':
            return 'El contacto cargado los presenta como una chusma que sale al camino, grita amenazas para cubrir su vacilación y ya empieza a discutir por las botas del viajero antes de haberlo vencido.'
        return 'The loaded contact presents them as a rabble spilling onto the road, shouting threats to cover its hesitation and already arguing over the traveller’s boots before it has beaten him.'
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
                    body += '\n\n*The longer lore record says:*\n\n' + lore
            extra=entity_note_extra(name,lang)
            chunks.append(f'##### {title}\n`{eid}`\n\n*{freq.capitalize()}.*\n\n{body}' + (f'\n\n{extra}' if extra else ''))
    return '\n\n'.join(chunks)

# Load exact rotation / biome text.
rotation_en = reg.get('rotation') or []
aspect_en = text(reg,'aspect','en')
aspect_es = ('El territorio de los Éothraim comprende las vastas y fértiles llanuras meridionales y las praderas onduladas del sur de Dor Rhunen, al sudoeste de las colinas de Eorstan y extendiéndose hacia el oeste hasta Greenwood the Great. Regado por el Aguascálidas y el Surubeki, este ambiente exuberante es el hogar de los Éothraim: maestros de caballos fieros, honestos y valerosos que viven como pastores y cazadores seminómadas.')

land_fact_es = 'Las llanuras del sur de Rhûn son praderas fértiles y onduladas, regadas por el turbio Aguascálidas y por el claro Surubeki de piedras rodadas. La ficha factual habla de unos ocho mil Éothraim y tres mil Gramuz, con la fuerza de ochocientos jinetes éothraim, mil doscientos jinetes de leva, setenta y cinco guerreros gramuz y ciento cincuenta de leva; los productos son grano, caballos y mercenarios. El signo éothraim es un caballo blanco sobre campo verde; el gramuz, una gavilla dorada sobre campo pardo.'
land_fact_en = 'The Southern Rhûn plains are fertile rolling grasslands watered by the turbid Warwater and the clear, pebble-strewn Surubeki. The factual record speaks of about eight thousand Éothraim and three thousand Gramuz, with eight hundred Éothraim cavalry, twelve hundred levy cavalry, seventy-five Gramuz warriors and one hundred and fifty levy warriors; its products are grain, horses and mercenaries. The Éothraim sign is a white horse on a green field; the Gramuz sign, a golden sheaf of grain on an umber field.'

biome_names_es={'dep:biome:1:forest':'Bosque','dep:biome:1:plain':'Llanura','dep:biome:1:road':'Camino','dep:biome:1:trail':'Senda'}
biome_names_en={'dep:biome:1:forest':'Forest','dep:biome:1:plain':'Plain','dep:biome:1:road':'Road','dep:biome:1:trail':'Trail'}

def rotations_block(lang):
    lines=[]
    for i,txt in enumerate(rotation_en,1):
        body=rotation_es[i-1] if lang=='es' else txt
        label='rotación' if lang=='es' else 'rotation'
        lines.append(f'**`dep:reg:1 · {label} {i}`**\n\n{body}')
    return '\n\n'.join(lines)

def biome_block(lang):
    lines=[]
    for bid in ['dep:biome:1:plain','dep:biome:1:forest','dep:biome:1:road','dep:biome:1:trail']:
        rec=narr_by_id[bid]
        phrases=(rec.get('variants') or [{}])[0].get('phrases') or []
        nm=(biome_names_es if lang=='es' else biome_names_en)[bid]
        translated=biome_es.get(bid,[])
        lines.append(f'##### {nm}\n`{bid}`')
        for i,ph in enumerate(phrases,1):
            body=(translated[i-1] if lang=='es' and i<=len(translated) else ph)
            lines.append(f'**`{bid} · {"frase" if lang=="es" else "phrase"} {i}`**\n\n{body}')
    return '\n\n'.join(lines)

def demote(block):
    return block.replace('#### ', '##### ', 1)

entry_es = demote(place_block('ET-00','es'))
entry_en = demote(place_block('ET-00','en'))
shared_es='\n\n'.join(demote(place_block(pid,'es')) for pid in ['ET-A1','ET-A2','ET-A3','RO-A1','RO-A2','RO-A3'])
shared_en='\n\n'.join(demote(place_block(pid,'en')) for pid in ['ET-A1','ET-A2','ET-A3','RO-A1','RO-A2','RO-A3'])
places_es='\n\n'.join([
    demote(place_block('ET-01','es')),
    demote(place_block('ET-02','es','dep:loc:442')),
    demote(place_block('ET-03','es')),
    demote(place_block('ET-04','es','dep:loc:513')),
    demote(place_block('ET-06','es')),
    demote(place_block('ET-07','es')),
    demote(place_block('ET-08','es')),
    demote(place_block('ET-09','es')),
    demote(place_block('ET-10','es')),
])
places_en='\n\n'.join([
    demote(place_block('ET-01','en')),
    demote(place_block('ET-02','en','dep:loc:442')),
    demote(place_block('ET-03','en')),
    demote(place_block('ET-04','en','dep:loc:513')),
    demote(place_block('ET-06','en')),
    demote(place_block('ET-07','en')),
    demote(place_block('ET-08','en')),
    demote(place_block('ET-09','en')),
    demote(place_block('ET-10','en')),
])

enc_es = encounter_entries('es')
enc_en = encounter_entries('en')

doc = f'''# Éothraim — Perfil narrativo regional
`region: 1 · depiction: dep:reg:1`

> **Nota de lectura.** Este documento junta en una sola lectura la interpretación editorial, el inventario narrativo cargado en seeds/DB y el diagnóstico crítico. Los IDs se muestran porque son la costura de trazabilidad; no se muestran JSON ni etiquetas mecánicas. Cuando un registro existe sólo en inglés, la versión española es una traducción editorial y el original literal aparece en la mitad inglesa. Las probabilidades de encuentro se expresan sólo en lenguaje relativo y horario, sin números. Los originales literales conservan incluso el lenguaje mecánico heredado cuando existe, porque una de las funciones de este documento es hacer visible esa contaminación.
>
> **Reading note.** This document joins in one reading the editorial interpretation, the narrative inventory loaded in seeds/DB, and the critical diagnosis. IDs are shown because they are the traceability seam; no JSON or mechanical tags are shown. When a record exists only in English, the Spanish version is an editorial translation and the literal original appears in the English half. Encounter probabilities are expressed only in relative and time-of-day language, without numbers. The literal originals preserve even inherited mechanical language where it exists, because one purpose of this document is to make that contamination visible.

## Español

### I. Apertura editorial

Éothraim es una región de horizonte antes que de monumentos. Su alma no está en una capital, ni siquiera en un trono estable: está en la hierba alta, en el viento que no cesa, en el olor a cuero y en la certeza de que una persona vale exactamente lo que su comunidad está dispuesta a pagar por su cabeza. Es el mundo antes de Rohan, pero no una versión incompleta de Rohan: es una civilización ecuestre todavía móvil, todavía contable en caballos, todavía capaz de desaparecer de un lugar sin dejar más que rodadas y pasto comido.

El máster literario no asigna autores explícitos para esta región; define en cambio un registro cultural y estético: **vikingo, anglosajón y magiar mezclados**. Como propuesta editorial —no como canon ya decidido— la lente más productiva sería triangular entre la poesía heroica anglosajona de *Beowulf* y las elegías del salón, el *Taras Bulba* de Gógol para la ética violenta de la estepa, y el mundo cosaco de Sholójov para el honor, la sangre, el caballo y la vida comunal al aire libre. Willa Cather puede servir como lente auxiliar para lo estrictamente físico: la llanura como fuerza psicológica, el clima como destino.

La firma sensorial es horizontalidad, viento, humo, leche de yegua, hierba dulce, cuero trabajado, pólvora ausente, metal escaso pero precioso. El paisaje emocional es de libertad orgullosa y vulnerabilidad constante: una gente que no se arrodilla, pero que vive mirando el este; una riqueza visible que no cabe en cofres; una memoria real de reyes perdidos y una sospecha creciente de que el cielo ya no amanece como antes.

Las historias que esta región invita a escribir no son historias de corte, sino de precio, deuda, hospitalidad y movimiento: una afrenta pagada en caballos; un matrimonio cerrado durante la asamblea de verano; un robo de una yegua excepcional; un espía oriental que pregunta quién manda en un camino; un viajero que cuelga el cabestro correcto en el bosquecillo sagrado; una aldea permanente mirada con envidia por los que todavía se mueven; un salón demasiado grande para un pueblo demasiado pequeño.

### II. La tierra tal como está escrita

#### Aspecto general
`dep:reg:1`

{aspect_es}

{land_fact_es}

#### Descripciones rotativas

{rotations_block('es')}

#### Terreno y modos de paso

{biome_block('es')}

#### Entrada a la región

{entry_es}

### III. Lugares y presencias

#### Patrimonio ambiental común de los Hombres del Norte

Estas piezas no pertenecen sólo a Éothraim: atraviesan el patrimonio compartido de Rohan, Wold, Éothraim y Dor Rhunen. Se incluyen completas porque forman el aire social que respira el viajero en esta región.

{shared_es}

#### Lugares propios

{places_es}

### IV. Encuentros y habitantes

La matriz de encuentros dibuja bien la primera verdad de la región: lo más probable no es un monstruo ni una maravilla, sino **campo sembrado, caballos y gente de caballo**. Después vienen los carnívoros de la hierba y la frontera este. Sin embargo, también hay ruido heredado de listas genéricas y material de otras geografías. La lectura siguiente usa la frecuencia relativa dentro de Éothraim y su ritmo horario; no reproduce porcentajes ni niveles. Casi todas las entidades pueden aparecer en grados distintos —rastro, humo, huellas, figuras lejanas, actividad observada o contacto directo—; esas formas no se repiten una por una salvo cuando cambian el sentido del encuentro.

{enc_es}

### V. Diagnóstico editorial

#### Lo que encaja

Encaja con fuerza el núcleo formado por campos de grano, manadas de caballos, Éothraim, Hombres del Este, lobos, perros salvajes, ciervos, cabras, vacunos orientales y fauna de llanura. Es coherente que el paisaje primero sea alimento y riqueza —grano y caballos— antes que población humana: esta es una tierra donde la economía se ve antes que la sociedad. También encaja la alternancia entre burgos fijos y movimiento pastoral, aunque esa segunda mitad todavía está subrepresentada.

Los lugares escritos a medida tienen una voz más clara que la mayoría de las entidades: los burgos, el bosquecillo sagrado, el kurgán y el poste de asamblea sostienen un sistema completo de honor, memoria, culto y arqueología de la estepa. Esa capa es lo mejor de la región.

#### Tensiones productivas

Los no-muertos pueden funcionar si se los amarra a los kurganes y a la regla de que nadie toca lo enterrado; usados como aparición genérica de noche, en cambio, banalizarían el misterio del montículo. Los orcos comunes podrían ser incursores excepcionales ligados a la presión del sur, pero no deberían formar parte del fondo cotidiano. Los dracos terrestres y las bestias aladas caídas sólo tienen sentido como catástrofe legendaria, borde de mapa o noticia lejana, jamás como fauna normal.

Los osos, cisnes negros, aves acuáticas y peces pueden tener lugar en los corredores de ríos y lagos, pero el documento actual no distingue microterritorios: todo parece igualmente posible en cualquier punto de la llanura.

#### Posibles desajustes

Los contactos de los Dúnedain son el desajuste más evidente: hablan de Weather Hills, Minhiriath, rangers de Eriador y una dama élfica. La escritura es buena, pero pertenece a otra geografía. Si los Dúnedain existen acá, deben ser noticia, exilio, linaje mercenario o rumor oriental, no una patrulla trasplantada.

“Gente rural” y “gente urbana” son categorías genéricas de Eriador/Gondor que no deberían competir con los Éothraim como identidad dominante. “Mastines de las ciénagas” está anclado a tierras dunedain; si se quieren perros de pastoreo del norte, convendría reescribirlos como perros de los Hombres del Norte. Los angusaiweli traen un registro de bestiario pulp y mecánica de juego que choca con la sobriedad etnográfica del resto. Varias fichas largas están contaminadas por estadísticas de juego —bonos, pies, libras, niveles de veneno, tiradas de resistencia— y necesitan una pasada literaria si se quiere que la DB hable en la misma voz que los lugares.

También hay duplicaciones conceptuales que convendría resolver: “Lobos” y “Lobos grises”; “Cabras” y “Cabras monteses”; “Manadas de caballos” y “Caballos salvajes”; “Aves” como categoría paraguas junto a cuervos, zorzales, búhos, crebain y demás; “Ciervos”, “Animales de pastoreo”, “Aurych”, “Caru” y “Vacunos de Araw” se solapan ecológicamente. No hace falta eliminar toda superposición, pero sí decidir qué entidad representa señal ambiental, cuál recurso y cuál evento.

#### Material literario no cargado, movido o transformado

**`ET-05 · La Aldea de los Carros` no está cargada como place.** Su ficha legacy dice que no es un sitio fijo, sino tres o cuatro puntos conocidos de la llanura según la estación. La mayoría de los Éothraim no vive en burgos: vive siguiendo a los rebaños y tiene por casa un carro. Cuando paran, los carros se juntan y forman un pueblo que existe durante tres semanas y después deja de existir. Cuando se van no queda marca, sólo hierba comida y rodadas; poseen la tierra moviéndose por ella. Si el viajero llega, lo ven desde lejos, mandan a dos y, si lo dejan entrar, lo meten en una tienda y le dan de comer; le preguntarán cuánto vale con naturalidad, porque necesitan saber dónde sentarlo.

La entidad cargada `ent:wagon_village` conserva una versión más corta del mismo hecho: un círculo de ochenta o cien carros, con las lanzas hacia adentro y las ruedas calzadas, formando un corral cerrado; adentro queda el ganado, y alrededor, afuera, las tiendas de fieltro y los fuegos. Está configurada para Éothraim, pero **no aparece en el snapshot `backend/region-encounters.csv` usado para este inventario**. Es una divergencia real: o la seed no llegó a la DB/reporte, o el snapshot quedó viejo. En cualquiera de los dos casos, el lugar más típico de la vida éothraim está hoy en una zona gris de carga.

**`ctx_los_hombres_del_norte_paquete_de_cuatro` no es un registro cargado**, pero explica la arquitectura cultural del paquete: Rohan, Wold, Éothraim y Dor Rhunen son el mismo pueblo en cuatro momentos. Su material sí sobrevive parcialmente en `ET-A1`, `ET-A2`, `ET-A3`, `RO-A1`, `RO-A2` y `RO-A3`.

**`et08_grove` fue transformado correctamente**: ya no existe como oferta separada, pero sus posibilidades viven en las interacciones del bosquecillo —entrar y mirar, colgar algo, cortar una rama, preguntar por el primer caballo—. Esta es una transformación sana.

**`ET-00 · Entering the Eothraim country` existe en la carga actual pero no en el paquete legacy extraído**; parece una pieza nueva de entrada y funciona bien como primera impresión.

#### Inconsistencias internas detectadas

La ficha factual habla de seis tribus; `ET-06` habla de siete clanes. Además, `ET-06` llama a los Anthar “los cinco clanes del oeste”, lo que sugiere una agrupación más compleja de la que el texto explica. Hay que decidir si Anthar es un clan, una confederación de cinco clanes, o una fracción política.

También hay una inconsistencia de nomenclatura fluvial: la región y las rotations dicen *Warwater*, las fichas de lugares dicen *Running Water*, y la traducción usa *Aguascálidas*. No queda claro si son dos nombres de un mismo río, dos ríos distintos o una herencia de traducciones cruzadas.

Las piezas `RO-A1`, `RO-A2` y `RO-A3` están asignadas también a Éothraim, pero su contenido menciona explícitamente Entwash, Montañas Blancas, Gondor, la Peste y la ocupación rohirrica de Calenardhon. Pertenecen a la memoria de Rohan, no a la experiencia éothraim. Si se quiere una ambientación compartida, hay que separar lo verdaderamente común —viento, montar, longhouses— de lo histórico-geográfico específico.

`Buhr Ailgra / Eolburg` y `Buhr Widu / Vidusbaurg` están correctamente fusionados en la narración, pero hay duplicados de locations sin geometría. Buhr Waldmarh y Buhr Mahrling también existen como locations sin geometría, lo que limita su uso real en el mapa.

No hay variantes estacionales o climáticas para las descripciones de la región. Esto es una pérdida importante: la propia prosa ya habla de primavera furiosa, veranos largos, inviernos mortales, barro de deshielo y luz contaminada del sur. Éothraim debería ser una candidata prioritaria para variantes.

#### Qué falta

Falta una representación plena de la vida móvil: campamentos que aparecen y desaparecen, rutas de pastoreo, pastos de verano por clan, marcas de humo nocturno, matrimonios y disputas que se arrastran hasta la asamblea. Falta también una capa de frontera este más rica: cambio de señales, puestos de observación, trueques con Dorwinion, rumores de caravanas, espías y traductores. Y falta una microgeografía narrativa de agua: el Aguascálidas turbio, el Surubeki claro, el Lago del Bosque, los arroyos escondidos que explican los rodales.

La región ya tiene un perfil fuerte, pero todavía está escrita en dos voces: una voz de autoría, concreta y culturalmente precisa; y una voz de bestiario genérico heredado. El trabajo editorial no debería añadir más cosas: debería reconciliar esas dos voces.

## English

### I. Editorial opening

Éothraim is a region of horizon before monuments. Its soul is not in a capital, nor even in a stable throne: it is in tall grass, unceasing wind, the smell of leather, and the certainty that a person is worth exactly what their community is prepared to pay for their head. It is the world before Rohan, but not an incomplete version of Rohan: it is an equestrian civilisation still mobile, still counted in horses, still able to vanish from a place leaving nothing but wheel-ruts and cropped grass.

The literary master does not assign explicit authors to this region; it defines instead a cultural and aesthetic register: **Viking, Anglo-Saxon and Magyar mixed**. As an editorial proposal — not as settled canon — the most productive lens would triangulate the heroic Anglo-Saxon poetry of *Beowulf* and the hall-elegies, Gogol’s *Taras Bulba* for the violent ethics of the steppe, and Sholokhov’s Cossack world for honour, blood, horses and communal life in the open air. Willa Cather may serve as an auxiliary lens for the strictly physical dimension: plain as psychological force, weather as destiny.

The sensory signature is horizontality, wind, smoke, mare’s milk, sweet grass, worked leather, absent gunpowder, scarce but precious metal. The emotional landscape is proud freedom joined to constant vulnerability: a people that does not kneel but lives watching the east; visible wealth that cannot be locked in chests; a real memory of lost kings; and a growing suspicion that the sky no longer dawns as it once did.

The stories this region invites are not court stories but stories of price, debt, hospitality and movement: an insult paid in horses; a marriage closed at the summer assembly; the theft of an exceptional mare; an eastern spy asking who commands a road; a traveller hanging the right halter in the sacred copse; a permanent village watched with envy by those who still move; a hall too large for the diminished people who inherit it.

### II. The land as written

#### General aspect
`dep:reg:1`

{aspect_en}

{land_fact_en}

#### Rotating descriptions

{rotations_block('en')}

#### Terrain and modes of passage

{biome_block('en')}

#### Entering the region

{entry_en}

### III. Places and presences

#### Shared ambient heritage of the Northmen

These pieces do not belong only to Éothraim: they cross the shared heritage of Rohan, Wold, Éothraim and Dor Rhunen. They are included in full because they form the social air the traveller breathes in this region.

{shared_en}

#### Places of its own

{places_en}

### IV. Encounters and inhabitants

The encounter matrix draws the region’s first truth well: the likeliest thing is neither monster nor marvel, but **cultivated field, horses, and horse-people**. After them come the grassland predators and the pressure of the eastern frontier. Yet there is also noise inherited from generic lists and material belonging to other geographies. The reading below uses frequency relative to Éothraim itself and its time-of-day rhythm; it does not reproduce percentages or levels. Almost every entity can appear in different degrees — sign, smoke, tracks, distant figures, observed activity or direct contact —; those forms are not repeated one by one unless they change the meaning of the encounter.

{enc_en}

### V. Editorial diagnosis

#### What fits

The core formed by grain fields, horse herds, Éothraim, Easterlings, wolves, wild dogs, deer, goats, eastern cattle and plains fauna fits strongly. It is coherent that the landscape should first be food and wealth — grain and horses — before human population: this is a land where economy is seen before society. The alternation between fixed burghs and pastoral movement also fits, though the second half is still underrepresented.

The authored places have a clearer voice than most entities: the burghs, the sacred copse, the kurgan and the assembly post sustain a complete system of honour, memory, worship and steppe archaeology. That layer is the region’s strongest material.

#### Productive tensions

Undead can work if tied to the kurgans and to the rule that nobody touches what is buried; used as a generic night apparition, however, they would trivialise the mound’s mystery. Common orcs could be exceptional incursors linked to pressure from the south, but they should not become part of the everyday background. Land drakes and fell beasts only make sense as legendary catastrophe, map-edge or distant news, never as normal fauna.

Bears, black swans, waterfowl and fish can belong in river and lake corridors, but the current document does not distinguish microterritories: everything seems equally possible anywhere on the plain.

#### Possible mismatches

The Dúnedain contacts are the clearest mismatch: they speak of the Weather Hills, Minhiriath, Eriador rangers and an elven lady. The writing is good, but it belongs to another geography. If Dúnedain exist here, they should be news, exile, mercenary lineage or eastern rumour, not a transplanted patrol.

“Rural Men” and “Urban Men” are generic Eriador/Gondor categories that should not compete with the Éothraim as the region’s dominant identity. “Marsh Mastiffs” are anchored in Dúnedain lands; if northern herding dogs are wanted, they should be rewritten as dogs of the Northmen. The angusaiweli bring a pulp-bestiary and game-mechanical register that clashes with the ethnographic sobriety of the rest. Several long entries are contaminated by game statistics — bonuses, feet, pounds, poison levels, resistance rolls — and need a literary pass if the DB is to speak in the same voice as the places.

There are also conceptual duplications to resolve: “Wolves” and “Grey Wolves”; “Goats” and “Wild Goats”; “Horse Herds” and “Wild Horses”; “Birds” as an umbrella category beside crows, thrushes, owls, crebain and others; “Deer”, “Grazing Animals”, “Aurych”, “Caru” and “Kine of Araw” overlap ecologically. Not all overlap needs removal, but the system should decide which entity is ambient sign, which resource, and which event.

#### Literary material not loaded, moved, or transformed

**`ET-05 · The Wagon Village` is not loaded as a place.** Its legacy entry says it is not a fixed site but three or four known points on the plains according to season. Most Éothraim do not live in burghs: they live following the herds, and what they have for a house is a wagon. When they stop, the wagons join and form a village that exists for three weeks and then stops existing. When they leave, no mark remains but eaten grass and wheel-ruts; they own the land by moving through it. When the traveller arrives, they see him from afar, send two riders and, if they let him in, put him in a tent and feed him; they will ask how much he is worth quite naturally, because they need to know where to seat him.

The loaded entity `ent:wagon_village` preserves a shorter version of the same fact: a circle of eighty or a hundred wagons, shafts inward and wheels chocked, forming a closed yard; inside, the livestock, and around the circle outside, the felt tents and the fires. It is configured for Éothraim, but **it does not appear in the `backend/region-encounters.csv` snapshot used for this inventory**. This is a real divergence: either the seed never reached the DB/report, or the snapshot is stale. Either way, the most typical form of Éothraim life is presently in a loading grey zone.

**`ctx_los_hombres_del_norte_paquete_de_cuatro` is not a loaded record**, but it explains the cultural architecture of the package: Rohan, Wold, Éothraim and Dor Rhunen are the same people at four moments. Its material partially survives in `ET-A1`, `ET-A2`, `ET-A3`, `RO-A1`, `RO-A2` and `RO-A3`.

**`et08_grove` was transformed correctly**: it no longer exists as a separate offer, but its possibilities live in the copse interactions — entering and looking, hanging something, cutting a branch, asking about the first horse. This is a healthy transformation.

**`ET-00 · Entering the Eothraim country` exists in the current load but not in the extracted legacy package**; it appears to be a new entrance piece and works well as a first impression.

#### Internal inconsistencies detected

The factual record speaks of six tribes; `ET-06` speaks of seven clans. Moreover, `ET-06` calls the Anthar “the five western clans”, suggesting a more complex grouping than the text explains. It must be decided whether Anthar is a clan, a confederation of five clans, or a political faction.

There is also a river-naming inconsistency: the region and rotations say *Warwater*, the place entries say *Running Water*, and the Spanish translation uses *Aguascálidas*. It is not clear whether these are two names for the same river, two distinct rivers, or an inheritance of crossed translations.

The pieces `RO-A1`, `RO-A2` and `RO-A3` are also assigned to Éothraim, but their content explicitly mentions the Entwash, the White Mountains, Gondor, the Plague and the Rohirric occupation of Calenardhon. They belong to Rohan’s memory, not to the Éothraim experience. If shared ambience is wanted, what is truly common — wind, riding, longhouses — must be separated from specific history and geography.

`Buhr Ailgra / Eolburg` and `Buhr Widu / Vidusbaurg` are correctly merged in the narration, but there are geometry-less duplicate locations. Buhr Waldmarh and Buhr Mahrling also exist as geometry-less locations, limiting their real use on the map.

There are no seasonal or weather variants for the region descriptions. This is a significant loss: the prose itself already speaks of furious spring, long summers, deadly winters, thaw-mire and light contaminated by the south. Éothraim should be a priority candidate for variants.

#### What is missing

A full representation of mobile life is missing: camps appearing and disappearing, grazing routes, clan summer pastures, night-smoke marks, marriages and disputes carried all the way to the assembly. A richer eastern frontier layer is also missing: changing signals, watch posts, trade with Dorwinion, caravan rumours, spies and translators. Finally, the narrative microgeography of water is missing: the turbid Warwater, the clear Surubeki, the Forest Lake, and the hidden streams that explain the tree stands.

The region already has a strong profile, but it is still written in two voices: an authored voice, concrete and culturally precise; and an inherited generic-bestiary voice. The editorial work should not add more things: it should reconcile those two voices.
'''

OUT.write_text(doc, encoding='utf-8')
print(OUT)
print('lines', len(doc.splitlines()), 'chars', len(doc))
