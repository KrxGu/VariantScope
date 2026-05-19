from src.evidence_pipeline import load_local_evidence
from src.models import VariantCase
from src.retriever import retrieve_evidence


def test_mecp2_query_retrieves_mecp2_evidence_first():
    variant_case = VariantCase(
        gene="MECP2",
        variant="p.Arg168*",
        phenotypes=["developmental regression", "seizures", "loss of speech", "hand stereotypies"],
        disease_context="Rett syndrome",
    )

    results = retrieve_evidence(variant_case, load_local_evidence(), top_k=3)

    assert results
    assert results[0].gene == "MECP2"
    assert results[0].relevance_score > 0
    assert any(chunk.evidence_type.value == "variant_database" for chunk in results)

