import base64
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import ci
import manage as m


class EgoLite(unittest.TestCase):
    def setUp(self):
        self.c = m.config("egolite")
        self.url = "https://cdn.ego.app/setup/macos/arm64/egolite-build.dmg"
        self.link = f'<a href="{self.url}">'
        self.sha = "a"*64

    def test_readme(self):
        intel = self.link.replace("arm64", "x64")
        self.assertEqual(m.ego_url(self.c, self.link*2 + intel), self.url)
        for text in [intel, self.link.replace("cdn.ego.app", "example.org"),
                     self.link + self.link.replace("build", "other")]:
            with self.assertRaises(ValueError):
                m.ego_url(self.c, text)

    def test_headers(self):
        raw = ("HTTP/1.1 200 Connection established\n\nHTTP/2 200\n"
               "X-Amz-Meta-Omaha-Version: 0.6.6.28\nx-amz-meta-sha256: " + self.sha + "\n\n")
        with patch("subprocess.check_output", return_value=raw):
            self.assertEqual(m.ego_metadata(self.url), ("0.6.6.28", self.sha))
        with patch("subprocess.check_output", return_value=raw.replace(self.sha, "")):
            with self.assertRaises(ValueError):
                m.ego_metadata(self.url)

    def test_rolling_url(self):
        body = json.dumps({"content": base64.b64encode(self.link.encode()).decode()})
        with (patch.object(m, "github", return_value=body),
              patch.object(m, "ego_metadata", return_value=("1.0", self.sha)) as meta,
              patch.object(m, "checksum", return_value=self.sha) as digest):
            old = m.candidate(self.c, {})
            self.assertEqual(list(ci.architectures(old)), ["arm64"])
            self.assertIn("depends_on arch: :arm64", m.render(self.c, old))
            self.assertEqual(m.candidate(self.c, old), old)
            digest.assert_called_once_with(self.url)
            for meta.return_value in [("0.9", self.sha), ("1.0", "b"*64), ("1.1", "b"*64)]:
                with self.assertRaises(ValueError):
                    m.candidate(self.c, old)
            digest.return_value = "b"*64
            self.assertEqual(m.candidate(self.c, old)["version"], "1.1")
