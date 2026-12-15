#!/usr/bin/env python3
"""Mechanical region merge — geometry dissolve + reference remap.

Usage: edit MERGES below (or pass a spec), then run. Curation of descriptions
must happen BEFORE this script (see docs/perfiles-regiones/INSTRUCCIONES.md
and the merge workflow): this script moves data, it does not edit prose.

Per merge (survivor absorbs retired):
  1. regions.geojson — geometry dissolved into survivor feature, retired removed
  2. retired_regions.json — retired id → surviving id mapping appended
  3. places.json / narration.json — region_ids remapped
  4. locations.sql — hardcoded region_id values remapped
  5. entities.csv — probability_by_region entries renamed with max dedupe
Encounter-matrix rows inside the live DB are migrated by load-seeds.js
retireRegions() on the next seed load — not by this script.
"""
import json, csv, re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / 'data'

# (surviving_id, surviving_name, [(retired_id, retired_name), ...])
MERGES = [
    (11, 'Lebennin', [(23, 'Tolfalas')]),
    (21, 'Enedhwaith', [(14, 'Westmarch')]),
    (13, 'Anfalas', [(19, 'Lamedon'), (78, 'Hairavercien')]),
]


def main():
    # ---------- 1. geometry ----------
    geo_path = DATA / 'geojson/regions.geojson'
    g = json.load(open(geo_path))
    feats = {f['properties']['id']: f for f in g['features']}

    from shapely.geometry import shape, mapping
    from shapely.ops import unary_union

    retire_geo = set()
    for surv_id, surv_name, retired in MERGES:
        surv = shape(feats[surv_id]['geometry'])
        parts = [surv]
        area = float(feats[surv_id]['properties']['area_km2'])
        for rid, _rname in retired:
            parts.append(shape(feats[rid]['geometry']))
            area += float(feats[rid]['properties']['area_km2'])
            retire_geo.add(rid)
        merged = unary_union(parts)
        feats[surv_id]['geometry'] = mapping(merged)
        feats[surv_id]['properties']['area_km2'] = str(area)
    g['features'] = [f for f in g['features'] if f['properties']['id'] not in retire_geo]
    json.dump(g, open(geo_path, 'w'), ensure_ascii=False)
    print(f'regions.geojson: {len(g["features"])} features ({len(retire_geo)} dissolved)')

    # ---------- 2. retired_regions.json ----------
    ret_path = DATA / 'json/retired_regions.json'
    ret = json.load(open(ret_path))
    for surv_id, surv_name, retired in MERGES:
        for rid, rname in retired:
            ret['retired'][str(rid)] = {
                'surviving': surv_id,
                'name': rname,
                'surviving_name': surv_name,
                'merge': 'batch-2',
            }
    json.dump(ret, open(ret_path, 'w'), indent=2)
    print(f'retired_regions.json: {len(ret["retired"])} entries')

    remap = {rid: surv_id for surv_id, _sn, retired in MERGES for rid, _rn in retired}

    # ---------- 3. region_ids in narration/places ----------
    for jf in ['narration.json', 'places.json', 'entities_narration.json', 'interactions.json']:
        p = DATA / 'json' / jf
        d = json.load(open(p))
        recs = d.get('records', []) if isinstance(d, dict) else d
        n = 0
        for r in recs:
            ids = r.get('region_ids') or []
            if isinstance(ids, list) and any(i in remap for i in ids):
                r['region_ids'] = sorted(set(remap.get(i, i) for i in ids))
                n += 1
        json.dump(d, open(p, 'w'), ensure_ascii=False, indent=2)
        print(f'{jf}: {n} records remapped')

    # ---------- 4. locations.sql ----------
    # Column order varies per row and inhabitant strings contain commas, so we
    # parse each INSERT positionally with a quote-aware splitter.
    loc_path = DATA / 'sql/locations.sql'
    lines = open(loc_path).readlines()

    def split_sql(vals):
        parts = []; depth = 0; cur = ''; inq = False; i = 0
        while i < len(vals):
            ch = vals[i]
            if inq:
                cur += ch
                if ch == "'":
                    if i + 1 < len(vals) and vals[i + 1] == "'":
                        cur += vals[i + 1]; i += 1
                    else:
                        inq = False
            else:
                if ch == "'": inq = True; cur += ch
                elif ch == '(': depth += 1; cur += ch
                elif ch == ')': depth -= 1; cur += ch
                elif ch == ',' and depth == 0: parts.append(cur.strip()); cur = ''
                else: cur += ch
            i += 1
        parts.append(cur.strip())
        return parts

    out = []; total = 0
    for l in lines:
        if not l.strip().startswith('INSERT'):
            out.append(l); continue
        m = re.match(r"INSERT INTO locations \(([^)]+)\) VALUES \((.*)\);", l.strip())
        if not m:
            out.append(l); continue
        cols = [c.strip() for c in m.group(1).split(',')]
        parts = split_sql(m.group(2))
        if len(parts) != len(cols) or 'region_id' not in cols:
            out.append(l); continue
        idx = cols.index('region_id')
        rv = parts[idx].strip()
        if rv.isdigit() and int(rv) in remap:
            parts[idx] = str(remap[int(rv)])
            head = re.match(r"(INSERT INTO locations \([^)]+\) VALUES \()", l.strip()).group(1)
            out.append(head + ', '.join(parts) + ');\n')
            total += 1
        else:
            out.append(l)
    open(loc_path, 'w').write(''.join(out))
    print(f'locations.sql: {total} rows remapped')

    # ---------- 5. entities.csv probability_by_region ----------
    name_map = {rname: sname for _sid, sname, retired in MERGES for _rid, rname in retired}
    csv_path = DATA / 'csv/entities.csv'
    rows = list(csv.DictReader(open(csv_path)))
    fields = list(rows[0].keys())
    changed = 0
    for r in rows:
        raw = (r.get('probability_by_region') or '').strip()
        if not raw or not any(f'"{rn}"' in raw for rn in name_map):
            continue
        arr = json.loads(raw)
        touched = False
        for old_name, new_name in name_map.items():
            old_e = next((e for e in arr if e['region'] == old_name), None)
            if not old_e:
                continue
            touched = True
            new_e = next((e for e in arr if e['region'] == new_name), None)
            if new_e:
                new_e['probability'] = max(int(new_e['probability']), int(old_e['probability']))
                arr = [e for e in arr if e['region'] != old_name]
            else:
                old_e['region'] = new_name
        if touched:
            r['probability_by_region'] = json.dumps(arr)
            changed += 1
    # entities.csv region_ids arrays use postgres brace format {2,6,10}
    n2 = 0
    for r in rows:
        raw2 = (r.get('region_ids') or '').strip()
        if raw2.startswith('{'):
            ids = [int(x) for x in raw2.strip('{}').split(',') if x.strip()]
            if any(i in remap for i in ids):
                new_ids = sorted(set(remap.get(i, i) for i in ids))
                r['region_ids'] = '{' + ','.join(str(i) for i in new_ids) + '}'
                n2 += 1
    with open(csv_path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f'entities.csv: {changed} probabilities updated, {n2} region_ids remapped')

    # entities_narration.json carries a singular region_id on contact records
    en_path = DATA / 'json/entities_narration.json'
    en = json.load(open(en_path))
    en_recs = en if isinstance(en, list) else en.get('records', [])
    n3 = 0
    for r in en_recs:
        if r.get('region_id') in remap:
            r['region_id'] = remap[r['region_id']]
            n3 += 1
    json.dump(en, open(en_path, 'w'), ensure_ascii=False, indent=2)
    print(f'entities_narration.json: {n3} contact region_ids remapped')


if __name__ == '__main__':
    main()
