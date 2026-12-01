"""ByteSmith TaskForge dashboard.  Run:  streamlit run app.py"""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
TASKS = ROOT / "tasks"

st.set_page_config(page_title="ByteSmith TaskForge", page_icon="🔨", layout="wide")


@st.cache_data
def load():
    manifest = json.loads((TASKS / "manifest.json").read_text(encoding="utf-8"))
    vpath = TASKS / "validation.json"
    val = {v["task_id"]: v for v in json.loads(vpath.read_text(encoding="utf-8"))} if vpath.exists() else {}
    rows = []
    for t in manifest:
        v = val.get(t["task_id"], {})
        rows.append({
            "task": t["task_id"], "difficulty": t["difficulty"], "bug type": t["operator"],
            "file": t["source_file"].replace("src/click/", ""), "line": t["source_line"],
            "function": t["function"], "failing tests": len(t["fail_to_pass"]),
            "baseline passes": v.get("baseline_pass"), "bug fails": v.get("bug_fails"),
            "fix passes": v.get("fix_passes"), "valid": v.get("valid"),
        })
    return manifest, pd.DataFrame(rows)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else "(missing)"


st.title("🔨 ByteSmith TaskForge")
st.caption("Validated, Harbor-format coding tasks generated from pallets/click")

if not (TASKS / "manifest.json").exists():
    st.error("No tasks found. Run:  python -m taskforge all --count 10 --seed 42")
    st.stop()

manifest, df = load()
by_id = {t["task_id"]: t for t in manifest}

c1, c2, c3, c4 = st.columns(4)
c1.metric("Tasks generated", len(df))
c2.metric("Validated", f"{int(df['valid'].fillna(False).sum())}/{len(df)}")
c3.metric("Bug types", df["bug type"].nunique())
c4.metric("Source files", df["file"].nunique())

st.subheader("Variation across tasks")
a, b, c = st.columns(3)
a.markdown("**Bug type**"); a.bar_chart(df["bug type"].value_counts())
b.markdown("**Difficulty**"); b.bar_chart(df["difficulty"].value_counts())
c.markdown("**Source file**"); c.bar_chart(df["file"].value_counts())

st.subheader("Tasks")
levels = st.multiselect("Filter by difficulty", ["easy", "medium", "hard"], default=["easy", "medium", "hard"])
view = df[df["difficulty"].isin(levels)]
st.dataframe(view, width="stretch", hide_index=True)

st.subheader("Task detail")
if view.empty:
    st.info("No tasks match the filter.")
    st.stop()
task_id = st.selectbox("Select a task", view["task"].tolist())
t, d = by_id[task_id], TASKS / task_id

m1, m2, m3, m4 = st.columns(4)
m1.metric("Difficulty", t["difficulty"])
m2.metric("Bug type", t["operator"])
m3.metric("Location", f"{t['source_file'].replace('src/click/', '')}:{t['source_line']}")
m4.metric("Failing tests", len(t["fail_to_pass"]))

st.markdown("**Validation (3-state check)**")
v = df[df["task"] == task_id].iloc[0]
v1, v2, v3 = st.columns(3)
v1.success("1. Baseline passes") if v["baseline passes"] else v1.error("1. Baseline passes")
v2.success("2. With bug: tests FAIL") if v["bug fails"] else v2.error("2. With bug: tests FAIL")
v3.success("3. With fix: tests PASS") if v["fix passes"] else v3.error("3. With fix: tests PASS")

tab1, tab2, tab3, tab4, tab5 = st.tabs(["Instruction", "Injected bug", "Reference fix", "Tests", "Dockerfile / task.toml"])
with tab1:
    st.markdown(read(d / "instruction.md"))
with tab2:
    st.caption(f"`{t['original_line']}`  →  `{t['mutated_line']}`")
    st.code(read(d / "environment" / "bug.patch"), language="diff")
with tab3:
    st.code(read(d / "solution" / "fix.patch"), language="diff")
with tab4:
    st.markdown("**Tests that must go from FAIL to PASS**")
    st.code("\n".join(t["fail_to_pass"]))
    st.markdown("**Verifier script**")
    st.code(read(d / "tests" / "test.sh"), language="bash")
with tab5:
    st.code(read(d / "environment" / "Dockerfile"), language="dockerfile")
    st.code(read(d / "task.toml"), language="toml")
