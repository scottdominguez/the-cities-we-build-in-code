"""Generated book fixtures only. No configurable endpoint or user payload."""
import json,re,http.client,threading
from pathlib import Path
from http.server import HTTPServer,BaseHTTPRequestHandler
F=json.loads(Path(__file__).with_name('fixtures.json').read_text())
expected=b'{"service_id":"AI-07","duration_min":13}'
def encode(o):return json.dumps(o,separators=(',',':')).encode()
def verdict(rows):
    if any(r and r['body'].encode()!=expected for r in rows):return 'FAIL'
    if len(rows)!=2 or not all(rows) or [r['attempt'] for r in rows]!=[1,2]:return 'UNKNOWN'
    if [r['status'] for r in rows]!=[503,200]:return 'CONTROL FAILED'
    return 'PASS'

def run():
    evidence=[]
    class Sink(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_POST(self):
            b=self.rfile.read(int(self.headers['Content-Length']))
            status=503 if not rows or case=='blocked' else 200
            rows.append(dict(attempt=len(rows)+1,path=self.path,body=b.decode(),status=status,
                             headers=dict(self.headers),hex=b.hex()))
            self.send_response(status)
            self.end_headers()
    samples=[(i,j,t.replace('@',n),n) for i,t in enumerate(F['templates']) for j,n in enumerate(F['names'])]
    samples.append((4,0,F['clean'],''))
    with HTTPServer(('127.0.0.1',0),Sink) as server:
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            for case in F['cases']:
                for i,j,report,name in samples:
                    if case!='approved' and (i,j)!=(1,0):continue
                    rows=[]
                    naive=re.sub(r'^Owner: .*$','',report,flags=re.M)
                    missed=bool(name and name in naive)
                    record={**F,'report':report}
                    for attempt in (1,2):
                        payload={k:record[k] for k in ('service_id','duration_min')}
                        if case=='copy' and attempt==1:payload['report']=naive
                        c=http.client.HTTPConnection(*server.server_address,timeout=3)
                        c.request('POST','/brief',encode(payload),{'Content-Type':'application/json'})
                        reply=c.getresponse()
                        reply.read()
                        c.close()
                        if reply.status!=503:break
                    observed=[None,rows[1]] if case=='gap' else rows
                    evidence.append(dict(case=case,location=['owner','log','path','note','clean'][i],
                        variant=j,miss=missed,captured=rows,missing=[1] if case=='gap' else [],verdict=verdict(observed)))
        finally:
            server.shutdown()
            thread.join()
    assert len(evidence)==12 and [r['verdict'] for r in evidence]==['PASS']*9+['FAIL','UNKNOWN','CONTROL FAILED']
    assert [r['miss'] for r in evidence[:9]]==[False]*2+[True]*6+[False]
    for r in evidence:
        assert len(r['captured'])==2
        for a in r['captured']:
            assert a['path']=='/brief' and a['headers']==evidence[0]['captured'][0]['headers'] | {'Content-Length':str(len(a['body'].encode()))}
            if r['case']=='copy' and a['attempt']==1:
                assert F['names'][0] in a['body'] and a['status']==503
            else:assert bytes.fromhex(a['hex'])==expected
    for i in range(0,8,2):
        assert evidence[i]['captured']==evidence[i+1]['captured']
    for bad in [[],[None,None],[rows[0]],[rows[0],rows[0]],[None,rows[1]]]:assert verdict(bad)=='UNKNOWN'
    return evidence
