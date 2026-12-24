"""Run only on disposable macOS runners. Never launch applications."""
import json
import os
import platform
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import manage as m


def run(*args):
    print("+", *args, flush=True)
    subprocess.run(args, check=True)


def read(*args):
    return subprocess.check_output(args, text=True).strip()


def check(lock):
    record = json.loads(read("brew", "info", "--cask", "--json=v2", full))["casks"][0]
    assert record["installed"] == lock["version"], record
    if path:
        assert path.is_dir(), path
        plist = path / "Contents/Info.plist"
        if c.get("bundle_id"):
            assert read("plutil", "-extract", "CFBundleIdentifier", "raw", plist) == c["bundle_id"]
        if c.get("team_id"):
            assert read("plutil", "-extract", "CFBundleShortVersionString", "raw", plist) == lock["version"]
            requirement = f'anchor apple generic and certificate leaf[subject.OU] = "{c["team_id"]}"'
            run("codesign", "--verify", "--deep", "-R=" + requirement, path)
            run("spctl", "--assess", "--type", "execute", "--verbose=2", path)
        if token in ("folia", "mirage"):
            assert read("plutil", "-extract", "CFBundleShortVersionString", "raw", plist) == lock["version"]
            assert "com.apple.quarantine" not in read("/usr/bin/xattr", path).splitlines()
        executable = read("plutil", "-extract", "CFBundleExecutable", "raw", plist)
        run("lipo", path / "Contents/MacOS" / executable, "-verify_arch", platform.machine())
    for receipt in receipts:
        run("pkgutil", "--pkg-info", receipt)


def remove():
    run("brew", "uninstall", "--cask", full)
    if path:
        assert not path.exists(), path
    for receipt in receipts:
        assert receipt not in read("pkgutil", "--pkgs").splitlines()


if __name__ == "__main__":
    if os.getenv("RUNNER_ENVIRONMENT") != "github-hosted" or platform.system() != "Darwin":
        sys.exit("Requires disposable GitHub-hosted macOS runner")
    token = os.environ["APP"]
    assert platform.machine() == os.environ["ARCH"]
    c = m.config(token)
    full = "threadonium/tap/" + token
    target = c["install"]["target"].replace("{version}", json.loads(os.environ["CHANGES"])[token]["version"]).replace("{tag}", json.loads(os.environ["CHANGES"])[token]["tag"])
    app = Path(target).name if target.endswith(".app") else c["install"].get("app")
    path = Path("/Applications") / app if app else None
    receipts = c.get("uninstall", {}).get("pkgutil", [])
    new = json.loads(os.environ["CHANGES"])[token]
    oldfile, _ = m.paths(token)
    old = json.loads(oldfile.read_text()) if oldfile.exists() else None
    if not old or old["version"] == new["version"]:
        old = json.loads(Path("tests/previous.json").read_text()).get(token)
    if token in ("folia", "mirage"):
        policy = Path.home()/".config/threadonium-tap/clear-quarantine"
        policy.parent.mkdir(parents=True, exist_ok=True)
        policy.write_text(c["bundle_id"] + "\n")
    run("brew", "tap", "threadonium/tap", str(m.ROOT))
    run("brew", "trust", "threadonium/tap")
    root = Path(read("brew", "--repository", "threadonium/tap"))
    (root / "Casks").mkdir(exist_ok=True)
    file = root / "Casks" / f"{token}.rb"
    file.write_text(m.render(c, new))
    run("brew", "myapps", "list")
    run("brew", "install", "--cask", "--require-sha", full)
    check(new)
    remove()
    # The EgoLite CDN replaces the file at the same URL. Never pass the
    # new DMG to brew under an old checksum to simulate an upgrade.
    if old and c["release"].get("source") == "ego-cdn":
        if old["assets"]["arm64"]["url"] == new["assets"]["arm64"]["url"]:
            print("Rolling CDN URL: previous build unavailable for upgrade test")
            old = None
    if old:
        file.write_text(m.render(c, old))
        run("brew", "install", "--cask", "--require-sha", full)
        check(old)
        file.write_text(m.render(c, new))
        run("brew", "myapps", "outdated")
        run("brew", "myapps", "upgrade")
        check(new)
        remove()
