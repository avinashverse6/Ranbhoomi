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
assert 'RELEASE_COMMIT' not in step['env'] and 'RELEASE_COMMIT' not in command
assert step['env']['OUTPUT_MODE']=='verify'
assert "'build',mode" in command
assert '/525fcc706c2b1d7ec01dc297eaa60b76d25a3173/ci/' in command
for file in ('host.py','android.sh'):
    assert hashlib.sha256((here/file).read_bytes()).hexdigest() in command
subprocess.run(['bash','-n'],input=command,text=True,check=True)
env=dict(step['env'],PATH=os.environ['PATH'])
for change, reason in [({},'Owner checks incomplete'),
                       ({'OWNER_TRIAL_OK':'confirmed'},'Owner checks incomplete'),
                       ({'OWNER_SDK_TERMS':'accepted'},'Owner checks incomplete'),
                       ({'OUTPUT_MODE':'public'},'Review output mode')]:
    result=subprocess.run(['bash','-c',command],env={**env,**change},text=True,capture_output=True)
    assert result.returncode and reason in result.stderr
print('PASS pinned controller hashes, no SHA input, separate owner gates and invalid output rejection')
