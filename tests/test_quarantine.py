"""Exercise the generated Homebrew block on a disposable, local sample only."""
import os
from pathlib import Path
import plistlib
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import manage as m


class Cleanup(unittest.TestCase):
    def test_target_scope(self):
        for token in m.tokens():
            c = m.config(token)
            code = "\n".join(m.postflight(c, c["install"]["target"]))
            self.assertIn('xattr -drs com.apple.quarantine "$1"', code)
            self.assertIn(c["bundle_id"], code)
            self.assertNotIn("sudo", code)
        with self.assertRaises(ValueError):
            m.postflight(dict(bundle_id="test", install=dict(type="pkg", app="../other.app")), "a.pkg")

    @unittest.skipUnless(sys.platform == "darwin", "macOS extended attributes")
    def test_policy(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            policy = root/".config/threadonium-tap/clear-quarantine"
            policy.parent.mkdir(parents=True)
            c = m.config("egolite")
            app = root/"ego lite.app"
            (app/"Contents").mkdir(parents=True)
            plist = app/"Contents/Info.plist"
            plist.write_bytes(plistlib.dumps({"CFBundleIdentifier": c["bundle_id"]}))
            outside = root/"outside"
            outside.touch()
            (app/"link").symlink_to(outside)
            key = "com.apple.quarantine"
            def attrs(path):
                return subprocess.check_output(["/usr/bin/xattr", path], text=True).splitlines()

            for path in (app, plist, outside):
                subprocess.run(["/usr/bin/xattr", "-w", key, "0081;60000000;Sample;", path], check=True)
            subprocess.run(["/usr/bin/xattr", "-w", "example.keep", "keep", plist], check=True)
            script = """
def postflight_steps(&block)
  instance_eval(&block)
end
def run(cmd, args:, **opts)
  expanded = args.map { |arg| arg.gsub("{{appdir}}", ENV.fetch("HOME")) }
  abort unless system(cmd, *expanded)
end
""" + "\n".join(m.postflight(c, app.name))

            def run():
                subprocess.run(["ruby"], text=True, input=script, env=dict(os.environ, HOME=temp), check=True)
            run()
            self.assertIn(key, attrs(app))
            policy.write_text("example.other\n")
            run()
            self.assertIn(key, attrs(app))
            policy.write_text(c["bundle_id"] + "\n")
            plist.write_bytes(plistlib.dumps({"CFBundleIdentifier": "example.unrelated"}))
            run()
            self.assertIn(key, attrs(app))
            plist.write_bytes(plistlib.dumps({"CFBundleIdentifier": c["bundle_id"]}))
            run()
            self.assertNotIn(key, attrs(app))
            self.assertNotIn(key, attrs(plist))
            self.assertIn(key, attrs(outside))
            self.assertIn("example.keep", attrs(plist))
