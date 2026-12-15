import sys
sys.path.insert(0, str((__import__('pathlib').Path(__file__).parent)))
from profile_batch_lib import write_region

phrase_es = {
'The Weather Hills — a long line of bare ridges south of the East Road, where the watch-towers of fallen Arthedain stand ringed and ruined on the heights.':'Las Colinas del Viento: una larga línea de lomos pelados al sur del Camino del Este, donde las atalayas de la Arthedain caída se alzan anilladas y en ruinas sobre las alturas.',
'Weathertop is the crown of the line — bare and windy, with the whole world spread below; the old fortress of Amon Sûl held the chief of the northern seeing-stones.':'Amon Sûl es la corona de la línea: pelada y ventosa, con el mundo entero extendido abajo; la vieja fortaleza guardó el principal de las piedras videntes del norte.',
'Scrub and stunted trees between barren reaches; the paths are faint and the thickets are tangled, and kingsfoil grows where a wise eye knows to look.':'Matorral y árboles achaparrados entre trechos estériles; las sendas son tenues y los bosquecillos enmarañados, y la kingsfoil crece donde un ojo sabio sabe buscar.',
'Rain sweeps the hills in fine soaking veils off the west; the ridges run with water and the stone is black and streaming, and after rain the air is washed and the sky is pale.':'La lluvia barre las colinas en velos finos y empapantes desde el oeste; los lomos corren con agua y la piedra queda negra y chorreante, y después de la lluvia el aire queda lavado y el cielo pálido.',
'A cold, watching country — the ruins see a long way and the land sees back; travellers keep to the Road and the hollows, and do not camp on the heights.':'Un país frío y vigilante: las ruinas ven lejos y la tierra devuelve la mirada; los viajeros se ciñen al Camino y a las hondonadas, y no acampan en las alturas.',
'East and south the marsh-pools and the thickets run on toward the wild; the hills are the last wall of the settled world before the Road goes into the Lone-lands.':'Al este y al sur las charcas y los bosquecillos corren hacia lo salvaje; las colinas son el último muro del mundo asentado antes de que el Camino entre en las Tierras Solitarias.',
'Scrub and stunted trees grow in dense patches between barren spaces — hawthorn, briar and wind-bent ash.':'El matorral y los árboles achaparrados crecen en manchas densas entre espacios estériles: espino, zarza y fresno doblado por el viento.',
'In the thickets grows kingsfoil, sweetening the air where a leaf is crushed.':'En los bosquecillos crece la kingsfoil, endulzando el aire donde se machaca una hoja.',
'The thickets are brittle with frost and the grey grass is stiff underfoot; nothing moves in the scrub but the wind, searching.':'Los bosquecillos están quebradizos de escarcha y la hierba gris tiesa bajo los pies; nada se mueve en el matorral salvo el viento, buscando.',
'West winds drive fine, soaking rain onto the dark hills; the ridges run with water and the stones are black and streaming.':'Los vientos del oeste traen una lluvia fina y empapante sobre las colinas oscuras; los lomos corren con agua y las piedras están negras y chorreantes.',
'Snow lies thin and dirty on the northern slopes, and the wind off the high moor cuts like a drawn blade; the ruined walls give no shelter.':'La nieve queda fina y sucia en las laderas del norte, y el viento del páramo alto corta como una hoja desenvainada; las murallas en ruinas no dan abrigo.',
'The cold comes down off the hills at dusk; sparse grass and withered leaves barely stir, and every hollow holds its own shadow and its own chill.':'El frío baja de las colinas al atardecer; la hierba rala y las hojas secas apenas se mueven, y cada hondonada guarda su propia sombra y su propio frío.',
'A long line of ancient hills marching north and south, crowned here and there with the ringed ruins of old watch-towers.':'Una larga línea de colinas antiguas marchando de norte a sur, coronadas aquí y allá con las ruinas anilladas de viejas atalayas.',
'Weathertop stands highest — bare, windy, and commanding all the Road below.':'Amon Sûl se alza más alta: pelada, ventosa y dominando todo el Camino que corre abajo.',
'In the low ground east of the ridge the Midgewater Marshes stretch flat and reedy — pools, sedge, and the cries of hidden birds under a wide grey sky.':'En el bajo al este del lomo, las Ciénagas de los Mosquitos se extienden planas y llenas de juncos: charcas, ciperáceas y gritos de aves escondidas bajo un cielo gris y ancho.',
'The East Road runs along the western feet of the hills — the last true way before the wild.':'El Camino del Este corre a los pies occidentales de las colinas: la última vía verdadera antes de lo salvaje.',
'From the ridges it shows pale and lonely under the sky.':'Desde los lomos se ve pálido y solitario bajo el cielo.',
"Rain curtains the hills and turns the Road's verge to black mud; the land runs with whispering water, and the towers stand unseen in the murk.":'La lluvia cortina las colinas y vuelve barro negro el borde del Camino; la tierra corre con agua susurrante y las torres quedan invisibles en la tiniebla húmeda.',
'Faint paths thread the heather and stone of the heights, made more by sheep and weather than by feet; south of the Road the ground is trackless scrub and thicket.':'Sendas tenues cosen el brezo y la piedra de las alturas, hechas más por ovejas y clima que por pies; al sur del Camino el suelo es matorral y bosquecillo sin huellas.',
'The Weather Hills in rain are a sodden secret country — grey ridges in streaming mist, with water running in every crevice of the old stones.':'Las Colinas del Viento bajo la lluvia son un país secreto y empapado: lomos grises en niebla chorreante, con agua corriendo en cada grieta de las piedras viejas.',
'Winter lays the hills bare — iron grass, black thorn, and the empty crowns of the watch-towers against a colourless sky.':'El invierno deja las colinas desnudas: hierba de hierro, espino negro y las coronas vacías de las atalayas contra un cielo sin color.',
'A searching cold owns these hills; it pours down the lee slopes at night and pools in the hollows till dawn.':'Un frío inquisidor posee estas colinas; se derrama por las laderas de sotavento de noche y se estanca en las hondonadas hasta el alba.',
}

cfg = {
'slug':'weather-hills','region_id':61,'title_es':'Colinas del Viento — la frontera que todavía mira el camino',
'phrase_es':phrase_es,
'aspect_es':"""Las Colinas del Viento son una cadena de lomas bajas, redondeadas y completamente expuestas, que corre de norte a sur al sur del Camino del Este. No son montañas: su carácter viene de la exposición y la vista, no de la altura. En la cumbre mayor quedan los restos quemados de Amon Sûl, la torre que guardó el principal palantír del norte. El camino concentra el tránsito de Eriador a sus pies; las cumbres no ofrecen reparo. De noche no se está afuera: esa es la ley que ordena todo lo demás.""",
'aspect_en':"""The Weather Hills are a chain of low, rounded, wholly exposed ridges running north to south below the East Road. They are not mountains: their character comes from exposure and view, not height. On the highest crown stand the burnt remains of Amon Sûl, the tower that kept the chief northern palantír. The road gathers Eriador's traffic at their feet; the heights offer no shelter. At night one is not outside: that is the law that orders everything else.""",
'land_fact_es':"""La ficha factual de `dep:reg:61` hereda el aspecto genérico de Arthedain en 1640 —un reino vivo gobernado desde Fornost— que no corresponde a la realidad de 3018. Las rotaciones sí están calibradas al presente: torres en ruinas, camino solitario, «las ruinas ven lejos y la tierra devuelve la mirada». La discrepancia queda registrada en el diagnóstico.""",
'land_fact_en':"""The factual record of `dep:reg:61` inherits the generic 1640 Arthedain aspect — a living kingdom ruled from Fornost — which does not match the reality of 3018. The rotations are correctly calibrated to the present: ruined towers, lonely road, 'the ruins see a long way and the land sees back'. The discrepancy is registered in the diagnosis.""",
'entry_ids':['TM-00'],
'ambient_ids':['TM-A1','TM-A2','TM-A3'],
'place_entries':[
 {'ids':['TM-11'],'locs':['dep:loc:535']}, {'ids':['TM-22']}, {'ids':['TM-23']}, {'ids':['TM-24']}, {'ids':['TM-25']}
],
'opening_es':"""El análogo real es el Peak District: un cordón de colinas peladas con Amon Sûl en el extremo sur. El registro no es abandono sino **frontera vigilada**: Buzzati otra vez, el de las almenaras de Anórien, pero con ochenta hombres para doscientos kilómetros y montaraces que entran y salen sin dar explicaciones. Como lente editorial adicional, el perfil curado propone **John Buchan** para el viaje bajo observación: quién domina la altura, qué ruta sigue siendo segura y cuánto tarda un perseguidor en aparecer. El suspenso nace del terreno y de la información incompleta, no de convertir cada colina en una escena de combate.

La mecánica de la región es una sola frase: **de noche no se está afuera**. Y de ahí sale todo. Hay que llegar a algún lado antes de que oscurezca; para llegar hay que saber dónde está el próximo fuego; y como los fuegos se huelen desde kilómetros, el olfato es el sistema de navegación. La gente de acá mantiene el fuego encendido siempre y no lo alimenta con cualquier cosa: cada fuego tiene una firma que los que saben leen como señal.

Los lobos no son solo lobos. Hace tiempo se les sumaron huargos que los dirigen, y a veces compañías de orcos de Angmar montadas en ellos. La gente del lugar lo dice desde hace generaciones y nadie de afuera les cree. Tienen razón y no saben hasta qué punto. La incertidumbre —olor a humo sin fuego visible, aullidos que empiezan y callan a la vez, un ritmo que no suena a animal corriendo— es parte del paso y no debe explicarse de inmediato.""",
'opening_en':"""The real-world analogue is the Peak District: a line of bare hills with Amon Sûl at the southern end. The register is not abandonment but **watched frontier**: Buzzati again, the one of Anórien's beacons, but with eighty men for two hundred kilometres and rangers coming and going without explanations. As an additional editorial lens, the curated profile proposes **John Buchan** for the journey under observation: who holds the height, which route remains safe and how long a pursuer takes to appear. Suspense grows from terrain and incomplete knowledge, not from turning every hill into a battle scene.

The region's mechanic is a single sentence: **at night one is not outside**. Everything follows. One must get somewhere before dark; to get there one must know where the next fire is; and since fires can be smelled from kilometres away, smell is the navigation system. The people here keep fire lit always and do not feed it with just anything: every fire has a signature that those who know can read as signal.

The wolves are not only wolves. Long ago wargs joined them and lead them, and sometimes companies of Angmar orcs mounted on them. Local people have said so for generations and nobody outside believes them. They are right, and they do not know how right. The uncertainty — smoke-scent with no visible fire, howls that begin and fall silent together, a rhythm unlike an animal running — is part of the passage and must not be explained at once.""",
'ambient_intro_es':"""Las tres piezas ambientales compartidas pertenecen al paquete de las tres Marcas del Norte —Talath Muil, Rammas Formen y las Colinas del Viento— y por eso hablan de «las tres regiones». El humo como sistema de navegación, la falta de abrigo y la noche habitada forman el sistema completo del que depende el viajero. En las Colinas el contraste es más agudo porque el camino está cerca: la civilización pasa al pie y la vigilancia sigue arriba.""",
'ambient_intro_en':"""The three shared ambient pieces belong to the three-region Northern Marches package — Talath Muil, Rammas Formen and the Weather Hills — which is why they speak of 'the three regions'. Smoke as navigation system, the lack of shelter and the inhabited night form the complete system on which the traveller depends. In the Hills the contrast is sharper because the road is close: civilisation passes at the foot while the watching continues above.""",
'encounter_intro_es':"""La matriz mezcla tres capas distintas. La primera es el tránsito del camino: hobbits Harfoots, hombres de Bree, gente común y rural, montaraces que no se muestran, patrullas y comercio. La segunda es la vida del páramo: zorros, liebres, aves, avispas de los riscos y la kingsfoil escondida en los bosquecillos. La tercera es el peligro heredado de la frontera: trolls de las colinas, patrullas de orcos, Tumularios y Mewlips. Esta última capa debe reservarse para encuentros puntuales y lugares concretos: la matriz la permite con pesos altos que el perfil literario no justifica como presencia cotidiana. La lectura siguiente conserva lo configurado en frecuencia relativa y ritmo horario, sin números.""",
'encounter_intro_en':"""The matrix mixes three distinct layers. The first is road traffic: Harfoot Hobbits, Bree-folk, common and rural folk, Rangers who do not show themselves, patrols and trade. The second is moorland life: foxes, hares, birds, cliff hornets and the kingsfoil hidden in the thickets. The third is the frontier's inherited danger: hill-trolls, Orc patrols, Barrow-wights and Mewlips. This last layer should be reserved for specific places and isolated encounters: the matrix allows it at weights the literary profile does not justify as everyday presence. The reading below preserves what is configured through relative frequency and time-of-day rhythm, without numbers.""",
'groups_es':[
 ('El tránsito del camino',['Bree-landers','Common Men','Common Folk','Rural Men','Dúnedain','Scouts','Harfoots (Common Hobbits)','Solitary Dwarf']),
 ('Armas y autoridad ausente',['Armed Patrol','Military Unit','Brigands & Outlaws','Orc Patrol','Common Orcs']),
 ('La economía del pie de las colinas',['Grain Fields','Sheep Pastures','Mines & Diggings']),
 ('Ruinas y obras encontradas',['Arthedain Site','Eriadorian Site','Edain Ruin','Dunlending Site','Burial Sites']),
 ('Depredadores y carroñeros',['Foxes','Wolves','Bears','North Bears','Boars']),
 ('Trolls y muertos que no descansan',['Hill-trolls','Forest-trolls','Cave-trolls','Snow-trolls','Barrow Wights','Mewlips']),
 ('Presas y animales de campo',['Deer','Elk','Goats','Sheep','Grazing Animals','Hares','Rabbits','Squirrels','Losrandír','Rats','Fish']),
 ('Aves, insectos y vida menor',['Birds','Crows','Owls','Barrow Owls','Gorcrows','Waterfowl','Bats','Hornets','Cliff Hornets','Wild Bees','Neekerbreekers','Wild Animals']),
 ('Accidente y guarida',['Lair','General Trap'])
],
'groups_en':[
 ('The traffic of the road',['Bree-landers','Common Men','Common Folk','Rural Men','Dúnedain','Scouts','Harfoots (Common Hobbits)','Solitary Dwarf']),
 ('Arms and absent authority',['Armed Patrol','Military Unit','Brigands & Outlaws','Orc Patrol','Common Orcs']),
 ('The economy of the hills’ feet',['Grain Fields','Sheep Pastures','Mines & Diggings']),
 ('Ruins and works found',['Arthedain Site','Eriadorian Site','Edain Ruin','Dunlending Site','Burial Sites']),
 ('Predators and scavengers',['Foxes','Wolves','Bears','North Bears','Boars']),
 ('Trolls and the restless dead',['Hill-trolls','Forest-trolls','Cave-trolls','Snow-trolls','Barrow Wights','Mewlips']),
 ('Prey and field animals',['Deer','Elk','Goats','Sheep','Grazing Animals','Hares','Rabbits','Squirrels','Losrandír','Rats','Fish']),
 ('Birds, insects, and small life',['Birds','Crows','Owls','Barrow Owls','Gorcrows','Waterfowl','Bats','Hornets','Cliff Hornets','Wild Bees','Neekerbreekers','Wild Animals']),
 ('Accident and lair',['Lair','General Trap'])
],
'contact_sample_names':['Bree-landers','Common Men','Rural Men','Dúnedain','Harfoots (Common Hobbits)','Brigands & Outlaws'],
'diagnosis_es':"""#### Lo que encaja

Encaja la geometría completa: colinas bajas y expuestas, la torre quemada que sigue dominando el camino, el refugio de montaraces en una cumbre menor, la fuente de la colina como recurso más valioso que la cima. La mecánica «de noche no se está afuera» ordena la región mejor que cualquier catálogo de peligros: el humo como navegación, la falta de abrigo y los aullidos coordinados convierten el atardecer en una cuenta regresiva.

También encaja la distinción entre cresta y pie: caminar por arriba es rápido y visible; caminar abajo es lento y oculto. Esa elección es exactamente el tipo de decisión Buchan que la lente editorial pide.

#### Tensiones productivas

La mejor tensión es la del camino transitado junto a las alturas vacías: el tránsito de Eriador pasa al pie de Amon Sûl y sin embargo no hay pueblo, ni posada, ni comunidad asentada. El viajero está simultáneamente en una vía civilizada y en una frontera vigilada. La segunda tensión es la de los lobos: la matriz los trata como fauna, pero el paquete literario los convierte en frontera inteligente. Mantener la ambigüedad —aullidos que callan a la vez, un ritmo que no suena a animal— es más valioso que confirmar huargos.

#### Posibles desajustes

La ficha factual de `dep:reg:61` describe la Arthedain de 1640 con reino vivo y Fornost funcionando; eso no es 3018. Las rotaciones están bien calibradas, pero la ficha general arrastra la misma contradicción temporal que afecta a toda la serie norteña. La matriz, por otro lado, da pesos altos a trolls, Tumularios, Mewlips e incluso osos del norte y trolls de nieve, que no corresponden a una cadena de colinas bajas del Peak District: deben leerse como posibilidades excepcionales, no como el clima ordinario del paso.

`Mines & Diggings` y `Grain Fields` como encuentros abundantes tampoco encajan con un cordón que «no crece un árbol en toda la extensión» y cuya economía de ladera es pastoreo de ovejas. Pueden justificarse en el piedemonte occidental, pero no en la cresta.

#### Material literario no cargado, movido o transformado

El paquete de las tres Marcas del Norte —el contraste entre Talath Muil, Rammas Formen y las Colinas del Viento— existe sólo como registro literario (`ctx_las_marcas_del_norte`), no como contenido cargado. Es la pieza que explica por qué el humo de acá no es el humo de allá: en Talath Muil el humo lleva a gente, en Rammas Formen a guarniciones, y en las Colinas del Viento a un fuego que hay que ganarse antes del anochecer. Cuando esas regiones se perfilen, esta pieza debería distribuirse entre las tres con el contraste intacto.""",
'diagnosis_en':"""#### What fits

The complete geometry fits: low exposed hills, the burnt tower still commanding the road, the Rangers' refuge on a lesser summit, the hill spring as a resource more valuable than the summit itself. The 'at night one is not outside' mechanic organises the region better than any catalogue of dangers: smoke as navigation, the lack of shelter and the coordinated howls turn dusk into a countdown.

The ridge-versus-foot distinction also fits: walking the tops is fast and visible; walking below is slow and hidden. That choice is exactly the kind of Buchan decision the editorial lens asks for.

#### Productive tensions

The best tension is the travelled road beside the empty heights: Eriador's traffic passes at the foot of Amon Sûl and yet there is no village, no inn, no settled community. The traveller is simultaneously on a civilised way and in a watched frontier. The second tension is the wolves: the matrix treats them as fauna, but the literary package turns them into an intelligent frontier. Keeping the ambiguity — howls falling silent together, a rhythm unlike an animal — is worth more than confirming wargs.

#### Possible mismatches

The factual record of `dep:reg:61` describes the 1640 Arthedain with living kingdom and functioning Fornost; that is not 3018. The rotations are well calibrated, but the general record carries the same temporal contradiction affecting the whole northern series. The matrix, meanwhile, gives high weights to trolls, Barrow-wights, Mewlips and even north bears and snow-trolls, which do not correspond to a low Peak District hill chain: they should be read as exceptional possibilities, not the ordinary climate of the pass.

`Mines & Diggings` and `Grain Fields` as abundant encounters also fit poorly with a ridge where 'not a tree grows on the whole line' and whose hillside economy is sheep pasture. They can be justified on the western foothills, but not on the crest.

#### Literary material not loaded, moved, or transformed

The three-region Northern Marches package — the contrast between Talath Muil, Rammas Formen and the Weather Hills — exists only as a literary record (`ctx_las_marcas_del_norte`), not as loaded content. It is the piece that explains why smoke here is not smoke there: in Talath Muil smoke leads to people, in Rammas Formen to garrisons, and in the Weather Hills to a fire that must be won before nightfall. When those regions are profiled, this piece should be distributed among the three with the contrast intact."""
}

if __name__ == '__main__':
    write_region('/tmp/weather_hills_extract.json', cfg)
