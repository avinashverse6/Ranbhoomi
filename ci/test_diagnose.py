"""Run the exact inline diagnostic with offline fixtures and check its output boundary."""
import contextlib, http.client, io, json, pathlib, subprocess, yaml
from unittest.mock import patch

root=pathlib.Path(__file__).resolve().parents[1]
step,=yaml.safe_load((root/'docs/buildkite-diagnose.yml').read_text())['steps']
full,=yaml.safe_load((root/'docs/buildkite-ue.yml').read_text())['steps']
assert step['if']==full['if'].replace('PRIVATE ARMV7 PROBE','CHECK UE ACCESS')
assert step['agents']=={'queue':'linux-large'} and step['timeout_in_minutes']==2
assert step['env']=={'BUILDKITE_SKIP_CHECKOUT':'true'}
assert not any(step['retry'].values()) and step['concurrency']==1
assert not set(step).intersection(['artifact_paths','plugins','secrets','cache'])
cmd=step['command']
subprocess.run(['bash','-n'],input=cmd,text=True,check=True)
code=compile(cmd.split("<<'PY'\n")[1].rsplit('\nPY',1)[0],'diagnose','exec')
TAG='4.27.2-release'
marker='NEVER_PRINT_THIS'
token='github_pat_'+marker
sha='a'*40
def simulate(case):
    calls=[]
    asset=dict(name='Commit.gitdeps.xml',state='uploaded',id=1,size=99,updated_at=marker)
    objects={'':{'full_name':'EpicGames/UnrealEngine'},
        '/git/ref/tags/'+TAG:dict(ref='refs/tags/'+TAG,object=dict(type='tag' if case=='annotated' else 'commit',sha=sha)),
        '/git/tags/'+sha:dict(tag=TAG,sha=sha,object=dict(type='commit',sha=sha)),
        '/git/commits/'+sha:dict(sha=sha),
        '/releases/tags/'+TAG:dict(tag_name=TAG,id=2,assets=[] if case=='missing' else [asset],
            target_commitish='b'*40 if case=='target' else 'release',published_at=marker,draft=False,prerelease=False),
        '/releases/assets/1':asset}
    class API:
        def __init__(self,host,timeout):
            assert host=='api.github.com'
        def request(self,method,path,headers):
            assert method=='GET' and headers['Accept']=='application/vnd.github+json'
            assert headers['Authorization']=='Bearer '+token
            self.path=path.removeprefix('/repos/EpicGames/UnrealEngine')
            assert self.path in objects
            calls.append(self.path)
        def close(self): pass
        def getresponse(self):
            self.status=case if type(case) is int else 200
            if case=='ref' and '/git/ref/' in self.path: self.status=404
            return self
        def getheader(self,k): return None
        def read(self,n):
            assert self.status==200
            if case=='malformed': return marker.encode()
            return json.dumps(objects[self.path]).encode()
    def fake(args,**kw):
        assert args==['buildkite-agent','secret','get','RAN_UE_READ']
        assert kw['capture_output']
        return subprocess.CompletedProcess(args,1 if case=='deny' else 0,
            b'NOT_CONFIGURED' if case=='unset' else (marker if case=='format' else token).encode(),
            b'403 '+marker.encode())
    buf=io.StringIO()
    with patch.object(subprocess,'run',fake),patch.object(http.client,'HTTPSConnection',API), \
         patch('signal.alarm'),patch('signal.signal'),contextlib.redirect_stdout(buf),contextlib.redirect_stderr(buf):
        try: exec(code,{})
        except SystemExit as e: print(e.code)
    if case in ('deny','format','unset'): assert not calls
    if case==302: assert calls==['']
    return buf.getvalue()
cases={'ok':'METADATA_OK','annotated':'METADATA_OK','deny':'SECRET_DENIED','format':'SECRET_FORMAT',
       'unset':'SECRET_UNSET',401:'REPO_AUTH',403:'REPO_FORBIDDEN',404:'REPO_NOT_FOUND',
       429:'REPO_RATE_LIMIT',302:'REPO_REDIRECT','ref':'REF_NOT_FOUND','target':'RELEASE_TARGET',
       'missing':'MANIFEST_MISSING','malformed':'REPO_UNEXPECTED'}
for case,expected in cases.items():
    assert simulate(case)=='UE_CHECK '+expected+'\n', case
print('PASS inline diagnostic guards and',len(cases),'sanitized offline fixtures')
