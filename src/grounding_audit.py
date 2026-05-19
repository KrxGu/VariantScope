from __future__ import annotations

import re

from src.models import GroundingAuditResult


SOURCE_ID_PATTERN = re.compile(r"\[S\d+\]")
CLAIM_SPLIT_PATTERN = re.compile(r"(?<=[.!?])\s+")
WEAK_LANGUAGE = ("missing", "insufficient", "unknown", "may", "requires expert review", "not a diagnosis")


def split_claims(report: str) -> list[str]:
    claims = []
    for line in report.splitlines():
        normalized_line = line.strip()
        if not normalized_line or normalized_line.startswith("#") or normalized_line.startswith("|---"):
            continue
        if SOURCE_ID_PATTERN.search(normalized_line):
            claims.append(normalized_line)
            continue
        for claim in CLAIM_SPLIT_PATTERN.split(normalized_line):
            normalized = claim.strip()
            if normalized:
                claims.append(normalized)
    return claims


def is_factual_claim(claim: str) -> bool:
    if claim.startswith("|") or claim.startswith("- "):
        return True
    return len(claim.split()) >= 5


def audit_report(report: str) -> GroundingAuditResult:
    supported: list[str] = []
    weak: list[str] = []
    unsupported: list[str] = []
    missing: list[str] = []

    for claim in split_claims(report):
        if not is_factual_claim(claim):
            continue
        lower_claim = claim.lower()
        if "missing" in lower_claim or "insufficient" in lower_claim:
            missing.append(claim)
        if SOURCE_ID_PATTERN.search(claim):
            supported.append(claim)
        elif any(term in lower_claim for term in WEAK_LANGUAGE):
            weak.append(claim)
        else:
            unsupported.append(claim)

    total = len(supported) + len(weak) + len(unsupported)
    grounding_score = round(len(supported) / total, 2) if total else 1.0
    return GroundingAuditResult(
        supported_claims=supported,
        weak_claims=weak,
        unsupported_claims=unsupported,
        missing_evidence=missing,
        grounding_score=grounding_score,
    )
