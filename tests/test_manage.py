import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import manage as m
import ci


class Releases(unittest.TestCase):
    def setUp(self):
        self.config = m.config("sapphire")
        self.asset = dict(name="Sapphire.pkg", size=123, state="uploaded", id=1,
                          digest="sha256:" + "a"*64,
                          browser_download_url="https://github.com/cshariq/Sapphire/releases/download/v3.7/Sapphire.pkg")
        self.release = dict(tag_name="v3.7", assets=[self.asset])
        self.fetch = patch.object(m, "fetch", return_value=self.release)
        self.request = self.fetch.start()
        self.addCleanup(self.fetch.stop)
        self.hash = patch.object(m, "checksum", return_value="a"*64)
        self.checksum = self.hash.start()
        self.addCleanup(self.hash.stop)

    def test_no_download_if_unchanged(self):
        old = m.candidate(self.config, {})
        self.assertEqual(m.candidate(self.config, old), old)
        self.checksum.assert_called_once()
        m.candidate(self.config, old, True)
        self.assertEqual(self.checksum.call_count, 2)

    def test_mismatch(self):
        self.asset["digest"] = "sha256:" + "b"*64
        with self.assertRaisesRegex(ValueError, "digest"):
            m.candidate(self.config, {})

    def test_replaced(self):
        old = m.candidate(self.config, {})
        self.asset["id"] = 2
        with self.assertRaisesRegex(ValueError, "replaced"):
            m.candidate(self.config, old)

    def test_missing_arch(self):
        with self.assertRaisesRegex(ValueError, "0 assets"):
            m.candidate(m.config("filee"), {})

    def test_regex(self):
        self.assertEqual(m.select(r"regex:Sapp.*\.pkg", self.release, "3.7"), self.asset)
        self.release["assets"].append(self.asset)
        with self.assertRaisesRegex(ValueError, "2 assets"):
            m.select("Sapphire.pkg", self.release, "3.7")

    def test_rollback(self):
        with self.assertRaisesRegex(ValueError, "rollback"):
            m.candidate(self.config, {"version": "3.10"})

    def test_network_failure_isolated(self):
        self.request.side_effect = OSError("offline")
        changes, failed = m.prepare(["sapphire"], force=True)
        self.request.assert_called_once_with("cshariq/Sapphire")
        self.assertFalse(changes)
        self.assertEqual(failed, ["sapphire"])

    def test_partial_publication(self):
        changes = json.loads((m.ROOT/"tests/previous.json").read_text())
        changes = {k: changes[k] for k in ("filee", "sapphire")}
        jobs = [{"name": f"verify {token} {arch}",
                 "conclusion": "cancelled" if (token, arch) == ("filee", "arm64") else "success"}
                for token in changes for arch in m.ARCHES]
        with (patch.dict(os.environ, GITHUB_REPOSITORY="example/test", GITHUB_RUN_ID="123"),
              patch("subprocess.check_output", return_value=json.dumps([{"jobs": jobs}])),
              patch.object(m, "write") as write, patch.object(m, "catalog")):
            ci.publish(changes)
            write.assert_called_once_with("sapphire", changes["sapphire"])

    def test_escape(self):
        self.assertIn(r"\#{", m.ruby('#{exit 1}'))

    def test_generated_ruby(self):
        historical = json.loads((m.ROOT/"tests/previous.json").read_text())
        for token, lock in historical.items():
            code = m.render(m.config(token), lock)
            subprocess.run(["ruby", "-c"], input=code, text=True, check=True)
            self.assertNotIn(":no_check", code)
