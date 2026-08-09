"""
Jira integration: opens an incident ticket pre-filled with lineage context
and error details, so a human doesn't start the investigation from zero.
"""

import os
import requests
from requests.auth import HTTPBasicAuth


class JiraTicketer:
    def __init__(
        self,
        base_url: str | None = None,
        email: str | None = None,
        api_token: str | None = None,
        project_key: str | None = None,
    ):
        self.base_url = (base_url or os.getenv("JIRA_BASE_URL", "")).rstrip("/")
        self.email = email or os.getenv("JIRA_EMAIL")
        self.api_token = api_token or os.getenv("JIRA_API_TOKEN")
        self.project_key = project_key or os.getenv("JIRA_PROJECT_KEY", "FLT")

    def create_incident_ticket(
        self, origin_asset: str, root_cause: str, affected_assets: list[dict]
    ) -> str | None:
        """
        Create a Jira ticket summarizing the incident and return the ticket URL.
        """
        if not (self.base_url and self.email and self.api_token):
            print("[jira] (no credentials configured) Would create incident ticket")
            return None

        affected_lines = "\n".join(
            f"- {a['name']} ({a['urn']})" for a in affected_assets
        )
        description = (
            f"Faultline detected a failure originating at {origin_asset}.\n\n"
            f"Root cause: {root_cause}\n\n"
            f"Affected downstream assets ({len(affected_assets)}):\n{affected_lines}"
        )

        payload = {
            "fields": {
                "project": {"key": self.project_key},
                "summary": f"[Faultline] Incident affecting {len(affected_assets)} downstream asset(s)",
                "description": {
                    "type": "doc",
                    "version": 1,
                    "content": [
                        {
                            "type": "paragraph",
                            "content": [{"type": "text", "text": description}],
                        }
                    ],
                },
                "issuetype": {"name": "Task"},
            }
        }

        resp = requests.post(
            f"{self.base_url}/rest/api/3/issue",
            json=payload,
            auth=HTTPBasicAuth(self.email, self.api_token),
            headers={"Content-Type": "application/json"},
        )

        if resp.status_code != 201:
            print(f"[jira] Failed to create ticket: {resp.status_code} {resp.text}")
            return None

        issue_key = resp.json()["key"]
        ticket_url = f"{self.base_url}/browse/{issue_key}"
        print(f"[jira] Created ticket {issue_key}: {ticket_url}")
        return ticket_url