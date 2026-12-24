"""Host-only checks. All APK tools below are fixtures, never real signatures."""
from pathlib import Path
import json, os, subprocess, tempfile, zipfile

repo = Path(__file__).resolve().parents[1]
os.chdir(repo)
subprocess.run(["bash","-n","tools/probe.sh"],check=True)
assert json.loads(Path("RanProbe.uproject").read_text())["Modules"][0]["Name"] == "RanProbe"
assert not json.loads(Path(".devcontainer/devcontainer.json").read_text()).get("forwardPorts")
ini = Path("Config/DefaultEngine.ini").read_text()
for flag in ["bBuildForArmV7=True","bBuildForArm64=False","bSupportsVulkan=False","bPackageDataInsideApk=True"]:
    assert flag in ini
assert "INTERNET" not in Path("Build/Android/ManifestRequirementsOverride.txt").read_text()

with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp)
    env = dict(os.environ, PROBE_PRIVATE=tmp, ANDROID_HOME=tmp, BUILD_TOOLS=tmp)
    def run(stage,*args,ok=False):
        p = subprocess.run(["bash","tools/probe.sh",stage,*args],env=env,capture_output=True,text=True)
        assert (p.returncode == 0) == ok, (p.stdout,p.stderr)
        return p.stderr
    assert "Missing private engine" in run("toolchain")
    env["PROBE_PRIVATE"]=str(repo/"bad")
    assert "outside the repository" in run("check")
    env["PROBE_PRIVATE"]=tmp
    version = base/"UE427/Engine/Build/Build.version"
    version.parent.mkdir(parents=True)
    version.write_text('{"MajorVersion":5,"MinorVersion":0,"PatchVersion":0}')
    assert "Expected official" in run("toolchain")
    assert "already present" in run("source")
    for name, body in [("apksigner",'exit "${FAKE_STATUS:-0}"'),("aapt",'cat "$BUILD_TOOLS/info"')]:
        script=base/name
        script.write_text("#!/bin/sh\n"+body+"\n")
        script.chmod(0o700)
    apk=base/"fixture.apk"
    with zipfile.ZipFile(apk,"w") as z:
        z.writestr("lib/armeabi-v7a/libUE4.so","fixture")
    info="""package: name='org.avinashverse.ranprobe' versionCode='1'
sdkVersion:'24'
targetSdkVersion:'30'
launchable-activity: name='fixture'
native-code: 'armeabi-v7a'
"""
    (base/"info").write_text(info)
    run("verify",apk,ok=True)
    env["FAKE_STATUS"]="1"
    run("verify",apk)
    del env["FAKE_STATUS"]
    for invalid in [info.replace("armeabi-v7a","arm64-v8a"),info.replace("ranprobe","other"),
                    info.replace("30","31"),info+"uses-permission: name='android.permission.INTERNET'\n"]:
        (base/"info").write_text(invalid)
        run("verify",apk)
print("PASS host configuration, private-path guards and simulated APK verifier cases")
