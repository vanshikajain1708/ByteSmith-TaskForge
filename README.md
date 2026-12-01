# ByteSmith TaskForge

Automated pipeline that turns [pallets/click](https://github.com/pallets/click) (pinned to tag `8.1.8`,
commit `934813e4d421071a1b3db3973c02fe2721359a6e`) into **validated, Harbor-format coding tasks**.

## How it works

1. **Pin** – clone click and check out the baseline tag; the commit SHA is recorded in every task.
2. **Inject** – AST-based mutation operators (comparison flip, boolean-operator swap, return-bool flip,
   off-by-one) plant a realistic one-line regression in `src/click/*.py`.
3. **Filter** – the full click test suite runs; a bug is kept only if it breaks a small, specific set of
   tests (1-15). Bugs that break nothing, or break everything, are rejected.
4. **Package** – each kept bug becomes a Harbor task folder:
   `task.toml`, `instruction.md`, `environment/Dockerfile` (+ `bug.patch`), `tests/test.sh`
   (+ pristine test files), `solution/solve.sh` (+ `fix.patch`).
5. **Validate** – every task is re-checked independently in three states:
   baseline passes -> with bug the target tests FAIL -> with reference fix they PASS again.
6. **Report** – `REPORT.md` summarises variation (bug type, file, difficulty) and validation results.

## Why tasks are different, reliable and repeatable

- **Different:** 4 bug operators x many files/lines; difficulty is derived from how many tests fail
  (loud bug = easy, single failing test = hard); hint level in `instruction.md` shrinks with difficulty.
- **Reliable:** nothing is published unless fail-before / pass-after is verified. The verifier restores pristine
  test files, so editing tests cannot earn reward. Git history is removed in the image so the original code
  cannot be recovered from `git log`.
- **Repeatable:** pinned commit + seeded sampling + task IDs hashed from (commit, file, line, operator).
  Same seed => same task IDs.

## Run it

```bash
python -m venv .venv && .venv\Scripts\activate      # Windows (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
git config --global core.autocrlf false            # important on Windows, BEFORE the first clone
python -m taskforge all --count 10 --seed 42       # generate + validate + report
```

Individual steps: `python -m taskforge generate|validate|report`.
Output: `tasks/<task-id>/` (Harbor packages), `tasks/manifest.json`, `tasks/validation.json`, `REPORT.md`.

## Notes / limitations

- Local validation uses pytest directly; the generated `environment/Dockerfile` is the one Harbor builds.
- `HARBOR_SCHEMA_VERSION` in `taskforge/config.py` should match the Harbor version in use.
