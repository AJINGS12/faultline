"""
DataHub connection layer for Faultline.

Wraps calls to the DataHub MCP Server (or Agent Context Kit) so the rest
of the agent doesn't need to know about transport details.

TODO: replace stub calls with real MCP Server tool calls once credentials
and the local DataHub instance (via Quickstart) are set up.
"""

import os


class DataHubClient:
    def __init__(self, mcp_server_url: str | None = None, token: str | None = None):
        self.mcp_server_url = mcp_server_url or os.getenv("DATAHUB_MCP_URL")
        self.token = token or os.getenv("DATAHUB_TOKEN")

    def get_downstream_lineage(self, urn: str) -> list[dict]:
        """
        Given a dataset/asset URN, return every downstream asset reachable
        through DataHub's lineage graph.

        Expected return shape (example):
        [
            {"urn": "urn:li:dataset:(...)", "type": "dataset", "name": "..."},
            {"urn": "urn:li:dashboard:(...)", "type": "dashboard", "name": "..."},
        ]
        """
        raise NotImplementedError("Wire this up to the DataHub MCP Server 'lineage' tool")

    def get_owners(self, urn: str) -> list[dict]:
        """
        Return the declared owners of a given asset.

        Expected return shape (example):
        [{"name": "Jane Doe", "email": "jane@company.com", "type": "TECHNICAL_OWNER"}]
        """
        raise NotImplementedError("Wire this up to the DataHub MCP Server 'ownership' tool")

    def get_asset_metadata(self, urn: str) -> dict:
        """Return schema, description, and tags for a given asset."""
        raise NotImplementedError("Wire this up to the DataHub MCP Server 'metadata' tool")
