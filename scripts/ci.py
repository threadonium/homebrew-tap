"""Separate release discovery from unprivileged macOS tests and publishing."""
import json
import os
import subprocess
import sys

import manage as m


def output(name, obj):
    with open(os.environ["GITHUB_OUTPUT"], "a") as f:
        print(name + "=" + json.dumps(obj, separators=(",", ":")), file=f)


def architectures(lock):
    return m.ARCHES if "universal" in lock["assets"] else lock["assets"].keys()


def plan():
    name = os.environ.get("APP")
    pending, failed = m.prepare([name] if name else m.tokens(), os.getenv("VERIFY") == "true")
    matrix = [{"app": t, "arch": arch} for t, lock in pending.items() for arch in architectures(lock)]
    output("changes", pending)
    output("failed", failed)
    output("matrix", matrix)
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
        print("### 待测试版本", file=f)
        for token, lock in pending.items():
            print("-", token, lock["version"], file=f)
        if not pending:
            print("没有待测试版本。", file=f)
        if failed:
            print("检查失败", ", ".join(failed), file=f)


def publish(changes):
    # Only the discovery job supplies data. Never run code or import files from test runners.
    endpoint = "repos/{GITHUB_REPOSITORY}/actions/runs/{GITHUB_RUN_ID}/jobs?per_page=100"
    raw = subprocess.check_output(["gh", "api", "--paginate", "--slurp", endpoint.format(**os.environ)])
    passed = {j["name"] for page in json.loads(raw) for j in page["jobs"]
              if j["conclusion"] == "success"}
    for token, lock in changes.items():
        if all(f"verify {token} {arch}" in passed for arch in architectures(lock)):
            m.write(token, lock)
            print("Verified", token, lock["version"])
        else:
            print("Skipped", token, "missing successful jobs")
    m.catalog()


if __name__ == "__main__":
    if sys.argv[1] == "plan":
        plan()
    elif sys.argv[1] == "publish":
        publish(json.loads(os.environ["CHANGES"]))
    elif sys.argv[1] == "stage":
        token = os.environ["APP"]
        m.write(token, json.loads(os.environ["CHANGES"])[token])
