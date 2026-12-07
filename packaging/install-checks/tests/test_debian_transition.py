import importlib.util
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('debian_transition', Path(__file__).parents[1] / 'debian_transition.py')
transition = importlib.util.module_from_spec(spec)
spec.loader.exec_module(transition)


class TransitionTest(unittest.TestCase):
    def test_existing_relations_and_description_are_preserved(self):
        control = 'Package: kittytune\nDescription: A player\n more text\nProvides: another-name\n'
        result = transition.add_relation(control, 'Provides', 'kitty-tune (= 2.0.0)')
        self.assertIn('Provides: another-name, kitty-tune (= 2.0.0)', result)
        self.assertIn('Description: A player\n more text\n', result)
        self.assertEqual(result, transition.add_relation(result, 'Provides', 'kitty-tune (= 2.0.0)'))

    @unittest.skipUnless(shutil.which('dpkg-deb'), 'Debian packaging tools required')
    def test_real_deb_keeps_payload_and_maintainer_scripts(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            package = root / 'package'
            (package / 'DEBIAN').mkdir(parents=True)
            (package / 'DEBIAN/control').write_text('Package: kittytune\nVersion: 2.0.0\nArchitecture: all\nMaintainer: Test <test@example.invalid>\nDescription: Fixture\n')
            hook = package / 'DEBIAN/postinst'
            hook.write_text('#!/bin/sh\nexit 0\n')
            hook.chmod(0o755)
            payload = package / 'opt/KittyTune/fixture'
            payload.parent.mkdir(parents=True)
            payload.write_bytes(b'unchanged payload')
            source, output = root / 'source.deb', root / 'candidate.deb'
            subprocess.run(['dpkg-deb', '--build', str(package), str(source)], check=True, stdout=subprocess.DEVNULL)
            original = source.read_bytes()
            transition.repair(source, output)
            self.assertEqual(original, source.read_bytes())
            unpacked = root / 'unpacked'
            subprocess.run(['dpkg-deb', '--raw-extract', str(output), str(unpacked)], check=True)
            self.assertEqual(payload.read_bytes(), (unpacked / 'opt/KittyTune/fixture').read_bytes())
            self.assertEqual(hook.read_bytes(), (unpacked / 'DEBIAN/postinst').read_bytes())
            control = (unpacked / 'DEBIAN/control').read_text()
            for field in ['Provides: kitty-tune (= 2.0.0)', 'Conflicts: kitty-tune', 'Replaces: kitty-tune']:
                self.assertIn(field, control)
            with self.assertRaises(ValueError):
                transition.repair(source, source)


if __name__ == '__main__':
    unittest.main()
