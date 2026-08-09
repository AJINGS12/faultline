
from src.datahub.client import DataHubClient


def compute_blast_radius(client: DataHubClient, origin_urn: str, max_hops: int = 5) -> list[dict]:
    """
    Walk the lineage graph downstream from origin_urn, breadth-first,
    up to max_hops levels deep, and return a flat, de-duplicated list of
    affected assets, each annotated with their owners.
    """
    visited = {origin_urn}
    frontier = [origin_urn]
    affected = []

    for _ in range(max_hops):
        if not frontier:
            break
        next_frontier = []
        for urn in frontier:
            downstream_assets = client.get_downstream_lineage(urn)
            for asset in downstream_assets:
                if asset["urn"] in visited:
                    continue
                visited.add(asset["urn"])
                owners = client.get_owners(asset["urn"])
                affected.append({**asset, "owners": owners})
                next_frontier.append(asset["urn"])
        frontier = next_frontier

    return affected