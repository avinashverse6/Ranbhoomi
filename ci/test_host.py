import hashlib, io, json, os, subprocess, tempfile, time, unittest, zipfile
from pathlib import Path
from unittest.mock import patch
import host

class Response(io.BytesIO):
    def __init__(self, status, data=b'', url=''):
        super().__init__(data)
        self.status, self.url = status, url
    def getheader(self, name):
        return self.url

class Checks(unittest.TestCase):
    def test_redirect(self):
        calls=[]
        def send(url, headers):
            calls.append(headers)
            if len(calls)==1:
                return Response(302,url='https://codeload.github.com/fixture')
            return Response(200,b'{}')
        host.retrieve('/fixture','dummy',200,send=send)
        self.assertIn('Authorization',calls[0])
        self.assertNotIn('Authorization',calls[1])
        for bad in ['http://codeload.github.com/a','https://codeload.github.com.invalid/a',
                    'https://codeload.github.com@invalid.test/x','file:///x']:
            with self.assertRaises(ValueError):
                host.retrieve('/fixture','dummy',200,send=lambda *_: Response(302,url=bad))

    def exercise(self,annotated=False,bad=None):
        sha='a'*40
        refs=[]
        releases=[]
        raw=json.dumps(dict(MajorVersion=4,MinorVersion=27,
                            PatchVersion=1 if bad=='version' else 2)).encode()
        def api(endpoint,token,limit,path=None):
            if endpoint=='/git/ref/tags/'+host.TAG:
                refs.append(endpoint)
                moved=len(refs)>1 and bad=='moved'
                return dict(ref='refs/tags/'+host.TAG,object=dict(
                    type='tree' if bad=='tree' else ('tag' if annotated else 'commit'),
                    sha='c'*40 if moved else ('b'*40 if annotated else sha)))
            if endpoint.startswith('/git/tags/'):
                return dict(sha=endpoint.split('/')[-1],tag='other' if bad=='tag' else host.TAG,
                            object=dict(type='commit',sha=sha))
            if endpoint.startswith('/git/commits/'):
                return dict(sha='0'*40 if bad=='commit' else endpoint.split('/')[-1])
            if endpoint=='/releases/tags/'+host.TAG:
                releases.append(endpoint)
                asset=dict(name='Commit.gitdeps.xml',size=4,state='uploaded',
                           id=2 if bad=='asset' and len(releases)>1 else 1,updated_at='today',
                           digest='sha256:'+hashlib.sha256(b'data').hexdigest())
                return dict(id=42,tag_name='wrong' if bad=='release' else host.TAG,
                            draft=False,prerelease=False,published_at='today',
                            target_commitish='e'*40 if bad=='target' else 'release',
                            assets=[asset,asset] if bad=='duplicate' else [asset])
            if endpoint=='/contents/Engine/Build/Build.version?ref='+sha:
                return dict(path='Engine/Build/Build.version',encoding='base64',
                            content=host.base64.b64encode(raw).decode())
            if endpoint=='/releases/assets/1':
                path.write_bytes(b'evil' if bad=='digest' else b'data')
                return
            self.assertEqual(endpoint,'/zipball/'+sha)
            with zipfile.ZipFile(path,'w') as z:
                z.comment=b'd'*40 if bad=='comment' else sha.encode()
                z.writestr('engine/Engine/Build/Build.version',raw+b' ' if bad=='bytes' else raw)
        with tempfile.TemporaryDirectory() as folder:
            frozen=Path(folder)/'resolved'
            if bad:
                with self.assertRaises(ValueError):
                    host.fetch(Path(folder),'dummy',api)
                self.assertFalse(frozen.exists())
            else:
                host.fetch(Path(folder),'dummy',api)
                self.assertEqual(frozen.read_text(),sha)
                self.assertEqual((len(refs),len(releases)),(2,2))

    def test_lightweight(self):
        self.exercise()

    def test_annotated(self):
        self.exercise(True)

    def test_mismatch(self):
        for bad in ['tree','commit','version','release','target','duplicate','digest',
                    'asset','comment','bytes','moved','tag']:
            with self.subTest(case=bad):
                self.exercise(True,bad)
        self.exercise(False,'moved')

    def test_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp)
            for i,name in enumerate(['root/../x','root//tmp/y','root/good']):
                path=base/'in.zip'
                with zipfile.ZipFile(path,'w') as z:
                    z.writestr(name,b'abc')
                if i==2:
                    host.unpack(path,base/str(i),3)
                    self.assertEqual((base/str(i)/'good').read_bytes(),b'abc')
                else:
                    with self.assertRaises(ValueError):
                        host.unpack(path,base/str(i),3)

    def test_prepare(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp)
            with zipfile.ZipFile(base/"source.zip","w") as z:
                z.comment=b'a'*40
                z.writestr("engine/Engine/Build/Build.version",
                           json.dumps(dict(MajorVersion=4,MinorVersion=27,PatchVersion=2)))
                z.writestr("engine/Engine/Build/BatchFiles/RunUAT.sh","fixture")
            with zipfile.ZipFile(base/"project.zip","w") as z:
                z.comment=host.PROJECT.encode()
                z.writestr("game/Config/DefaultEngine.ini","fixture")
            (base/'manifest.xml').write_text('<DependencyManifest/>')
            host.prepare(base,'a'*40)
            self.assertEqual((base/'private/UE427/Engine/Build/Commit.gitdeps.xml').read_text(),
                             '<DependencyManifest/>')
            self.assertIn('android-24',(base/'game/Config/DefaultEngine.ini').read_text())

    def test_watchdog(self):
        for seconds, free in [(-1,200),(30,14)]:
            with subprocess.Popen(['sleep','30'],start_new_session=True) as p:
                with self.assertRaises(TimeoutError):
                    host.monitor(p,time.monotonic()+seconds,lambda: free*host.GB)
                self.assertIsNotNone(p.poll())

    def test_execution_boundaries(self):
        calls=[]
        def run(label,args,deadline,cwd,env):
            calls.append(label)
            if label=='private retrieval':
                self.assertEqual(args[3:],['fetch'])
                (cwd/'resolved').write_text('a'*40)
            else:
                self.assertNotIn('BUILDKITE_AGENT_ACCESS_TOKEN',env)
            if label in ('archive checks','Android SDK','compile','package'):
                self.assertIn('--no-new-privs',args)
            if label=='APK checks':
                raise RuntimeError('fixture stop')
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ,dict(
                BUILDKITE_COMMIT=host.PROJECT,BUILDKITE_SOURCE='ui',
                BUILDKITE_BRANCH='feasibility/ue427-armv7',OWNER_SDK_TERMS='accepted',
                OWNER_TRIAL_OK='confirmed',BUILDKITE_AGENT_ACCESS_TOKEN='dummy')), \
                patch.object(host,'run',run),patch.object(host,'watch_capacity'), \
                patch('host.shutil.which',return_value='fixture'),patch('host.os.chown'), \
                patch('host.pwd.getpwnam') as account:
            account.return_value.pw_gid=1001
            with self.assertRaisesRegex(RuntimeError,'fixture stop'):
                host.build(Path(d),'verify')
            self.assertLess(calls.index('private retrieval'),calls.index('compile'))
            self.assertNotIn('private APK upload',calls)

if __name__=='__main__':
    unittest.main()
