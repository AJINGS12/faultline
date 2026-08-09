from datetime import datetime, timezone

from datahub.emitter.mcp import MetadataChangeProposalWrapper
from datahub.metadata.schema_classes import (
    ChangeTypeClass,
    GlobalTagsClass,
    TagAssociationClass,
    TagPropertiesClass,
    InstitutionalMemoryClass,
    InstitutionalMemoryMetadataClass,
    AuditStampClass,
)

from src.datahub.client import DataHubClient

INCIDENT_TAG_URN = "urn:li:tag:incident-active"


def _ensure_incident_tag_exists(client: DataHubClient) -> None:
    """Create the [INCIDENT: ACTIVE] tag entity itself, if it doesn't exist yet."""
    mcp = MetadataChangeProposalWrapper(
        entityUrn=INCIDENT_TAG_URN,
        aspect=TagPropertiesClass(
            name="INCIDENT: ACTIVE",
            description="Applied by Faultline when this asset is affected by an active data incident.",
        ),
        changeType=ChangeTypeClass.UPSERT,
    )
    client.graph.emit(mcp)


def tag_incident_active(client: DataHubClient, urn: str, incident_id: str) -> None:
    """Apply the [INCIDENT: ACTIVE] tag to an affected asset, preserving any existing tags."""
    _ensure_incident_tag_exists(client)

    existing = client.graph.get_aspect(entity_urn=urn, aspect_type=GlobalTagsClass)
    existing_tags = list(existing.tags) if existing else []

    if any(t.tag == INCIDENT_TAG_URN for t in existing_tags):
        return  # already tagged

    existing_tags.append(TagAssociationClass(tag=INCIDENT_TAG_URN))

    mcp = MetadataChangeProposalWrapper(
        entityUrn=urn,
        aspect=GlobalTagsClass(tags=existing_tags),
        changeType=ChangeTypeClass.UPSERT,
    )
    client.graph.emit(mcp)


def clear_incident_tag(client: DataHubClient, urn: str, incident_id: str) -> None:
    """Remove the [INCIDENT: ACTIVE] tag once the incident is resolved."""
    existing = client.graph.get_aspect(entity_urn=urn, aspect_type=GlobalTagsClass)
    if not existing:
        return

    remaining_tags = [t for t in existing.tags if t.tag != INCIDENT_TAG_URN]

    mcp = MetadataChangeProposalWrapper(
        entityUrn=urn,
        aspect=GlobalTagsClass(tags=remaining_tags),
        changeType=ChangeTypeClass.UPSERT,
    )
    client.graph.emit(mcp)


def log_incident_note(
    client: DataHubClient,
    origin_urn: str,
    root_cause: str,
    affected_assets: list[dict],
    owners_notified: list[str],
) -> dict:
    """
    Write a structured incident record onto the origin asset's timeline
    in DataHub (as an institutional memory note), so future investigations
    (human or agent) can look it up.
    """
    now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)

    affected_names = ", ".join(a["name"] for a in affected_assets) or "none"
    owners_str = ", ".join(owners_notified) or "none"

    description = (
        f"[Faultline Incident] {root_cause}\n"
        f"Affected assets ({len(affected_assets)}): {affected_names}\n"
        f"Owners notified: {owners_str}"
    )

    note = InstitutionalMemoryMetadataClass(
        url="https://github.com/AJINGS12/faultline",
        description=description,
        createStamp=AuditStampClass(
            time=now_ms,
            actor="urn:li:corpuser:datahub",
        ),
    )

    existing = client.graph.get_aspect(entity_urn=origin_urn, aspect_type=InstitutionalMemoryClass)
    existing_elements = list(existing.elements) if existing else []
    existing_elements.append(note)

    mcp = MetadataChangeProposalWrapper(
        entityUrn=origin_urn,
        aspect=InstitutionalMemoryClass(elements=existing_elements),
        changeType=ChangeTypeClass.UPSERT,
    )
    client.graph.emit(mcp)

    return {
        "timestamp": now_ms,
        "root_cause": root_cause,
        "affected_asset_count": len(affected_assets),
        "affected_assets": [a["urn"] for a in affected_assets],
        "owners_notified": owners_notified,
    }