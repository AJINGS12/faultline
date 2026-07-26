"""
Write-back layer: this is what makes Faultline more than a read-only bot.

After an incident is investigated and owners are notified, Faultline writes
structured incident context back into DataHub so:
  - anyone browsing the catalog sees the data is currently unreliable
  - the next incident (or the next run of this agent) inherits the history
"""

from datetime import datetime, timezone

from src.datahub.client import DataHubClient


def tag_incident_active(client: DataHubClient, urn: str, incident_id: str) -> None:
    """Apply an [INCIDENT: ACTIVE] tag/glossary term to an affected asset."""
    raise NotImplementedError(
        "Wire this up to the DataHub MCP Server tag/glossary-term write tool"
    )


def clear_incident_tag(client: DataHubClient, urn: str, incident_id: str) -> None:
    """Remove the [INCIDENT: ACTIVE] tag once the incident is resolved."""
    raise NotImplementedError("Wire this up to the DataHub MCP Server tag removal tool")


def log_incident_note(
    client: DataHubClient,
    origin_urn: str,
    root_cause: str,
    affected_assets: list[dict],
    owners_notified: list[str],
) -> dict:
    """
    Write a structured incident record onto the origin asset's timeline
    in DataHub, so future investigations (human or agent) can look it up.
    """
    note = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "root_cause": root_cause,
        "affected_asset_count": len(affected_assets),
        "affected_assets": [a["urn"] for a in affected_assets],
        "owners_notified": owners_notified,
    }
    raise NotImplementedError(
        "Wire this up to the DataHub MCP Server 'add structured property / note' tool. "
        f"Note payload prepared: {note}"
    )
