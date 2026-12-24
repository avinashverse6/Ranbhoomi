"""One-shot runner for a private, owner-approved, ephemeral Linux job."""
import base64
import hashlib
import http.client
import json
import os
from pathlib import Path
import platform
import pwd
import re
import resource
import shutil
import signal
import stat
import subprocess as sp
import sys
import tempfile
import time
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
import zipfile

PROJECT = 'ac4b6a6515f4eb6a3f1a03e93b48fee0195ec14b'
TAG = '4.27.2-release'
BASE = 'https://api.github.com/repos/EpicGames/UnrealEngine'
HOSTS = {'codeload.github.com','release-assets.githubusercontent.com',
         'objects.githubusercontent.com','github-releases.githubusercontent.com'}
CLEAN = dict(PATH='/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin',
             LANG='C.UTF-8', DEBIAN_FRONTEND='noninteractive')
GB = 10**9
PHASE = 'validation'


def require(condition):
    if not condition:
        raise ValueError('gate rejected')


def request(url, headers):
    parts = urlsplit(url)
    require(parts.scheme == 'https' and parts.netloc in HOSTS | {'api.github.com'})
    conn = http.client.HTTPSConnection(parts.netloc, timeout=90)
    conn.request('GET', parts.path + ('?' + parts.query if parts.query else ''), headers=headers)
    return conn.getresponse()


def retrieve(endpoint, token, limit, target=None, send=request):
    # Never use ambient proxy credentials, cookies, netrc or automatic redirects.
    headers = {'Cache-Control':'no-cache', 'User-Agent':'RanProbe-private', 'Authorization':'Bearer '+token,
               'Accept':'application/octet-stream' if target else 'application/vnd.github+json'}
    response = send(BASE + endpoint, headers)
    if response.status == 302:
        location = response.getheader('Location')
        response.close()
        parsed = urlsplit(location)
        require(parsed.scheme == 'https' and parsed.netloc in HOSTS)
        response = send(location, {'User-Agent':'RanProbe-private'})
    with response:
        if response.status != 200:
            raise ValueError('API access failed')
        if not target:
            data = response.read(limit+1)
            require(len(data) <= limit)
            return json.loads(data)
        with target.open('xb') as f:
            total = 0
            while True:
                data = response.read(1024*1024)
                if not data:
                    break
                total += len(data)
                require(total <= limit)
                f.write(data)
            require(total > 0)


def oid(value):
    require(isinstance(value,str) and re.fullmatch('[0-9a-f]{40}',value))
    return value


def resolve(token,get):
    ref = get('/git/ref/tags/'+TAG,token,65536)
    require(ref['ref']=='refs/tags/'+TAG)
    obj = ref['object']
    ref_oid = oid(obj['sha'])
    if obj['type']=='tag':
        tag = get('/git/tags/'+ref_oid,token,1024**2)
        require(tag['sha']==ref_oid and tag['tag']==TAG)
        obj = tag['object']
    require(obj['type']=='commit')
    sha = oid(obj['sha'])
    require(get('/git/commits/'+sha,token,8*1024**2)['sha']==sha)
    return ref_oid,sha


def release_identity(token,get):
    release = get('/releases/tags/'+TAG,token,4*1024**2)
    require(release['tag_name']==TAG and release['draft'] is False and
            release['prerelease'] is False and release['published_at'])
    asset, = [a for a in release['assets'] if a['name']=='Commit.gitdeps.xml']
    for item in (release,asset):
        require(type(item['id']) is int and item['id']>0)
    require(asset['state']=='uploaded' and 0 < asset['size'] <= 256*1024**2)
    return (release['id'],release['target_commitish'],release['published_at'],
            asset['id'],asset['size'],asset['updated_at'],asset.get('digest'))


def check_version(data):
    version=json.loads(data.decode('utf-8-sig'))
    require([version[k] for k in ('MajorVersion','MinorVersion','PatchVersion')]==[4,27,2])


def fetch(folder, token, get=retrieve):
    # Freeze both the tag object and its peeled commit before fetching any archive.
    frozen = resolve(token,get)
    sha = frozen[1]
    metadata = release_identity(token,get)
    _,target,_,asset_id,size,_,digest = metadata
    # GitHub often returns a branch name here. It is never used as a ref.
    if re.fullmatch('[0-9a-fA-F]{40}',target):
        require(target.lower()==sha)
    version = get('/contents/Engine/Build/Build.version?ref='+sha,token,65536)
    require(version['path']=='Engine/Build/Build.version' and version['encoding']=='base64')
    raw = base64.b64decode(''.join(version['content'].split()),validate=True)
    check_version(raw)
    manifest = folder/'manifest.xml'
    get('/releases/assets/'+str(asset_id),token,256*1024**2,manifest)
    require(manifest.stat().st_size==size)
    if digest:
        require('sha256:'+hashlib.sha256(manifest.read_bytes()).hexdigest()==digest)
    get('/zipball/'+sha,token,5*GB,folder/'source.zip')
    require(release_identity(token,get)==metadata and resolve(token,get)==frozen)
    with zipfile.ZipFile(folder/'source.zip') as z:
        require(z.comment==sha.encode())
        prefix=z.filelist[0].filename.split('/')[0]
        info=z.getinfo(prefix+'/Engine/Build/Build.version')
        require(info.file_size==len(raw) and z.read(info)==raw)
    (folder/'resolved').write_text(sha)


def unpack(archive, output, ceiling, expected=None):
    # Only materialize regular files. Preserve safe relative symlinks last.
    with zipfile.ZipFile(archive) as z:
        require(0 < len(z.filelist) < 800000)
        if expected:
            require(z.comment == expected.encode())
        root = z.filelist[0].filename.split('/')[0]
        require(root not in ('','.','..'))
        output.mkdir(mode=0o700,parents=True)
        links = []
        for entry in z.filelist:
            prefix, sep, rest = entry.filename.partition('/')
            require(prefix == root and sep and '\\' not in rest and '..' not in rest.split('/'))
            if entry.is_dir():
                continue
            ceiling -= entry.file_size
            require(ceiling >= 0 and rest and not rest.startswith('/'))
            dest = output/rest
            dest.parent.mkdir(parents=True,exist_ok=True)
            mode = entry.external_attr >> 16
            if stat.S_ISLNK(mode):
                require(entry.file_size < 4096)
                link = z.read(entry).decode()
                require(not os.path.isabs(link) and (dest.parent/link).resolve().is_relative_to(output.resolve()))
                links.append((dest,link))
                continue
            require(stat.S_IFMT(mode) in (0,stat.S_IFREG))
            with z.open(entry) as src, dest.open('xb') as dst:
                shutil.copyfileobj(src,dst)
            dest.chmod(0o700 if mode & 0o111 or dest.suffix=='.sh' else 0o600)
        for dest,link in links:
            dest.symlink_to(link)
        for dest,_ in links:
            require(dest.resolve().is_relative_to(output.resolve()))


def monitor(proc, deadline, free):
    try:
        while proc.poll() is None:
            if time.monotonic() >= deadline or free() < 15*GB:
                raise TimeoutError()
            time.sleep(1)
        require(proc.returncode == 0)
    finally:
        if proc.poll() is None:
            try:
                os.killpg(proc.pid,signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.wait()


def run(label, args, deadline, cwd, env):
    global PHASE
    PHASE = label
    print('Stage:',label,flush=True)
    free = lambda: shutil.disk_usage(cwd).free
    require(free() >= 15*GB and time.monotonic() < deadline)
    with sp.Popen(args, cwd=cwd, env=env, start_new_session=True, stdin=sp.DEVNULL,
                  stdout=sp.DEVNULL, stderr=sp.DEVNULL, close_fds=True) as p:
        monitor(p,deadline,free)


def watch_capacity():
    require(platform.machine()=='x86_64' and os.getuid()==0)
    require(len(os.sched_getaffinity(0))>=8 and shutil.disk_usage('/tmp').free >= 130*GB)
    ram = int(Path('/proc/meminfo').read_text().splitlines()[0].split()[1])*1024
    cap = Path('/sys/fs/cgroup/memory.max')
    if cap.exists() and cap.read_text().strip().isdigit():
        ram = min(ram,int(cap.read_text()))
    cpu = Path('/sys/fs/cgroup/cpu.max')
    if cpu.exists():
        quota,period = cpu.read_text().split()
        require(quota=='max' or int(quota)>=8*int(period))
    require(ram >= 28*GB)


def prepare(work, sha):
    engine = work/'private/UE427'
    unpack(work/'source.zip',engine,18*GB,sha)
    (work/'source.zip').unlink()
    check_version((engine/'Engine/Build/Build.version').read_bytes())
    manifest = work/'manifest.xml'
    require(ET.parse(manifest).getroot().tag=='DependencyManifest')
    manifest.replace(engine/'Engine/Build/Commit.gitdeps.xml')
    unpack(work/'project.zip',work/'game',5*1024**2,PROJECT)
    (work/'project.zip').unlink()
    (work/'game/Content').mkdir(exist_ok=True)
    # Use the pinned Android platform instead of whatever SDK happens to be newest.
    with (work/'game/Config/DefaultEngine.ini').open('a') as ini:
        ini.write('\n[/Script/AndroidPlatformEditor.AndroidSDKSettings]\nSDKAPILevel=android-30\nNDKAPILevel=android-24\n')
    # The installed engine template must provide its own JAR dependencies.
    require((engine/'Engine/Build/BatchFiles/RunUAT.sh').is_file())


def build(work,export):
    global PHASE
    start=time.monotonic()
    stop=start+410*60
    setup_end=start+75*60
    agent=shutil.which('buildkite-agent')
    require(agent and os.environ.get('BUILDKITE_COMMIT')==PROJECT)
    require(os.environ.get('OWNER_SDK_TERMS')=='accepted' and os.environ.get('OWNER_TRIAL_OK')=='confirmed')
    require(os.environ.get('BUILDKITE_SOURCE')=='ui' and
            os.environ.get('BUILDKITE_BRANCH')=='feasibility/ue427-armv7')
    require(export in ('verify','private-apk'))
    watch_capacity()
    me=Path(__file__).resolve()
    root=dict(CLEAN,HOME='/root')
    run('public project',['curl','-q','-fsS','--proto','=https','--max-time','120',
        'https://codeload.github.com/avinashverse6/Ranbhoomi/zip/'+PROJECT,
        '-o',str(work/'project.zip')],setup_end,work,root)
    # Only this child handles secret bytes. It exits before any third-party code runs.
    run('private retrieval',[sys.executable,'-I',str(me),'fetch'],min(setup_end,start+1200),work,dict(os.environ))
    sha = oid((work/'resolved').read_text())
    (work/'resolved').unlink()
    print('FETCH COMPLETE. Revoke GitHub token and remove secret when convenient.',flush=True)
    PHASE='archive checks'
    run('base packages',['apt-get','update','-q'],setup_end,work,root)
    run('host tools',['apt-get','install','-y','--no-install-recommends','unzip','zip','git',
        'build-essential','cmake','mono-complete','openjdk-8-jdk-headless','openjdk-11-jdk-headless',
        'libvulkan1','libglu1-mesa','libxrandr2','libxinerama1','libxcursor1','libxi6','libxss1',
        'libasound2','libgtk-3-0','libnss3','libssl-dev','rsync','dos2unix','util-linux','file',
        'libncurses5','libtinfo5','libxml2','libpulse0','libxkbcommon0','python3','libc6-i386',
        'lib32stdc++6','lib32z1','libx11-dev','libxext-dev','libxrender-dev','libxrandr-dev','libxi-dev','libxinerama-dev','libxcursor-dev','libgl1-mesa-dev','libvulkan-dev','libicu-dev','autoconf','automake','libtool','xz-utils','libc++-dev','libc++abi-dev','lld','clang','patch','wget','procps','libfontconfig1','libxcomposite1','libxtst6','libxrender1'],
        setup_end,work,root)
    run('isolated account',['useradd','-M','-d',str(work),'-s','/bin/bash','ranbuilder'],setup_end,work,root)
    account=pwd.getpwnam('ranbuilder')
    shutil.copyfile(me,work/'host.py')
    shutil.copyfile(me.with_name('android.sh'),work/'android.sh')
    for item in [*work.iterdir(),work]:
        os.chown(item,account.pw_uid,account.pw_gid)
    user=['setpriv','--reuid=ranbuilder','--regid='+str(account.pw_gid),'--clear-groups',
          '--no-new-privs','--bounding-set=-all','--']
    env=dict(CLEAN,HOME=str(work),USER='ranbuilder',LOGNAME='ranbuilder',
             PROBE_PRIVATE=str(work/'private'),ANDROID_HOME=str(work/'sdk'),
             NDKROOT=str(work/'sdk/ndk/21.3.6528147'),JAVA_HOME='/usr/lib/jvm/java-8-openjdk-amd64')
    run('archive checks',user+['python3','-I','host.py','prepare',sha],setup_end,work,env)
    run('Android SDK',user+['bash','android.sh'],setup_end,work,env)
    for stage,minutes in [('toolchain',2),('setup',65),('compile',265),('package',60)]:
        end=setup_end if stage in ('toolchain','setup') else stop
        run(stage,user+['bash','game/tools/probe.sh',stage],min(end,time.monotonic()+minutes*60),
            work,dict(env,LIMIT_MINUTES=str(minutes)))
    run('APK checks',user+['bash','android.sh','verify'],stop,work,env)
    # End all user processes before touching output with the agent.
    require(sp.run(['pkill','-KILL','-u','ranbuilder'],env=root,
                   stdout=sp.DEVNULL,stderr=sp.DEVNULL).returncode in (0,1))
    PHASE='single output'
    result=work/'RanProbe-armv7.apk'
    info=result.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink==1 and info.st_uid==account.pw_uid)
    digest=hashlib.sha256()
    with result.open('rb') as apk:
        for block in iter(lambda: apk.read(1024*1024),b''):
            digest.update(block)
    print('Verified package bytes',info.st_size,'SHA256',digest.hexdigest(),flush=True)
    if export=='private-apk':
        run('private APK upload',[agent,'artifact','upload',result.name],stop,work,dict(os.environ))


def main():
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    os.umask(0o077)
    mode = sys.argv[1]
    if mode=='fetch':
        secret=sp.check_output(['buildkite-agent','secret','get','RAN_UE_READ'],
                               stderr=sp.DEVNULL,timeout=30).decode().strip()
        require(secret.startswith('github_pat_'))
        fetch(Path.cwd(),secret)
    elif mode=='prepare':
        require(os.getuid()!=0)
        prepare(Path.cwd(),oid(sys.argv[2]))
    elif mode=='build':
        signal.signal(signal.SIGTERM,lambda *_: sys.exit(2))
        with tempfile.TemporaryDirectory(prefix='ran-',dir='/tmp') as folder:
            build(Path(folder),sys.argv[2])
    else:
        raise ValueError()


if __name__=='__main__':
    try:
        main()
    except Exception:
        sys.exit('Stopped during '+PHASE+'. No automatic retry.')
