import json,sys,urllib.request as req,urllib.error,datetime
from pathlib import Path
base=sys.argv[1].rstrip('/') if len(sys.argv)>1 else 'http://127.0.0.1:8000'
data=json.loads(Path('data.json').read_text())
def fetch(path,expected=200):
    try:r=req.urlopen(base+path,timeout=40)
    except urllib.error.HTTPError as e:r=e
    with r:
        assert r.status==expected,(path,r.status)
        return json.load(r) if path!='/' else r.read().decode()
def rows(path):return [e['resource'] for e in fetch('/fhir/'+path).get('entry',[])]
print(datetime.datetime.now(datetime.timezone.utc).isoformat(),base)
remote=fetch('/health')['backend']=='HAPI'
if len(sys.argv)>1:assert remote
print('PASS health', 'HAPI' if remote else 'local')
if remote:
    m=fetch('/fhir/metadata')
    assert m['resourceType']=='CapabilityStatement' and m['fhirVersion'].startswith('4.0')
    print('PASS FHIR',m['fhirVersion'],m.get('software'))
assert 'Tra cứu hồ sơ' in fetch('/')
print('PASS web HTML')
patients=rows('Patient')
assert {p['id'] for p in patients}=={p['id'] for p in data if p['resourceType']=='Patient'}
print('PASS Patient',len(patients))
for p in patients:
    name=p['name'][0]['given'][0]
    assert [x['id'] for x in rows('Patient?name='+name)]==[p['id']]
    ref='Patient/'+p['id']
    visits=rows('Encounter?patient='+ref)
    assert len(visits)==3 and all(x['subject']['reference']==ref for x in visits)
    assert {x['id'] for x in visits}=={x['id'] for x in data if x.get('subject',{}).get('reference')==ref}
    print('PASS',name,ref,len(visits),'matched Encounters')
assert not rows('Patient?name=ZzzNoMatch874')
assert not rows('Encounter?patient=Patient/zzzmissing874')
print('PASS empty Patient and Encounter results')
for path in ['/fhir/Encounter','/fhir/Encounter?patient=bad','/fhir/Patient?_include=all']:
    fetch(path,400)
    print('PASS 400',path)
