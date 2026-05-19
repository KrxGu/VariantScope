from src.grounding_audit import audit_report


def test_audit_flags_uncited_factual_claims():
    report = """
# Report
MECP2 is associated with Rett syndrome. [S1]
This variant is clinically definitive.
Missing segregation evidence is noted.
"""

    audit = audit_report(report)

    assert len(audit.supported_claims) == 1
    assert any("clinically definitive" in claim for claim in audit.unsupported_claims)
    assert any("Missing segregation" in claim for claim in audit.missing_evidence)
    assert audit.grounding_score < 1

