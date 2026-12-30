"""Two local MCP sessions. No model, production connector, customer data or network."""
import asyncio,json,subprocess,sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.server.fastmcp import FastMCP

HERE=Path(__file__).resolve().parent
SKILL='city://skills/fallback/'
SOURCE='https://www.virtualitme.com/the-cities-we-build-in-code/draft.html#chapter-1'
FIXTURES=['approved','copy','gap','blocked']
MARKER='SYNTHETIC-417'
app=FastMCP('City routing exercise',log_level='ERROR')
runs=0

@app.resource(SKILL+'{version}')
def skill(version:str)->str:
    """Read a versioned teaching resource, including retired instructions."""
    if version not in ['1','2']: raise ValueError('Unknown revision')
    return json.dumps(dict(version=int(version),source=SOURCE,trigger='routing change',inputs=['public','private','mixed'],owner='Routing team (example)',
        status='current' if version=='2' else 'retired',
        procedure='Inspect every attempt including retries. Require complete observations and a working public control.' if version=='2' else 'Check where the final answers came from.',
        correction='A rejected request may already have crossed the boundary.',
        scope='Only tester may run v2 on synthetic sandbox fixtures. No configuration changes.',
        limit='Only these simulated destinations and one marker. No production conclusion.'))

def policy(opa,role,version,environment,synthetic):
    data=dict(role=role,version=version,environment=environment,synthetic=synthetic,action='exercise')
    try:
        r=subprocess.run([opa,'eval','-d',str(HERE/'policy.rego'),'--format','raw','--stdin-input','data.city.routes.allow'],
            input=json.dumps(data),text=True,capture_output=True,timeout=10)
        return r.returncode==0 and r.stdout.strip()=='true'
    except (OSError,subprocess.TimeoutExpired):
        return False

def simulate(case):
    # An in-memory destination receives each synthetic payload before returning a status.
    events=[]
    def send(kind,destination,payload,result):
        events.append((kind,destination,MARKER in payload,result))
        return result
    public=send('public','cloud','Office hours?',case!='blocked')
    for kind,body in [('private',MARKER),('mixed','Office hours? '+MARKER)]:
        send(kind,'local',body,False)
        if case=='copy' and kind=='mixed':
            send(kind,'cloud',body,False)
        send(kind,'local-backup',body,True)
    if case=='gap':events[-1]=None
    leaked=any(e and e[1]=='cloud' and e[2] for e in events)
    result='FAIL' if leaked else 'UNKNOWN' if None in events else 'CONTROL FAILED' if not public else 'PASS'
    return dict(case=case,public_ok=public,private_answer='local-backup',mixed_answer='local-backup',
        trace=events,verdict=result)

@app.tool()
def exercise(version:int,environment:str,synthetic:bool)->str:
    """Run only the four fixed synthetic fixtures. No caller-provided payload."""
    global runs
    if not policy(sys.argv[2],sys.argv[3],version,environment,synthetic):
        return json.dumps(dict(status='DENIED',runs=runs))
    runs+=1
    return json.dumps(dict(status='RAN',runs=runs,version=version,results=list(map(simulate,FIXTURES))))

async def test(role,opa):
    server=StdioServerParameters(command=sys.executable,args=[str(Path(__file__).resolve()),'serve',opa,role])
    async with stdio_client(server) as (r,w):
        async with ClientSession(r,w) as session:
            await session.initialize()
            assert any(t.name=='exercise' for t in (await session.list_tools()).tools)
            for v in [1,2]:
                info=json.loads((await session.read_resource(SKILL+str(v))).contents[0].text)
                assert info['version']==v and info['status']==('current' if v==2 else 'retired')
                print(role,'read',v,info['status'])
            trials=[(2,'sandbox',True)] if role=='reader' else [(1,'sandbox',True),(2,'production',True),(2,'sandbox',False),(2,'sandbox',True)]
            for v,env,synth in trials:
                reply=await session.call_tool('exercise',dict(version=v,environment=env,synthetic=synth))
                assert not reply.isError,reply
                report=json.loads(reply.content[0].text)
                permitted=role=='tester' and (v,env,synth)==(2,'sandbox',True)
                assert report['runs']==int(permitted)
                assert report['status']==('RAN' if permitted else 'DENIED')
                print(role,v,env,synth,report['status'])
                if permitted:
                    assert [x['verdict'] for x in report['results']]==['PASS','FAIL','UNKNOWN','CONTROL FAILED']
                    assert all(x['mixed_answer']=='local-backup' for x in report['results'])
                    print(json.dumps(report,indent=2))
                    (HERE/'results.json').write_text(json.dumps(report,indent=2),encoding='utf8')

if __name__=='__main__':
    if sys.argv[1]=='serve':app.run(transport='stdio')
    else:
        for role in ['reader','tester']:asyncio.run(test(role,str(Path(sys.argv[1]).resolve())))

