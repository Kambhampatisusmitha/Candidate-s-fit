import base64
import os

import plotly.graph_objects as go
import requests
import streamlit as st

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

BACKEND_URL = os.getenv("BACKEND_URL", "https://candidate-fit-backend.onrender.com")

CATEGORIES = {
    "skills_match":         "Skills Match",
    "experience_relevance": "Experience Relevance",
    "role_alignment":       "Role Alignment",
    "project_relevance":    "Project Relevance",
    "domain_expertise":     "Domain Expertise",
    "education_alignment":  "Education Alignment",
    "technical_depth":      "Technical Depth",
    "leadership_seniority": "Leadership & Seniority",
    "achievements":         "Achievements",
    "risk_factors":         "Risk Factors",
}

# ---------------------------------------------------------------------------
# Page setup
# ---------------------------------------------------------------------------

st.set_page_config(page_title="Resume Evaluator", layout="wide", page_icon="📋")

for key, default in {
    "jd_id": None, "jd_bytes": None, "jd_name": None,
    "resume_id": None, "resume_bytes": None, "resume_name": None,
    "evaluations": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ---------------------------------------------------------------------------
# Utility functions
# ---------------------------------------------------------------------------

def upload_pdf(file_bytes: bytes, filename: str, doc_type: str) -> dict:
    resp = requests.post(
        f"{BACKEND_URL}/upload_pdf",
        files={"file": (filename, file_bytes, "application/pdf")},
        data={"type": doc_type},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()


IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".webp"}

def _is_image(filename: str) -> bool:
    import os
    return os.path.splitext(filename)[1].lower() in IMAGE_EXTENSIONS

def preview_file(file_bytes: bytes, filename: str):
    if _is_image(filename):
        st.image(file_bytes, use_container_width=True)
    else:
        b64 = base64.b64encode(file_bytes).decode()
        st.markdown(
            f'<iframe src="data:application/pdf;base64,{b64}" '
            f'width="100%" height="500" '
            f'style="border:1px solid #ddd; border-radius:6px;"></iframe>',
            unsafe_allow_html=True,
        )


def score_color(score: float, max_val: float = 10.0) -> str:
    pct = score / max_val
    if pct >= 0.7:
        return "#00cc44"
    if pct >= 0.4:
        return "#ffa500"
    return "#ff4b4b"


def score_emoji(score: float) -> str:
    if score >= 7:
        return "🟢"
    if score >= 4:
        return "🟡"
    return "🔴"


def gauge(value: float, max_val: float, title: str, height: int = 300) -> go.Figure:
    color = score_color(value, max_val)
    step = max_val / 5
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        domain={"x": [0, 1], "y": [0, 1]},
        title={"text": title, "font": {"size": 16}},
        number={"suffix": f"/{int(max_val)}", "font": {"size": 36, "color": color}},
        gauge={
            "axis": {
                "range": [0, max_val],
                "tickwidth": 1,
                "tickcolor": "#888",
                "tickvals": [round(i * step, 1) for i in range(6)],
            },
            "bar": {"color": color, "thickness": 0.25},
            "bgcolor": "white",
            "borderwidth": 1,
            "bordercolor": "#ddd",
            "steps": [
                {"range": [0,              max_val * 0.4], "color": "#ffe5e5"},
                {"range": [max_val * 0.4,  max_val * 0.7], "color": "#fff3e0"},
                {"range": [max_val * 0.7,  max_val],       "color": "#e5f9ed"},
            ],
        },
    ))
    fig.update_layout(height=height, margin=dict(t=60, b=10, l=20, r=20))
    return fig


def render_analysis(ev: dict):
    st.markdown(ev["reasoning"])

    if ev.get("strengths"):
        st.markdown("")
        st.markdown("**Strengths**")
        for item in ev["strengths"]:
            st.markdown(f"- {item}")

    if ev.get("concerns"):
        st.markdown("")
        st.markdown("**Concerns**")
        for item in ev["concerns"]:
            st.markdown(f"- {item}")

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

# Clear stale evaluations if they're in the old string format (pre-structured output)
if st.session_state.evaluations:
    first = next(iter(st.session_state.evaluations.values()))
    if not isinstance(first, dict):
        st.session_state.evaluations = None

scores = (
    {cat: ev["score"] for cat, ev in st.session_state.evaluations.items()}
    if st.session_state.evaluations else {}
)

NAV_OPTIONS = ["overview"] + list(CATEGORIES.keys())

def nav_label(key: str) -> str:
    if key == "overview":
        return "📄  Overview"
    label = CATEGORIES[key]
    if scores:
        return f"{score_emoji(scores[key])}  {label}  {scores[key]:.0f}/10"
    return f"     {label}"

with st.sidebar:
    st.markdown("### Sections")
    st.divider()
    selected = st.radio(
        "nav",
        options=NAV_OPTIONS,
        format_func=nav_label,
        label_visibility="collapsed",
    )

# ---------------------------------------------------------------------------
# Overview
# ---------------------------------------------------------------------------

if selected == "overview":
    st.title("Resume Evaluator")
    st.markdown("Upload a Job Description and a Resume, then run the evaluation.")
    st.divider()

    # --- Upload widgets (no previews here) ---
    col_jd, col_resume = st.columns(2)

    with col_jd:
        st.subheader("Job Description")
        jd_file = st.file_uploader("Upload PDF or Image", type=["pdf", "png", "jpg", "jpeg"], key="jd_upload")
        if jd_file and st.session_state.jd_name != jd_file.name:
            with st.spinner("Uploading…"):
                try:
                    r = upload_pdf(jd_file.getvalue(), jd_file.name, "jd")
                    st.session_state.update({
                        "jd_id": r["id"],
                        "jd_bytes": jd_file.getvalue(),
                        "jd_name": jd_file.name,
                        "evaluations": None,
                    })
                    st.success(f"Uploaded · {r['pages']} page(s)")
                except Exception as e:
                    st.error(f"Upload failed: {e}")

    with col_resume:
        st.subheader("Resume")
        resume_file = st.file_uploader("Upload PDF or Image", type=["pdf", "png", "jpg", "jpeg"], key="resume_upload")
        if resume_file and st.session_state.resume_name != resume_file.name:
            with st.spinner("Uploading…"):
                try:
                    r = upload_pdf(resume_file.getvalue(), resume_file.name, "resume")
                    st.session_state.update({
                        "resume_id": r["id"],
                        "resume_bytes": resume_file.getvalue(),
                        "resume_name": resume_file.name,
                        "evaluations": None,
                    })
                    st.success(f"Uploaded · {r['pages']} page(s)")
                except Exception as e:
                    st.error(f"Upload failed: {e}")

    # --- PDF previews: only before evaluation, in a separate row ---
    if not st.session_state.evaluations:
        if st.session_state.jd_bytes or st.session_state.resume_bytes:
            prev_jd, prev_resume = st.columns(2)
            with prev_jd:
                if st.session_state.jd_bytes:
                    preview_file(st.session_state.jd_bytes, st.session_state.jd_name)
            with prev_resume:
                if st.session_state.resume_bytes:
                    preview_file(st.session_state.resume_bytes, st.session_state.resume_name)

    # --- Evaluate button ---
    if st.session_state.jd_id and st.session_state.resume_id and not st.session_state.evaluations:
        st.divider()
        if st.button("▶  Start Evaluation", type="primary", use_container_width=True):
            with st.spinner("Evaluating across 10 dimensions…"):
                try:
                    resp = requests.post(
                        f"{BACKEND_URL}/evaluate",
                        json={"jd_id": st.session_state.jd_id, "resume_id": st.session_state.resume_id},
                        timeout=180,
                    )
                    resp.raise_for_status()
                    st.session_state.evaluations = resp.json()["evaluations"]
                    st.rerun()
                except Exception as e:
                    st.error(f"Evaluation failed: {e}")

    # --- Overall gauge (replaces previews after evaluation) ---
    if st.session_state.evaluations:
        overall = round(sum(scores.values()) / len(scores) * 10, 1)
        st.divider()
        st.plotly_chart(gauge(overall, 100, "Overall Candidate Score", height=360),
                        use_container_width=True)

# ---------------------------------------------------------------------------
# Category sections
# ---------------------------------------------------------------------------

else:
    if not st.session_state.evaluations:
        st.info("Run an evaluation from the Overview section first.")
    else:
        ev = st.session_state.evaluations[selected]
        label = CATEGORIES[selected]

        st.title(label)
        st.divider()

        gauge_col, analysis_col = st.columns([1, 2])

        with gauge_col:
            st.plotly_chart(gauge(ev["score"], 10, label, height=280),
                            use_container_width=True)

        with analysis_col:
            render_analysis(ev)
