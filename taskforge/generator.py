"""Generate tasks: inject a bug, keep it only if it breaks a small, specific set of tests."""
import ast
import hashlib
import json
import random
from collections import Counter

from . import config, repo as repo_mod
from .mutators import find_mutations, apply_mutation
from .packager import make_diff, write_task
from .runner import run_pytest


def enclosing_function(source, line):
    best = "<module>"
    for n in ast.walk(ast.parse(source)):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.lineno <= line <= n.end_lineno:
            best = n.name
    return best


def difficulty_for(n_failing):
    if n_failing >= 6:
        return "easy"       # loud bug, many symptoms
    if n_failing >= 2:
        return "medium"
    return "hard"           # a single failing test: quiet, hard to localise


def generate(count=10, seed=42, max_candidates=80, log=print):
    repo, sha = repo_mod.ensure_repo()
    base = run_pytest(repo, parallel=True)
    base_failed = set(base["failed"])
    log(f"[baseline] commit {sha[:10]} | failing at baseline: {len(base_failed)}")

    candidates = []
    for f in sorted((repo / "src" / "click").glob("*.py")):
        if f.name in config.SKIP_FILES:
            continue
        rel = f"src/click/{f.name}"
        src = f.read_text(encoding="utf-8")
        candidates += list(find_mutations(rel, src))
    candidates.sort(key=lambda m: (m.file, m.line, m.operator))
    random.Random(seed).shuffle(candidates)
    log(f"[candidates] {len(candidates)} possible bug sites")

    quota_op = count // 4 + 1
    quota_file = max(2, count // 4)
    per_op, per_file, made, tried = Counter(), Counter(), [], 0

    for m in candidates:
        if len(made) >= count or tried >= max_candidates:
            break
        if per_op[m.operator] >= quota_op or per_file[m.file] >= quota_file:
            continue
        tried += 1
        path = repo / m.file
        original = path.read_text(encoding="utf-8")
        mutated = apply_mutation(original, m)
        try:
            compile(mutated, m.file, "exec")
            path.write_text(mutated, encoding="utf-8", newline="")
            res = run_pytest(repo, parallel=True)
        finally:
            path.write_text(original, encoding="utf-8", newline="")

        failing = sorted(set(res["failed"]) - base_failed)
        if res["errors"] or not (1 <= len(failing) <= config.MAX_FAILING_TESTS):
            log(f"  skip {m.file}:{m.line} {m.operator} -> {len(failing)} failing")
            continue

        # Re-check exactly the way the verifier/validator will run (sequential, same test files) so
        # OS-specific baseline failures (e.g. Windows-only tests) are recorded and deselected.
        test_files = sorted({t.split("::")[0].split("/")[-1] for t in failing})
        chk_args = [f"tests/{f}" for f in test_files] + [a for d in sorted(base_failed) for a in ("--deselect", d)]
        chk = run_pytest(repo, chk_args)
        extra = set(chk["failed"]) - base_failed
        if chk["errors"] or set(failing) & extra:
            log(f"  skip {m.file}:{m.line} {m.operator} -> target tests unstable at baseline")
            continue
        baseline_failures = sorted(base_failed | extra)

        tid = hashlib.sha1(f"{sha}:{m.file}:{m.line}:{m.operator}".encode()).hexdigest()[:6]
        task_id = f"click-{m.operator.replace('_', '-')}-{tid}"
        spec = {
            "task_id": task_id, "operator": m.operator, "source_file": m.file,
            "source_line": m.line, "function": enclosing_function(original, m.line),
            "original_line": m.original_line.strip(), "mutated_line": m.mutated_line.strip(),
            "base_commit": sha, "difficulty": difficulty_for(len(failing)),
            "fail_to_pass": failing,
            "reasons": {t: res["failed"][t] for t in failing},
            "test_files": test_files,
            "baseline_failures": baseline_failures,
        }
        write_task(task_id, spec, make_diff(m.file, original, mutated),
                   make_diff(m.file, mutated, original), repo)
        per_op[m.operator] += 1
        per_file[m.file] += 1
        made.append(spec)
        log(f"  OK   {task_id} [{spec['difficulty']}] {m.file}:{m.line} ({len(failing)} tests fail)")

    config.TASKS_DIR.mkdir(exist_ok=True)
    (config.TASKS_DIR / "manifest.json").write_text(json.dumps(made, indent=2), encoding="utf-8")
    log(f"[done] generated {len(made)} tasks from {tried} candidates")
    return made
