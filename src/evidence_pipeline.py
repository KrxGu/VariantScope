from __future__ import annotations

import json
from pathlib import Path

from src.models import EvidenceChunk, EvidenceType, VariantCase, project_root


LOCAL_EVIDENCE_FILES = (
    "clinvar_demo.json",
    "hpo_demo.json",
    "pubmed_demo.json",
)


def load_json(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, list):
        raise ValueError(f"Expected a list in {path}")
    return data


def load_demo_cases(data_dir: Path | None = None) -> list[VariantCase]:
    data_dir = data_dir or project_root() / "data"
    return [VariantCase(**item) for item in load_json(data_dir / "demo_cases.json")]


def evidence_from_record(record: dict) -> EvidenceChunk:
    return EvidenceChunk(
        source=record["source"],
        title=record["title"],
        evidence_type=EvidenceType(record["evidence_type"]),
        content=record["content"],
        key_finding=record["key_finding"],
        confidence=record.get("confidence", "unspecified"),
        link_or_citation=record.get("link_or_citation", "Local demo evidence"),
        gene=record.get("gene") or None,
        variant=record.get("variant") or None,
    )


def assign_source_ids(chunks: list[EvidenceChunk]) -> list[EvidenceChunk]:
    assigned: list[EvidenceChunk] = []
    for index, chunk in enumerate(chunks, start=1):
        assigned.append(chunk.model_copy(update={"source_id": f"S{index}"}))
    return assigned


def load_local_evidence(data_dir: Path | None = None) -> list[EvidenceChunk]:
    data_dir = data_dir or project_root() / "data"
    chunks: list[EvidenceChunk] = []
    for filename in LOCAL_EVIDENCE_FILES:
        for record in load_json(data_dir / filename):
            chunks.append(evidence_from_record(record))
    return assign_source_ids(chunks)


def uploaded_text_to_evidence(filename: str, text: str) -> EvidenceChunk | None:
    normalized = text.strip()
    if not normalized:
        return None
    return EvidenceChunk(
        source_id="",
        source="Uploaded file",
        title=filename,
        evidence_type=EvidenceType.UPLOADED_REPORT,
        content=normalized[:4000],
        key_finding="Uploaded document text was provided by the user and should be treated as case-specific evidence requiring expert review.",
        confidence="user uploaded",
        link_or_citation=filename,
    )


def collect_evidence(uploaded_chunks: list[EvidenceChunk] | None = None) -> list[EvidenceChunk]:
    chunks = load_local_evidence()
    chunks.extend(uploaded_chunks or [])
    return assign_source_ids(chunks)

