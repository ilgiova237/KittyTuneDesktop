import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('smoke', Path(__file__).parents[1] / 'smoke.py')
smoke = importlib.util.module_from_spec(spec)
spec.loader.exec_module(smoke)


class DownloadTest(unittest.TestCase):
    def test_api_credential_is_not_forwarded_to_asset_download(self):
        tag = 'v2.0.0'
        name = 'kitty-tune_2.0.0_amd64.deb'
        payload = b'fixture'
        asset = {
            'name': name, 'state': 'uploaded', 'size': len(payload),
            'browser_download_url': f'{smoke.BASE}/releases/download/{tag}/{name}',
            'digest': 'sha256:' + hashlib.sha256(payload).hexdigest(),
        }
        calls = []

        def response(request, **kwargs):
            calls.append(request)
            if len(calls) == 1:
                return io.BytesIO(json.dumps({'assets': [asset]}).encode())
            return io.BytesIO(payload)

        with tempfile.TemporaryDirectory() as directory, \
             patch.dict(os.environ, {'GITHUB_TOKEN': 'test-token'}), \
             patch.object(smoke.urllib.request, 'urlopen', side_effect=response):
            path = smoke.download(tag, 'deb', Path(directory))
            self.assertEqual(payload, path.read_bytes())
        self.assertEqual('Bearer test-token', calls[0].get_header('Authorization'))
        self.assertIsInstance(calls[1], str)
        self.assertEqual(asset['browser_download_url'], calls[1])

    def test_invalid_tag_cannot_make_network_request(self):
        with patch.object(smoke.urllib.request, 'urlopen') as request:
            with self.assertRaises(ValueError):
                smoke.download('../unexpected', 'deb', Path('.'))
            request.assert_not_called()


if __name__ == '__main__':
    unittest.main()
