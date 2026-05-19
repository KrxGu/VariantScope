from src.evidence_pipeline import load_local_evidence
from src.grounding_audit import audit_report
from src.models import EvidenceReport, VariantCase
from src.report_generator import REPORT_SECTIONS, generate_mock_report
from src.retriever import retrieve_evidence


def test_mock_report_contains_required_sections_and_safety_language():
    variant_case = VariantCase(
        gene="MECP2",
        variant="p.Arg168*",
        phenotypes=["developmental regression", "seizures"],
        disease_context="Rett syndrome",
    )
    evidence = retrieve_evidence(variant_case, load_local_evidence(), top_k=5)

    report = generate_mock_report(variant_case, evidence)

    assert "# VariantScope Evidence Review Report" in report
    for section in REPORT_SECTIONS:
        assert section in report
    assert "not a diagnosis" in report.lower()
    assert "expert review" in report.lower()


def test_evidence_report_schema_accepts_generated_report():
    variant_case = VariantCase(
        gene="MECP2",
        variant="p.Arg168*",
        phenotypes=["developmental regression"],
    )
    evidence = retrieve_evidence(variant_case, load_local_evidence(), top_k=3)
    markdown = generate_mock_report(variant_case, evidence)
    audit = audit_report(markdown)

    report = EvidenceReport(case=variant_case, evidence=evidence, markdown=markdown, audit=audit)

    assert report.case.gene == "MECP2"
    assert report.evidence
    assert report.audit.grounding_score >= 0

