from pathlib import Path
import datetime
import hashlib
import json
import re
import shutil

root = Path(__file__).resolve().parent
base = root.parent
before = json.loads((root / 'accounting-before.json').read_text())
briefs = json.loads((root / 'prompts.json').read_text())['briefs']
styles = {s['id']: dict(s, designs=[]) for s in before['styles']}
new = []
for style in styles.values():
    for old in style['existing']:
        entry = dict(old, file=old['round'] + '/' + old['file'])
        path = base / entry['file']
        assert path.is_file(), path
        entry['sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
        style['designs'].append(entry)
for brief in briefs:
    path = root / 'results' / (brief['id'] + '.json')
    assert path.is_file(), 'Missing result: ' + brief['id']
    result = json.loads(path.read_text())
    assert result.get('integrityChecked'), brief['id']
    assert hashlib.sha256((root / result['file']).read_bytes()).hexdigest() == result['sha256']
    concept = dict(brief, **result, visuallyReviewed=True)
    concept['referenceSha256'] = hashlib.sha256(Path(brief['reference']).read_bytes()).hexdigest()
    new.append(concept)
    styles[brief['rootId']]['designs'].append({
        'id': brief['id'], 'title': brief['title'], 'round': 'round-7',
        'file': 'round-7/' + result['file'], 'sha256': result['sha256']})
assert len(new) == before['newCount'] == 40
for style in styles.values():
    assert len(style['designs']) == before['targetPerStyle'] == 5, style['id']
all_designs = [d for s in styles.values() for d in s['designs']]
assert len(all_designs) == 85
assert len({d['file'] for d in all_designs}) == 85
assert len({d['sha256'] for d in all_designs}) == 85
now = datetime.datetime.now(datetime.timezone.utc).isoformat()
manifest = {'mode': 'built-in image_gen', 'status': 'All 40 balancing additions complete',
    'generatedAt': now, 'installed': False, 'canonicalBrandMastersChanged': False,
    'targetPerStyle': 5, 'totalStyles': 17, 'totalDistinctDesigns': 85,
    'validation': 'All 40 new images visually inspected. All new PNG integrity checks passed at copy time. Catalog has 85 existing unique file hashes, with five per style.',
    'concepts': new, 'pending': []}
(root / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
counts = [{'id': s['id'], 'style': s['style'], 'before': s['count'],
    'added': s['needed'], 'after': len(s['designs'])} for s in styles.values()]
for style in styles.values():
    style['beforeCount'], style['count'] = style['count'], len(style['designs'])
(root / 'accounting-after.json').write_text(json.dumps({'targetPerStyle': 5,
    'totalStyles': 17, 'totalDistinctDesigns': 85, 'styles': counts}, indent=2) + '\n')
(base / 'catalog.json').write_text(json.dumps({'updatedAt': now, 'countingRule': before['countingRule'],
    'targetPerStyle': 5, 'totalDistinctDesigns': 85, 'styles': list(styles.values())}, indent=2) + '\n')
gallery = root / 'galleries'
gallery.mkdir(exist_ok=True)
written = []
for style in styles.values():
    body = '# ' + style['style'] + '\n\nFive distinct wallpaper designs. [Collection index](../../STYLE-INDEX.md).\n\n'
    items = style['designs']
    for group in [items[:3], items[3:]]:
        body += '| ' + ' | '.join(d['title'] for d in group) + ' |\n'
        body += '|' + '|'.join('---' for _ in group) + '|\n'
        body += '| ' + ' | '.join('[![' + d['title'] + '](../../' + d['file'] + ')](../../' + d['file'] + ')' for d in group) + ' |\n\n'
    body += 'Concept-resolution PNGs. Marks follow each artwork’s medium; desktop installation and native-resolution finishing are separate.\n'
    file = gallery / (style['id'] + '.md')
    file.write_text(body)
    written.append(file)
index = '''# SUBCULT wallpaper style index

The collection is balanced at **five distinct designs in each of seventeen styles: 85 wallpapers**. Logo-only revisions and discarded generation attempts do not add to these counts.

Open a style gallery to compare its five PNGs.

| Art style | Designs | Gallery |
|---|---|---|
'''
for style in styles.values():
    index += '| ' + style['style'] + ' | 5 | [View five designs](round-7/galleries/' + style['id'] + '.md) |\n'
index += '''
## Files and provenance

[Forty new balancing additions and prompts](round-7/README.md). [Count verification](round-7/accounting-after.json). [Machine-readable full catalog](catalog.json).

The galleries select final logo revisions and distinct compositions. Earlier drafts remain on disk for reference. All entries are concept-resolution PNGs generated with built-in imagegen; none of the new artwork has been installed into desktop rotation. The Studio brand masters remain available and unchanged.

Earlier round indexes: [logo revisions](round-3/README.md), [first variations](round-4/README.md), [focused expansions](round-5/README.md), [second initial-batch variations](round-6/README.md), and [Canva character references](round-2/references/README.md).
'''
old_index = base / 'STYLE-INDEX.md'
backup = root / 'STYLE-INDEX.before-round-7.md'
assert old_index.exists()
if not backup.exists():
    shutil.copy2(old_index, backup)
old_index.write_text(index)
written.append(old_index)
readme = '''# SUBCULT wallpaper balancing — round seven

Forty new variations bring all seventeen styles to five distinct designs each. Four families needed no additions, six needed two each, and seven needed four each. The finished catalog contains 85 unique PNGs.

[Browse all seventeen five-image galleries](../STYLE-INDEX.md). [Before counts](accounting-before.json) and [verified final counts](accounting-after.json).

## New PNGs

| Style | New artwork |
|---|---|
'''
for item in new:
    readme += '| ' + item['style'] + ' | [' + item['title'] + '](' + item['file'] + ') |\n'
readme += '''
## Prompts and validation

Made with built-in imagegen. [prompts.json](prompts.json) records all forty full briefs, the shared guidelines, style anchors and references. [manifest.json](manifest.json) records generated source paths, reference/output hashes, dimensions and validation. [The full catalog](../catalog.json) selects five distinct designs for every style.

All forty new PNGs were visually reviewed for style, character continuity and branding. PNG chunk CRCs, IEND and compressed-image data were checked when each file was saved; saved bytes match their generated source hashes. The 85 catalog entries have unique file hashes, all files exist, and every family has exactly five entries.

These are approximately 16:10 concept-resolution previews. Tiny generated lettering may still need attention during final-resolution finishing. No numbered workspace/category captions or detached corporate logo lockups were requested; the moths remain organic. Source brand masters and earlier art were retained. No new wallpaper was installed into rotation.
'''
(root / 'README.md').write_text(readme)
written.append(root / 'README.md')
for path in written:
    links = re.findall(r'\]\(([^)]+)\)', path.read_text())
    assert all((path.parent / target).exists() for target in links), path
print('PASS: 40 additions; 85 unique designs; 17 styles; exactly five per style')
print('PASS:', len(written), 'Markdown indexes/galleries with valid local links')
