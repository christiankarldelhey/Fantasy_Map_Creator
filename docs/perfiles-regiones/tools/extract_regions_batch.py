import json,csv,re,collections
from pathlib import Path
BASE=Path('/Users/christiankarldelhey/Documents/Middle Earth Map')
DL=Path('/Users/christiankarldelhey/Downloads')
REGIONS=[(70,'Eregion',['70_eregion.json'])]

def load_json(p): return json.load(open(p))
def txt(v,lang='en'):
    if isinstance(v,dict): return v.get(lang) or v.get('en') or v.get('es') or ''
    return v or ''
def slim_record(r):
    keep={}
    for k in ['id','kind','name','type','region_ids','refs','aspect','brief','presence','lore','facts','notes','secret','sections','situations','rotation','variants','payload','channel','traveller_use','intensity','priority','entity_id','entity_type','label','act']:
        if r.get(k) not in (None,[],{},''): keep[k]=r.get(k)
    return keep
def norm(s): return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')

def phase_adjust(level, active, phase):
    delta=0
    if phase=='night':
        if active=='nocturnal': delta=1
        elif active=='day': delta=-1
    else:
        if active=='day': delta=1
        elif active=='nocturnal': delta=-1
    return max(1,min(8,level+delta))

def apply_editorial_overrides(enc, region_name):
    relevant=[o for o in encounter_overrides if o.get('region')==region_name]
    if not relevant: return
    for ov in relevant:
        name=ov.get('entity')
        if ov.get('action')=='remove':
            enc.pop(name,None)
        elif ov.get('action')=='set_level' and name in enc:
            enc[name]['raw_levels']=[int(ov['level'])]
    phases=['morning','afternoon','night']
    weights={p:{} for p in phases}
    adjusted={name:set() for name in enc}
    for name,a in enc.items():
        if not a.get('raw_levels'): continue
        raw=int(a['raw_levels'][0])
        for p in phases:
            adj=phase_adjust(raw,a.get('active') or 'all-day',p)
            adjusted[name].add(adj)
            weights[p][name]=(adj,1.6**adj)
    for p in phases:
        total=sum(w for _,w in weights[p].values()) or 1
        for name,(adj,w) in weights[p].items():
            prop=(region_props.get(region_name) or {}).get('chance_of_encounter')
            rows=[r for r in enc_rows if r['region']==region_name and r['phase']==p and r['entity_name']==name]
            if prop not in (None,''):
                base=float(prop)
            elif rows:
                base=float(rows[0]['base_encounter_chance_pct'])
            else:
                base=55.0
            cond=(w/total)*100
            enc[name]['phases'][p]={'absolute':cond*base/100,'conditional':cond}
    for name,a in enc.items():
        a['adjusted_levels']=sorted(adjusted[name])
        a['mean_abs']=sum(p['absolute'] for p in a['phases'].values())/max(1,len(a['phases']))
        a['max_abs']=max(p['absolute'] for p in a['phases'].values())

narr=load_json(BASE/'database/seeds/data/json/narration.json')['records']
places=load_json(BASE/'database/seeds/data/json/places.json')['records']
entsn=load_json(BASE/'database/seeds/data/json/entities_narration.json')
inter=load_json(BASE/'database/seeds/data/json/interactions.json')
entities_csv=list(csv.DictReader(open(BASE/'database/seeds/data/csv/entities.csv')))
enc_rows=list(csv.DictReader(open(BASE/'backend/region-encounters.csv')))
encounter_overrides=load_json(BASE/'database/seeds/data/json/encounter_overrides.json').get('overrides',[])
region_features=load_json(BASE/'database/seeds/data/geojson/regions.geojson')['features']
region_props={f['properties']['name']:f['properties'] for f in region_features if 'name' in f.get('properties',{})}
by_name={norm(r['name']):r for r in entities_csv}
entn_by_eid={r.get('entity_id'):r for r in entsn if r.get('kind')=='entity' and r.get('entity_id')}
entn_by_slug={r.get('id','').replace('ent:',''):r for r in entsn if r.get('kind')=='entity'}
forms_by_type=collections.defaultdict(list)
contacts_by_eid=collections.defaultdict(list)
for r in entsn:
    if r.get('kind')=='form': forms_by_type[r.get('entity_type')].append(slim_record(r))
    if r.get('kind')=='contact' and r.get('entity_id'): contacts_by_eid[r.get('entity_id')].append(slim_record(r))
inter_by_contact=collections.defaultdict(list)
for r in inter:
    if r.get('entities_narration_id'):
        inter_by_contact[r['entities_narration_id']].append(r)

for RID,RNAME,legacy_files in REGIONS:
    def ids_match(r):
        ids=r.get('region_ids') or ([] if r.get('region_id') is None else [r.get('region_id')])
        if isinstance(ids,int): ids=[ids]
        return RID in ids
    # merged regions pass several legacy packages (survivor + absorbed); each
    # per-region package is taken whole — the id/name filter is redundant and
    # drops absorbed-region records (their ids/names are the retired ones)
    legacy=[]
    for legacy_file in legacy_files:
        legacy_path=DL/'lugares'/legacy_file
        if legacy_path.exists(): legacy.extend(load_json(legacy_path)['records'])
    narr_hits=[r for r in narr if ids_match(r)]
    place_hits=[r for r in places if ids_match(r)]
    legacy_hits=legacy
    place_ids={r['id'] for r in place_hits}
    place_inter_hits=[r for r in inter if r.get('places_narration_id') in place_ids]

    enc={}
    for row in enc_rows:
        if row['region']!=RNAME: continue
        e=row['entity_name']
        a=enc.setdefault(e,{'entity_type':row['entity_type'],'active':row['active'],'danger':int(row['danger'] or 0),'phases':{},'raw_levels':set(),'adjusted_levels':set()})
        a['phases'][row['phase']]={'absolute':float(row['absolute_probability_pct']),'conditional':float(row['conditional_probability_pct'])}
        a['raw_levels'].add(int(row['raw_level'])); a['adjusted_levels'].add(int(row['adjusted_level']))
    for a in enc.values():
        a['raw_levels']=sorted(a['raw_levels']); a['adjusted_levels']=sorted(a['adjusted_levels'])
        a['mean_abs']=sum(p['absolute'] for p in a['phases'].values())/max(1,len(a['phases']))
        a['max_abs']=max(p['absolute'] for p in a['phases'].values())
    apply_editorial_overrides(enc,RNAME)

    enc_detail={}; unmatched=[]; entity_inter_hits=[]
    for name,a in enc.items():
        row=by_name.get(norm(name))
        entn=None
        if row: entn=entn_by_eid.get(row['id'])
        if not entn: entn=entn_by_slug.get(norm(name))
        if not row and not entn: unmatched.append(name)
        contacts=[]
        if row and row['id'] in contacts_by_eid: contacts=contacts_by_eid[row['id']]
        contact_ids=[c.get('id') for c in contacts if c.get('id')]
        cinter=[]
        for cid in contact_ids:
            cinter.extend(inter_by_contact.get(cid,[]))
        entity_inter_hits.extend(cinter)
        enc_detail[name]={**a,
            'entity_csv': {k:row[k] for k in ['id','name','slug','type','active','danger','description','description_summary','probability_by_region'] if row and row.get(k)} if row else None,
            'entity_narration': slim_record(entn) if entn else None,
            'forms': forms_by_type.get(a['entity_type'],[])[:8],
            'contacts': contacts[:4],
            'contact_interactions': cinter,
        }

    curids={r['id'] for r in place_hits}
    legacy_missing=[slim_record(r) for r in legacy_hits if r.get('id') not in curids]
    current_new=[slim_record(r) for r in place_hits if r.get('id') not in {x.get('id') for x in legacy_hits}]
    result={
     'region':{'id':RID,'name':RNAME},
     'narration':[slim_record(r) for r in narr_hits],
     'places':[slim_record(r) for r in place_hits],
     'interactions':place_inter_hits,
     'entity_interactions':entity_inter_hits,
     'legacy':[slim_record(r) for r in legacy_hits],
     'legacy_missing_from_current':legacy_missing,
     'current_not_in_legacy':current_new,
     'encounters':enc_detail,
     'unmatched_entities':unmatched,
    }
    slug=RNAME.lower().replace(' ','_')
    out=f'/tmp/{slug}_extract.json'
    json.dump(result,open(out,'w'),ensure_ascii=False,indent=2)

    lines=[f'# Raw {RNAME} inventory','']
    def add(s=''): lines.append(s)
    def fieldtxt(label,v):
        if v in (None,[],{},''): return
        add(f'**{label}**')
        if isinstance(v,(dict,list)): add('```json\n'+json.dumps(v,ensure_ascii=False,indent=2)+'\n```')
        else: add(str(v))
        add('')
    for r in result['narration']:
        add(f"\n## narration {r.get('id')} — {txt(r.get('name'))}")
        for k,v in r.items():
            if k not in ('id','name'): fieldtxt(k,v)
    for r in result['places']:
        add(f"\n## place {r.get('id')} — {txt(r.get('name'))}")
        for k,v in r.items():
            if k not in ('id','name'): fieldtxt(k,v)
    for r in place_inter_hits:
        add(f"\n## interaction {r.get('id')} — place {r.get('places_narration_id')}")
        fieldtxt('label',r.get('label'))
        fieldtxt('outcomes',r.get('outcomes'))
    for name,d in sorted(enc_detail.items(), key=lambda kv:kv[1]['max_abs'], reverse=True):
        add(f"\n## encounter {name}")
        add(f"type {d['entity_type']} active {d['active']} danger {d['danger']} raw {d['raw_levels']} adjusted {d['adjusted_levels']} phases {d['phases']}")
        if d.get('entity_csv'):
            add('CSV description: '+(d['entity_csv'].get('description') or ''))
            add('CSV summary: '+(d['entity_csv'].get('description_summary') or ''))
        if d.get('entity_narration'):
            fieldtxt('entity narration',d['entity_narration'])
        if d.get('contacts'):
            fieldtxt('contacts',d['contacts'])
        if d.get('contact_interactions'):
            fieldtxt('contact interactions',d['contact_interactions'])
    add('\n## legacy missing')
    for r in legacy_missing:
        add(f"### {r.get('id')} — {txt(r.get('name'))}")
        for k,v in r.items():
            if k not in ('id','name'): fieldtxt(k,v)
    outmd=f'/tmp/{slug}_raw_inventory.md'
    open(outmd,'w').write('\n'.join(lines))
    print(RNAME,out,outmd)
    print(' narr',len(narr_hits),'places',len(place_hits),'place_inter',len(place_inter_hits),'entity_inter',len(entity_inter_hits),'encounters',len(enc_detail),'legacy_missing',len(legacy_missing),'current_new',len(current_new),'unmatched',unmatched)
