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

    def test_fetch(self):
        def api(endpoint,token,limit,path=None):
            if endpoint.startswith('/commits/'):
                return {'sha':'a'*40}
            if endpoint.startswith('/releases/tags/'):
                return dict(tag_name=host.TAG,draft=False,assets=[dict(name='Commit.gitdeps.xml',
                    id=1,size=4,state='uploaded',digest='sha256:'+hashlib.sha256(b'data').hexdigest())])
            self.assertIn(endpoint,['/releases/assets/1','/zipball/'+'a'*40])
            path.write_bytes(b'data')
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                host.fetch(Path(folder),'b'*40,'dummy',api)
            host.fetch(Path(folder),'a'*40,'dummy',api)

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
                self.assertEqual(args[3],'fetch')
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
                host.build(Path(d),'a'*40,'verify')
            self.assertLess(calls.index('private retrieval'),calls.index('compile'))
            self.assertNotIn('private APK upload',calls)

if __name__=='__main__':
    unittest.main()
