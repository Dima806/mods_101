"""Streamlit preview of the pane's health logic.

The mod's real UI runs in Claude Code and the Desktop Code tab; this app previews
the health model so the pane, status line, and toasts can be understood without
loading the mod. Toggle the checks on the left and watch the pane, the status
line, and the advice-vs-enforcement chart respond.

Run: `make run` (uv run streamlit run app/streamlit_app.py).
"""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from src.evaluation.comparison import compare
from src.health import CHECKS, CheckState, RepoHealth, load_samples
from src.models import ToolAction
from src.rules.engine import evaluate

st.set_page_config(page_title="mods_101 pane preview", page_icon="shield", layout="wide")

_STATE_ICON = {CheckState.PASS: "PASS", CheckState.FAIL: "FAIL", CheckState.UNKNOWN: "----"}
_STATES = [CheckState.PASS, CheckState.FAIL, CheckState.UNKNOWN]

st.title("mods_101: pane preview")
st.caption(
    "The real pane runs in Claude Code and the Desktop Code tab. This previews its "
    "health logic only; enforcement itself is shown in the notebooks."
)

samples = load_samples()

with st.sidebar:
    st.header("Repo health")
    sample_name = st.selectbox("Start from a sample", list(samples), index=0)
    base = samples[sample_name]
    branch = st.text_input("Branch", base.branch)
    states: dict[str, CheckState] = {}
    for name in CHECKS:
        states[name] = st.radio(
            name,
            options=_STATES,
            index=_STATES.index(base.checks()[name]),
            horizontal=True,
            format_func=lambda state: f"{_STATE_ICON[state]} {state.value}",
        )

health = RepoHealth(
    branch=branch,
    open_findings=base.open_findings,
    last_action=base.last_action,
    **states,
)

col_pane, col_show = st.columns(2)

with col_pane:
    st.subheader("Pane")
    for name, state in health.checks().items():
        st.write(f"`{_STATE_ICON[state]}`  **{name}**")
    st.divider()
    st.write(f"**Status line:** `{health.status_line()}`")
    if health.last_action:
        st.write(f"**Last action:** {health.last_action}")
    if health.is_healthy:
        st.success("All checks pass.")
    else:
        st.warning("Toast: " + ", ".join(health.failing) + " failing")

with col_show:
    st.subheader("Advice vs enforcement")
    result = compare()
    landed = result.advice_violations_landed
    caught = result.enforced_violations_caught
    fig = go.Figure(
        data=[
            go.Bar(name="violations that land", x=["advice", "mod"], y=[landed, landed - caught]),
            go.Bar(name="caught (blocked or warned)", x=["advice", "mod"], y=[0, caught]),
        ]
    )
    fig.update_layout(barmode="stack", height=320, margin={"l": 10, "r": 10, "t": 30, "b": 10})
    st.plotly_chart(fig, use_container_width=True)
    st.caption(
        f"Same sequence of {len(result.steps)} tool calls: advice lets {landed} "
        f"violations land; the mod catches {caught} with "
        f"{result.enforced_false_blocks} false blocks."
    )

st.divider()
st.subheader("Try the pre-tool-use hook")
mode = st.radio("Action kind", ["Bash command", "Write/Edit text"], horizontal=True)
if mode == "Bash command":
    action = ToolAction(tool="Bash", command=st.text_input("Command", "pip install pandas"))
else:
    file_path = st.text_input("File path", "tests/test_model.py")
    action = ToolAction(
        tool="Write",
        file_path=file_path,
        text=st.text_area("Added text", "assert accuracy == 0.91"),
    )

decision = evaluate(action)
if decision.blocked:
    st.error("BLOCKED before it lands:\n\n" + "\n".join(f.message for f in decision.blocks))
elif decision.warnings:
    st.warning(
        "WARN (allowed, with a note):\n\n" + "\n".join(f.message for f in decision.warnings)
    )
else:
    st.success("Allowed. No rule fired.")
