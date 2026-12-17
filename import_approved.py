import argparse, hashlib, json, pathlib, shutil
p=argparse.ArgumentParser()
p.add_argument('--sources',required=True,type=pathlib.Path)
p.add_argument('--approved',required=True,type=pathlib.Path)
p.add_argument('--destination',required=True,type=pathlib.Path)
args=p.parse_args()
root=pathlib.Path(__file__).resolve().parent
m=json.loads((root/'asset-inventory.json').read_text())
approved=json.loads(args.approved.read_text())
if not isinstance(approved,list) or any(not isinstance(x,str) for x in approved):
    raise SystemExit('Expected a list of reviewed and approved Git blob hashes')
approved=set(approved)
known={x['sha'] for x in m['images']}
if approved-known: raise SystemExit('Unknown approved hashes in list')
if not approved: raise SystemExit('No approved assets. Review and approve files first.')
groups={}
for x in m['images']:
    if x['sha'] in approved: groups.setdefault(x['sha'],[]).append(x)
checked={}
for sha, items in groups.items():
    selected=None
    for x in items:
        repo=(args.sources/x['repo']).resolve()
        src=(repo/x['path']).resolve()
        if not src.is_relative_to(repo) or not src.is_file(): continue
        b=src.read_bytes()
        digest=hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()
        if digest==sha and len(b)==x['bytes']:
            selected=(src,x)
            break
    if selected is None: raise SystemExit('Missing or changed approved source: '+sha)
    checked[sha]=selected
args.destination.mkdir(parents=True,exist_ok=True)
records=[]
for sha,(src,x) in checked.items():
    filename=sha+src.suffix.lower()
    dest=args.destination/filename
    if dest.exists() and dest.read_bytes()!=src.read_bytes(): raise SystemExit('Existing destination differs: '+filename)
    if not dest.exists(): shutil.copyfile(src,dest)
    records.append({'file':filename,'sha':sha,'sources':groups[sha]})
(args.destination/'asset-map.json').write_text(json.dumps(records,indent=2)+'\n')
print(f'Imported {len(records)} approved unique assets.')
