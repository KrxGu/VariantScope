# AGENTS.md

## Project: VariantScope

VariantScope is a Gemma 4 powered copilot for rare disease variant interpretation and grounded genomic evidence review. The project helps researchers, clinicians, and genomics teams turn scattered evidence from variant databases, phenotype ontologies, biomedical literature, and uploaded reports into structured, cited, uncertainty aware reports for expert review.

This project must never claim to diagnose patients, replace clinicians, or provide medical advice. It is a research and evidence synthesis tool.

## Core mission

Build a functional proof of concept that demonstrates how Gemma 4 can support rare disease variant evidence review by combining retrieval, structured reasoning, source grounding, and transparent uncertainty reporting.

The system should show that the model is not acting as an unsupported medical oracle. It should behave like a disciplined evidence copilot that only reasons over retrieved or uploaded evidence.

## Target problem statement

Rare disease genome sequencing is becoming more accessible, but variant interpretation remains slow, expert heavy, and fragmented. A single case may require review across ClinVar style variant records, HPO phenotype descriptions, PubMed papers, population frequency signals, and lab notes. VariantScope uses Gemma 4 to convert that fragmented evidence into a grounded report that experts can audit and act on.

## Non negotiable safety boundaries

The assistant must follow these rules in every generated report:

1. Do not diagnose patients.
2. Do not provide treatment recommendations.
3. Do not claim clinical validity.
4. Do not invent citations, papers, databases, classifications, or evidence.
5. Every factual statement should be tied to retrieved evidence when possible.
6. Missing evidence should be explicitly marked as missing.
7. The output should always say that expert review is required.
8. The system should distinguish between supported evidence, weak evidence, and unknowns.
9. The tool is for research triage and evidence review only.

## Primary demo case

Use this as the main demo case unless the user later replaces it:

- Gene: MECP2
- Variant: p.Arg168* or c.502C>T
- Phenotypes: developmental regression, seizures, loss of speech, hand stereotypies
- Disease context: Rett syndrome

The demo should show how VariantScope retrieves and synthesizes evidence for a known rare disease relationship while still presenting uncertainty and expert review requirements.

## Secondary optional demo cases

Use these only after the primary demo works:

- CFTR and cystic fibrosis
- PAH and phenylketonuria
- DMD and Duchenne muscular dystrophy
- BRCA1 and hereditary breast and ovarian cancer risk

## Expected end user flow

1. User opens the Streamlit app.
2. User enters a gene, variant, and phenotype list.
3. User optionally uploads a report, paper, or lab note.
4. The app normalizes the query into a structured case object.
5. The evidence collector gathers local evidence and optional live PubMed evidence.
6. The retrieval system selects the most relevant evidence chunks.
7. Gemma 4 generates a structured report using only the supplied evidence.
8. A trust and audit layer flags unsupported or weak claims.
9. The app displays the final report with evidence cards, citations, uncertainty, and expert review checklist.
10. User can export the report as Markdown.

## Expected output report structure

Every generated report should follow this structure:

```markdown
# VariantScope Evidence Review Report

## 1. Case Summary
- Gene:
- Variant:
- Submitted phenotypes:
- Scope: Research evidence review only, not diagnosis.

## 2. Retrieved Evidence Snapshot
| Source | Evidence Type | Key Finding | Confidence | Link or Citation |
|---|---|---|---|---|

## 3. Gene Disease Relevance
Summarize the evidence connecting the gene to the disease area.

## 4. Variant Evidence
Summarize known evidence about the specific variant. If unavailable, say insufficient evidence.

## 5. Phenotype Match
Compare submitted phenotypes with known disease or gene phenotypes.

## 6. Literature Evidence
Summarize relevant papers or abstracts. Do not invent papers.

## 7. Population Frequency and Constraint Signals
Summarize frequency evidence if available. If unavailable, mark as missing.

## 8. Evidence Strength
Classify as one of:
- Strong supporting evidence
- Moderate supporting evidence
- Weak or incomplete evidence
- Insufficient evidence

## 9. Missing Evidence
List what is missing, such as segregation data, functional assays, population frequency, inheritance pattern, or expert curation.

## 10. Expert Review Checklist
List next review steps for a human expert.

## 11. Final Non Clinical Interpretation Support
Give a cautious, evidence grounded summary. Always include that this is not a diagnosis and requires expert review.
```

## Recommended technical stack

Use this stack for a MacBook Air M3 friendly implementation:

- Python 3.11+
- Streamlit for the UI
- ChromaDB for local vector retrieval
- sentence-transformers for lightweight embeddings
- Pydantic for structured case and evidence objects
- Requests for API calls
- Gemma 4 local inference via MLX, llama.cpp, Ollama, or an OpenAI compatible local endpoint
- Optional: PyMuPDF or pdfplumber for PDF text extraction
- Optional: pytesseract only if image OCR becomes necessary

Do not add complex infrastructure before the basic demo works. Avoid databases, queues, auth, background jobs, and Kubernetes.

## Repository structure

Create or maintain this layout:

```text
variantscope/
  AGENTS.md
  README.md
  requirements.txt
  .env.example
  app/
    streamlit_app.py
  src/
    __init__.py
    models.py
    gemma_client.py
    evidence_pipeline.py
    retriever.py
    pubmed_client.py
    report_generator.py
    grounding_audit.py
    export.py
  data/
    demo_cases.json
    clinvar_demo.json
    hpo_demo.json
    pubmed_demo.json
  prompts/
    system_prompt.txt
    report_prompt.txt
  tests/
    test_retriever.py
    test_grounding_audit.py
    test_report_schema.py
  assets/
    architecture.puml
    screenshots/
```

## Step by step implementation plan

### Phase 1: Static demo foundation

Goal: Create a complete app shell that works even before model integration.

Tasks:

1. Create the repository structure.
2. Build `app/streamlit_app.py` with form fields:
   - gene
   - variant
   - phenotypes
   - optional uploaded file
3. Add a hardcoded MECP2 demo case in `data/demo_cases.json`.
4. Add static local evidence files:
   - `clinvar_demo.json`
   - `hpo_demo.json`
   - `pubmed_demo.json`
5. Render evidence cards in the UI.
6. Render a placeholder structured report.

Expected result:

- User can enter MECP2, p.Arg168*, and phenotypes.
- App displays curated evidence cards.
- App shows the expected final report layout.
- No model call is required yet.

Success criteria:

- `streamlit run app/streamlit_app.py` launches without errors.
- The UI looks like a credible scientific tool, not a generic chatbot.
- The report contains safety disclaimers.

### Phase 2: Data models and evidence pipeline

Goal: Convert user input and evidence into typed objects.

Tasks:

1. Implement `src/models.py` with Pydantic models:
   - `VariantCase`
   - `EvidenceChunk`
   - `EvidenceCard`
   - `EvidenceReport`
   - `GroundingAuditResult`
2. Implement `src/evidence_pipeline.py` to load local JSON evidence.
3. Convert each evidence item into normalized `EvidenceChunk` objects.
4. Add simple evidence categories:
   - ClinVar style variant evidence
   - HPO style phenotype evidence
   - PubMed style literature evidence
   - Population frequency evidence, optional

Expected result:

- The app can convert raw JSON into structured evidence chunks.
- Evidence can be displayed consistently in the UI.

Success criteria:

- No untyped dict soup in the main app.
- All evidence passed to the model has a source, title, content, and evidence type.

### Phase 3: Retrieval

Goal: Retrieve relevant evidence chunks for the submitted case.

Tasks:

1. Implement `src/retriever.py`.
2. Use sentence-transformers to embed evidence chunks.
3. Use ChromaDB as the local vector store.
4. Build a query from gene, variant, and phenotype terms.
5. Retrieve top 5 to 10 evidence chunks.
6. Return evidence chunks with relevance scores.

Expected result:

- MECP2 query retrieves MECP2 and Rett syndrome evidence first.
- Irrelevant cases are ranked lower.

Success criteria:

- Retrieval returns meaningful evidence without needing Gemma.
- App shows the retrieved evidence before generation.

### Phase 4: Gemma 4 integration

Goal: Connect the app to Gemma 4 through a clean client abstraction.

Tasks:

1. Implement `src/gemma_client.py`.
2. Support at least one local backend:
   - MLX command wrapper
   - llama.cpp server
   - Ollama local API
   - OpenAI compatible local endpoint
3. Keep the model client backend configurable through environment variables.
4. Add timeout handling and clear error messages.
5. Make the app usable even if the model is not running by showing a helpful setup error.

Expected result:

- The app can send a prompt and retrieved evidence to Gemma 4.
- Gemma returns a structured Markdown report.

Success criteria:

- Model backend can be swapped without changing the Streamlit app.
- All prompt construction happens outside the UI layer.

### Phase 5: Prompting and report generation

Goal: Generate a safe, structured, evidence grounded report.

Tasks:

1. Write `prompts/system_prompt.txt` with strict safety rules.
2. Write `prompts/report_prompt.txt` with report format requirements.
3. Implement `src/report_generator.py`.
4. Pass only retrieved evidence into the generation context.
5. Include source IDs beside evidence chunks.
6. Require the model to cite source IDs in each report section.

Expected result:

- The report is structured, cautious, and source aware.
- The report does not make unsupported clinical claims.

Success criteria:

- Missing evidence is explicitly marked.
- Every final report includes expert review language.
- Report does not invent source names.

### Phase 6: Trust and grounding audit

Goal: Make the project technically differentiated by showing an audit layer.

Tasks:

1. Implement `src/grounding_audit.py`.
2. Parse the generated report into sentences or bullet claims.
3. Check whether claims contain source references.
4. Flag claims that do not cite a retrieved source.
5. Display audit results in the UI:
   - supported claims
   - weak claims
   - unsupported claims
   - missing evidence
6. Add a simple grounding score.

Expected result:

- The app clearly separates model output from evidence backed output.
- Judges can see that the system is built for safety and trust.

Success criteria:

- Unsupported claims are not hidden.
- Audit layer is visible in the demo.
- Audit result is exportable with the report.

### Phase 7: Live PubMed retrieval

Goal: Make the demo feel real and not hardcoded.

Tasks:

1. Implement `src/pubmed_client.py`.
2. Use NCBI E utilities or a simple requests based PubMed search.
3. Query with terms like `{gene} {variant} rare disease phenotype`.
4. Fetch titles, abstracts, journal, year, and links where possible.
5. Convert PubMed results into `EvidenceChunk` objects.
6. Merge live PubMed chunks with local evidence before retrieval.

Expected result:

- User can enable live PubMed search from the UI.
- Retrieved papers appear as evidence cards.

Success criteria:

- Live retrieval failure does not break the app.
- The app falls back to curated evidence if internet or API fails.

### Phase 8: File upload support

Goal: Add practical utility and a stronger demo moment.

Tasks:

1. Add file upload in Streamlit.
2. Support text and PDF first.
3. Extract text from uploaded file.
4. Add extracted content as evidence chunks.
5. Let Gemma use the uploaded report as part of the evidence context.

Expected result:

- User uploads a small lab note or mock report.
- System extracts gene, variant, and phenotype hints or adds it to evidence.

Success criteria:

- Uploaded file content appears in evidence cards.
- Report cites uploaded content when used.

### Phase 9: Evaluation

Goal: Provide technical proof in the README and Kaggle writeup.

Tasks:

1. Add `data/demo_cases.json` with at least 5 cases.
2. Create `tests/test_retriever.py` to ensure the right evidence ranks high.
3. Create `tests/test_grounding_audit.py` to ensure uncited claims are flagged.
4. Create `tests/test_report_schema.py` to ensure the report has required sections.
5. Add a small `notebooks/evaluation.ipynb` only if needed.

Expected result:

- The repo proves the system is not just a UI demo.
- The writeup can mention concrete tests.

Success criteria:

- `pytest` passes.
- README shows evaluation results.

### Phase 10: Demo polish

Goal: Make the project competition ready.

Tasks:

1. Improve UI copy.
2. Add a clear banner:
   - Research use only
   - Not medical advice
   - Expert review required
3. Add architecture diagram image from PlantUML.
4. Add screenshots to `assets/screenshots`.
5. Add a Markdown export button.
6. Add a sample report file.
7. Write a strong README.
8. Record a 3 minute video.

Expected result:

- The project looks complete and serious.
- The video can show the full workflow end to end.

Success criteria:

- A judge can understand the problem in 30 seconds.
- A judge can run or inspect the repo.
- The model usage is visible and authentic.

## Gemma client design

Implement a backend agnostic model client. Do not hardcode one provider into the app.

Suggested interface:

```python
class GemmaClient:
    def generate_report(self, system_prompt: str, user_prompt: str, evidence: list[EvidenceChunk]) -> str:
        raise NotImplementedError
```

Environment variables:

```bash
GEMMA_BACKEND=ollama
GEMMA_MODEL=gemma4:e4b
GEMMA_BASE_URL=http://localhost:11434
GEMMA_TIMEOUT_SECONDS=120
```

Supported backends in priority order:

1. Ollama local API, easiest for demo if Gemma 4 is available there.
2. llama.cpp OpenAI compatible server.
3. MLX local wrapper.
4. Mock backend for development.

The mock backend is important because it allows UI, retrieval, and audit development even before local model setup is stable.

## Prompt requirements

The report prompt must include:

1. The user's structured case.
2. Retrieved evidence chunks with source IDs.
3. Mandatory report schema.
4. Safety rules.
5. Instruction to say insufficient evidence when evidence is missing.
6. Instruction to cite source IDs.

Example source format:

```text
[S1] Source: ClinVar demo
Type: variant_database
Gene: MECP2
Content: MECP2 p.Arg168* has been reported in association with Rett syndrome in curated variant evidence.

[S2] Source: HPO demo
Type: phenotype_ontology
Content: Rett syndrome is commonly associated with developmental regression, loss of speech, hand stereotypies, and seizures.
```

## Grounding audit approach

The first version can be simple and transparent:

1. Split report into sentences and bullets.
2. Mark a sentence as supported if it contains a source ID like `[S1]` or `[S2]`.
3. Mark it as weak if it contains cautious language but no citation.
4. Mark it as unsupported if it makes a factual claim without a source ID.
5. Compute grounding score as supported claims divided by total factual claims.

This does not need to be perfect. It needs to show that the system is designed for auditability.

## UI requirements

The Streamlit app should include these sections:

1. Header:
   - VariantScope
   - Gemma 4 powered rare disease evidence copilot
2. Safety banner:
   - Research use only. Not medical advice. Expert review required.
3. Input form:
   - Gene
   - Variant
   - Phenotypes
   - Optional file upload
   - Toggle live PubMed search
4. Evidence cards:
   - Source
   - Evidence type
   - Key content
   - Relevance score
5. Generated report:
   - Markdown report
6. Grounding audit:
   - Supported claims
   - Unsupported claims
   - Missing evidence
   - Grounding score
7. Export:
   - Download Markdown report

## README requirements

README must include:

1. What VariantScope is.
2. What problem it solves.
3. What it does not do.
4. Why Gemma 4 is used.
5. Architecture diagram.
6. Setup instructions.
7. How to run the app.
8. Demo case.
9. Safety limitations.
10. Evaluation summary.
11. Screenshots.

## Expected final project outputs

The finished MVP should produce:

1. A working Streamlit web app.
2. A public GitHub repository.
3. A clear README.
4. A 3 minute demo video.
5. A Kaggle writeup under 1,500 words.
6. A sample evidence report for MECP2.
7. A visible trust and grounding audit.
8. A local Gemma 4 inference path.
9. Optional live PubMed retrieval.
10. Optional uploaded report extraction.

## Expected demo output example

For the MECP2 case, the output should look like:

```markdown
# VariantScope Evidence Review Report

## Case Summary
The submitted case asks for research level evidence review of MECP2 p.Arg168* with phenotypes including developmental regression, seizures, loss of speech, and hand stereotypies. This report is not a diagnosis and requires expert review.

## Gene Disease Relevance
Retrieved evidence supports a known relationship between MECP2 and Rett syndrome like neurodevelopmental phenotypes. [S1] [S2]

## Phenotype Match
The submitted phenotypes overlap with reported Rett syndrome features, including developmental regression, loss of speech, seizures, and hand stereotypies. [S2]

## Variant Evidence
The available curated evidence indicates that MECP2 p.Arg168* has been reported in association with Rett syndrome. [S1]

## Missing Evidence
This review does not include segregation evidence, complete population frequency evidence, functional assay data, or full clinical context.

## Final Non Clinical Interpretation Support
The retrieved evidence supports prioritizing this variant for expert review in the context of the submitted phenotypes. This is not a diagnosis, not medical advice, and should be reviewed by a qualified genetics professional.
```

## Development commands

Suggested setup:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app/streamlit_app.py
```

Suggested tests:

```bash
pytest -q
```

## Coding standards

1. Keep functions small and readable.
2. Prefer typed Pydantic objects over loose dictionaries.
3. Keep UI code separate from pipeline logic.
4. Do not hide model errors.
5. Do not silently remove unsupported claims.
6. Keep prompts in `prompts/`, not inline inside Streamlit.
7. Add comments only where they clarify non obvious behavior.
8. Avoid overengineering.
9. Prioritize a reliable demo path over perfect biological completeness.

## Competition positioning

Position VariantScope as:

> A Gemma 4 powered research copilot for rare disease variant evidence review, designed to make genomic interpretation more grounded, auditable, and accessible.

Do not position it as:

> An AI doctor.
> A rare disease diagnosis engine.
> A clinically validated genetic interpretation system.

## Final build priority

If time is limited, implement in this order:

1. Streamlit UI
2. curated MECP2 evidence
3. retrieval
4. Gemma report generation
5. grounding audit
6. README and architecture diagram
7. demo video
8. live PubMed retrieval
9. file upload
10. tests and evaluation

A polished, safe, grounded MECP2 demo is better than a broad but unreliable genomics platform.

## PlantUML architecture diagram

```plantuml
@startuml VariantScope_Architecture
!theme plain
skinparam backgroundColor white
skinparam shadowing false
skinparam roundcorner 18
skinparam defaultFontName Inter
skinparam packageStyle rectangle
skinparam ArrowColor #333333
skinparam RectangleBorderColor #333333
skinparam ComponentBorderColor #333333
skinparam DatabaseBorderColor #333333
skinparam NoteBorderColor #666666
skinparam NoteBackgroundColor #FAFAFA

title VariantScope: Gemma 4 Copilot for Rare Disease Variant Evidence Review

actor "Researcher / Clinician\nExpert Reviewer" as User

rectangle "Streamlit Web App" as UI {
  rectangle "Case Input Form\nGene, variant, phenotypes" as Input
  rectangle "File Upload\nPDF, text, report" as Upload
  rectangle "Evidence Cards" as EvidenceCards
  rectangle "Generated Report View" as ReportView
  rectangle "Grounding Audit View" as AuditView
  rectangle "Markdown Export" as ExportView
}

rectangle "Case Normalization Layer" as Normalize {
  rectangle "VariantCase Object" as CaseObj
  rectangle "Phenotype Parser" as PhenParser
  rectangle "Uploaded Text Extractor" as Extractor
}

package "Evidence Sources" as Sources {
  database "Curated Demo Evidence\nClinVar style JSON" as ClinVar
  database "HPO style Phenotype Data\nLocal JSON" as HPO
  database "PubMed Abstracts\nLive or cached" as PubMed
  database "Uploaded Report Text\nUser provided" as UploadedEvidence
}

rectangle "Evidence Pipeline" as Pipeline {
  rectangle "Evidence Collector" as Collector
  rectangle "EvidenceChunk Builder" as Chunker
  rectangle "Source ID Assigner\nS1, S2, S3" as SourceIDs
}

rectangle "Retrieval Layer" as Retrieval {
  rectangle "Embedding Model\nsentence-transformers" as Embedder
  database "Vector Store\nChromaDB" as Chroma
  rectangle "Top-K Retriever" as TopK
}

rectangle "Gemma 4 Reasoning Layer" as GemmaLayer {
  rectangle "Prompt Builder\nSystem rules + evidence" as PromptBuilder
  rectangle "Gemma Client Abstraction" as GemmaClient
  rectangle "Local Backend\nMLX, llama.cpp, or Ollama" as LocalBackend
  rectangle "Structured Markdown Report" as RawReport
}

rectangle "Trust and Safety Layer" as Trust {
  rectangle "Claim Splitter" as ClaimSplitter
  rectangle "Citation Checker" as CitationChecker
  rectangle "Unsupported Claim Flagger" as UnsupportedFlagger
  rectangle "Grounding Score" as GroundingScore
  rectangle "Expert Review Checklist" as Checklist
}

rectangle "Final Output" as Output {
  rectangle "Auditable Evidence Report" as FinalReport
  rectangle "Supported Claims" as SupportedClaims
  rectangle "Weak or Missing Evidence" as MissingEvidence
  rectangle "Research Use Only Warning" as Warning
}

User --> UI
UI --> Input
UI --> Upload
Input --> Normalize
Upload --> Extractor
Normalize --> CaseObj
Normalize --> PhenParser

ClinVar --> Collector
HPO --> Collector
PubMed --> Collector
UploadedEvidence --> Collector
Extractor --> UploadedEvidence

CaseObj --> Collector
PhenParser --> Collector
Collector --> Chunker
Chunker --> SourceIDs
SourceIDs --> EvidenceCards
SourceIDs --> Embedder
Embedder --> Chroma
Chroma --> TopK
CaseObj --> TopK
TopK --> PromptBuilder

PromptBuilder --> GemmaClient
GemmaClient --> LocalBackend
LocalBackend --> RawReport
RawReport --> ClaimSplitter
ClaimSplitter --> CitationChecker
CitationChecker --> UnsupportedFlagger
UnsupportedFlagger --> GroundingScore
UnsupportedFlagger --> Checklist

RawReport --> FinalReport
GroundingScore --> FinalReport
Checklist --> FinalReport
FinalReport --> ReportView
GroundingScore --> AuditView
UnsupportedFlagger --> AuditView
FinalReport --> ExportView

FinalReport --> SupportedClaims
FinalReport --> MissingEvidence
FinalReport --> Warning

note right of GemmaClient
Backend must be configurable.
Do not hardcode one model server.
Support mock mode for development.
end note

note bottom of Trust
The system must not diagnose,
provide treatment advice,
or invent evidence.
end note

@enduml
```
