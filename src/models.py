from __future__ import annotations

from enum import Enum
from pathlib import Path

from pydantic import BaseModel, Field, field_validator


class EvidenceType(str, Enum):
    VARIANT_DATABASE = "variant_database"
    PHENOTYPE_ONTOLOGY = "phenotype_ontology"
    LITERATURE = "literature"
    POPULATION_FREQUENCY = "population_frequency"
    UPLOADED_REPORT = "uploaded_report"


class VariantCase(BaseModel):
    gene: str
    variant: str
    phenotypes: list[str] = Field(default_factory=list)
    disease_context: str | None = None

    @field_validator("gene", "variant")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Value cannot be empty")
        return value

    @field_validator("phenotypes", mode="before")
    @classmethod
    def normalize_phenotypes(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        return [item.strip() for item in value if item.strip()]

    @property
    def query_text(self) -> str:
        phenotype_text = " ".join(self.phenotypes)
        disease_text = self.disease_context or ""
        return f"{self.gene} {self.variant} {phenotype_text} {disease_text}".strip()


class EvidenceChunk(BaseModel):
    source_id: str = ""
    source: str
    title: str
    evidence_type: EvidenceType
    content: str
    key_finding: str
    confidence: str
    link_or_citation: str
    gene: str | None = None
    variant: str | None = None
    relevance_score: float = 0.0

    @property
    def searchable_text(self) -> str:
        parts = [
            self.source,
            self.title,
            self.gene or "",
            self.variant or "",
            self.evidence_type.value,
            self.key_finding,
            self.content,
        ]
        return " ".join(parts).lower()


class EvidenceCard(BaseModel):
    source_id: str
    source: str
    evidence_type: EvidenceType
    key_finding: str
    confidence: str
    link_or_citation: str
    relevance_score: float


class GroundingAuditResult(BaseModel):
    supported_claims: list[str] = Field(default_factory=list)
    weak_claims: list[str] = Field(default_factory=list)
    unsupported_claims: list[str] = Field(default_factory=list)
    missing_evidence: list[str] = Field(default_factory=list)
    grounding_score: float = 0.0


class EvidenceReport(BaseModel):
    case: VariantCase
    evidence: list[EvidenceChunk]
    markdown: str
    audit: GroundingAuditResult


def project_root() -> Path:
    return Path(__file__).resolve().parents[1]

