"""Real Homebrew extraction and removal, with locally built dummy apps and PKGs."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import hashlib
import os
import platform
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import manage as m


def run(*args, **kwargs):
    subprocess.run(args, check=True, **kwargs)


def fixture(fmt, kind):
    token = "tap-fixture-" + fmt.replace(".", "-") + "-" + kind
    folder = Path(token)
    nested = folder/"Nested"
    nested.mkdir(parents=True)
    name = token + ".app"
    target = "Nested/" + token + "." + kind
    receipt = "org.example." + token
    app = (nested if kind == "app" else Path("payload-" + token)) / name
    binary = app/"Contents/MacOS"
    binary.mkdir(parents=True)
    shutil.copy("/usr/bin/true", binary/"stub")
    (app/"Contents/Info.plist").write_text(
        f'<plist version="1.0"><dict><key>CFBundleIdentifier</key><string>{receipt}</string>'
        '<key>CFBundleExecutable</key><string>stub</string><key>CFBundlePackageType</key>'
        '<string>APPL</string><key>CFBundleShortVersionString</key><string>1.0</string></dict></plist>')
    if kind == "pkg":
        run("pkgbuild", "--root", app.parent, "--install-location", "/Applications",
            "--identifier", receipt, "--version", "1.0", folder/target)
    archive = Path(token + "." + fmt)
    if fmt == "dmg":
        run("hdiutil", "create", "-fs", "HFS+", "-srcfolder", folder, archive)
    elif fmt == "zip":
        run("zip", "-qr", archive.absolute(), "Nested", cwd=folder)
    else:
        run("tar", "czf", archive, "-C", folder, "Nested")
    c = dict(name=token, token=token, repo="threadonium/homebrew-tap", desc="Test only",
             min_macos="14.2", bundle_id=receipt,
             install=dict(type=kind, target=target, app=name), uninstall=dict(pkgutil=[receipt]))
    asset = dict(url=f"http://127.0.0.1:{server.server_port}/{archive}",
                 sha256=hashlib.sha256(archive.read_bytes()).hexdigest())
    code = m.render(c, dict(version="1.0", assets={"universal": asset}))
    Path("tap/Casks", token+".rb").write_text(code)
    return token


if __name__ == "__main__":
    if os.getenv("RUNNER_ENVIRONMENT") != "github-hosted" or platform.system() != "Darwin":
        sys.exit("Requires disposable GitHub-hosted macOS runner")
    with TemporaryDirectory() as temp:
        os.chdir(temp)
        Path("tap/Casks").mkdir(parents=True)
        shutil.copytree(m.ROOT/"cmd", "tap/cmd")
        with ThreadingHTTPServer(("127.0.0.1", 0), SimpleHTTPRequestHandler) as server:
            Thread(target=server.serve_forever, daemon=True).start()
            tokens = [fixture(f, k) for f in ("zip", "tar.gz", "dmg") for k in ("app", "pkg")]
            run("git", "init", "-b", "main", "tap")
            run("git", "-C", "tap", "add", ".")
            run("git", "-C", "tap", "-c", "user.name=test", "-c", "user.email=test@example.org",
                "commit", "-m", "Fixtures")
            run("brew", "tap", "threadonium/tap", Path("tap").absolute())
            run("brew", "trust", "threadonium/tap")
            policy = Path.home()/".config/threadonium-tap/clear-quarantine"
            policy.parent.mkdir(parents=True, exist_ok=True)
            policy.write_text("".join("org.example." + token + "\n" for token in tokens))
            run("brew", "myapps", "install", "--all")
            for token in tokens:
                app = Path("/Applications", token + ".app")
                assert app.is_dir(), app
                attrs = subprocess.check_output(["/usr/bin/xattr", app], text=True)
                assert "com.apple.quarantine" not in attrs.splitlines(), app
                run("brew", "uninstall", "--cask", "threadonium/tap/" + token)
                assert not app.exists(), app
            server.shutdown()
