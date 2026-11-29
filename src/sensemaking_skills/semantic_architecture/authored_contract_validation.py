"""Shared source-bound validation of explicitly authored artifact-contract flows.

The snapshot builder and proposal preflight own their separate record sets
and validation contexts. This adapter checks only the cited manifest mapping;
it neither builds a semantic snapshot nor accepts reviewed knowledge.
"""

from __future__ import annotations

from pathlib import Path

from .knowledge import KnowledgeClaim, KnowledgeRelation
from .source_access import _source


def _validate_authored_contract_flows(
    root: Path, tracked: set[str], claims: list[KnowledgeClaim], edges: list[KnowledgeRelation],
) -> None:
    """Check cited artifact-manifest producer/consumer flows, not arbitrary graph edges.

    This optional, evidence-specific adapter preserves the general knowledge schema
    in repos without Sensemaking's artifact-contracts.yaml format.
    """
    import yaml

    by_id = {c.id: c for c in claims}
    manifests: dict[str, dict] = {}
    for edge in edges:
        if edge.predicate != "flows_to":
            continue
        references = [r[5:] for r in edge.evidence_refs
                      if r.startswith("file:") and r.endswith("artifact-contracts.yaml")]
        if not references:
            continue
        contract = by_id.get(edge.attributes.get("carries"))
        source = by_id.get(edge.subject)
        target = by_id.get(edge.object)
        if not contract or not source or not target:
            raise ValueError(f"flow has unresolved endpoints/contract: {edge.id}")
        artifact_id = contract.attributes.get("artifact_id")
        producer = source.attributes.get("contract_actor")
        consumer = target.attributes.get("contract_actor")
        if not all(isinstance(x, str) and x for x in (artifact_id, producer, consumer)):
            raise ValueError(f"flow lacks artifact_id or actor mapping: {edge.id}")
        for reference in references:
            if reference not in manifests:
                body = yaml.safe_load(_source(root, tracked, reference).read_text(encoding="utf-8"))
                artifacts = (body or {}).get("artifacts", []) if isinstance(body, dict) else []
                if not isinstance(artifacts, list):
                    raise ValueError(f"artifact contract source has no artifacts list: {reference}")
                manifests[reference] = {item["id"]: item for item in artifacts
                                        if isinstance(item, dict) and isinstance(item.get("id"), str)}
            entry = manifests[reference].get(artifact_id)
            if not entry or entry.get("produced_by") != producer or consumer not in entry.get("consumed_by", []):
                raise ValueError(f"authored data flow contradicts artifact contract: {edge.id}")
