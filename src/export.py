from __future__ import annotations

from src.models import GroundingAuditResult


def build_markdown_export(report: str, audit: GroundingAuditResult) -> str:
    unsupported = "\n".join(f"- {claim}" for claim in audit.unsupported_claims) or "- None flagged."
    weak = "\n".join(f"- {claim}" for claim in audit.weak_claims) or "- None flagged."
    return f"""{report.rstrip()}

---

# Grounding Audit

- Grounding score: {audit.grounding_score}
- Supported claims: {len(audit.supported_claims)}
- Weak claims: {len(audit.weak_claims)}
- Unsupported claims: {len(audit.unsupported_claims)}

## Weak Claims
{weak}

## Unsupported Claims
{unsupported}
"""

