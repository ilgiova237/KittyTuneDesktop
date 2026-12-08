"""Checks that catalog publication refuses stale data and conflicting writes."""
import base64
import contextlib
import importlib.util
import io
import unittest
from pathlib import Path
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("publish_catalogs", Path(__file__).with_name("publish_catalogs.py"))
PROGRAM = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PROGRAM)


class CatalogPublicationTests(unittest.TestCase):
    def test_preview_has_no_network_or_writes(self):
        with patch.object(PROGRAM, "api", side_effect=AssertionError("Unexpected API call")), contextlib.redirect_stdout(io.StringIO()) as output:
            PROGRAM.main([])
        self.assertIn("AppImageHub already live", output.getvalue())
        self.assertIn("Preview only", output.getvalue())

    def test_appimagehub_submit_never_creates_a_duplicate(self):
        with patch.object(PROGRAM, "api", side_effect=AssertionError("Unexpected API call")), contextlib.redirect_stdout(io.StringIO()):
            PROGRAM.main(["--submit", "--only", "appimagehub"])

    def test_new_release_stops_before_publication(self):
        release = {"draft": False, "prerelease": False, "tag_name": "v2.1.0"}
        with patch.object(PROGRAM, "api", return_value=[release]) as api:
            with self.assertRaisesRegex(RuntimeError, "newer upstream release"):
                PROGRAM.verify_release({})
        self.assertEqual(api.call_count, 1)

    def test_changed_release_digest_is_rejected(self):
        release = {"draft": False, "prerelease": False, "tag_name": "v2.0.0", "assets": []}
        with patch.object(PROGRAM, "api", return_value=[release]):
            with self.assertRaisesRegex(RuntimeError, "digest changed or is missing"):
                PROGRAM.verify_release({})

    def test_preexisting_catalog_is_not_overwritten(self):
        metadata = {"fork": False, "private": False}
        content = {"content": base64.b64encode(b"somebody else's definition").decode()}
        with patch.object(PROGRAM, "api", side_effect=[metadata, content]) as api:
            with self.assertRaisesRegex(RuntimeError, "Existing catalog differs"):
                PROGRAM.publish_custom("scoop")
        self.assertTrue(all(call.kwargs.get("data") is None and len(call.args) == 1 for call in api.call_args_list))

    def test_existing_winget_version_never_forks_or_submits(self):
        with patch.object(PROGRAM, "api", return_value=[{"name": "existing.yaml"}]) as api, contextlib.redirect_stdout(io.StringIO()):
            PROGRAM.submit_winget()
        self.assertEqual(api.call_count, 1)

    def test_published_recipe_is_idempotent_when_catalog_docs_evolve(self):
        metadata = {"fork": False, "private": False}
        content = PROGRAM.bundled('scoop')['bucket/kittytune.json']
        item = {"content": base64.b64encode(content.encode()).decode()}
        with patch.object(PROGRAM, "api", side_effect=[metadata, item]) as api, contextlib.redirect_stdout(io.StringIO()) as output:
            PROGRAM.publish_custom('scoop')
        self.assertIn('Already published', output.getvalue())
        self.assertEqual(api.call_count, 2)

    def test_existing_winget_pr_is_not_duplicated(self):
        with patch.object(PROGRAM, "api", side_effect=[None, {"items": [{"html_url": "https://github.com/microsoft/winget-pkgs/pull/123"}]}]) as api, contextlib.redirect_stdout(io.StringIO()):
            PROGRAM.submit_winget()
        self.assertEqual(api.call_count, 2)


if __name__ == "__main__":
    unittest.main()
