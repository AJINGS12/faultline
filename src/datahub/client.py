import os
from datahub.ingestion.graph.client import DataHubGraph, DataHubGraphConfig
from datahub.metadata.schema_classes import OwnershipClass, DatasetPropertiesClass


class DataHubClient:
    def __init__(self, server: str | None = None, token: str | None = None):
        self.server = server or os.getenv("DATAHUB_GMS_URL", "http://localhost:8080")
        self.token = token or os.getenv("DATAHUB_TOKEN")
        self.graph = DataHubGraph(
            DataHubGraphConfig(server=self.server, token=self.token)
        )

    def get_downstream_lineage(self, urn: str) -> list[dict]:
        """
        Return every downstream asset reachable from `urn` (one hop) using
        DataHub's searchAcrossLineage GraphQL API.
        """
        query = """
        query getLineage($urn: String!) {
          searchAcrossLineage(
            input: {
              urn: $urn
              direction: DOWNSTREAM
              start: 0
              count: 50
              orFilters: []
            }
          ) {
            searchResults {
              degree
              entity {
                urn
                type
              }
            }
          }
        }
        """
        result = self.graph.execute_graphql(query, variables={"urn": urn})
        results = []
        for item in result["searchAcrossLineage"]["searchResults"]:
            if item["degree"] != 1:
                continue
            entity = item["entity"]
            entity_urn = entity["urn"]
            entity_type = entity["type"].lower()
            parts = entity_urn.rstrip(")").split(",")
            if entity_type == "dataset" and len(parts) >= 2:
                name = parts[-2]
            else:
                name = parts[-1] if parts else entity_urn
            results.append({"urn": entity_urn, "name": name, "type": entity_type})
        return results

    def get_owners(self, urn: str) -> list[dict]:
        """Return the declared owners of a given asset."""
        ownership = self.graph.get_aspect(entity_urn=urn, aspect_type=OwnershipClass)
        if not ownership:
            return []
        owners = []
        for owner in ownership.owners:
            owner_urn = owner.owner
            name = owner_urn.split(":")[-1] if ":" in owner_urn else owner_urn
            owners.append({
                "name": name,
                "email": f"{name}@company.com",
                "type": str(owner.type),
            })
        return owners

    def get_asset_metadata(self, urn: str) -> dict:
        """Return basic properties for a given dataset asset."""
        props = self.graph.get_aspect(entity_urn=urn, aspect_type=DatasetPropertiesClass)
        if not props:
            return {}
        return {"name": props.name, "description": props.description}