import ast
import json
from pathlib import Path

from entity_translations_batch import extra_entity_es, extra_entity_es_title
from interaction_translations_batch import interaction_es, interaction_en

ROOT = Path('/Users/christiankarldelhey/Documents/Middle Earth Map')


def _literal_assignments(path, names):
    tree = ast.parse(Path(path).read_text())
    found = {}
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id in names:
                    found[target.id] = ast.literal_eval(node.value)
    return found


_base = _literal_assignments(ROOT / 'docs/perfiles-regiones/tools/generate_eothraim_profile.py', {'entity_es', 'entity_es_title'})
entity_es = dict(_base.get('entity_es', {}))
entity_es.update(extra_entity_es)
entity_es_title = dict(_base.get('entity_es_title', {}))
entity_es_title.update(extra_entity_es_title)


def freq_phrase(d, lang='es'):
    m = d['max_abs']
    if m >= 4.0:
        base = 'una de las presencias más constantes y probables de la región' if lang == 'es' else 'one of the region’s most constant and likely presences'
    elif m >= 2.4:
        base = 'parte del fondo ordinario del viaje' if lang == 'es' else 'part of the ordinary background of travel'
    elif m >= 1.75:
        base = 'un encuentro habitual sin llegar a dominar la jornada' if lang == 'es' else 'a habitual encounter without dominating the day'
    elif m >= 1.4:
        base = 'un encuentro ocasional' if lang == 'es' else 'an occasional encounter'
    elif m >= 0.9:
        base = 'una presencia infrecuente' if lang == 'es' else 'an infrequent presence'
    elif m >= 0.55:
        base = 'una posibilidad rara pero real' if lang == 'es' else 'a rare but real possibility'
    else:
        base = 'una excepción, más propia del asombro o de la mala fortuna que de la rutina' if lang == 'es' else 'an exception, belonging more to wonder or ill luck than to routine'
    active = d['active']
    phases = d['phases']
    daymax = max(phases['morning']['conditional'], phases['afternoon']['conditional'])
    night = phases['night']['conditional']
    if active == 'day':
        rhythm = 'sobre todo de día y mucho menos de noche' if lang == 'es' else 'chiefly by day and much less after dark'
    elif active == 'nocturnal':
        rhythm = 'sobre todo de noche' if lang == 'es' else 'chiefly by night'
    elif night > daymax * 1.5:
        rhythm = 'posible a cualquier hora, pero marcadamente más de noche' if lang == 'es' else 'possible at any hour, but markedly more so at night'
    elif daymax > night * 1.5:
        rhythm = 'posible a cualquier hora, aunque más de día que de noche' if lang == 'es' else 'possible at any hour, though more by day than by night'
    else:
        rhythm = 'posible a cualquier hora' if lang == 'es' else 'possible at any hour'
    return f'{base}, {rhythm}'


def md_paragraphs(txt):
    if not txt:
        return ''
    paras=[]
    for p in str(txt).replace('\r\n','\n').split('\n\n'):
        body=' '.join(line.strip() for line in p.split('\n') if line.strip())
        if body:
            paras.append(body)
    return '\n\n'.join(paras)


def clean_lore(txt):
    if not txt:
        return ''
    kept = []
    for line in str(txt).split('\n'):
        s = line.strip()
        low = s.lower()
        if s.startswith('*') and ('canal:' in low or 'channel:' in low):
            continue
        if low.startswith('**near:**'):
            continue
        kept.append(line)
    return '\n'.join(kept).strip()


def plain_text(value, lang):
    if isinstance(value, dict):
        return value.get(lang) or value.get('en') or value.get('es') or ''
    return value or ''


def clean_lore_en(text):
    if not text:
        return text
    text = text.replace(' Note: Treat Hornet venom as a first level poison. A normal, nonallergic reaction is -25 to all actions for 1-30 hours. There is a 35% chance (01-35) of allergic reaction, a percentage that may be modified by the victim\'s Constitution. In the case of an allergic reaction, an incapacitating fever and respiratory distress will afflict the victim for 1-4 days, and five or more stings may cause death in 1 to 10 hours.',
        ' In severe cases the venom can bring incapacitating fever and respiratory distress, and enough stings may kill.')
    text = text.replace(', enabling the undead remnant to drain 5 Co points per round in the interim', '')
    text = text.replace('Its potent venom (level 8) causes massive internal hemorrhage, causing tremendous (24-60 hits) shock and often (with 26+ RR failure) death.',
        'Its potent venom causes massive internal hemorrhage, tremendous shock and often death.')
    text = text.replace('A 25 gp bounty sits on their heads; Dunlanders buy live ones for fights against Bears or Wolves.',
        'A bounty sits on their heads; Dunlanders buy live ones for fights against bears or wolves.')
    text = text.replace('The (5th lvl) bite is rarely fatal,', 'The bite is rarely fatal,')
    text = text.replace('In some cases (15% chance, modified by Co bonus) the injection may cause the entire limb to turn gangrenous and fall off; otherwise the victim will be incapacitated for 3-6 days with high fever and hallucinations.',
        'In severe cases the injection may cause the entire limb to turn gangrenous; otherwise the victim may be incapacitated for days with high fever and hallucinations.')
    text = text.replace('hard (-20) to spot', 'hard to spot')
    text = text.replace(' Note: Once bitten, a victim will not be attacked again, but they must roll an additional attack to knock the fish loose, with no subtractions for DB, armor etc.',
        ' Once bitten, the victim may have to wrench the fish loose; pike rarely attack a swimmer twice.')
    text = text.replace('a potent (3rd lvl) venom that immobilizes (1-100 rds with RR failure 01-65) or kills (1-10 rds with RR failure 66+)',
        'a potent venom that can immobilize or kill')
    text = text.replace('extremely hard (-30) to detect', 'extremely hard to detect')
    text = text.replace('Victims falling through the lid receive one to three +25 short sword attacks from the strong, knife-like silk tendrils.',
        'Victims falling through the lid are torn by strong, knife-like silk tendrils.')
    text = text.replace('The K i n g Spider', 'The King Spider')
    text = text.replace('biles it', 'bites it')
    text = text.replace('A RR f a i l u r e of 1-50 results in paralysis; a failure of 51+ results in death as the internal organs dissolve.',
        'Its poison brings paralysis; in severe cases death follows as the internal organs dissolve.')
    hummerhorn = "Surely one of Endor's most vicious insects"
    if hummerhorn in text:
        text = text[:text.index(hummerhorn)].rstrip()
    text = text.replace(' +25 bonus to Tracking maneuvers; +15 bonus for Foraging.', '')
    return text


section_key_en = {
    'Nota de diseño — las tres luces': 'Design note — the three lights',
    'Lo que se ve desde el cabo': 'What can be seen from the cape',
    'El peligro': 'The danger',
    'Lo que el viajero va a notar': 'What the traveller will notice',
    'Lo que le van a contar si se para a mirar': 'What they will tell him if he stops to watch',
    'Los de la Guardia del Norte': 'The Northern Guard',
    'Lo que se consigue': 'What can be obtained',
    'Calenlinn': 'Calenlinn',
    'Lo que se consigue de él': 'What can be obtained from him',
    'Lo que el viajero debería comprar': 'What the traveller should buy',
    'Lo que va a notar': 'What he will notice',
    'Lo que hay al lado': 'What lies beside it',
    'Cómo reciben': 'How they receive him',
    'Lo que hay en la otra orilla': 'What is on the other bank',
    'Lo que se siente al cruzar hacia el sur': 'What crossing south feels like',
    'La torre': 'The tower',
    'Lo que hacen': 'What they do',
    'Lo que hace la gente que queda': 'What the remaining people do',
    'Lo que no hay': 'What is absent',
    'Adentro': 'Inside',
    'Lo que pasa si sube': 'What happens if he climbs',
    'Lo que dice la gente': 'What people say',
    'Lo que dicen los elfos de Greenholm': 'What the Elves of Greenholm say',
    'Lo que el viajero va a calcular': 'What the traveller will calculate',
    'Lo que hay enterrado': 'What is buried there',
    'Lo que sí hay': 'What there is',
    'La lengua': 'The language',
    'Lo que la hace útil': 'What makes it useful',
    'Lo que hay cada tanto': 'What appears every so often',
    'Lo que no hay que hacer': 'What not to do',
    'El Comercio Negro': 'The Black Trade',
    'El Maestro de Aduanas': 'The Customs Master',
    'El canal bueno': 'The good channel',
    'El porteo': 'The portage',
    'En abril': 'In April',
    'La forma heredada': 'The inherited form',
    'La otra': 'The other one',
    'La primera': 'The first one',
    'Las dos orillas': 'The two shores',
    'Lo que el viajero debería hacer': 'What the traveller should do',
    'Lo que el viajero va a entender': 'What the traveller will understand',
    'Lo que el viajero va a oír': 'What the traveller will hear',
    'Lo que eso cuenta': 'What that tells',
    'Lo que hacen los jinetes': 'What the riders do',
    'Lo que hay abajo, al pie': 'What is below, at the foot',
    'Lo que hay al fondo': 'What is at the far end',
    'Lo que hay al norte del río': 'What is north of the river',
    'Lo que hay al pie de la colina': 'What is at the foot of the hill',
    'Lo que hay en cada orilla': 'What is on each bank',
    'Lo que hay en el espino': 'What is in the thorn-tree',
    'Lo que hay que decidir': 'What must be decided',
    'Lo que la hace rara': 'What makes it strange',
    'Lo que le van a decir': 'What they will tell him',
    'Lo que le van a ofrecer al viajero': 'What they will offer the traveller',
    'Lo que lo hace valioso': 'What makes it valuable',
    'Lo que no se hace': 'What is not done',
    'Lo que se jura acá': 'What is sworn here',
    'Lo que se oye acá': 'What is heard here',
    'Lo que se siente al pasar entre ellas': 'What passing between them feels like',
    'Lo que se usa esto para': 'What this is used for',
    'Lo que se ve al este': 'What is seen to the east',
    'Lo que se ve desde abajo': 'What is seen from below',
    'Lo que tiene de incómodo': 'What is uncomfortable about it',
    'Lo que todos dicen': 'What everyone says',
    'Lo que viven ahí': 'What live there',
    'Los lobos': 'The wolves',
    'Si funciona': 'If it works',
}

legacy_offer_display = {
    'sa12_silent': {'es': 'la vieja posibilidad del Castillo Silencioso', 'en': 'the old possibility at the Silent Castle'},
    'rh01_mill': {'es': 'las posibilidades viejas del molino', 'en': 'the old possibilities of the mill'},
    'rh04_tower': {'es': 'la vieja posibilidad de la torre ocupada', 'en': 'the old possibility of the occupied tower'},
    'rh09_reciter': {'es': 'la recitación del cuentapalabras', 'en': 'the word-counter’s recitation'},
    'rh10_raid': {'es': 'la escena del robo reglado de ganado', 'en': 'the scene of the regulated cattle raid'},
    'rh16_cattle': {'es': 'la escena del ganado suelto', 'en': 'the scene of the loose cattle'},
    'rhw4_hermit': {'es': 'la hospitalidad del ermitaño del pinar', 'en': 'the hospitality of the hermit of the pinewood'},
    'rh19_fair': {'es': 'la escena de la feria estacional', 'en': 'the scene of the seasonal fair'},
}

biome_name_es = {
    'forest': 'Bosque', 'hills': 'Colinas', 'marsh': 'Ciénaga', 'road': 'Camino', 'trail': 'Senda',
    'mountains_high': 'Alta montaña', 'mountains_med': 'Media montaña', 'mountains_low': 'Montaña baja', 'plain': 'Llanura'
}
biome_name_en = {
    'forest': 'Forest', 'hills': 'Hills', 'marsh': 'Marsh', 'road': 'Road', 'trail': 'Trail',
    'mountains_high': 'High mountains', 'mountains_med': 'Middle mountains', 'mountains_low': 'Low mountains', 'plain': 'Plain'
}


class RegionRenderer:
    def __init__(self, extract_path, cfg):
        self.cfg = cfg
        self.extract = json.load(open(extract_path))
        self.places = {p['id']: p for p in self.extract['places']}
        self.narr_by_id = {r['id']: r for r in self.extract['narration']}
        self.inter_by_place = {}
        for it in self.extract['interactions']:
            self.inter_by_place.setdefault(it.get('places_narration_id'), []).append(it)
        self.reg = self.narr_by_id[f"dep:reg:{cfg['region_id']}"]

    def translation(self, pid, field):
        return (self.cfg.get('place_translations') or {}).get(pid, {}).get(field)

    def local(self, obj, field, lang, pid=None):
        value = obj.get(field)
        if isinstance(value, dict) and value.get(lang):
            return value.get(lang)
        if pid:
            override = self.translation(pid, field if lang == 'en' else f'{field}_es')
            if override and lang == 'en':
                return override
        if isinstance(value, dict):
            return value.get(lang) or value.get('en') or value.get('es') or ''
        return value or ''

    def interaction_text(self, it, lang):
        success = (it.get('outcomes') or {}).get('success') or {}
        txt = success.get('text') or {}
        raw = txt.get(lang)
        override = (interaction_es if lang == 'es' else interaction_en).get(it.get('id'))
        if raw and raw != '—':
            return raw
        if override and override != '—':
            return override
        if raw:
            return raw
        if lang == 'es':
            return interaction_es.get(it.get('id')) or txt.get('en') or txt.get('es') or ''
        return interaction_en.get(it.get('id')) or txt.get('en') or txt.get('es') or ''

    def interaction_lines(self, place_id, lang):
        out = []
        for it in self.inter_by_place.get(place_id, []):
            t = self.interaction_text(it, lang)
            if t and t != '—':
                out.append(f"- `{it.get('id')}` — {t}")
        return '\n'.join(out)

    def localized_secret(self, p, lang, pid):
        secret = p.get('secret')
        if not secret:
            return ''
        if isinstance(secret, dict) and isinstance(secret.get('text'), dict):
            txt = secret['text'].get(lang) or secret['text'].get('en') or secret['text'].get('es') or ''
        elif isinstance(secret, dict):
            txt = secret.get(lang) or ''
            if not txt and lang == 'en':
                txt = self.translation(pid, 'secret') or ''
            if not txt:
                txt = secret.get('en') or secret.get('es') or ''
        else:
            txt = str(secret)
        return md_paragraphs(txt)

    def localized_keeper(self, p, lang, pid):
        facts = p.get('facts') or {}
        keeper = facts.get('keeper')
        if not keeper:
            return ''
        if isinstance(keeper, dict):
            txt = keeper.get(lang) or ''
            if not txt and lang == 'en':
                txt = self.translation(pid, 'keeper') or ''
            if not txt:
                txt = keeper.get('en') or keeper.get('es') or ''
        else:
            txt = str(keeper)
        return txt

    def brief_block(self, brief, lang):
        if not isinstance(brief, dict):
            return ''
        localized = brief.get(lang) or brief.get('en') or brief.get('es') or {}
        if not isinstance(localized, dict):
            return ''
        labels = {
            'es': {
                'es': 'Lo que es', 'voz': 'Voz', 'se_percibe': 'Lo que se percibe',
                'nunca': 'Nunca', 'firma': 'Firma'
            },
            'en': {
                'es': 'What it is', 'voz': 'Voice', 'se_percibe': 'What is perceived',
                'nunca': 'Never', 'firma': 'Signature'
            }
        }[lang]
        parts = []
        for key in ('es', 'voz', 'se_percibe', 'nunca', 'firma'):
            text = localized.get(key)
            if not text:
                continue
            label = labels[key]
            if key == 'firma':
                parts.append(f'**{label}.** *{text}*')
            else:
                parts.append(f'**{label}.** {text}')
        return '\n\n'.join(parts)

    def loc_block(self, loc_id, lang):
        rec = self.narr_by_id.get(loc_id)
        if not rec:
            return ''
        chunks = []
        name = plain_text(rec.get('name'), lang)
        aspect = md_paragraphs(plain_text(rec.get('aspect'), lang))
        lore = md_paragraphs(plain_text(rec.get('lore'), lang))
        brief = self.brief_block(rec.get('brief'), lang)
        if name:
            chunks.append(f'*{name}*')
        if aspect:
            chunks.append(aspect)
        if lore:
            chunks.append(lore)
        if brief:
            label = 'Brief declarado de la location' if lang == 'es' else 'Declared location brief'
            chunks.append(f'*{label}:*\n\n{brief}')
        return '\n\n'.join(chunks)

    def place_block(self, entry, lang):
        ids = entry['ids'] if isinstance(entry, dict) else [entry]
        locs = entry.get('locs', []) if isinstance(entry, dict) else []
        first = self.places[ids[0]] if ids else None
        if isinstance(entry, dict) and entry.get(f'title_{lang}'):
            name = entry[f'title_{lang}']
        elif first:
            name = self.local(first, 'name', lang, ids[0]) or ids[0]
        elif locs:
            name = plain_text(self.narr_by_id.get(locs[0], {}).get('name'), lang) or locs[0]
        else:
            name = 'unknown'
        lines = [f"##### {name}\n`{' · '.join(ids + locs)}`\n"]
        multiple = len(ids) > 1
        for pid in ids:
            p = self.places[pid]
            parts = []
            pres = md_paragraphs(self.local(p, 'presence', lang, pid))
            lore = md_paragraphs(clean_lore(self.local(p, 'lore', lang, pid)))
            if pres:
                parts.append(pres)
            if lore:
                parts.append(lore)
            brief = self.brief_block(p.get('brief'), lang)
            if brief:
                label = 'Brief declarado del lugar' if lang == 'es' else 'Declared place brief'
                parts.append(f'*{label}:*\n\n{brief}')
            keeper = self.localized_keeper(p, lang, pid)
            if keeper:
                label = 'La custodia del lugar' if lang == 'es' else 'The keeping of the place'
                parts.append(f'**{label}.** {keeper}')
            for variant in p.get('variants') or []:
                vtxt = variant.get('text') or {}
                body = vtxt.get(lang) or vtxt.get('en') or vtxt.get('es') or ''
                if body:
                    vlabel = variant.get('label') or {}
                    vid = vlabel.get(lang) or vlabel.get('en') or vlabel.get('es') or variant.get('id') or ('variante' if lang == 'es' else 'variant')
                    if isinstance(vid, list):
                        vid = ', '.join(str(x) for x in vid)
                    label = 'Cuando cambian las condiciones' if lang == 'es' else 'When conditions change'
                    parts.append(f'**{label} `{vid}`.** {body}')
            for s in p.get('sections') or []:
                body = s.get(lang) or s.get('en') or s.get('es') or ''
                if body:
                    key = s.get('key') or ''
                    if lang == 'en':
                        key = section_key_en.get(key, key)
                    parts.append(f'**{key}.** {body}')
            ilines = self.interaction_lines(pid, lang)
            if ilines:
                intro = 'Las posibilidades narrativas cargadas incluyen:' if lang == 'es' else 'The loaded narrative possibilities include:'
                parts.append(f'*{intro}*\n\n{ilines}')
            secret = self.localized_secret(p, lang, pid)
            if secret:
                label = 'Lo secreto' if lang == 'es' else 'The hidden thing'
                parts.append(f'**{label}.**\n\n{secret}')
            use = self.local(p, 'traveller_use', lang, pid)
            if use:
                label = 'Para el viajero' if lang == 'es' else 'For the traveller'
                parts.append(f'*{label}:* {use}')
            body = '\n\n'.join(parts)
            if multiple:
                label = 'Versión' if lang == 'es' else 'Version'
                body = f'**{label} `{pid}`.**\n\n{body}' if body else f'**{label} `{pid}`.**'
            if body:
                lines.append(body)
        for loc in locs:
            lb = self.loc_block(loc, lang)
            if lb:
                label = 'La ficha de location conserva otra versión:' if lang == 'es' else 'The location record preserves another version:'
                lines.append(f'*{label}*\n\n{lb}')
        return '\n\n'.join(lines)

    def phrase(self, txt, lang):
        if lang == 'es':
            return (self.cfg.get('phrase_es') or {}).get(txt, txt)
        return txt

    def rotations_block(self, lang):
        lines = []
        rid = self.cfg['region_id']
        for i, txt in enumerate(self.reg.get('rotation') or [], 1):
            label = 'rotación' if lang == 'es' else 'rotation'
            lines.append(f'**`dep:reg:{rid} · {label} {i}`**\n\n{self.phrase(txt, lang)}')
        return '\n\n'.join(lines)

    def region_variants_block(self, lang):
        lines = []
        rid = self.cfg['region_id']
        for variant in self.reg.get('variants') or []:
            vid = variant.get('id') or 'variant'
            for i, ph in enumerate(variant.get('phrases') or [], 1):
                label = 'frase' if lang == 'es' else 'phrase'
                lines.append(f'**`dep:reg:{rid} · {vid} · {label} {i}`**\n\n{self.phrase(ph, lang)}')
        return '\n\n'.join(lines)

    def biome_block(self, lang):
        lines = []
        biome_ids = [r['id'] for r in self.extract['narration'] if r['id'].startswith('dep:biome')]
        for bid in biome_ids:
            rec = self.narr_by_id[bid]
            subtype = bid.rsplit(':', 1)[-1]
            nm = (biome_name_es if lang == 'es' else biome_name_en).get(subtype, subtype)
            lines.append(f'##### {nm}\n`{bid}`')
            for variant in rec.get('variants') or []:
                vid = variant.get('id') or 'variant'
                for i, ph in enumerate(variant.get('phrases') or [], 1):
                    label = 'frase' if lang == 'es' else 'phrase'
                    lines.append(f'**`{bid} · {vid} · {label} {i}`**\n\n{self.phrase(ph, lang)}')
        return '\n\n'.join(lines)

    def overnight_block(self, lang):
        chunks = []
        for oid in self.cfg.get('overnight_ids', []):
            rec = self.narr_by_id.get(oid)
            if not rec:
                continue
            txt = plain_text(rec.get('presence'), lang)
            if lang == 'es':
                txt = (self.cfg.get('phrase_es') or {}).get(txt, txt)
            typ = plain_text(rec.get('type'), lang)
            title = ((self.cfg.get('overnight_titles') or {}).get(oid) or {}).get(lang) or typ or oid
            chunks.append(f'##### {title}\n`{oid}`\n\n{txt}')
        return '\n\n'.join(chunks)

    def simple_place_ids(self, ids, lang):
        return '\n\n'.join(self.place_block({'ids': [pid]}, lang) for pid in ids)

    def places_section(self, lang):
        chunks = []
        for entry in self.cfg.get('place_entries', []):
            chunks.append(self.place_block(entry, lang))
        return '\n\n'.join(chunks)

    def contact_samples(self, d, lang, name=None):
        interactions = d.get('contact_interactions') or []
        wanted = ((self.cfg.get('contact_interaction_ids') or {}).get(name) or [])
        if wanted:
            rank = {iid: i for i, iid in enumerate(wanted)}
            interactions = sorted((it for it in interactions if it.get('id') in rank), key=lambda it: rank[it.get('id')])
        chosen = []
        seen_contacts = set()
        for it in interactions:
            contact = it.get('entities_narration_id') or it.get('id')
            if contact in seen_contacts:
                continue
            txt = self.interaction_text(it, lang)
            if txt and txt != '—':
                chosen.append((it.get('id'), txt))
                seen_contacts.add(contact)
            if len(chosen) >= 2:
                break
        return chosen

    def encounter_entries(self, lang):
        chunks = []
        groups = self.cfg['groups_es'] if lang == 'es' else self.cfg['groups_en']
        covered = {n for _, names in groups for n in names}
        leftovers = [n for n in self.extract['encounters'] if n not in covered]
        if leftovers:
            groups = groups + ([('Otros encuentros configurados', leftovers)] if lang == 'es' else [('Other configured encounters', leftovers)])
        for group_title, names in groups:
            chunks.append(f'#### {"Grupo narrativo" if lang == "es" else "Narrative grouping"}: {group_title}')
            for name in names:
                d = self.extract['encounters'].get(name)
                if not d:
                    continue
                ent = d.get('entity_narration') or {}
                eid = ent.get('id') or 'ent:?'
                title = entity_es_title.get(name, name) if lang == 'es' else name
                freq = freq_phrase(d, lang)
                if lang == 'es':
                    body = entity_es.get(name) or (ent.get('aspect') or {}).get('en') or ''
                else:
                    aspect = (ent.get('aspect') or {}).get('en') or (d.get('entity_csv') or {}).get('description_summary') or ''
                    lore = (ent.get('lore') or {}).get('en') or (d.get('entity_csv') or {}).get('description') or ''
                    body = aspect
                    if lore and lore != aspect:
                        body += '\n\n*The longer lore record says:*\n\n' + clean_lore_en(lore)
                chunks.append(f'##### {title}\n`{eid}`\n\n*{freq.capitalize()}.*\n\n{body}')
                if name in (self.cfg.get('contact_sample_names') or []):
                    samples = self.contact_samples(d, lang, name)
                    if samples:
                        label = 'Contactos cargados posibles:' if lang == 'es' else 'Possible loaded contacts:'
                        lines = '\n'.join(f'- `{iid}` — {txt}' for iid, txt in samples)
                        chunks.append(f'*{label}*\n\n{lines}')
        return '\n\n'.join(chunks)

    def legacy_block(self, lang):
        rows = []
        notes = self.cfg.get('legacy_notes') or {}
        seen_legacy = set()
        for rec in self.extract.get('legacy_missing_from_current') or []:
            rid = rec['id']
            if rid in seen_legacy:
                continue
            seen_legacy.add(rid)
            note = notes.get(rid, {})
            txt = note.get(lang) or note.get('es') or note.get('en') or ''
            name = plain_text(rec.get('name'), lang) or (legacy_offer_display.get(rid) or {}).get(lang) or rid
            if txt:
                rows.append(f'- `{rid}` — **{name}**. {txt}')
            else:
                rows.append(f'- `{rid}` — **{name}**.')
        if not rows:
            return ''
        title = 'Piezas del material literario que no llegaron al inventario' if lang == 'es' else 'Literary pieces that did not reach the inventory'
        return f'#### {title}\n\n' + '\n'.join(rows)

    def render_language(self, lang):
        cfg = self.cfg
        aspect = cfg[f'aspect_{lang}']
        land_fact = cfg[f'land_fact_{lang}']
        opening = cfg[f'opening_{lang}']
        encounter_intro = cfg[f'encounter_intro_{lang}']
        diagnosis = cfg[f'diagnosis_{lang}']
        ambient_label = 'Aire compartido de la región' if lang == 'es' else 'The shared air of the region'
        ambient_intro = cfg.get(f'ambient_intro_{lang}', '')
        places_label = 'Lugares propios' if lang == 'es' else 'Places of its own'
        variants = self.region_variants_block(lang)
        variants_section = ''
        if variants:
            title = 'Variantes de estación y clima' if lang == 'es' else 'Seasonal and weather variants'
            variants_section = f'#### {title}\n\n{variants}\n\n'
        overnight = self.overnight_block(lang)
        overnight_section = ''
        if overnight:
            title = 'Pasar la noche' if lang == 'es' else 'Spending the night'
            overnight_section = f'#### {title}\n\n{overnight}\n\n'
        regional_brief = self.brief_block(self.reg.get('brief'), lang)
        regional_brief_section = ''
        if regional_brief:
            title = 'Voz y límites declarados de la región' if lang == 'es' else 'Declared voice and limits of the region'
            regional_brief_section = f'#### {title}\n\n{regional_brief}\n\n'
        entry = '\n\n'.join(self.place_block(e if isinstance(e, dict) else {'ids': [e]}, lang) for e in cfg.get('entry_ids', []))
        ambient = '\n\n'.join(self.place_block(e if isinstance(e, dict) else {'ids': [e]}, lang) for e in cfg.get('ambient_ids', []))
        places = self.places_section(lang)
        return f'''### I. {"Apertura editorial" if lang == 'es' else 'Editorial opening'}

{opening}

### II. {"La tierra tal como está escrita" if lang == 'es' else 'The land as written'}

#### {"Aspecto general" if lang == 'es' else 'General aspect'}
`dep:reg:{cfg['region_id']}`

{aspect}

{land_fact}

{regional_brief_section}#### {"Descripciones rotativas" if lang == 'es' else 'Rotating descriptions'}

{self.rotations_block(lang)}

{variants_section}#### {"Terreno y modos de paso" if lang == 'es' else 'Terrain and ways of passage'}

{self.biome_block(lang)}

{overnight_section}#### {"Entrada a la región" if lang == 'es' else 'Entering the region'}

{entry}

### III. {"Lugares y presencias" if lang == 'es' else 'Places and presences'}

#### {ambient_label}

{ambient_intro}

{ambient}

#### {places_label}

{places}

### IV. {"Encuentros y habitantes" if lang == 'es' else 'Encounters and inhabitants'}

{encounter_intro}

{self.encounter_entries(lang)}

### V. {"Diagnóstico editorial" if lang == 'es' else 'Editorial diagnosis'}

{diagnosis}

{self.legacy_block(lang)}
'''

    def render(self):
        cfg = self.cfg
        absorbed = f" · absorbió: {cfg['absorbed']}" if cfg.get('absorbed') else ''
        return f'''# {cfg['title_es']} — Perfil narrativo regional
`region: {cfg['region_id']} · depiction: dep:reg:{cfg['region_id']}{absorbed}`

> **Nota de lectura.** Este documento junta en una sola lectura la interpretación editorial, el inventario narrativo cargado en seeds/DB y el diagnóstico crítico. Los IDs se muestran porque son la costura de trazabilidad; no se muestran JSON ni etiquetas mecánicas. Cuando un registro existe sólo en inglés, la versión española es una traducción editorial y el original literal aparece en la mitad inglesa; cuando un registro nuevo existe sólo en castellano, la versión inglesa es la traducción editorial inversa. Las probabilidades de encuentro se expresan sólo en lenguaje relativo y horario, sin números. Los fragmentos de estadísticas puras heredados pueden suavizarse en la versión inglesa; cuando el lenguaje mecánico persiste o revela un problema mayor, queda diagnosticado.
>
> **Reading note.** This document joins in one reading the editorial interpretation, the narrative inventory loaded in seeds/DB, and the critical diagnosis. IDs are shown because they are the traceability seam; no JSON or mechanical tags are shown. When a record exists only in English, the Spanish version is an editorial translation and the literal original appears in the English half; when a newer record exists only in Spanish, the English version is the reverse editorial translation. Encounter probabilities are expressed only in relative and time-of-day language, without numbers. Inherited raw stat fragments may be lightly smoothed in the English version; where mechanical language persists or reveals a larger problem, it is diagnosed.

## Español

{self.render_language('es')}

## English

{self.render_language('en')}
'''


def write_region(extract_path, cfg):
    from pathlib import Path as _P
    if not _P(str(extract_path)).exists():
        fallback = _P(__file__).parent / 'extracts' / _P(str(extract_path)).name
        if fallback.exists():
            extract_path = str(fallback)
    renderer = RegionRenderer(extract_path, cfg)
    doc = renderer.render()
    out = ROOT / 'docs/perfiles-regiones' / cfg.get('output_relpath', f"{cfg['slug']}.md")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc)
    print(out)
    print('lines', len(doc.splitlines()), 'chars', len(doc))
    return doc
