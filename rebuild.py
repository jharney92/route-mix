import json,tempfile,subprocess,pathlib
root=pathlib.Path(__file__).resolve().parent
tmp=pathlib.Path(tempfile.mkdtemp())
config=tmp/'box.json'
scopes={k:dict(roots=[]) for k in ['skills','memory','transcripts','files']}
scopes['files']['roots']=[str(root/'rules')]
config.write_text(json.dumps(dict(output=str(tmp/'output'),grokHome=str(tmp/'empty'),
                                  agents=['box'],scopes=scopes)))
for op,args in [('build',[]),('export',['--out',tmp/'release','--license','Apache-2.0'])]:
    subprocess.run([root/'node_modules/.bin/knolo-box',op,'--config',config,*args],check=True)
print(tmp/'release')
