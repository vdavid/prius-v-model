"""
Puts fittings_plan.py into the parts list and into why/: every part that isn't there yet. What's there stays as it is, so later edits are safe.

    python3 assemblies/outside-fittings/write.py
"""
import json
import os
import subprocess

from fittings_plan import PARTS

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')
LISTS = {name: json.load(open(f'{ROOT}/parts/{name}.json', encoding='utf8')) for name in ('body', 'doors')}
if not any(a['id'] == 'front-end' for a in LISTS['body']['assemblies']):
    LISTS['body']['assemblies'].insert(3, {'id': 'front-end', 'name': 'Front end', 'catalog_sections': ['5304'], 'status': 'modeled', 'parts': []})
for one in LISTS['body']['assemblies']:
    if one['id'] == 'body-shell' and '5304' in one['catalog_sections']:
        one['catalog_sections'].remove('5304')


def nodes(name, sides):
    return [name] if sides == 1 else [f'{name}-left', f'{name}-right'] if sides == 2 else [f'{name}-{k}' for k in range(1, int(sides) + 1)]


lines = {'body': [], 'doors': []}
for name, title, kind, assembly, groups, number, many, sides, why in PARTS:
    where, home = next((w, a) for w, l in LISTS.items() for a in l['assemblies'] if a['id'] == assembly)
    lines[where].append(f'- `{name}`: {why}. (likely)')
    if any(p['id'] == name for p in home['parts']):
        continue
    counted = many != 2 or sides != 2
    home['parts'].append({
        'id': name, 'name': title, 'kind': kind, 'parent': assembly,
        'quantity': {'value': many, 'source': 'catalog-drawings', 'why': 'As the drawing has it' if sides in (1, 2) else 'By eye: the drawing doesn’t say how many'},
        'applies': {'value': 'yes', 'source': 'catalog', 'why': 'The catalog fits it to this version, for the time this car was built'},
        'part_number': {'value': number, 'source': 'catalog'}, 'catalog_groups': groups,
        'nodes': nodes(name, sides), 'place': {'basis': 'room'}, 'accuracy': 'rough',
        'missing': ['A photo of this number: its shape is the catalog’s drawing, by eye', 'Its place: beside what the drawing has it on, where there’s room'],
    })
for name, data in LISTS.items():
    path = f'parts/{name}.json'
    with open(f'{ROOT}/{path}', 'w', encoding='utf8') as file:
        json.dump(data, file, ensure_ascii=False, indent=1)
    subprocess.run(['go', 'run', './cmd/parts', 'fmt', path], cwd=ROOT, check=True)
# The page is written by hand since: only what it doesn't have yet goes in, after its assembly's last line there.
page = f'{ROOT}/why/body/outside-fittings.md'
with open(page, encoding='utf8') as file:
    text = file.read()
for all_ in lines.values():
    last = None
    for line in all_:
        start = line.split(':')[0]
        if start not in text and last:
            at = text.index('\n- ', text.index(last)) if '\n- ' in text[text.index(last) :] else len(text.rstrip())
            text = text[:at] + '\n' + line + text[at:]
        last = start
with open(page, 'w', encoding='utf8') as file:
    file.write(text)
