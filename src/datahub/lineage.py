"""
Lineage traversal helpers built on top of DataHubClient.

Given a broken asset, compute the full "blast radius" — every downstream
asset affected, along with who owns each one — so the agent knows exactly
who to notify.
"""

from src.datahub.client import DataHubClient


def compute_blast_radius(client: DataHubClient, origin_urn: str) -> list[dict]:
    """
    Walk the lineage graph downstream from origin_urn and return a flat
    list of affected assets, each annotated with their owners.

    Returns:
        [
            {
                "urn": "...",
                "name": "...",
                "type": "dashboard" | "dataset" | "ml_model",
                "owners": [{"name": "...", "email": "..."}],
            },
            ...
        ]
    """
    downstream_assets = client.get_downstream_lineage(origin_urn)

    affected = []
    for asset in downstream_assets:
        owners = client.get_owners(asset["urn"])
        affected.append({**asset, "owners": owners})

    return affected
