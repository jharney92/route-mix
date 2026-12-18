import subprocess as sp, json, os, hashlib, tempfile
from fractions import Fraction as F
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
cli=str(root/'node_modules/.bin/knolo')
def run(*args):
 return sp.check_output([cli,*args],text=True)
tmp=tempfile.TemporaryDirectory()
folder=Path(tmp.name)
config=str(folder/'mount.json')
image='pack/files.v5'
pin=json.loads(Path('pack/pin.json').read_text())
assert hashlib.sha256(Path(image).read_bytes()).hexdigest()==pin['sha256']
Path(config).write_text(json.dumps(dict(agentId='box',auditDir=str(folder/'audit'),mounts=[
 dict(id='files',agents=['box'],principal='box:reader',path=str(root/image),
 policyPath=str(root/'pack/policy.json'),sha256=pin['sha256'],stateRoot=pin['stateRoot'])])))
p=sp.Popen([str(root/'node_modules/.bin/knolo-mcp'),'--config',config],stdin=sp.PIPE,stdout=sp.PIPE,text=True)
def rpc(method,params={},id=1):
 req=dict(jsonrpc="2.0",method=method,params=params)
 if id:req['id']=id
 print(json.dumps(req),file=p.stdin,flush=True)
 if id:
  res=json.loads(p.stdout.readline())
  if 'error' in res:raise ValueError(res)
  return res['result']
rpc("initialize",dict(protocolVersion="2025-06-18",capabilities={},clientInfo=dict(name="stream-audit",version="1")))
rpc("notifications/initialized",id=None)
def tool(name,**args):
 r=rpc("tools/call",dict(name='knolo_'+name,arguments=args))
 if r.get('isError'):raise ValueError(r)
 return json.loads(r['content'][0]['text'])
from audit import assess, cases
proof=Path('proof')
proof.mkdir(exist_ok=True)
log={}
try:
 for key,(a,b,expected) in cases.items():
  rule,details=assess(a,b)
  assert rule==expected
  src=Path('rules',rule+'.md')
  title=src.read_text().splitlines()[0][2:]
  r=tool('search',query=title)
  hits=r['hits']
  assert len(hits)==1 and hits[0]['match']=='all'
  hit=hits[0]
  assert hit['stateRoot']==pin['stateRoot'] and src.read_text().strip() in hit['excerpt']
  receipt=str(proof/(key+'.json'))
  run('receipt','export',hit['receiptId'],'--config',config,'--out',receipt,'--redact')
  verify=json.loads(run('receipt','verify',receipt,'--pack',image))
  cite=json.loads(run('receipt','cite',receipt,'--pack',image))
  assert verify['ok'] and verify['decision']=='allow' and verify['redactedCaller']
  assert verify['integrity']=='record-and-replay' and verify['receiptId']==hit['receiptId']
  assert cite['pack']['stateRoot']==pin['stateRoot'] and cite['pack']['byteSha256']==pin['sha256']
  log[key]=dict(tickets=a,target_pct=b,result=details,rule=title,source=str(src),verify=verify,cite=cite)
  print(key,title,details)
 assert not tool('search',query='unlistedmetric')['hits']
 bad=folder/'changed.v5'
 data=bytearray(Path(image).read_bytes())
 data[len(data)//2]^=1
 bad.write_bytes(data)
 test=sp.run([cli,'receipt','cite',receipt,'--pack',str(bad)],capture_output=True)
 assert test.returncode and not test.stdout
 print('Absent rule and changed image controls passed.')
 (proof/'results.json').write_text(json.dumps(log,indent=2)+'\n')
finally:
 p.stdin.close()
 p.wait(timeout=10)
 tmp.cleanup()
