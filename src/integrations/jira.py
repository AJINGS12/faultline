"""
Jira integration: opens an incident ticket pre-filled with lineage context
and error details, so a human doesn't start the investigation from zero.
"""

import os


class JiraTicketer:
    def __init__(self, base_url: str | None = None, api_token: str | None = None):
        self.base_url = base_url or os.getenv("JIRA_BASE_URL")
        self.api_token = api_token or os.getenv("JIRA_API_TOKEN")

    def create_incident_ticket(
        self, origin_asset: str, root_cause: str, affected_assets: list[dict]
    ) -> str:
        """
        Create a Jira ticket summarizing the incident and return the ticket URL/key.
        """
        description = (
            f"Faultline detected a failure originating at `{origin_asset}`.\n\n"
            f"Root cause: {root_cause}\n\n"
            f"Affected downstream assets ({len(affected_assets)}):\n"
            + "\n".join(f"- {a['name']} ({a['urn']})" for a in affected_assets)
        )
        raise NotImplementedError(
            f"Wire this up to the Jira REST API (POST /rest/api/3/issue). Draft: {description}"
        )
