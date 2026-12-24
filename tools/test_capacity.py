"""Offline tests only. Requires Python 3 and PyYAML. No Buildkite calls."""
from pathlib import Path
import ast, subprocess, yaml

spec = yaml.safe_load((Path(__file__).resolve().parents[1]/"docs/buildkite-capacity.yml").read_text())
step, = spec["steps"]
assert step["agents"] == {"queue":"linux-large"}
assert step["timeout_in_minutes"] == 5 and step["concurrency"] == 1
assert not any(step["retry"].values())
assert step["env"] == {"BUILDKITE_SKIP_CHECKOUT":"true"}
assert set(step) == set("key label if agents env timeout_in_minutes concurrency concurrency_group retry command".split())
for guard in ['build.source == "ui"', 'build.pull_request.id == null',
              'build.branch == "feasibility/ue427-armv7"', 'build.message == "CHECK CAPACITY ONLY"',
              'build.commit == "ac4b6a6515f4eb6a3f1a03e93b48fee0195ec14b"']:
    assert guard in step["if"]
subprocess.run(["bash","-n"],input=step["command"],text=True,check=True)
code=step["command"].split("<<'PY'\n")[1].rsplit("\nPY",1)[0]
tree=ast.parse(code)
compile(tree,"capacity","exec")
func, = [x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=="assess"]
scope={}
exec(compile(ast.Module(body=[func],type_ignores=[]),"capacity","exec"),scope)
good=["x86_64",8,32_000_000_000,130_000_000_000,True]
assert scope["assess"](*good)
for i,bad in enumerate(["aarch64",4,16_000_000_000,129_999_999_999,False]):
    trial=good.copy()
    trial[i]=bad
    assert not scope["assess"](*trial)
print("PASS local YAML, guards, command syntax and six capacity cases")
