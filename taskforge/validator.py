"""Independent validation of each task package:
   1) baseline passes  2) with bug.patch the tests FAIL  3) with fix.patch they PASS again."""
import json
import subprocess

from . import config, repo as repo_mod
from .runner import run_pytest


def _git_apply(repo, patch_file):
    p = subprocess.run(["git", "apply", "--whitespace=nowarn", str(patch_file)], cwd=repo,
                       capture_output=True, text=True)
    return p.returncode == 0


def validate_task(task_dir, repo):
    spec = json.loads((task_dir / "tests" / "spec.json").read_text(encoding="utf-8"))
    files = [f"tests/{f}" for f in spec["test_files"]]
    deselect = [a for d in spec["baseline_failures"] for a in ("--deselect", d)]
    args = files + deselect
    result = {"task_id": spec["task_id"], "baseline_pass": False, "bug_fails": False,
              "fix_passes": False, "valid": False}
    try:
        repo_mod.run(["git", "checkout", "-q", "-f", "--", "src"], cwd=repo)
        result["baseline_pass"] = run_pytest(repo, args)["rc"] == 0

        if _git_apply(repo, task_dir / "environment" / "bug.patch"):
            r = run_pytest(repo, args)
            result["bug_fails"] = r["rc"] != 0 and set(spec["fail_to_pass"]) <= set(r["failed"])
            if _git_apply(repo, task_dir / "solution" / "fix.patch"):
                result["fix_passes"] = run_pytest(repo, args)["rc"] == 0
    finally:
        repo_mod.run(["git", "checkout", "-q", "-f", "--", "src"], cwd=repo)
    result["valid"] = all([result["baseline_pass"], result["bug_fails"], result["fix_passes"]])
    return result


def validate_all(log=print):
    repo, _ = repo_mod.ensure_repo()
    results = []
    for d in sorted(p for p in config.TASKS_DIR.iterdir() if (p / "task.toml").exists()):
        r = validate_task(d, repo)
        results.append(r)
        log(f"  {'PASS' if r['valid'] else 'FAIL'}  {r['task_id']}  "
            f"(baseline={r['baseline_pass']} bug_fails={r['bug_fails']} fix_passes={r['fix_passes']})")
    (config.TASKS_DIR / "validation.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    log(f"[validation] {sum(r['valid'] for r in results)}/{len(results)} tasks valid")
    return results
