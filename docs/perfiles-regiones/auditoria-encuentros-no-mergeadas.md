# Auditoría barata de encuentros — las 44 regiones no fusionadas

Pasada barata acordada junto a la limpieza profunda de las 18 regiones fusionadas: **no se tocó nada**, sólo se detectaron ruidos potenciales para que la futura pasada de perfiles de cada región los evalúe con contexto. Método: barrido de la matriz de encuentros buscando una lista de entidades sospechosas cuando aparecen con probabilidad alta (4+) — los niveles bajos se ignoran deliberadamente porque una presencia rara casi siempre es defendible.

## Ruido real probable (para corregir en la pasada de cada región)

| Región | Hallazgo | Por qué es sospechoso |
|---|---|---|
| **The Shire** | `Lossoth(6)` | El hallazgo más absurdo del barrido: el pueblo de las nieves de Forochel como presencia común en la Comarca. Casi con seguridad error de seedeo a granel. |
| **Dagorlad** | `Gondorian settlers(6)` | El mismo artefacto que se cortó en Lone-lands/Trollshaws: Gondor no tiene colonos en el campo de batalla muerto. |
| **Dor Guldur** | `Gondorian settlers(6)` | Igual — territorio del nigromante, no franja de colonización. |
| **Mirkwood Wilds** | `Gondorian settlers(6)` | Igual. |
| **Woodmen** | `Gondorian settlers(6)` | Igual — aunque la región está habitada por northmen, no por gondorianos. |
| **West Rhudaur** | `Gondorian settlers(6)` | Igual que en las fusionadas de Eriador. |
| **Eregion** | `Spotted Lions(5)` | El mismo problema de fauna de sabana que se rebajó en Minhiriath/Lone-lands. |
| **Rast Vorn** | `Lions(4)` | Misma familia de ruido — aunque ver abajo, Rast Vorn es un caso especial. |

## Falsos positivos del barrido (correctos como están — no tocar)

| Región | Entidad | Por qué está bien |
|---|---|---|
| Forochel, Talath Muil, Talath Uichel | `Lossoth` | Es su tierra — correcto. |
| Druadan Forest, Druwaith Laur, Dunland | `Woses` | Los Drúedain son de exactamente estas tierras — correcto. |
| Belegaer sea, Dor-en-Emyl | `Corsairs`/`Haradrim` | Costa y mar del sur — correcto. |
| Dorwinion, Gramuz | `Easterlings` | Frontera del este — correcto. |
| Parth Celebrant | `Rohirrim` | Campo histórico junto a la frontera norte de Calenardhon — plausible. |
| Nan Anduin, Mirkwood Wilds, Woodmen, Dor Guldur | `Eothraim` | Aquí sí son plausibles: los Eothraim son un pueblo northman de Rhovanion — en estas regiones están en casa o de visita de parientes. (El corte en Enedhwaith fue por geografía: al oeste de las montañas no.) |
| Rast Vorn | `Woses(5)` | MERP: el cabo oscuro del sur de Eriador es tierra púkel — correcto. Leones(4) arriba es el verdadero candidato a revisión. |

## Observaciones transversales

1. **`Gondorian settlers` es un artefacto de seedeo a granel** — aparece en regiones de Eriador y Rhovanion donde Gondor jamás colonizó. Vale la pena revisar de dónde salió en la seed original: probablemente una asignación masiva por "civilización humana" sin geografía. Las cinco regiones de arriba deberían cortarlo o renombrarlo en su pasada.
2. **Los felinos grandes (`Spotted Lions`, `Lions`) son fauna MERP de latitud incorrecta** para Eriador templado — criterio de la limpieza: rebajar a relato raro, no cortar.
3. **Los recursos agrícolas (`Grain Fields`, `Cattle Herds`, `Apiaries`, `Mines & Diggings`) en probabilidad máxima** aparecen en regiones donde la agricultura no es plausible — ya se corrigió en las Misty Mountains, pero conviene revisar el patrón en regiones salvajes no fusionadas (Mirkwood Wilds, Gramuz, Forovirian) en sus pasadas.
4. Regiones sin banderas que vale destacar por lo bien que están: **Bree, Fangorn, Lorien, Mordor, The Shire** (salvo el Lossoth), **Rivendell** — tablas coherentes con su identidad.

## Regiones con tablas sospechosamente chicas (para la pasada de autoría)

Las tablas con menos de ~45 entidades suelen indicar regiones con material pobre que la pasada de autoría debería engordar: Tol Fuin [42], Celanoriand [43], Druadan Forest [44], Druwaith Laur [44], Dor-en-Emyl [44], Eregion [46], Mordor [47], Numeriador [47], Belegaer sea [47], Old Forest [48], Lorien [25] — Lorien con sólo 25 entidades es el caso editorial más llamativo de todo el mundo.

---

*Generada en la pasada de limpieza post-fusión de regiones. No es fuente de verdad: cada hallazgo debe evaluarse con el contenido narrativo de la región en la mano antes de tocar la matriz.*
