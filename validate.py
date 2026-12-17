import json,pathlib
root=pathlib.Path(__file__).resolve().parent
m=json.loads((root/'asset-inventory.json').read_text())
d=json.loads((root/'duplicate-groups.json').read_text())
a=m['images']
assert len(m['sources'])==7 and all(not s['treeTruncated'] for s in m['sources'])
assert len(a)==248 and len({x['sha'] for x in a})==190
assert sum(len(x['files'])-1 for x in d)==58
assert sum(x['bytes'] for x in a)==m['totals']['bytes']
assert len({(x['repo'],x['path']) for x in a})==len(a)
assert all(len(x['sha'])==40 and x['review']=='pending' for x in a)
assert sum(r['imageFiles'] for r in m['sources'])==len(a)
print('PASS: 7 repositories / 248 files / 190 unique / 58 duplicate copies')
