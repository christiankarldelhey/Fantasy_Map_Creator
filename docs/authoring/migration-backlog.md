# Migration backlog — variants, secrets, offers, briefs

Generated from the seeds. Four work items per region, per the playbook:
- **variants legacy**: keyed ids without explicit tags (the id still means something;
  migration is mechanical)
- **secrets without offers**: a `secret` spec with no `offer: true` situation to deliver it
- **unmarked offers**: offer-shaped situations with 2+ interaction rows but no `offer: true` —
  they stay inert until marked (curation decision, not automatic)
- **lore without brief**: narrator-invisible knowledge not yet woven into the ficha brief

| region | variants legacy | secrets s/offer | offers sin marcar | lore s/brief | total |
|---|---|---|---|---|---|
| Lebennin (11) | 5 | 8 | 36 | 63 | 112 |
| Anfalas (13) | 5 | 12 | 32 | 61 | 110 |
| The Shire (85) | 3 | 13 | 27 | 35 | 78 |
| Ithilien (18) | 8 | 15 | 15 | 40 | 78 |
| Tower Hills (40) | 10 | 14 | 11 | 40 | 75 |
| Lone-lands (81) | 10 | 16 | 12 | 36 | 74 |
| Minhiriath (16) | 0 | 9 | 18 | 40 | 67 |
| Evendim Hills (56) | 1 | 9 | 13 | 38 | 61 |
| Mordor (74) | 10 | 7 | 12 | 26 | 55 |
| Anorien (7) | 3 | 6 | 15 | 30 | 54 |
| Trollshaws (44) | 11 | 8 | 9 | 23 | 51 |
| Dunland (72) | 4 | 5 | 18 | 23 | 50 |
| Enedhwaith (21) | 0 | 6 | 13 | 30 | 49 |
| Harlindon (32) | 0 | 2 | 20 | 26 | 48 |
| Mirkwood Wilds (3) | 8 | 8 | 10 | 17 | 43 |
| Northern Anduin (35) | 6 | 10 | 6 | 19 | 41 |
| Andrast (79) | 6 | 6 | 7 | 21 | 40 |
| Angmar (46) | 4 | 11 | 4 | 20 | 39 |
| South Arthedain (15) | 3 | 9 | 3 | 19 | 34 |
| Forlindon (53) | 0 | 0 | 13 | 19 | 32 |
| Dale (25) | 5 | 5 | 5 | 13 | 28 |
| Dagorlad (8) | 8 | 5 | 1 | 13 | 27 |
| Misty Mountains (39) | 5 | 2 | 5 | 14 | 26 |
| Fornost (57) | 1 | 4 | 5 | 16 | 26 |
| Rohan (62) | 3 | 5 | 1 | 17 | 26 |
| Talath Muil (54) | 7 | 1 | 6 | 11 | 25 |
| Southern Ered Luin (27) | 1 | 2 | 7 | 14 | 24 |
| Harondor (12) | 0 | 4 | 6 | 13 | 23 |
| Forovirian (66) | 1 | 3 | 5 | 13 | 22 |
| West Rhudaur (41) | 3 | 3 | 4 | 12 | 22 |
| Old Forest (58) | 1 | 3 | 5 | 11 | 20 |
| Bree (86) | 5 | 2 | 2 | 9 | 18 |
| Nan Anduin (38) | 4 | 3 | 3 | 8 | 18 |
| Numeriador (48) | 1 | 4 | 2 | 10 | 17 |
| Woodmen (37) | 3 | 3 | 3 | 6 | 15 |
| Woodland Realm (4) | 1 | 1 | 6 | 7 | 15 |
| Coldfells (45) | 3 | 1 | 2 | 9 | 15 |
| Rammas Formen (55) | 2 | 0 | 4 | 9 | 15 |
| Eothraim (1) | 0 | 3 | 1 | 10 | 14 |
| Rast Vorn (17) | 0 | 4 | 1 | 9 | 14 |
| Fangorn (82) | 2 | 2 | 1 | 8 | 13 |
| Forochel (73) | 0 | 3 | 2 | 7 | 12 |
| Northern Ered Luin (47) | 1 | 2 | 2 | 7 | 12 |
| Lorien (84) | 0 | 3 | 0 | 8 | 11 |
| Druwaith Laur (77) | 0 | 3 | 1 | 6 | 10 |
| Weather Hills (61) | 4 | 2 | 0 | 3 | 9 |
| Gramuz (2) | 0 | 2 | 3 | 4 | 9 |
| Celanoriand (52) | 0 | 2 | 3 | 4 | 9 |
| Talath Uichel (67) | 0 | 2 | 1 | 5 | 8 |
| Rivendell (80) | 0 | 1 | 1 | 6 | 8 |
| Iron Hills (24) | 0 | 2 | 0 | 3 | 5 |
| Nurn (76) | 0 | 0 | 2 | 2 | 4 |
| Belegaer sea (29) | 0 | 0 | 2 | 2 | 4 |
| Druadan Forest (9) | 1 | 1 | 1 | 1 | 4 |
| Dor Guldur (83) | 0 | 0 | 1 | 2 | 3 |
| Ronalindon (26) | 0 | 0 | 1 | 1 | 2 |
| Parth Celebrant (5) | 2 | 0 | 0 | 0 | 2 |

**57 regions, 1726 items.** Eregion (70) is the reference
implementation: zero pending items of every class.
