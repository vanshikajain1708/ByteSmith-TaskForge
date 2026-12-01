"""Clone and pin the target repository."""
import subprocess
from . import config


def run(cmd, cwd=None, check=True):
    return subprocess.run(cmd, cwd=cwd, check=check, capture_output=True, text=True)


def ensure_repo():
    """Clone click (if needed), check out the pinned tag, return (path, commit_sha)."""
    config.WORKSPACE.mkdir(exist_ok=True)
    path = config.WORKSPACE / "click"
    if not path.exists():
        run(["git", "clone", "-q", config.REPO_URL, str(path)])
    run(["git", "checkout", "-q", "-f", config.BASELINE_TAG], cwd=path)
    run(["git", "clean", "-fdq"], cwd=path)
    sha = run(["git", "rev-parse", "HEAD"], cwd=path).stdout.strip()
    return path, sha
