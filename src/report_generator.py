from __future__ import annotations

from pathlib import Path

from src.gemma_client import GemmaClient
from src.models import EvidenceChunk, VariantCase, project_root


REPORT_SECTIONS = [
    "## 1. Case Summary",
    "## 2. Retrieved Evidence Snapshot",
    "## 3. Gene Disease Relevance",
    "## 4. Variant Evidence",
    "## 5. Phenotype Match",
    "## 6. Literature Evidence",
    "## 7. Population Frequency and Constraint Signals",
    "## 8. Evidence Strength",
    "## 9. Missing Evidence",
    "## 10. Expert Review Checklist",
    "## 11. Final Non Clinical Interpretation Support",
]


def load_prompt(filename: str, prompts_dir: Path | None = None) -> str:
    prompts_dir = prompts_dir or project_root() / "prompts"
    return (prompts_dir / filename).read_text(encoding="utf-8")


def format_evidence_context(evidence: list[EvidenceChunk]) -> str:
    blocks = []
    for chunk in evidence:
        content = chunk.content[:700]
        blocks.append(
            "\n".join(
                [
                    f"[{chunk.source_id}] Source: {chunk.source}",
                    f"Title: {chunk.title}",
                    f"Type: {chunk.evidence_type.value}",
                    f"Gene: {chunk.gene or 'not specified'}",
                    f"Variant: {chunk.variant or 'not specified'}",
                    f"Confidence: {chunk.confidence}",
                    f"Key finding: {chunk.key_finding}",
                    f"Content: {content}",
                ]
            )
        )
    return "\n\n".join(blocks)


def build_user_prompt(variant_case: VariantCase, evidence: list[EvidenceChunk]) -> str:
    template = load_prompt("report_prompt.txt")
    phenotypes = ", ".join(variant_case.phenotypes)
    return f"""{template}

Structured case:
- Gene: {variant_case.gene}
- Variant: {variant_case.variant}
- Submitted phenotypes: {phenotypes}
- Disease context: {variant_case.disease_context or "not specified"}

Retrieved evidence:
{format_evidence_context(evidence)}
"""


def evidence_by_type(evidence: list[EvidenceChunk], evidence_type: str) -> list[EvidenceChunk]:
    return [chunk for chunk in evidence if chunk.evidence_type.value == evidence_type]


def source_refs(chunks: list[EvidenceChunk]) -> str:
    refs = " ".join(f"[{chunk.source_id}]" for chunk in chunks if chunk.source_id)
    return refs or "No cited source available."


def generate_mock_report(variant_case: VariantCase, evidence: list[EvidenceChunk]) -> str:
    variant_chunks = evidence_by_type(evidence, "variant_database")
    phenotype_chunks = evidence_by_type(evidence, "phenotype_ontology")
    literature_chunks = evidence_by_type(evidence, "literature")
    frequency_chunks = evidence_by_type(evidence, "population_frequency")
    phenotype_text = ", ".join(variant_case.phenotypes)

    rows = [
        f"| {chunk.source} [{chunk.source_id}] | {chunk.evidence_type.value} | {chunk.key_finding} | {chunk.confidence} | {chunk.link_or_citation} |"
        for chunk in evidence
    ]

    return f"""# VariantScope Evidence Review Report

## 1. Case Summary
- Gene: {variant_case.gene}
- Variant: {variant_case.variant}
- Submitted phenotypes: {phenotype_text}
- Scope: Research evidence review only, not diagnosis. Expert review is required.

## 2. Retrieved Evidence Snapshot
| Source | Evidence Type | Key Finding | Confidence | Link or Citation |
|---|---|---|---|---|
{chr(10).join(rows)}

## 3. Gene Disease Relevance
Retrieved evidence supports reviewing {variant_case.gene} in the submitted disease context using local curated evidence only. {source_refs(phenotype_chunks + literature_chunks)}

## 4. Variant Evidence
Available variant evidence states that {variant_case.variant} has curated demo evidence relevant to {variant_case.gene}. {source_refs(variant_chunks)}

## 5. Phenotype Match
The submitted phenotypes overlap with retrieved phenotype evidence when considering: {phenotype_text}. {source_refs(phenotype_chunks)}

## 6. Literature Evidence
The retrieved literature summary supports MECP2 and Rett syndrome evidence review when relevant to the submitted case. {source_refs(literature_chunks)}

## 7. Population Frequency and Constraint Signals
Complete population frequency and constraint evidence is missing or incomplete in this demo dataset. {source_refs(frequency_chunks)}

## 8. Evidence Strength
Moderate supporting evidence. This reflects curated demo evidence and phenotype overlap, not clinical validity. {source_refs(evidence)}

## 9. Missing Evidence
- Segregation evidence is missing.
- Functional assay evidence is missing.
- Complete population frequency and constraint evidence may be missing.
- Full clinical context and inheritance information are missing.

## 10. Expert Review Checklist
- Confirm variant nomenclature and transcript.
- Review original database records and primary literature.
- Assess inheritance, segregation, and population frequency.
- Evaluate phenotype fit using expert clinical genetics review.
- Document uncertainty and unresolved evidence gaps.

## 11. Final Non Clinical Interpretation Support
The retrieved evidence supports prioritizing this variant for expert research review in the context of the submitted phenotypes. This is not a diagnosis, not medical advice, not a clinical validity claim, and requires expert review. {source_refs(evidence)}
"""


def generate_report(variant_case: VariantCase, evidence: list[EvidenceChunk], client: GemmaClient | None = None) -> str:
    client = client or GemmaClient()
    system_prompt = load_prompt("system_prompt.txt")
    user_prompt = build_user_prompt(variant_case, evidence)
    generated = client.generate_report(system_prompt, user_prompt, evidence)
    if generated:
        return generated
    return generate_mock_report(variant_case, evidence)
