# VariantScope

VariantScope is a Gemma 4 powered research copilot for rare disease variant evidence review. It helps turn gene, variant, phenotype, curated evidence, and optional uploaded text into a structured, cited, uncertainty-aware Markdown report.

VariantScope is not a diagnostic tool, does not provide treatment recommendations, and is not clinically validated. It is for research triage and evidence synthesis only. Expert review is always required.

## Current MVP

- Streamlit app with a default MECP2 `p.Arg168*` Rett syndrome demo case.
- Polished domain-specific UI with workflow cards, backend status, evidence board, report tab, audit tab, and export tab.
- Local curated evidence files for ClinVar-style, HPO-style, PubMed-style, and missing population-frequency evidence.
- Typed Pydantic models for cases, evidence chunks, reports, and grounding audits.
- Deterministic lexical retriever so the demo works without downloading embeddings.
- Backend-agnostic Gemma client with `mock` and `ollama` modes.
- Structured Markdown report generation with safety language.
- Grounding audit that separates supported, weak, unsupported, and missing-evidence claims.
- Markdown export from the UI.

## Architecture

The architecture source is in `assets/architecture.puml`.

```text
Streamlit UI
  -> VariantCase normalization
  -> local evidence pipeline
  -> retriever
  -> Gemma client or mock report generator
  -> grounding audit
  -> Markdown export
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run The App

```bash
streamlit run app/streamlit_app.py
```

Expected result:

- Browser opens a VariantScope UI.
- Default input is `MECP2`, `p.Arg168*`, and Rett-like phenotypes.
- Clicking `Generate Evidence Review` displays evidence cards, a structured report, a grounding audit, and a Markdown download button.
- The report includes safety language: research use only, not diagnosis, not medical advice, expert review required.

## Test The Project

```bash
pytest -q
```

Expected result:

- All tests pass.
- Retriever test confirms MECP2 evidence ranks near the top for the MECP2 demo case.
- Grounding audit test confirms uncited factual claims are flagged.
- Report schema test confirms the generated report includes all required sections and safety language.

## Gemma Backend

The default backend is mock mode, which keeps the demo runnable without a local model.

```bash
GEMMA_BACKEND=mock
```

For Ollama-compatible local inference:

```bash
GEMMA_BACKEND=ollama
GEMMA_MODEL=gemma4:e4b
GEMMA_BASE_URL=http://localhost:11434
GEMMA_TIMEOUT_SECONDS=300
GEMMA_NUM_CTX=3072
GEMMA_NUM_PREDICT=700
```

The app surfaces model connection errors instead of hiding them.
The first Gemma request can take several minutes because Ollama has to load the model into memory. If the first request fails after loading, rerun generation once the model is warm.

For fastest demo runs, keep `GEMMA_NUM_PREDICT=700`, warm the model first with `ollama run gemma4:e4b "Return exactly: ready"`, and close memory-heavy apps before starting the Streamlit demo.

## Demo Case

Primary demo:

- Gene: MECP2
- Variant: p.Arg168*
- Phenotypes: developmental regression, seizures, loss of speech, hand stereotypies
- Disease context: Rett syndrome

## Safety Limitations

- The current evidence is curated demo data, not a complete clinical evidence base.
- Population frequency, segregation, functional assays, transcript details, and full clinical context may be missing.
- The grounding audit is intentionally simple: source-ID citation presence is used as the first-pass support signal.
- Human expert review is required before any clinical use.

## Next Implementation Steps

1. Add live PubMed retrieval with graceful fallback.
2. Add PDF text extraction for uploaded reports.
3. Add ChromaDB and sentence-transformers retrieval as an optional richer retriever.
4. Add screenshots and a sample exported report.
5. Record the 3-minute demo video.
