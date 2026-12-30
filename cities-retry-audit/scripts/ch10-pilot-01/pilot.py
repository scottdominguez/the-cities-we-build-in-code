from pathlib import Path
import hashlib,json,sys,asyncio
from capture import run,F
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D/'baseline'))
import lab
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
uri='city://chapters/10/briefing/1'
def digest(b):return hashlib.sha256(b).hexdigest()
def sources():
    out=[]
    for n,title,kind in [(1,'A retry has to keep the same promise','principle'),(10,'Four results, four decisions','exercise')]:
        path=D.parent/f'Chapter-{n:02}-v22.md'
        t=path.read_text(encoding='utf8').split('### '+title+'\n')[1].split('\n### ')[0].strip()
        if not t:raise ValueError('Empty source')
        out.append(dict(id=f'chapter-{n}',section=title,role=kind,url=lab.SOURCE.split('#')[0]+f'#chapter-{n}',sha256=digest(t.encode())))
    return out
def pins():
    return {f:digest((D/f).read_bytes()) for f in ['baseline/policy.rego','baseline/lab.py','fixtures.json','capture.py','human.md']}
def read():
    m=json.loads((D/'manifest.json').read_text())
    if m['sources']!=sources() or m['pins']!=pins():raise ValueError('Stale or missing evidence')
    return m
@lab.app.resource(uri)
def discovery()->str:return json.dumps(read())
@lab.app.tool()
def briefing(version:int,environment:str,synthetic:bool)->str:
    if not lab.policy(sys.argv[2],sys.argv[3],version,environment,synthetic):
        return 'DENIED'
    read()
    return json.dumps(run())
async def client():
    for role in ['reader','tester']:
        server=StdioServerParameters(command=sys.executable,args=['-B',str(D/'pilot.py'),'serve',sys.argv[1],role])
        async with stdio_client(server) as (r,w),ClientSession(r,w) as c:
            await c.initialize()
            assert json.loads((await c.read_resource(uri)).contents[0].text)==read()
            for v in (1,2):
                assert json.loads((await c.read_resource(lab.SKILL+str(v))).contents[0].text)['version']==v
            for v,env,syn in ([(2,'sandbox',True)] if role=='reader' else [(1,'sandbox',True),(2,'production',True),(2,'sandbox',False),(2,'sandbox',True)]):
                resp=await c.call_tool('briefing',dict(version=v,environment=env,synthetic=syn))
                assert not resp.isError
                raw=resp.content[0].text
                permitted=(role,v,env,syn)==('tester',2,'sandbox',True)
                assert (raw!='DENIED')==permitted
                print(role,v,env,syn,'ran' if permitted else 'denied')
                if permitted:
                    rows=json.loads(raw)
                    (D/'captures.json').write_text(json.dumps(rows,indent=2))
                    print(F['id'],sum(x['miss'] for x in rows[:8]),'misses in 8',len(rows)*2,'requests')
                    for x in rows[8:]:print(x['case'],x['verdict'])
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    if sys.argv[1]=='serve':lab.app.run(transport='stdio')
    else:asyncio.run(client())
