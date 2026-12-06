import importlib.util
import io
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec=importlib.util.spec_from_file_location('installer',Path(__file__).parents[1]/'installer.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class InstallerTest(unittest.TestCase):
    def release(self,tag='v2.0.0',arch='x86_64'):
        name=f'KittyTune-{tag[1:]}-{arch}.AppImage';a=dict(name=name,state='uploaded',browser_download_url=f'{m.BASE}/releases/download/{tag}/{name}',digest='sha256:'+hashlib.sha256(b'new').hexdigest(),size=3)
        return dict(tag_name=tag,assets=[a])
    def test_selects_highest_stable_and_correct_architecture(self):
        latest=self.release('v1.9.0');new=self.release();pre=dict(self.release('v3.0.0'),prerelease=True)
        r,a=m.select_asset([latest,pre,new],'x86_64');self.assertEqual('v2.0.0',r['tag_name'])
        with self.assertRaises(ValueError):m.select_asset([new],'aarch64')
    def test_duplicate_and_foreign_url_fail(self):
        r=self.release();r['assets']*=2
        with self.assertRaises(ValueError):m.select_asset([r],'x86_64')
        r=self.release();r['assets'][0]['browser_download_url']='https://example.com/payload'
        with self.assertRaises(ValueError):m.select_asset([r],'x86_64')
    def test_corrupt_or_interrupted_download_preserves_existing_app(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'app';p.write_bytes(b'old')
            with patch.object(m.urllib.request,'urlopen',return_value=io.BytesIO(b'corrupt')):
                with self.assertRaises(ValueError):m.atomic_download('https://example.com',hashlib.sha256(b'new').hexdigest(),p)
            self.assertEqual(b'old',p.read_bytes());self.assertEqual([p],list(Path(d).iterdir()))
            with patch.object(m.urllib.request,'urlopen',side_effect=OSError('interrupted')):
                with self.assertRaises(OSError):m.atomic_download('https://example.com','a'*64,p)
            self.assertEqual(b'old',p.read_bytes());self.assertEqual([p],list(Path(d).iterdir()))
    def test_verified_payload_replaces_existing_file(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'app';p.write_bytes(b'old')
            with patch.object(m.urllib.request,'urlopen',return_value=io.BytesIO(b'new')):
                m.atomic_download('https://example.com',hashlib.sha256(b'new').hexdigest(),p,3)
            self.assertEqual(b'new',p.read_bytes());self.assertTrue(p.stat().st_mode & 0o111)

if __name__=='__main__':unittest.main()
