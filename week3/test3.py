import json,sys,urllib.request as req,urllib.error,datetime,os,ssl,base64
from pathlib import Path
base=sys.argv[1].rstrip('/') if len(sys.argv)>1 else 'http://127.0.0.1:8000'
data=json.loads(Path('data.json').read_text(encoding='utf8'))
password=os.environ['VIEWER_PASSWORD']
context=ssl.create_default_context(cafile=os.environ.get('FHIR_CA_FILE')) if base.startswith('https:') else None
def fetch(path,expected=200,auth=True,wrong=False):
    headers={'Authorization':'Basic '+base64.b64encode(('viewer874:'+('wrong' if wrong else password)).encode()).decode()} if auth else {}
    try:r=req.urlopen(req.Request(base+path,headers=headers),timeout=40,context=context)
    except urllib.error.HTTPError as e:r=e
    with r:
        assert r.status==expected,(path,r.status,expected)
        assert r.headers['Cache-Control']=='no-store'
        return r.read().decode() if path=='/' and expected==200 else json.load(r)
def rows(path):return [e['resource'] for e in fetch('/fhir/'+path).get('entry',[])]
print(datetime.datetime.now(datetime.timezone.utc).isoformat(),base)
backend=fetch('/health',auth=False)['backend']
print('PASS unauthenticated health',backend)
if len(sys.argv)>1:
    assert backend=='HAPI'
    m=fetch('/fhir/metadata')
    assert m['resourceType']=='CapabilityStatement' and m['fhirVersion'].startswith('4.0')
    print('PASS FHIR',m['fhirVersion'],m.get('software'))
for path in ('/','/fhir/Patient','/fhir/metadata'):
    fetch(path,401,auth=False);fetch(path,401,wrong=True)
print('PASS 6 unauthorized requests HTTP 401')
assert 'FHIR 874' in fetch('/')
print('PASS authenticated web')
patients=rows('Patient')
assert {p['id'] for p in patients}=={p['id'] for p in data if p['resourceType']=='Patient'}
print('PASS Patient',len(patients))
for p in patients:
    name=p['name'][0]['given'][0]
    assert [x['id'] for x in rows('Patient?name='+name)]==[p['id']]
    ref='Patient/'+p['id']
    visits=rows('Encounter?patient='+ref)
    expected={x['id'] for x in data if x.get('subject',{}).get('reference')==ref}
    assert {x['id'] for x in visits}==expected and len(visits)==len(expected)
    assert all(x['subject']['reference']==ref for x in visits)
    print('PASS',name,len(visits),'linked encounters')
assert not rows('Patient?name=ZzzNoMatch874')
assert not rows('Encounter?patient=Patient/zzzmissing874')
print('PASS empty Patient and Encounter')
for path in ['/fhir/Encounter','/fhir/Encounter?patient=bad','/fhir/Patient?_include=all']:
    fetch(path,400)
    print('PASS 400',path)
