import json,sys,pathlib
data=[]
for path in sorted(pathlib.Path(sys.argv[1]).glob('*.json')):
    items=[x['resource'] for x in json.loads(path.read_text(encoding='utf8'))['entry']]
    if items[0]['resourceType']!='Patient':continue
    for r in [items[0]]+[x for x in items if x['resourceType']=='Encounter'][-3:]:
        row={k:r[k] for k in 'resourceType id name birthDate gender status class type period'.split() if k in r}
        if r!=items[0]:row['subject']={'reference':'Patient/'+items[0]['id']}
        data.append(row)
assert len(data)>0
pathlib.Path('data.json').write_text(json.dumps(data,indent=2),encoding='utf8')
