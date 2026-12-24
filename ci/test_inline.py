"""Test the actual inline entry point locally, with no agent or credentials."""
import hashlib, os, pathlib, subprocess, yaml
here=pathlib.Path(__file__).resolve().parent
spec=yaml.safe_load((here.parent/'docs/buildkite-ue.yml').read_text())
step,=spec['steps']
assert step['timeout_in_minutes']==420 and step['agents']=={'queue':'linux-large'}
assert not any(step['retry'].values()) and step['concurrency']==1
assert 'secrets' not in step and 'artifact_paths' not in step
assert step['env']['BUILDKITE_SKIP_CHECKOUT']=='true'
for item in ('build.source == "ui"', 'build.pull_request.id == null',
             'build.message == "PRIVATE ARMV7 PROBE"',
             'build.branch == "feasibility/ue427-armv7"',
             'build.commit == "ac4b6a6515f4eb6a3f1a03e93b48fee0195ec14b"'):
    assert item in step['if']
command=step['command']
for file in ('host.py','android.sh'):
    assert hashlib.sha256((here/file).read_bytes()).hexdigest() in command
subprocess.run(['bash','-n'],input=command,text=True,check=True)
env=dict(step['env'],PATH=os.environ['PATH'])
for reason in ['Review release pin','Owner checks incomplete']:
    result=subprocess.run(['bash','-c',command],env=env,text=True,capture_output=True)
    assert result.returncode and reason in result.stderr
    env['RELEASE_COMMIT']='a'*40
print('PASS pinned controller hashes, one-step guard and both default refusal paths')
