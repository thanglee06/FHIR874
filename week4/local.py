"""Local regression only, never reads AWS credentials."""
import json,os,subprocess,sys,time,secrets,socket
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
root=Path(__file__).resolve().parents[1]
src=root/'week3'
data=json.loads((src/'data.json').read_text('utf8'))
assert len(set((x['resourceType'],x['id']) for x in data))==len(data)==28
pats={'Patient/'+x['id'] for x in data if x['resourceType']=='Patient'}
assert len(pats)==7 and Counter(x['subject']['reference'] for x in data if x['resourceType']=='Encounter')=={p:3 for p in pats}
env=dict(os.environ,VIEWER_PASSWORD=secrets.token_urlsafe(20),PYTHONUTF8='1')
env.pop('FHIR_URL',None)
env.pop('PYTHONOPTIMIZE',None)
print('LOCAL ONLY',datetime.now(timezone.utc).isoformat(),flush=True)
with socket.socket() as s:s.bind(('127.0.0.1',8000))
import tempfile
stream=tempfile.TemporaryFile(mode='w+',encoding='utf8')
proc=subprocess.Popen([sys.executable,'viewer.py'],cwd=src,env=env,stdout=stream,text=True)
try:
    for i in range(40):
        with socket.socket() as s:
            if not s.connect_ex(('127.0.0.1',8000)):break
        time.sleep(.1)
    assert proc.poll() is None
    subprocess.run([sys.executable,'test3.py'],cwd=src,env=env,check=True,timeout=60)
finally:
    proc.terminate()
    proc.wait(timeout=5)
    stream.seek(0)
    logs=stream.read()
    stream.close()
events=[json.loads(x) for x in logs.splitlines() if x.startswith('{')]
counts=Counter(x['status'] for x in events)
assert counts[401]==6 and counts[400]==3 and counts[200]==19,counts
assert len({x['request_id'] for x in events})==len(events)==28
assert env['VIEWER_PASSWORD'] not in logs and 'Authorization' not in logs
print('PASS 7 patients / 21 encounters. Unique audit IDs:',len(events),dict(counts))

