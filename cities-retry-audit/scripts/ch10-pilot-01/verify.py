"""Read back receiver evidence independently of the sender."""
import json,unittest.mock as mock
import pilot as p
def check():
    m=p.read()
    for refs in [[],m['sources'][:1],list(reversed(m['sources']))]:
        with mock.patch.object(p,'sources',return_value=refs):
            try:p.read()
            except ValueError:continue
            raise AssertionError('missing source accepted')
    rows=json.loads((p.D/'captures.json').read_text())
    assert len(rows)==12
    assert [(x['case'],x['verdict']) for x in rows[8:]]==[(x['case'],x['verdict']) for x in json.loads((p.D/'baseline/results.json').read_text())['results']]
    approved=b'{"service_id":"AI-07","duration_min":13}'
    bad=[]
    for x in rows:
        a,b=x['captured']
        assert (a['status'],b['status'])==(503,503 if x['case']=='blocked' else 200)
        for item in (a,b):
            body=bytes.fromhex(item['hex'])
            assert body.decode()==item['body'] and len(body)==int(item['headers']['Content-Length'])
            if body!=approved:bad.append((x['case'],item['attempt']))
    assert bad==[('copy',1)] and rows[10]['missing']==[1]
    assert all(rows[n]['captured']==rows[n+1]['captured'] for n in range(0,8,2))
    print('24 receipts, 23 exact projections, one intentional failure. Pairs, controls and source rejection verified.')
if __name__=='__main__':check()
