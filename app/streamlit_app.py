from __future__ import annotations

import sys
import time
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.evidence_pipeline import collect_evidence, uploaded_text_to_evidence
from src.export import build_markdown_export
from src.gemma_client import GemmaClient, GemmaClientError
from src.grounding_audit import audit_report
from src.models import VariantCase
from src.report_generator import generate_report
from src.retriever import retrieve_evidence

st.set_page_config(
    page_title="VariantScope",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded",
)


def inject_css() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

        :root {
          --vs-bg: #f8fafc;
          --vs-panel: #ffffff;
          --vs-border: #e2e8f0;
          --vs-text: #0f172a;
          --vs-muted: #64748b;
          --vs-teal: #0d9488;
          --vs-blue: #2563eb;
          --vs-violet: #7c3aed;
          --vs-red: #be123c;
          --vs-amber: #b45309;
        }

        /* ── App background with dot grid ── */
        .stApp {
          background-color: #f8fafc;
          background-image: radial-gradient(#cbd5e1 1px, transparent 1px);
          background-size: 40px 40px;
          font-family: 'Inter', sans-serif;
          color: #0f172a;
        }

        /* ── Sidebar ── */
        [data-testid="stSidebar"] {
          background-color: #ffffff;
          border-right: 1px solid #e2e8f0;
        }
        [data-testid="stSidebar"] * { font-family: 'Inter', sans-serif; }
        [data-testid="stSidebar"] label { color: #0f172a !important; font-weight: 500; font-size: 0.85rem; }
        [data-testid="stSidebar"] .stTextInput input,
        [data-testid="stSidebar"] .stTextArea textarea {
          background: #f1f5f9 !important;
          border: 1px solid #e2e8f0 !important;
          border-radius: 6px !important;
          color: #0f172a !important;
          font-family: 'JetBrains Mono', monospace !important;
          font-size: 0.875rem !important;
        }
        [data-testid="stSidebar"] button[data-testid="baseButton-primary"] {
          width: 100%;
          border-radius: 6px !important;
          background: #0f172a !important;
          border: 1px solid #0f172a !important;
          color: white !important;
          font-weight: 600 !important;
          font-size: 0.875rem !important;
          padding: 0.6rem 1rem !important;
          transition: background 0.2s, border-color 0.2s;
        }
        [data-testid="stSidebar"] button[data-testid="baseButton-primary"]:hover {
          background: #2563eb !important;
          border-color: #2563eb !important;
        }

        /* ── File Uploader ── */
        [data-testid="stFileUploader"] {
          margin-top: 0.25rem;
        }
        [data-testid="stFileUploaderDropzone"] {
          background-color: #f8fafc !important;
          border: 1px dashed #cbd5e1 !important;
          border-radius: 8px !important;
          color: #0f172a !important;
          padding: 0.75rem !important;
          min-height: 96px !important;
          align-items: center !important;
          gap: 0.65rem !important;
        }
        [data-testid="stFileUploaderDropzone"] div,
        [data-testid="stFileUploaderDropzone"] span,
        [data-testid="stFileUploaderDropzone"] small,
        [data-testid="stFileUploaderDropzone"] p {
          color: #0f172a !important;
          line-height: 1.25 !important;
          margin-bottom: 0 !important;
        }
        [data-testid="stFileUploaderDropzone"] button {
          background: #ffffff !important;
          border: 1px solid #cbd5e1 !important;
          border-radius: 6px !important;
          color: #0f172a !important;
          font-weight: 600 !important;
          min-height: 2.25rem !important;
          height: auto !important;
          padding: 0.45rem 0.7rem !important;
          box-shadow: none !important;
        }
        [data-testid="stFileUploaderDropzone"] button:hover {
          border-color: #2563eb !important;
          color: #2563eb !important;
          background: #eff6ff !important;
        }
        [data-testid="stFileUploader"] small {
          color: #64748b !important;
          display: block !important;
          margin-top: 0.35rem !important;
        }

        /* ── Hero ── */
        .vs-hero {
          background: rgba(255,255,255,0.85);
          backdrop-filter: blur(12px);
          border: 1px solid #e2e8f0;
          border-radius: 12px;
          padding: 2rem 2.25rem;
          margin-bottom: 1.75rem;
          box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05), 0 2px 4px -1px rgba(0,0,0,0.03);
        }
        .vs-hero-title {
          font-size: 2rem;
          font-weight: 700;
          letter-spacing: -0.025em;
          margin: 0 0 0.35rem 0;
          color: #0f172a;
          display: flex;
          align-items: center;
          gap: 0.6rem;
        }
        .vs-hero-sub {
          font-size: 1rem;
          color: #64748b;
          margin: 0 0 1.25rem 0;
        }
        .vs-badges { display: flex; gap: 0.6rem; flex-wrap: wrap; }
        .vs-badge {
          display: inline-block;
          padding: 0.2rem 0.65rem;
          border-radius: 4px;
          font-size: 0.72rem;
          font-weight: 600;
          letter-spacing: 0.04em;
          text-transform: uppercase;
          border: 1px solid #e2e8f0;
          background: #ffffff;
          color: #64748b;
        }
        .vs-badge-safety { background: #fef2f2; color: #be123c; border-color: #fecaca; }
        .vs-badge-backend { background: #f0fdfa; color: #0d9488; border-color: #99f6e4; }

        /* ── Workflow ── */
        .vs-workflow {
          display: grid;
          grid-template-columns: repeat(4, 1fr);
          gap: 0.85rem;
          margin-bottom: 1.75rem;
        }
        .vs-step {
          background: rgba(255,255,255,0.5);
          border: 1px solid #e2e8f0;
          border-radius: 8px;
          padding: 0.9rem 1rem;
        }
        .vs-step-active {
          background: #ffffff;
          border: 1px solid #2563eb;
          border-radius: 8px;
          padding: 0.9rem 1rem;
          box-shadow: 0 4px 6px -1px rgba(37,99,235,0.08);
        }
        .vs-step-num { font-family: 'JetBrains Mono', monospace; font-size: 0.72rem; color: #64748b; margin-bottom: 0.2rem; }
        .vs-step-active .vs-step-num { color: #2563eb; font-weight: 600; }
        .vs-step-title { font-weight: 600; font-size: 0.85rem; color: #0f172a; }

        /* ── Evidence cards ── */
        .vs-ev-card {
          background: #ffffff;
          border: 1px solid #e2e8f0;
          border-radius: 8px;
          padding: 1.1rem 1.25rem;
          margin-bottom: 0.9rem;
          box-shadow: 0 1px 3px rgba(0,0,0,0.08);
        }
        .vs-ev-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding-bottom: 0.65rem;
          margin-bottom: 0.65rem;
          border-bottom: 1px solid #e2e8f0;
        }
        .vs-ev-title { display: flex; gap: 0.5rem; align-items: center; }
        .vs-sid {
          background: #7c3aed;
          color: white;
          padding: 0.1rem 0.45rem;
          border-radius: 4px;
          font-family: 'JetBrains Mono', monospace;
          font-size: 0.72rem;
          font-weight: 600;
        }
        .vs-ev-type {
          font-size: 0.7rem;
          color: #64748b;
          text-transform: uppercase;
          letter-spacing: 0.05em;
          font-weight: 500;
        }
        .vs-ev-body { font-size: 0.88rem; line-height: 1.55; color: #1e293b; margin-bottom: 0.65rem; }
        .vs-ev-foot {
          display: flex; gap: 1rem; flex-wrap: wrap;
          font-size: 0.74rem; color: #64748b;
          background: #f8fafc; padding: 0.45rem 0.6rem; border-radius: 4px;
        }

        /* ── Audit dashboard ── */
        .vs-audit-grid {
          display: grid;
          grid-template-columns: repeat(5, 1fr);
          gap: 0.85rem;
          margin-bottom: 1.75rem;
        }
        .vs-audit-stat {
          background: #ffffff;
          border: 1px solid #e2e8f0;
          border-radius: 8px;
          padding: 1.25rem 1rem;
          text-align: center;
          box-shadow: 0 1px 2px rgba(0,0,0,0.04);
        }
        .vs-audit-val { font-size: 2rem; font-weight: 700; font-family: 'JetBrains Mono', monospace; margin-bottom: 0.2rem; }
        .vs-audit-lbl { font-size: 0.68rem; color: #64748b; text-transform: uppercase; letter-spacing: 0.05em; font-weight: 600; }

        /* ── Claim pill rows ── */
        .vs-claim {
          padding: 0.75rem 1rem;
          margin-bottom: 0.6rem;
          border-radius: 6px;
          font-size: 0.875rem;
          line-height: 1.5;
          border-left: 4px solid transparent;
        }
        .vs-claim-supported { background: #f0fdfa; border-left-color: #0d9488; color: #134e4a; }
        .vs-claim-weak      { background: #fffbeb; border-left-color: #b45309; color: #78350f; }
        .vs-claim-unsup     { background: #fef2f2; border-left-color: #be123c; color: #7f1d1d; }
        .vs-claim-missing   { background: #f1f5f9; border-left-color: #64748b; color: #334155; }

        /* ── Empty state ── */
        .vs-empty {
          background: rgba(255,255,255,0.75);
          border: 1px dashed #94a3b8;
          border-radius: 10px;
          padding: 3rem 2rem;
          text-align: center;
          margin-top: 1rem;
        }

        /* ── Report prose ── */
        .vs-report-wrap {
          background: #ffffff;
          border: 1px solid #e2e8f0;
          border-radius: 8px;
          padding: 2rem 2.5rem;
          box-shadow: 0 4px 6px -1px rgba(0,0,0,0.04);
        }
        .vs-report-wrap h1, .vs-report-wrap h2, .vs-report-wrap h3 { color: #0f172a; }
        .vs-report-wrap table { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
        .vs-report-wrap th { background: #f1f5f9; padding: 0.5rem 0.75rem; text-align: left; border: 1px solid #e2e8f0; }
        .vs-report-wrap td { padding: 0.5rem 0.75rem; border: 1px solid #e2e8f0; }

        /* ── Streamlit overrides ── */
        .block-container { padding-top: 1.5rem; }
        .stTabs [data-baseweb="tab-list"] {
          gap: 0.35rem;
          background: #ffffff;
          border: 1px solid #e2e8f0;
          border-radius: 10px;
          padding: 0.25rem;
          box-shadow: 0 1px 2px rgba(15,23,42,0.04);
        }
        .stTabs [data-baseweb="tab"] {
          border-radius: 7px;
          min-height: 2.45rem;
          padding: 0.45rem 0.9rem;
          background: transparent;
          border: 0;
        }
        .stTabs [data-baseweb="tab"] p {
          color: #64748b !important;
          font-size: 0.88rem;
          font-weight: 600;
          margin: 0 !important;
        }
        .stTabs [data-baseweb="tab"][aria-selected="true"] {
          background: #eff6ff;
          box-shadow: inset 0 0 0 1px #bfdbfe;
        }
        .stTabs [data-baseweb="tab"][aria-selected="true"] p {
          color: #2563eb !important;
          font-weight: 700;
        }
        .stTabs [data-baseweb="tab-highlight"] {
          display: none;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ── Helpers ──────────────────────────────────────────────────────────────────

def read_uploaded_file(uploaded_file) -> str:
    if uploaded_file is None:
        return ""
    raw = uploaded_file.read()
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return ""


def render_hero(backend_name: str) -> None:
    label = "Gemma via Ollama" if backend_name == "ollama" else "Mock mode"
    st.markdown(
        f"""
        <div class="vs-hero">
          <div class="vs-hero-title">
            <svg width="28" height="28" viewBox="0 0 24 24" fill="none"
                 stroke="#2563eb" stroke-width="2.2" stroke-linecap="round"
                 stroke-linejoin="round"><path d="M2 12h6l2-9 4 18 2-9h6"/></svg>
            VariantScope
          </div>
          <div class="vs-hero-sub">Gemma 4-powered rare disease evidence copilot</div>
          <div class="vs-badges">
            <span class="vs-badge vs-badge-safety">Research use only · Not diagnosis · Expert review required</span>
            <span class="vs-badge vs-badge-backend">Backend: {label}</span>
            <span class="vs-badge">Retrieve evidence · Generate grounded report · Audit claims</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_workflow(active: int) -> None:
    steps = [
        ("01", "Define Case"),
        ("02", "Retrieve Evidence"),
        ("03", "Generate Report"),
        ("04", "Audit Claims"),
    ]
    cells = ""
    for i, (num, title) in enumerate(steps, start=1):
        cls = "vs-step-active" if active >= i else "vs-step"
        cells += f'<div class="{cls}"><div class="vs-step-num">{num}</div><div class="vs-step-title">{title}</div></div>'
    st.markdown(f'<div class="vs-workflow">{cells}</div>', unsafe_allow_html=True)


def render_evidence_cards(evidence) -> None:
    if not evidence:
        st.info("No evidence chunks retrieved for this query.")
        return
    for chunk in evidence:
        st.markdown(
            f"""
            <div class="vs-ev-card">
              <div class="vs-ev-header">
                <div class="vs-ev-title">
                  <span class="vs-sid">{chunk.source_id}</span>
                  <strong>{chunk.title}</strong>
                </div>
                <span class="vs-ev-type">{chunk.evidence_type.value}</span>
              </div>
              <div class="vs-ev-body">{chunk.key_finding}</div>
              <div class="vs-ev-foot">
                <span><b>Source:</b> {chunk.source}</span>
                <span><b>Confidence:</b> {chunk.confidence}</span>
                <span><b>Relevance:</b> {chunk.relevance_score:.2f}</span>
                <span><b>Citation:</b> {chunk.link_or_citation}</span>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_audit_dashboard(audit) -> None:
    score_pct = f"{audit.grounding_score:.0%}"
    st.markdown(
        f"""
        <div class="vs-audit-grid">
          <div class="vs-audit-stat">
            <div class="vs-audit-val" style="color:#2563eb;">{score_pct}</div>
            <div class="vs-audit-lbl">Grounding Score</div>
          </div>
          <div class="vs-audit-stat">
            <div class="vs-audit-val" style="color:#0d9488;">{len(audit.supported_claims)}</div>
            <div class="vs-audit-lbl">Supported Claims</div>
          </div>
          <div class="vs-audit-stat">
            <div class="vs-audit-val" style="color:#b45309;">{len(audit.weak_claims)}</div>
            <div class="vs-audit-lbl">Weak Claims</div>
          </div>
          <div class="vs-audit-stat">
            <div class="vs-audit-val" style="color:#be123c;">{len(audit.unsupported_claims)}</div>
            <div class="vs-audit-lbl">Unsupported</div>
          </div>
          <div class="vs-audit-stat">
            <div class="vs-audit-val" style="color:#64748b;">{len(audit.missing_evidence)}</div>
            <div class="vs-audit-lbl">Missing Evidence</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_claim_list(claims: list[str], css_class: str, empty_msg: str) -> None:
    if not claims:
        st.markdown(f"<p style='color:#64748b; font-size:0.875rem;'>{empty_msg}</p>", unsafe_allow_html=True)
        return
    html = "".join(f'<div class="vs-claim {css_class}">{c}</div>' for c in claims)
    st.markdown(html, unsafe_allow_html=True)


# ── Page shell ───────────────────────────────────────────────────────────────

inject_css()

# Single GemmaClient instance for the whole session
client = GemmaClient()
render_hero(client.backend)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        "<h3 style='margin:0 0 0.15rem; color:#0f172a;'>Case Intake</h3>"
        "<p style='font-size:0.82rem; color:#64748b; margin:0 0 1.4rem;'>Define parameters for evidence synthesis.</p>",
        unsafe_allow_html=True,
    )

    gene = st.text_input("Gene", value="MECP2")
    variant = st.text_input("Variant", value="p.Arg168*")
    phenotypes = st.text_area(
        "Phenotypes",
        value="developmental regression, seizures, loss of speech, hand stereotypies",
        height=100,
    )
    disease_context = st.text_input("Disease context", value="Rett syndrome")

    st.markdown("<hr style='margin:1.25rem 0; border-color:#e2e8f0;' />", unsafe_allow_html=True)

    uploaded_file = st.file_uploader("Upload optional report", type=["txt", "md"])
    live_pubmed = st.toggle("Live PubMed search", value=False)

    st.markdown("<div style='height:1.25rem;'></div>", unsafe_allow_html=True)
    generate = st.button("Generate Evidence Review", type="primary")

# ── PubMed notice ─────────────────────────────────────────────────────────────
if live_pubmed:
    st.info("Live PubMed retrieval is not enabled in this MVP. The app uses curated local evidence.")

# ── Main content ──────────────────────────────────────────────────────────────
if not generate:
    render_workflow(1)
    st.markdown(
        """
        <div class="vs-empty">
          <svg width="44" height="44" viewBox="0 0 24 24" fill="none"
               stroke="#94a3b8" stroke-width="1.5" stroke-linecap="round"
               stroke-linejoin="round" style="margin-bottom:1rem;">
            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
            <polyline points="14 2 14 8 20 8"/>
            <line x1="16" y1="13" x2="8" y2="13"/>
            <line x1="16" y1="17" x2="8" y2="17"/>
          </svg>
          <h3 style="margin:0 0 0.5rem; color:#0f172a;">Ready for Analysis</h3>
          <p style="color:#64748b; max-width:480px; margin:0 auto; font-size:0.9rem;">
            The default <strong>MECP2 p.Arg168*</strong> Rett syndrome demo case is pre-loaded.<br/>
            Click <strong>Generate Evidence Review</strong> in the sidebar to begin.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.stop()

# ── Validate case ─────────────────────────────────────────────────────────────
try:
    variant_case = VariantCase(
        gene=gene,
        variant=variant,
        phenotypes=phenotypes,
        disease_context=disease_context or None,
    )
except ValueError as exc:
    st.error(f"Invalid case input: {exc}")
    st.stop()

# ── Handle file upload ────────────────────────────────────────────────────────
uploaded_chunks = []
uploaded_text = read_uploaded_file(uploaded_file)
if uploaded_file is not None:
    if not uploaded_text:
        st.warning("Uploaded file could not be decoded as UTF-8 text.")
    else:
        chunk = uploaded_text_to_evidence(uploaded_file.name, uploaded_text)
        if chunk:
            uploaded_chunks.append(chunk)

# ── Pipeline execution ────────────────────────────────────────────────────────
with st.status("Running evidence review pipeline…", expanded=True) as status:
    st.write("① Collecting and retrieving structured evidence…")
    time.sleep(0.4)
    all_evidence = collect_evidence(uploaded_chunks)
    retrieved = retrieve_evidence(variant_case, all_evidence, top_k=5)

    st.write("② Building grounded prompt and generating report…")
    if client.backend == "ollama":
        st.caption("Gemma first run can be slow while Ollama loads the model. Subsequent runs are usually faster.")
    try:
        report = generate_report(variant_case, retrieved, client)
    except GemmaClientError as exc:
        status.update(label="Generation failed", state="error", expanded=True)
        st.error(f"Model backend error: {exc}")
        st.stop()

    st.write("③ Auditing claims for citation support…")
    audit = audit_report(report)

    status.update(label="Evidence review complete", state="complete", expanded=False)

# ── Workflow bar (completed) ──────────────────────────────────────────────────
render_workflow(4)

# ── KPI strip ─────────────────────────────────────────────────────────────────
k1, k2, k3, k4 = st.columns(4)
k1.metric("Gene", variant_case.gene)
k2.metric("Variant", variant_case.variant)
k3.metric("Evidence chunks", len(retrieved))
k4.metric("Backend", client.backend)

st.divider()

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab_ev, tab_rep, tab_audit, tab_export = st.tabs(
    ["Evidence Board", "Generated Report", "Grounding Audit", "Export"]
)

# Evidence Board ──────────────────────────────────────────────────────────────
with tab_ev:
    st.markdown("### Retrieved Evidence Board")
    st.caption("The report generator only receives these selected chunks — evidence-first by design.")
    render_evidence_cards(retrieved)

# Generated Report ────────────────────────────────────────────────────────────
with tab_rep:
    nav_col, rep_col = st.columns([1, 3])
    with nav_col:
        st.markdown(
            """
            <div style="position:sticky; top:2rem; background:#fff; border:1px solid #e2e8f0;
                        border-radius:8px; padding:1.25rem; font-size:0.82rem;">
              <strong style="font-size:0.8rem; text-transform:uppercase;
                             letter-spacing:0.05em; color:#64748b;">Report Sections</strong>
              <div style="margin-top:0.75rem; display:flex; flex-direction:column; gap:0.4rem;">
                <a href="#1-case-summary" style="color:#0f172a; text-decoration:none;">1. Case Summary</a>
                <a href="#2-retrieved-evidence-snapshot" style="color:#0f172a; text-decoration:none;">2. Evidence Snapshot</a>
                <a href="#3-gene-disease-relevance" style="color:#0f172a; text-decoration:none;">3. Gene Disease Relevance</a>
                <a href="#4-variant-evidence" style="color:#0f172a; text-decoration:none;">4. Variant Evidence</a>
                <a href="#5-phenotype-match" style="color:#0f172a; text-decoration:none;">5. Phenotype Match</a>
                <a href="#6-literature-evidence" style="color:#0f172a; text-decoration:none;">6. Literature Evidence</a>
                <a href="#7-population-frequency-and-constraint-signals" style="color:#0f172a; text-decoration:none;">7. Population Frequency</a>
                <a href="#8-evidence-strength" style="color:#0f172a; text-decoration:none;">8. Evidence Strength</a>
                <a href="#9-missing-evidence" style="color:#0f172a; text-decoration:none;">9. Missing Evidence</a>
                <a href="#10-expert-review-checklist" style="color:#0f172a; text-decoration:none;">10. Expert Checklist</a>
                <a href="#11-final-non-clinical-interpretation-support" style="color:#0f172a; text-decoration:none;">11. Final Support</a>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with rep_col:
        # BUG FIX: render report as native Markdown, NOT injected into a raw HTML div.
        # Wrapping in a styled container div for the border/shadow, then rendering markdown below.
        st.markdown(
            "<div class='vs-report-wrap'>",
            unsafe_allow_html=True,
        )
        st.markdown(report)
        st.markdown("</div>", unsafe_allow_html=True)

# Grounding Audit ─────────────────────────────────────────────────────────────
with tab_audit:
    st.markdown("### Trust & Grounding Audit")
    render_audit_dashboard(audit)

    st.markdown("**Unsupported Claims** — factual statements with no cited source")
    render_claim_list(audit.unsupported_claims, "vs-claim-unsup", "No unsupported claims flagged. ✓")

    st.markdown("**Weak Claims** — hedged statements with limited or absent citation")
    render_claim_list(audit.weak_claims, "vs-claim-weak", "No weak claims flagged. ✓")

    with st.expander("Supported claims", expanded=False):
        render_claim_list(audit.supported_claims, "vs-claim-supported", "No supported claims detected.")

    with st.expander("Missing evidence flags", expanded=True):
        render_claim_list(audit.missing_evidence, "vs-claim-missing", "No missing evidence flags.")

# Export ──────────────────────────────────────────────────────────────────────
with tab_export:
    st.markdown("### Export Review Package")
    st.caption("Downloads the generated report and grounding audit as a single Markdown file.")
    export_markdown = build_markdown_export(report, audit)
    fname = f"variantscope_{variant_case.gene}_{variant_case.variant}.md".replace("/", "_")

    dl_col, btn_col, _ = st.columns([1, 1, 4])
    with dl_col:
        st.download_button(
            "Download Markdown",
            data=export_markdown,
            file_name=fname,
            mime="text/markdown",
            type="primary",
        )
    with btn_col:
        st.button("Copy Expert Checklist", disabled=True, help="Coming in a future phase.")
