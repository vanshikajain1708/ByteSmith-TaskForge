"""Summarise generated tasks into REPORT.md (evidence of variation + validation)."""
import json
from collections import Counter
from . import config


def build_report():
    manifest = json.loads((config.TASKS_DIR / "manifest.json").read_text(encoding="utf-8"))
    vpath = config.TASKS_DIR / "validation.json"
    val = {v["task_id"]: v for v in json.loads(vpath.read_text(encoding="utf-8"))} if vpath.exists() else {}
    n_valid = sum(1 for v in val.values() if v["valid"])
    lines = ["# TaskForge report", "",
             f"- Target: `{config.REPO_URL}` @ `{config.BASELINE_TAG}` (`{manifest[0]['base_commit'] if manifest else '?'}`)",
             f"- Tasks generated: **{len(manifest)}**",
             f"- Tasks validated (baseline passes, bug fails, fix passes): **{n_valid}/{len(val)}**", "",
             "## Variation", ""]
    for title, key in [("Bug type", "operator"), ("Source file", "source_file"), ("Difficulty", "difficulty")]:
        lines.append(f"**{title}**: " + ", ".join(f"{k} x{v}" for k, v in sorted(Counter(t[key] for t in manifest).items())))
        lines.append("")
    lines += ["## Tasks", "", "| Task | Difficulty | Bug type | Location | Failing tests | Valid |", "|---|---|---|---|---|---|"]
    for t in manifest:
        ok = "yes" if val.get(t["task_id"], {}).get("valid") else ("no" if t["task_id"] in val else "-")
        lines.append(f"| {t['task_id']} | {t['difficulty']} | {t['operator']} | {t['source_file']}:{t['source_line']} "
                     f"| {len(t['fail_to_pass'])} | {ok} |")
    (config.ROOT / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return "\n".join(lines)
