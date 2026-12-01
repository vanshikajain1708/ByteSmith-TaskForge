"""Write one Harbor-format task package to disk."""
import difflib
import json
import shlex
import shutil
from pathlib import Path
from . import config


def make_diff(rel_file, before, after):
    return "".join(difflib.unified_diff(
        before.splitlines(keepends=True), after.splitlines(keepends=True),
        fromfile=f"a/{rel_file}", tofile=f"b/{rel_file}"))


def build_instruction(spec):
    fails = spec["fail_to_pass"]
    shown = "\n".join(f"- `{t}`" + (f" ({spec['reasons'][t][:160]})" if spec["reasons"].get(t) else "")
                      for t in fails[:5])
    more = f"\n- ...and {len(fails) - 5} more" if len(fails) > 5 else ""
    hint = ""
    if spec["difficulty"] == "easy":
        hint = f"\nThe problem is located in `{spec['source_file']}`, in `{spec['function']}`.\n"
    elif spec["difficulty"] == "medium":
        hint = f"\nThe problem is located somewhere in `{spec['source_file']}`.\n"
    return f"""# Fix a regression in Click

The Click command line library is checked out at `/app` (source in `/app/src/click`).
A recent change introduced a regression: behaviour that used to work is now broken,
and these tests currently fail:

{shown}{more}
{hint}
## Your task

Find the root cause and fix it in the library source code.

## Rules

- Change only files under `/app/src/click`. Do not modify the tests.
- Make the failing tests pass without breaking the rest of the test suite.
- Keep the fix minimal and in the style of the surrounding code.
"""


def build_dockerfile(sha):
    return f"""FROM {config.DOCKER_BASE_IMAGE}

RUN apt-get update && apt-get install -y --no-install-recommends git patch \\
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
RUN git clone {config.REPO_URL} /app && git checkout {sha}

# Inject the regression, then drop git history so the original code cannot be recovered.
COPY bug.patch /tmp/bug.patch
RUN patch -p1 < /tmp/bug.patch && rm /tmp/bug.patch && rm -rf /app/.git

RUN pip install --no-cache-dir -e . pytest
"""


def build_task_toml(task_id, spec):
    tags = ", ".join(f'"{t}"' for t in ["python", "click", "debugging", spec["operator"]])
    return f"""schema_version = "{config.HARBOR_SCHEMA_VERSION}"

[task]
name = "bytesmith/{task_id}"
description = "Fix a one-line regression ({spec['operator']}) in pallets/click"

[metadata]
author_name = "ByteSmith"
difficulty = "{spec['difficulty']}"
category = "debugging"
tags = [{tags}]
operator = "{spec['operator']}"
source_file = "{spec['source_file']}"
source_line = {spec['source_line']}
base_repo = "{config.REPO_URL}"
base_tag = "{config.BASELINE_TAG}"
base_commit = "{spec['base_commit']}"

[verifier]
timeout_sec = 600.0

[agent]
timeout_sec = 1200.0

[environment]
build_timeout_sec = 900.0
cpus = 1
memory_mb = 2048
storage_mb = 10240
"""


def build_test_sh(spec):
    files = " ".join(f"tests/{f}" for f in spec["test_files"])
    deselect = " ".join(f"--deselect {shlex.quote(d)}" for d in spec["baseline_failures"])
    return f"""#!/bin/bash
# Verifier: restore pristine test files, run them, write reward (1 = all pass, 0 = otherwise).
mkdir -p /logs/verifier
cd /app
cp -r /tests/files/. /app/tests/
python -m pytest -q -p no:cacheprovider -W ignore {files} {deselect} > /logs/verifier/pytest.log 2>&1
if [ $? -eq 0 ]; then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi
"""


def write_task(task_id, spec, bug_patch, fix_patch, repo_path):
    d = config.TASKS_DIR / task_id
    if d.exists():
        shutil.rmtree(d)
    (d / "environment").mkdir(parents=True)
    (d / "tests" / "files").mkdir(parents=True)
    (d / "solution").mkdir()

    (d / "task.toml").write_text(build_task_toml(task_id, spec), encoding="utf-8", newline="\n")
    (d / "instruction.md").write_text(build_instruction(spec), encoding="utf-8", newline="\n")
    (d / "environment" / "Dockerfile").write_text(build_dockerfile(spec["base_commit"]), encoding="utf-8", newline="\n")
    (d / "environment" / "bug.patch").write_text(bug_patch, encoding="utf-8", newline="\n")
    (d / "solution" / "fix.patch").write_text(fix_patch, encoding="utf-8", newline="\n")
    (d / "solution" / "solve.sh").write_text("#!/bin/bash\ncd /app && patch -p1 < /solution/fix.patch\n", encoding="utf-8", newline="\n")
    (d / "tests" / "test.sh").write_text(build_test_sh(spec), encoding="utf-8", newline="\n")
    for f in spec["test_files"] + ["conftest.py"]:
        src = repo_path / "tests" / f
        if src.exists():
            shutil.copy(src, d / "tests" / "files" / f)
    (d / "tests" / "spec.json").write_text(json.dumps(spec, indent=2), encoding="utf-8", newline="\n")
    return d
