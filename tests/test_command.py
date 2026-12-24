"""Exercise the public CLI without touching the local Homebrew installation."""
from pathlib import Path
import os
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class MyApps(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root/"Casks").mkdir()
        for name in ("test-a", "test-b"):
            (self.root/"Casks"/f"{name}.rb").touch()
        fake = self.root/"brew"
        fake.write_text("""#!/bin/bash
echo "$*" >> calls
case "$1" in
  --repository) pwd ;;
  info) cat <<'JSON'
{"casks":[
{"tap":"threadonium/tap","full_token":"threadonium/tap/test-a","installed":"1","outdated":true},
{"tap":"threadonium/tap","full_token":"threadonium/tap/test-b","installed":"1","outdated":true,"pinned":true},
{"tap":"homebrew/cask","full_token":"test-c","installed":"1","outdated":true},
{"tap":"threadonium/tap","full_token":"threadonium/tap/test-d","installed":"1","outdated":false}
]}
JSON
;;
esac
""")
        fake.chmod(0o755)

    def command(self, *args):
        env = dict(os.environ, PATH=f"{self.root}:/usr/bin:/bin")
        env.pop("HOMEBREW_NO_AUTO_UPDATE", None)
        return subprocess.check_output([ROOT/"cmd/brew-myapps", *args],
                                       text=True, cwd=self.root, env=env).strip()

    def test_upgrade(self):
        self.assertEqual(self.command("outdated"), "threadonium/tap/test-a")
        self.command("upgrade")
        lines = (self.root/"calls").read_text().splitlines()
        self.assertEqual([x for x in lines if x.startswith("upgrade ")],
                         ["upgrade --cask --require-sha threadonium/tap/test-a"])

    def test_incompatible_arch_skipped(self):
        (self.root/"Casks"/"test-a.rb").write_text("  depends_on arch: :arm64\n")
        uname = self.root/"uname"
        uname.write_text("#!/bin/sh\necho x86_64\n")
        uname.chmod(0o755)
        self.command("install", "--all")
        calls = (self.root/"calls").read_text()
        self.assertNotIn("test-a", calls)
        self.assertIn("test-b", calls)

    def test_all(self):
        self.assertEqual(self.command("list"), "test-a\ntest-b")
        self.command("install", "--all")
        lines = (self.root/"calls").read_text().splitlines()
        self.assertEqual([x for x in lines if x.startswith("install ")],
                         [f"install --cask --require-sha threadonium/tap/test-{x}" for x in "ab"])
