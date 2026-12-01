"""Run pytest against a checkout and parse failures."""
import os
import re
import shutil
import subprocess
import sys
from . import config

try:
    import xdist  # noqa: F401
    HAS_XDIST = True
except ImportError:
    HAS_XDIST = False



def _purge_pycache(repo):
    for d in (repo / "src").rglob("__pycache__"):
        shutil.rmtree(d, ignore_errors=True)


def run_pytest(repo, args=(), parallel=False, timeout=900):
    env = dict(os.environ)
    env["PYTHONPATH"] = str(repo / "src")
    env["PYTHONDONTWRITEBYTECODE"] = "1"   # same-size edits (e.g. "+ 1" -> "- 1") must not hit a stale .pyc
    _purge_pycache(repo)
    cmd = [sys.executable, "-m", "pytest", *config.PYTEST_FLAGS, "--tb=no", "-rfE", *args]
    if parallel and HAS_XDIST:
        cmd += ["-n", "auto"]
    p = subprocess.run(cmd, cwd=repo, env=env, capture_output=True, text=True, timeout=timeout)
    failed, errors = {}, 0
    for line in p.stdout.splitlines():
        if line.startswith("FAILED "):
            # test ids may contain spaces (e.g. "test_x[a-cat 0]"), so split on the " - " reason separator
            test_id, _, reason = line[len("FAILED "):].strip().partition(" - ")
            failed[test_id.strip()] = reason.strip()
        elif line.startswith("ERROR "):
            errors += 1
    return {"rc": p.returncode, "failed": failed, "errors": errors, "stdout": p.stdout}
