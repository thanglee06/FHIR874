import os,json,time,threading,base64,hmac,uuid,urllib.request as req,urllib.parse as url,re
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
remote=os.getenv('FHIR_URL')
password=os.getenv('VIEWER_PASSWORD')
if not password: raise RuntimeError('VIEWER_PASSWORD required')
username='viewer874'
records=json.loads(Path('data.json').read_text())
ready=False
def call(path,row=None):
    r=req.Request(remote+'/'+path,data=json.dumps(row).encode() if row else None,method='PUT' if row else 'GET',headers={'Accept':'application/fhir+json','Content-Type':'application/fhir+json'})
    with req.urlopen(r,timeout=25) as f:return json.loads(f.read() or b'{}')
def init():
    global ready
    while True:
        try:
            if remote:
                assert call('metadata')['fhirVersion'].startswith('4.0')
                for row in records:call(row['resourceType']+'/'+row['id'],row)
            ready=True
            print('READY',len(records),flush=True)
            return
        except Exception as e:
            print(str(e)[:120],flush=True)
            time.sleep(12)
def search(kind,args):
    if remote:return call(kind+'?'+url.urlencode(dict(args,_count=30)))
    hits=[x for x in records if x['resourceType']==kind]
    if kind=='Patient':
        q=args.get('name','').lower()
        hits=[x for x in hits if any(s.lower().startswith(q) for n in x['name'] for s in n.get('given',[])+[n.get('family','')])]
    else:hits=[x for x in hits if x['subject']['reference']==args['patient']]
    return dict(resourceType='Bundle',type='searchset',total=len(hits),entry=[dict(resource=x) for x in hits])
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def do_GET(self):
        u=url.urlsplit(self.path)
        start=time.monotonic()
        actor='anonymous'
        route=u.path if u.path in ('/','/health','/fhir/Patient','/fhir/Encounter','/fhir/metadata') else 'other'
        expected='Basic '+base64.b64encode((username+':'+password).encode()).decode()
        authenticated=hmac.compare_digest(self.headers.get('Authorization','').encode(),expected.encode())
        if authenticated: actor=username
        challenge=False
        if u.path!='/health' and remote and self.headers.get('X-Forwarded-Proto')!='https':
            code,body=403,{'error':'HTTPS required'}
        elif u.path!='/health' and not authenticated:
            code,body=401,{'error':'Authentication required'}
            challenge=True
        else:
            code,body,mime=self.handle_request(u)
            return self.respond(code,body,mime,actor,route,start,False)
        self.respond(code,body,'application/json',actor,route,start,challenge)
    def handle_request(self,u):
        q=dict(url.parse_qsl(u.query))
        code=200
        mime='application/fhir+json'
        if not ready:code,body=503,{'status':'loading'}
        elif u.path=='/':
            mime='text/html'
            body=Path('index.html').read_text(encoding='utf8').replace('MODE','HAPI FHIR R4' if remote else 'Bản cục bộ · JSON')
        elif u.path=='/health':
            mime='application/json'
            body={'ready':True,'backend':'HAPI' if remote else 'local'}
        else:
            try:
                if u.path=='/fhir/Patient' and set(q)<={'name'} and len(q.get('name',''))<=80:body=search('Patient',q)
                elif u.path=='/fhir/Encounter' and set(q)=={'patient'} and re.fullmatch('Patient/[A-Za-z0-9.-]{1,64}',q['patient']):body=search('Encounter',q)
                elif u.path=='/fhir/metadata' and remote:body=call('metadata')
                else:code,body=400,{'error':'Invalid search'}
            except Exception:code,body=502,{'error':'Backend unavailable'}
        return code,body,mime
    def respond(self,code,body,mime,actor,route,start,challenge):
        b=(body if isinstance(body,str) else json.dumps(body)).encode()
        print(json.dumps({'type':'audit','time':time.strftime('%FT%TZ',time.gmtime()),'request_id':uuid.uuid4().hex,'actor':actor,'action':'GET','route':route,'status':code,'duration_ms':round((time.monotonic()-start)*1000,2)}),flush=True)
        self.send_response(code)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Content-Length',str(len(b)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        if remote: self.send_header('Strict-Transport-Security','max-age=86400')
        if challenge: self.send_header('WWW-Authenticate','Basic realm="FHIR874", charset="UTF-8"')
        self.end_headers()
        self.wfile.write(b)
if __name__=='__main__':
    threading.Thread(target=init,daemon=True).start()
    ThreadingHTTPServer(('0.0.0.0' if remote else '127.0.0.1',8000),Handler).serve_forever()
