# Cómo se generan los perfiles narrativos de regiones

Documento de continuación: todo lo necesario para retomar el proceso tras una
pausa, sin depender del contexto de una conversación anterior.

## Qué es cada documento

Un archivo bilingüe por región en `docs/perfiles-regiones/<slug>.md`
(**español completo primero, inglés completo después**, separados por
`## English`). El objetivo: que un humano pueda leer todo lo narrativo de una
región en un solo lugar — el alma editorial, el inventario literal de lo que
hay en seeds/DB y un diagnóstico de qué encaja, qué sobra y qué falta — y
pueda localizar cada fragmento en las fuentes por su ID.

No es fuente de verdad ni hay sync automático: es un **snapshot legible
generado desde seeds/DB**, pensado para comparar y para encontrar divergencias.
Las ediciones de contenido se hacen en las seeds y luego se regenera.

## Reglas acordadas (no renegociar sin motivo)

1. **Estructura del documento** (por idioma):
   - **I. Apertura editorial** — alma de la región, registro, mood, autores/lente
     literaria, firma sensorial, qué historias invita a escribir.
   - **II. La tierra tal como está escrita** — aspecto general, rotaciones una
     por una con `ID · rotación N`, variants de clima/estación, depictions de
     biomas (`forest`, `road`, `trail`…), entrada a la región y piezas ambientales.
   - **III. Lugares y presencias** — places con ID visible y prosa narrativa;
     interactions integradas como posibilidades narrativas (sin tablas ni
     vocabulario mecánico).
   - **IV. Encuentros y habitantes** — entidades agrupadas por papel narrativo,
     con frecuencia **en prosa relativa/horaria, nunca con números** ("una de
     las presencias más probables de la región", "una excepción nocturna"…).
   - **V. Diagnóstico editorial** — qué encaja / tensiones productivas /
     posibles desajustes / material literario no cargado, movido o transformado.
2. **Lo único técnico visible es el ID.** Sin JSON, sin fences, sin tags, sin
   probabilidades numéricas. Los localizadores internos (`dep:reg:57 · rotación 3`)
   son convenciones editoriales derivadas de ID + posición, no campos de la seed.
3. **Traducciones**: si la seed tiene ES y EN, se reproduce tal cual. Si solo
   hay inglés, la mitad española usa **traducción editorial** (avisada una sola
   vez por sección); el original literal queda en la mitad inglesa. Lo mismo en
   sentido inverso para el material nuevo escrito solo en castellano
   (traducciones inversas en `tools/new_batch_place_translations.py`).
4. **Limpieza inglesa**: fragmentos mecánicos heredados del material de juego
   (porcentajes de veneno, "Co points", "level 8", "25 gp") se suavizan en la
   prosa inglesa; contaminaciones mayores se diagnostican, no se ocultan.
5. **Duplicados conceptuales** (mismo lugar en `places.json` y en
   `narration.json` como `dep:loc`): se fusionan en una sola entrada narrativa
   con todos los IDs en el encabezado, ej. `ET-02 · dep:loc:442`.
6. **Piezas compartidas entre regiones** (`RO-A1`, `TM-A1`…): se incluyen
   completas en cada región donde aplican, explicando su carácter común.
7. **Material legacy no cargado o transformado**: no se mezcla en el inventario;
   va a la subsección de diagnóstico "Piezas del material literario que no
   llegaron al inventario", explicando qué era y dónde quedó (si quedó).
8. **Encounters**: la fuente de lectura es el snapshot `backend/region-encounters.csv`
   (informe derivado, no seed editable). **Regenerarlo antes de extraer**:
   `cd database/seeds/scripts && node export-region-encounters.mjs` (lee la DB
   local ya recargada). Un snapshot viejo esconde entidades y produce
   diagnósticos falsos. Contact/forms de `entities_narration.json` solo cuando
   aportan diferencia narrativa real.
9. **Tono del diagnóstico**: narrativo, en tres tonos — encaja / tensión
   productiva / posible desajuste. Nunca tabla de correcciones.
10. **No inventar canon**: si el máster no asigna autor literario, se puede
    proponer uno pero marcado como **propuesta editorial**, nunca como canon.
11. **No commitear** salvo pedido explícito.
12. **Briefs declarados**: cuando una región, place o location tiene `brief`, se
    muestra como capa editorial declarada con campos legibles —lo que es, voz,
    lo que se percibe, nunca, firma— nunca como JSON. En regiones va en la
    sección II después del aspecto factual; en places/locations va dentro de la
    ficha correspondiente. El campo interno `es` significa “lo que es” en ambos
    idiomas, no “español”.

## Fuentes (orden de precedencia)

1. `docs/perfiles-narrativos-de-regiones.md` — perfil curado donde exista
   (mood, pulso narrativo, lente literaria).
2. `/Users/christiankarldelhey/Downloads/lugares-tierra-media (1).md` — máster
   literario (registro, autores, paquetes regionales). **Ojo**: la versión sin
   `(1)` es solo un extracto de Eregion/Forovirian, no usar como máster.
3. Seeds/DB como contenido narrativo factual:
   - `database/seeds/data/json/narration.json` — depictions de regiones/biomas/locations, rotaciones y variants.
   - `database/seeds/data/json/places.json` — fichas authored de lugares.
   - `database/seeds/data/json/entities_narration.json` — entidades, forms, contacts.
   - `database/seeds/data/json/interactions.json` — posibilidades narrativas de places y contacts.
   - `database/seeds/data/csv/entities.csv` — probabilidades configuradas (incompleto: usa COALESCE).
   - `backend/region-encounters.csv` — snapshot derivado completo de la matriz de encuentros.
4. `docs/regions-y-locations.md` — geografía y locations.
5. Legacy por región en `/Users/christiankarldelhey/Downloads/lugares/<id>_<region>.json`.

## Infraestructura (en este repo, `docs/perfiles-regiones/tools/`)

- `extract_regions_batch.py` — extractor. Tiene hardcodeada la lista
  `REGIONS=[(id, 'Nombre', 'archivo_legacy.json')]`; editarla para el batch y
  correrlo. Escribe `/tmp/<slug>_extract.json`. Copiar el resultado a
  `tools/extracts/` (los generadores ya buscan ahí como fallback).
- `profile_batch_lib.py` — motor de render (`write_region(extract_path, cfg)`).
  Contiene `section_key_en` (mapeo de encabezados), `clean_lore_en` (limpieza
  de lenguaje mecánico) y `legacy_offer_display`.
- `entity_translations_batch.py` — traducciones ES de nombres de entidades.
- `interaction_translations_batch.py` — traducciones de interactions.
- `new_batch_place_translations.py` — traducciones inversas ES→EN de places
  escritos solo en castellano (incl. `place_translations_fornost`, etc.).
- `generate_<slug>_profile.py` — **config editorial por región**: apertura,
  aspecto, grupos de encounters (en ambos idiomas), place_entries con fusiones
  `ids`+`locs`, entry/ambient ids, `phrase_es` (traducciones de rotaciones),
  diagnóstico completo en ES y EN. Es el archivo principal a escribir por región.
- `extracts/` — JSONs de extracción de los batches ya hechos.

Uso: `cd docs/perfiles-regiones/tools && python3 generate_<slug>_profile.py`
regenera `../<slug>.md`. Los scripts son idempotentes: **cualquier edición
manual del .md se pierde al regenerar** — corregir siempre en el generate script.

## Flujo para un batch nuevo de 3 regiones

1. Elegir una tríada con contraste editorial y verificar los IDs reales en
   `data_public`/`regions.geojson` (varios nombres de reinos NO existen como
   regiones; usar las provincias reales).
2. Editar `REGIONS` en `extract_regions_batch.py`, correrlo, copiar los
   `*_extract.json` a `tools/extracts/`.
3. Leer el extract de cada región: narration (rotaciones/variants), places,
   interactions, entities, `legacy_missing_from_current`, `current_not_in_legacy`.
4. Buscar el perfil curado en `docs/perfiles-narrativos-de-regiones.md` y el
   paquete en el máster literario; si hay contradicción temporal (material de
   1640 vs presente 3018) preservarla y diagnosticarla, no erasarla.
5. Escribir `generate_<slug>_profile.py` por región tomando como plantilla uno
   existente. Completar traducciones faltantes en los archivos de traducción.
6. Generar y correr la batería de verificación (abajo).
7. Reportar hallazgos principales por región. No commitear.

## Batería de verificación (correr sobre los 3 docs del batch)

- Todos los IDs de narration, places y encounters presentes en el doc.
- Todas las interactions **con texto real** presentes. Las opciones cuyo
  outcome es `—` o vacío (típicamente "seguir camino") se omiten a propósito:
  son silencio deliberado, no contenido. Ojo: un outcome `—` puede ser
  editorialmente significativo (ej. `ar01_fornost_offer:acampar adentro`) —
  mencionarlo en el diagnóstico si es así.
- 6 rotaciones en ES y 6 en EN (o el número que tenga la región).
- `doc.count('```') == 0`, sin llaves `{`, sin `\d+%`.
- Sin filtración de idioma: heurística de function-words inglesas en la mitad
  ES y españolas en la mitad EN (script de verificación en el historial o
  reescribir: son ~20 líneas).
- Grupos de encounters completos: toda entidad de la matriz aparece en algún
  grupo, sin categoría residual automática.

## Regiones fusionadas (pasada post-consolidación, 60 regiones)

Las regiones que absorbieron otras se trabajan **de a una**, con grilling
pregunta por pregunta: qué mood sobrevive a la fusión, quién vive realmente
ahí (canon de fines de la Tercera Edad frente al material MERP), cuál es la
causa de la tensión, y qué corrige la limpieza de seeds. Orden de trabajo:

1. Recargar la DB y regenerar el snapshot de encuentros (regla 8).
2. Re-extraer la región con su legacy y el de cada región absorbida.
3. Acordar la apertura (mood, autores con su porqué, gente, economía, causa).
4. Revisar sección por sección; las correcciones de datos van a las seeds
   (overrides de encuentros en `encounter_overrides.json`, texto en
   `narration.json`/`places.json`) y se recarga.
5. Regenerar el perfil y correr la batería de verificación.

**Antes de cargar material del máster como `place`**, buscar si ya existe
como entidad (`ficha:<ID>` en `entities.csv`). La gente que se mueve (aldeas de
carros, columnas, caravanas) son encuentros, no lugares: ver el glosario de
`backend/CONTEXT.md`. Si la ficha de la entidad quedó recortada, lo que hay
que restituir es la entidad.

## Posicionar places (georef) — ciclo durable

El panel georef del frontend (admin, toggle violeta) escribe en la DB viva;
para que el posicionamiento sobreviva una recarga desde cero hay que volcarlo
a las seeds en el mismo paso:

1. Posicionar en el panel (backend+frontend locales corriendo).
2. `node database/seeds/scripts/export-locations-sql.mjs` — puntos, nombres,
   tipos y visibilidad → `locations.sql`. El nombre de la location debe ser
   exactamente el `name.en` de la ficha (el re-ancla es por nombre).
3. `node database/seeds/scripts/export-place-anchors.mjs` — escribe
   `payload.location_ref` y los radios tuneados en `places.json` con edición
   quirúrgica (el loader prefiere radios explícitos del seed desde esta
   pasada; `location_ref` gana sobre el match por nombre).
4. Si se escribieron descriptions en el panel:
   `node database/seeds/scripts/export-narration.js`.

Ojo: `export-current-data.js` está roto (busca `entities.description`, columna
que ya no existe) y regenerar `entities.csv` desde la DB perdería la columna
`description` que leen los extractores — no usarlo hasta decidir qué se hace
con esa columna.

## Estado actual

Completos: eothraim (rehecho post-fusión con Dor Rhunen), bree, andrast,
angmar, south-arthedain, minhiriath (pre-fusión: falta integrar Mintyrnath),
west-rhudaur, evendim-hills, fornost, weather-hills.

Con sólo mood y apertura (pendientes II–V): rohan, lebennin, anfalas,
trollshaws, dale, ithilien, misty-mountains, enedhwaith, rammas-formen,
lone-lands, northern-anduin, coldfells, northern-ered-luin,
southern-ered-luin, harlindon, forlindon.

Sin perfil: las 34 regiones restantes de las 60. Las que no tienen perfil
curado ni paquete en el máster requieren derivar el mood editorialmente y
marcarlo como propuesta. El contraste de las tres Marcas del Norte que quedó
pendiente en weather-hills (`ctx_las_marcas_del_norte`) se completa con Talath
Muil y Rammas Formen (esta última ya fusionada con En Udanoriath).

## Trampas conocidas

- **Contradicción temporal transversal**: gran parte de las descriptions de
  Eriador/Arnor están escritas en 1640 (reinos vivos) pero el presente del
  juego es 3016–3018. Preservar, diagnosticar; no unificar a martillazos.
- `regions` en `places.json` es solo un mapa id→nombre; no hay campo de
  autor/mood en seeds.
- `entities.csv` no contiene todas las probabilidades (COALESCE preserva DB);
  por eso se usa `region-encounters.csv` como snapshot.
- Algunas entidades existen en seeds pero no en el snapshot si éste es
  pre-fusión: por eso la regla 8 (regenerar `region-encounters.csv` antes de
  extraer). Con el snapshot fresco no hay zona gris.
- **Renombrar el id de un place deja una fila huérfana en `places_narration`**:
  el loader poda sólo places sin anchor (`location_id IS NULL`); los huérfanos
  anclados hay que borrarlos a mano después de la recarga (pasó con
  DR-06 → WO-03).
- La georreferencia de una location puede estar simplemente equivocada (la 171
  estaba junto al Anduin cuando el máster la ubica en el Onodlo): cruzar el
  `approx_point` del payload con la región que contiene el punto antes de
  decidir scope.
- Las interacciones de piezas ambientales (`TM-A1`…) se renderizan con la pieza;
  las de places van dentro de cada lugar.
- El máster a veces cubre varias regiones en un solo paquete (Mirkwood,
  Mordor, las Marcas del Norte): decidir cómo repartirlo y dejarlo anotado.

## Checklist de variants condicionales (por región)

Doctrina completa: ADR-0024 (enmienda) + `docs/authoring/conditional-variants.md`.
Proceso operativo de migración: `docs/authoring/variant-migration-playbook.md`
(ejemplo canónico: `eregion-variant-matrix.md`).
Al revisar o autorar la variación de una región:

1. ¿La región tiene brief invariante declarado? Las variants nunca
   contradicen sus `nunca`.
2. ¿Qué caras **World** existen (estación/clima/fase/suelo)? ¿Alguna sigue
   dependiendo del `id` legacy en vez de `tags` explícitas?
3. ¿Qué caras **Passage** existen (primera entrada, regreso, días dentro)?
   ¿O el paso del viajero no cambia honestamente nada aquí?
4. ¿Qué modulaciones **Inner** existen (miedo/paz/melancolía según el perfil)?
   ¿Son modulaciones de la percepción o re-descripciones encubiertas?
5. ¿Alguna variante cruza lanes (mezcla familias de dos lanes)? Inválido.
6. ¿Algún happening está duplicado como variante? Los happenings narran lo
   que ocurre; las variants sólo cómo se percibe lo que ya está.
7. ¿El orden del array refleja la precedencia editorial deseada? (empate =
   gana la primera; no existe `priority`).
8. ¿La región tiene evidencia sereno/asustado en golden journeys, con traza
   de selección?

Un lane vacío porque el lugar honestamente no cambia es una matriz correcta,
no una incompleta.
