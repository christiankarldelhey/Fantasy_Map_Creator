# Hoja de ruta — después de la etapa uno (briefs y happenings)

Documento de continuación: todo lo que falta después de ADR-0024 etapa uno,
con los pasos concretos y los issues que habría que crear. Escrito para que
cualquier sesión futura — con o sin contexto previo — pueda retomar el trabajo
sin depender de una conversación anterior.

> **Cómo leer esto.** La etapa uno está terminada y verificada (ver §1).
> El trabajo pendiente se organiza en cuatro frentes: issues residuales (§2),
> la gran pasada de autoría de regiones (§3), pendientes técnicos anotados (§4)
> y los hexágonos H3 (§5). El orden sugerido está en §6.

---

## 1. Estado actual — qué está terminado

**Etapa uno de ADR-0024 implementada y verificada** (rama `feat/briefs-and-happenings`,
PR #260, apilado sobre PR #257). Commits clave: `3e44feb` (pipeline de briefs +
fix de forks legacy), `3959727` (doctrina del ADR), `c79135b` (persistencia de
ánimo), `e6a0c0b` (transcripts dorados finales).

Lo que ya funciona de punta a punta:

- **Pool de lugares**: happenings determinísticos tag-gated, máximo uno por
  lugar, una vez por viaje (cualquier disparo consume el lugar, incluido el
  default).
- **Ánimo corriente**: la mente entrega el Mood al host; las compuertas se leen
  al momento de resolución. Tag exacto agrupado tarde: palabra exacta gana,
  luego grupo, luego default. El ánimo del día **persiste a través de la noche**
  (fix del aterrizaje: el close escribe `episode_mood` antes de regresar).
- **Variants en encuentros**: rows con `payload.variant_of` desplazan a su base
  dentro del fork sin colapsarlo. `risk:`/`need:` son blandos (legacy); sólo el
  vocabulario del momento (`mood:`, `mind:`, `stay:`, `entry:`, `weather:`)
  compuerta duro.
- **Briefs**: el narrador recibe la ficha (`es` / `se percibe` / `nunca` /
  `firma`) en vez de la prosa cruda cuando el lugar tiene brief — en notas de
  escena y en overnight. System prompt corregido: la exigencia de "hacer que
  algo pase" cede ante los límites declarados.
- **Piloto Eregion cargado**: ficha de la hondonada (E-04) con 3 veladas
  (`velada_recuerdo` default, `velada_miedo` gate `mood:fear`,
  `velada_alborada` gate `mood:peace`) y el canto apenas oído con variants
  (`listen:fear`, `listen:fatigue`, `accept:fear`) y outcomes base reescritos.
- **Verificación dorada pasa** (`docs/golden-journeys/stage-one-final/`):
  frightened `angry→worried→worried` con `listen:fear` + `velada_miedo`;
  serene `steady` todo el camino con `walk_on` + `velada_default`. La
  hondonada sana al asustado (pull `felt:settled` en ambas veladas — doctrina
  mixta). Transcripts commiteados.

**Estado de tests**: backend 385/385 (aprox.), mind-engine 1011/1011.

---

## 2. Issues residuales a crear (de la verificación dorada)

Cada uno es un issue de GitHub independiente. Títulos propuestos:

### 2.1 Voz declarada de región — mecanismo (el último pedazo de scope de etapa uno)

El ADR lo exige: la voz de la región se declara una vez en el brief de la
**región** y se hereda hacia abajo (region → place → hexágono). Hoy la ficha
del **lugar** llega al narrador, pero el brief de la **región** no está
cableado — no existe la región como portadora de brief en seeds ni el
mecanismo de layering/herencia (facts con resumen, límites acumulativos).
Sin esto, el narrador no sabe nunca en qué registro está salvo que el lugar
individual se lo diga.

### 2.2 Fabricación temporal del narrador

En la verificación, el narrador referenció "el canto de la noche anterior"
**antes de que el canto ocurriera**. El modelo inventa memoria. Hay que
investigar qué contexto temporal recibe (¿sabe qué pasó qué día?) y endurecer
el contrato — posiblemente el brief/reading necesita anclas temporales
explícitas o el system prompt una regla sobre no referenciar eventos no
percibidos.

### 2.3 Declaraciones de sentimiento residuales en la prosa

Aun con el brief correcto, quedan restos: "a weight in his chest", frases que
deciden el estado interno del viajero. La violación principal del viejo canon
está mucho mejor pero no erradicada. Revisar si el system prompt necesita
ejemplos negativos explícitos o si hay material legacy en el pipeline que aún
modela el mal hábito.

### 2.4 El contenido overnight no sabe dónde está

Dos síntomas en la verificación:
- El overnight genérico narró "the friendly dark of a settled land" — texto de
  **la Comarca** — en pleno Eregion.
- Un `ad1_stay_offer` (oferta de posada) apareció en el yermo de Eregion.

El contenido de overnight/estadias es agnóstico de región y bioma. Preexistente
a ADR-0024 pero visible en la verificación. Relacionado con #255 (biome gating
de piezas ambientales) — evaluar si se fusionan.

### 2.5 El tag de compuerta se filtra a la percepción

`mood:fear` (el tag de gating) aparece en los tags del evento percibido —
ruido: la mente recibe un tag mecánico como si fuera tono. Hay que separar los
tags de compuerta de los tags de percepción al construir el outcome event.

### 2.6 Timeout del close de episodio

`[mind] close failed (non-fatal): timeout` recurrente. El server completa —
es el timeout del cliente demasiado corto para la reflexión LLM del close.
Cosmético pero ruidoso: esconde errores reales y contamina los logs de la
verificación.

### 2.7 `presence` del canto quedó sin outcome en la verificación

En las decisiones del día dorado, `cnt:eregion_singing:presence:sit` aparece
con outcome `null`. Investigar: ¿las opciones accept/resist no resolvieron por
un bug del harness, o hay rows con outcome vacío en seeds? Puede ser parte de
la familia del §4.2.

---

## 3. La gran pasada de autoría: todas las regiones, empezando por Eregion

**Este es el frente principal.** Rehacer todas las regiones con la nueva lógica
— places y encounters con variants por mood — trabajando mano a mano con el
usuario. Eregion es la primera y el piloto ya tiene base, pero hay que
completarla (sólo 2 lugares tienen contenido nuevo: E-04 y el canto).

### 3.1 Nomenclatura acordada (no renegociar sin motivo)

- **happening** — situación determinística de lugar (pool de lugares), una sola
  row `:sole`, sin elección. Tag-gated, máximo uno por lugar por viaje.
- **variant** — row de encounter con `payload.variant_of` que desplaza a su row
  base dentro del fork cuando su compuerta se cumple. **Sí, el nombre es
  "variant" y queda ese.** Una variant nunca elimina las otras opciones del
  fork — ocupa el lugar exacto de su base.
- **compuerta / gate** — `need_tags` con vocabulario del momento:
  - `mood:<palabra exacta>` — ej. `mood:afraid` (sólo esa palabra)
  - `mood:<grupo>` — ej. `mood:fear` cubre uneasy, afraid, worried, distressed,
    watchful, alert. Grupos: **fear** (uneasy, afraid, worried, distressed,
    watchful, alert), **anger** (irritated, angry), **melancholy** (melancholy,
    sad, depressed, listless, bored, despairing), **peace** (settled, calm,
    mellow, relaxed, pleased, content), **cheer** (heartened, happy, eager,
    excited, exultant). `steady` cae al default.
  - `mind:fatigue` etc. — cuerpo, no ánimo.
  - `stay:`, `entry:` (ej. `entry:return` para revisitas), `weather:`.
  - **NUNCA compuertan**: `risk:*`, `need:*` — son etiquetas blandas de
    disposición que el chooser de la mente pesa.
- **`felt:*`** — en outcomes, la dirección del tirón emocional hacia un blanco
  fijo (nunca amplificación sin techo; el contraste es automático: el mismo
  calm mueve más al asustado).
- **doctrina mixta** — el lugar tiene cualidad emocional propia: el mood elige
  QUÉ escena se vive, no ADÓNDE lleva. La hondonada tira `felt:settled` para
  todos. Excepción declarada: fenómenos genuinamente ambiguos (el canto) pueden
  tirar según la lectura — sólo ahí una variant puede llevar `felt` distinto de
  su base. La regla de autoría: el pull default vive en la ficha; una variant
  sólo lo tuerce donde el perfil declara la ambigüedad.
- **brief / ficha** — `es` (hechos invariantes) / `se percibe` (lo sensible,
  sin decidir lo sentido) / `puede pasar` (los happenings) / `nunca` (los
  límites — contrato anti-contradicción) / `firma` (máximo una frase de voz).
- **canon de prosa** — el outcome nunca declara un sentimiento: cuerpo,
  cognición y comparación sí ("la marcha se hace más fácil, como si…");
  evaluación y emoción nombrada no. Nada se confirma en Eregion.

### 3.2 La disciplina DB ↔ perfiles

**Todo lo que escribamos en la base de datos debe estar en el perfil, y todo lo
del perfil debe reflejar la base.** Los perfiles viven en
`docs/perfiles-regiones/finales/<slug>.md` (hoy: `eregion.md`, `rohan.md`,
`eothraim.md`). Ver `docs/perfiles-regiones/INSTRUCCIONES.md` para el formato:
documento bilingüe (español completo, luego inglés), snapshot legible generado
desde seeds/DB. Al terminar la pasada de autoría de una región hay que
regenerar/actualizar su perfil en `finales/` para que refleje las variants y
happenings nuevos — el perfil es la vidriera legible del trabajo.

**Ojo**: el INSTRUCCIONES.md actual describe el formato pre-variants. Parte del
trabajo es actualizar las instrucciones para documentar cómo se muestran
happenings, variants y compuertas en el perfil (sin volverlo mecánico — el
perfil es para lectura humana).

### 3.3 Qué implica la pasada de cada región

1. **Leer el perfil actual** (`docs/perfiles-regiones/<slug>.md` — las no
   fusionadas tienen el suyo; las fusionadas están en `finales/`) y la
   auditoría (`auditoria-encuentros-no-mergeadas.md` marca ruido conocido por
   región: ej. Eregion tiene `Spotted Lions(5)` — fauna de sabana fuera de
   latitud).
2. **Escribir el brief de región** (voz declarada, límites, hechos dominantes)
   — depende del mecanismo de §2.1 o al menos del formato.
3. **Place por place**: ficha completa + happenings. Muchos places ya tienen
   variants por season y sensaciones que antes eran el texto default — hay que
   **reencuadrar**: lo que era prosa default que declaraba sensación se
   convierte en outcomes correctos + variants por momento. Agregar variants de
   mood donde faltan. Preguntar mucho al usuario — el tono y el contenido se
   deciden juntos, como se hizo con la hondonada y el canto.
4. **Encuentros**: revisar forks existentes, reescribir outcomes que declaren
   sentimientos, agregar variants de mood/cuerpo donde la lectura del mismo
   evento cambia (el modelo es el canto: el asustado que *escucha* sale peor,
   el que *acepta* sale calmado — la elección del jugador importa
   emocionalmente).
5. **Authoring de `felt:*` en contenido legacy** — el lobo ya tenía
   `felt:afraid`, pero la mayoría de las rows pre-ADR-0024 no tienen tags
   `felt` de outcome: sin ellos, el ánimo no se entera de lo que pasó.
6. **Cargar en seeds + regenerar perfil** (§3.2).

### 3.4 Orden de regiones

1. **Eregion** (completar — es la primera y el piloto).
2. Las fusionadas ya limpiadas (18 regiones — tienen perfil en `finales/` o
   pasada editorial hecha).
3. Las no fusionadas (tienen auditoría de ruido barata; ver la tabla de
   tablas sospechosamente chicas: Lorien con sólo 25 entidades es el caso más
   llamativo — material pobre que hay que engordar).

### 3.5 Método de trabajo acordado con el usuario

El proceso que funcionó en el piloto y hay que repetir:

1. Presentar el material existente del place/encounter (qué hay cargado).
2. Diagnosticar contra el canon (qué declara sentimientos, qué falta).
3. Draftear outcomes/variants/happenings en castellano, **mostrando cómo se
   leería la prosa en cada caso** (el motor resuelve el outcome exacto; el
   narrador compone libre — mostrar ambos niveles).
4. El usuario edita y aprueba antes de cargar nada en seeds.
5. Traducción editorial inglesa al cargar.

---

## 4. Pendientes técnicos anotados para más adelante

### 4.1 Issue #258 — las 1107 opciones no jugadas

`Place choices: revisit the 1107 unplayed options` — interactions legacy con
elección que el refactor de narración dejó fuera. ADR-0024 lo declara
explícitamente fuera de scope de etapa uno. Es la gran deuda de contenido
mecánico: revisar qué se convierte en happening, qué en encounter con fork, qué
se corta.

### 4.2 Situations sin outcome

Familia de problemas detectada al pasar: rows de situation cuyas options no
resuelven outcome (o outcome null/vacío). El caso visible: `presence` del canto
en la verificación (§2.7), pero hay que hacer un barrido sistemático en seeds:
toda situation debería tener al menos una row con outcome resoluble, o ser
candidata a conversión. Relacionado con #258 pero más chico: un lint de seeds
podría detectarlas todas de una vez.

### 4.3 Otros issues abiertos relacionados

- **#255** — ambient legends sin cablear (Lady of the Marsh RO-14), necesita
  biome gating — solapa con §2.4.
- **#251** — probabilidades de encuentro aplanadas region-wide después de los
  merges — decidir scoping espacial. **Este issue es un puente natural hacia
  H3** (§5): la granularidad espacial que los hexágonos darían.
- **#170, #169, #168…** — la familia de limpieza del mind-engine (traits,
  beliefs, voice packs). No bloquean la pasada de autoría pero compiten por
  atención; priorizar con el usuario.

---

## 5. Hexágonos H3

Anotado en ADR-0024 como fuera de scope de etapa uno pero con dos ganchos ya
sembrados:

- **Los briefs se diseñaron para componer**: "Facts and limits are
  distinguishable on purpose: with H3 they will have to compose and inherit."
  Layering region → place → **hexágono**, por herencia con resumen; límites
  acumulativos.
- **#251** (probabilidades aplanadas) es la motivación geográfica: hoy un
  encuentro tiene la misma probabilidad en cualquier punto de la región; los
  hexágonos darían scoping espacial fino.

Lo que habría que pensar antes de empezar (diseño, no implementación):

1. **Qué vive en el hexágono**: ¿bioma? ¿encounter tables? ¿brief propio?
   ¿siluetas de distancia? (las siluetas también quedaron fuera de scope).
2. **Resolución H3**: qué tamaño de hexágono (H3 tiene 16 niveles) para qué
   uso — el de encuentros y el de narración pueden ser distintos.
3. **Migración desde regiones**: hoy todo cuelga de `region`; los hexágonos no
   reemplazan regiones (la voz y los límites son regionales) sino que las
   refinan.
4. **Costo de datos**: ¿hay que generar geometría nueva o se deriva de lo
   existente?

Sugerencia: antes de codificar nada, escribir un ADR de exploración o al menos
un spike documentado. Este frente es grande y conviene encararlo con la pasada
de autoría ya en marcha (para no bloquear el contenido por la infraestructura).

---

## 6. Orden sugerido

1. **Cerrar PR #260** (etapa uno verificada — crear los issues de §2 primero
   para que no se pierdan).
2. **§2.1 voz de región** — último pedazo de scope de etapa uno; habilita el
   brief regional que la pasada de autoría necesita.
3. **Completar Eregion** (§3) — la primera pasada de autoría completa, mano a
   mano con el usuario. Incluye actualizar INSTRUCCIONES.md y el perfil final.
4. En paralelo o después, según energía: pasada de autoría del resto de
   regiones (§3.4), issues residuales de prosa (§2.2–2.6), #258/§4.2.
5. **H3** (§5) cuando la autoría regional esté rodada — es infraestructura que
   multiplica el valor del contenido, no lo precede.

---

## 7. Referencias rápidas para la próxima sesión

- ADR canónico: `docs/adr/0024-briefs-and-tag-gated-happenings.md` (incluye la
  doctrina mixta y la semántica de compuertas — leer antes de tocar nada).
- Transcripts de la verificación que pasa: `docs/golden-journeys/stage-one-final/`
  (comparar contra `baseline/` y `stage-one/` para ver la evolución).
- Harness dorado: `backend/scripts/golden_journey.js` — correr con
  `node scripts/golden_journey.js --run=<name>` (mind-engine en :8001,
  `.venv/bin/uvicorn`; cuesta narraciones reales).
- Glosarios: `CONTEXT.md` (mente), `backend/CONTEXT.md` (mundo).
- Formato de perfiles: `docs/perfiles-regiones/INSTRUCCIONES.md`.
- Workflow de issues/PRs: `docs/agents/workflow.md`.
