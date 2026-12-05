"""Streamlit page for source-backed ROS 2 / Gazebo / SLAM / Nav2 research."""
from __future__ import annotations

import json
import os
from typing import Any
from urllib.parse import urlparse

import streamlit as st

from olostep_research import (
    OlostepResearchError,
    is_research_enabled,
    run_robotics_research,
)

st.set_page_config(
    page_title="Olostep Robotics Research | RoboFix Edge 2.0",
    page_icon="🌐",
    layout="wide",
)


def _configured_api_key() -> str:
    key = os.getenv("OLOSTEP_API_KEY", "")
    try:
        key = st.secrets.get("OLOSTEP_API_KEY", key)
    except Exception:
        # No Streamlit secrets file is a normal local-development setup.
        pass
    return str(key or "").strip()


def _session_diagnostic_evidence() -> str:
    """Collect only evidence already present in this Streamlit session."""
    pieces: list[str] = []
    live_results: Any = st.session_state.get("live_results")
    live_faults: Any = st.session_state.get("live_faults")
    telemetry: Any = st.session_state.get("telemetry_assessments")

    if isinstance(live_results, dict):
        pieces.append("ROS 2 resource discovery:\n" + json.dumps(live_results, indent=2, default=str))
    if isinstance(live_faults, list) and live_faults:
        pieces.append("Configured detector findings:\n" + json.dumps(live_faults, indent=2, default=str))
    if isinstance(telemetry, dict) and telemetry:
        pieces.append("Telemetry assessments:\n" + json.dumps(telemetry, indent=2, default=str))

    return "\n\n".join(pieces)[:12000]


def _render_list(title: str, items: Any, empty_text: str) -> None:
    st.markdown("#### " + title)
    if not isinstance(items, list) or not items:
        st.caption(empty_text)
        return
    for item in items:
        st.markdown("- " + str(item))


st.title("🌐 Robotics Web Research")
st.caption(
    "Olostep Answers API · Live web research for ROS 2, Gazebo, SLAM Toolbox and Nav2 · "
    "Evidence stays separate from robot telemetry"
)

st.info(
    "This is a research assistant, not a robot controller or an autonomous repair tool. "
    "It does not execute suggested checks, publish ROS messages, or change the simulation."
)

api_key = _configured_api_key()
eligibility_confirmed = (
    os.getenv("OLOSTEP_ELIGIBILITY_CONFIRMED", "").strip().lower() == "true"
)
research_enabled = is_research_enabled(api_key, eligibility_confirmed)
if not eligibility_confirmed:
    st.warning(
        "Olostep research is locked. Its Terms contain conflicting age-eligibility "
        "clauses, and its Privacy Policy says the services are not directed to people "
        "under 18. Do not register, redeem credits, create an API key or make API "
        "requests as a minor until Olostep confirms eligibility in writing and a "
        "parent or guardian has given express permission. The eligibility gate must "
        "remain off until both conditions are satisfied."
    )
elif not api_key:
    st.info("Eligibility is confirmed, but OLOSTEP_API_KEY is not configured privately.")

session_evidence = _session_diagnostic_evidence()
with st.form("olostep_robotics_research_form"):
    question = st.text_area(
        "What robotics question should Olostep research?",
        value=(
            "A Nav2 lifecycle node remains unconfigured after startup. "
            "What are the documented causes and which read-only checks can help isolate it?"
        ),
        height=110,
        max_chars=1200,
        help="Ask one focused question. The result includes source URLs returned by Olostep.",
    )
    attach_session = st.checkbox(
        "Attach ROS 2 diagnostics and telemetry already collected in this app session",
        value=False,
        disabled=not bool(session_evidence),
    )
    with st.expander("Preview attached session evidence", expanded=False):
        if session_evidence:
            st.code(session_evidence[:12000])
        else:
            st.caption("No diagnostic or telemetry evidence is stored in this app session yet.")
    submitted = st.form_submit_button(
        "Research with Olostep",
        type="primary",
        use_container_width=True,
        disabled=not research_enabled,
    )

if submitted:
    if not question.strip():
        st.error("Enter a question before starting research.")
    else:
        evidence = session_evidence if attach_session else ""
        with st.spinner("Researching current web sources with Olostep…"):
            try:
                result = run_robotics_research(
                    question=question,
                    diagnostic_evidence=evidence,
                    api_key=api_key,
                )
                st.session_state["olostep_robotics_research_latest"] = result
            except (OlostepResearchError, ValueError) as exc:
                st.error(str(exc))

result = st.session_state.get("olostep_robotics_research_latest")
if isinstance(result, dict):
    answer = result.get("answer", {})
    if not isinstance(answer, dict):
        answer = {}
    st.divider()
    st.markdown("### Research result")
    st.markdown(answer.get("summary", "No summary was returned."))
    _render_list(
        "Evidence-based findings",
        answer.get("evidence_based_findings"),
        "No separate findings were returned.",
    )
    _render_list(
        "Possible explanations (not confirmed faults)",
        answer.get("possible_explanations"),
        "No possible explanations were returned.",
    )
    _render_list(
        "Safe, read-only checks",
        answer.get("safe_read_only_checks"),
        "No read-only checks were returned.",
    )
    _render_list(
        "Limitations",
        answer.get("limitations"),
        "No additional limitations were returned. Independently verify advice before acting.",
    )

    sources = result.get("sources", [])
    st.markdown("#### Sources returned by Olostep")
    safe_count = 0
    if isinstance(sources, list):
        for source in sources:
            if not isinstance(source, str):
                continue
            parsed = urlparse(source)
            if parsed.scheme == "https" and parsed.netloc:
                safe_count += 1
                st.markdown(f"{safe_count}. [{parsed.netloc}]({source})")
    if not safe_count:
        st.caption("Olostep did not return any valid HTTPS source URLs for this response.")
    if result.get("request_id"):
        st.caption("Olostep request ID: " + str(result["request_id"]))

st.divider()
st.caption(
    "Credit note: Olostep's Answers documentation lists 20 credits per request. "
    "The 5,000-credit Homingo perk would therefore cover about 250 Answers requests "
    "at that published rate; check the account balance because provider pricing can change."
)
st.caption(
    "Human review required: source-backed web research can still be incomplete or wrong. "
    "It does not establish a robot fault, validate a repair, or certify safe operation."
)
