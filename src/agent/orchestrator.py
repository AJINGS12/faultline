"""
Faultline orchestrator: the main agent loop.

    Trigger -> Read DataHub -> Reason -> Act -> Write Back

This is the file that ties every module together. Each step currently
raises NotImplementedError deeper in the stack (DataHub calls, Slack, Jira)
until those integrations are wired up — this file defines the *shape* of
the agent so the team can build out each piece independently.
"""

import uuid

from src.agent.reasoning import summarize_root_cause, prioritize_affected_assets
from src.datahub.client import DataHubClient
from src.datahub.lineage import compute_blast_radius
from src.datahub.writeback import tag_incident_active, log_incident_note
from src.integrations.slack import SlackNotifier
from src.integrations.jira import JiraTicketer


def handle_incident(origin_urn: str, error_message: str) -> None:
    incident_id = str(uuid.uuid4())
    print(f"[orchestrator] New incident {incident_id} at {origin_urn}")

    datahub = DataHubClient()
    slack = SlackNotifier()
    jira = JiraTicketer()

    # 1. Read DataHub: compute blast radius (downstream assets + owners)
    print("[orchestrator] Computing blast radius via DataHub lineage...")
    affected_assets = compute_blast_radius(datahub, origin_urn)
    affected_assets = prioritize_affected_assets(affected_assets)

    # 2. Reason: turn the raw error into a clear root cause summary
    root_cause = summarize_root_cause(origin_urn, error_message)
    print(f"[orchestrator] Root cause: {root_cause}")
    print(f"[orchestrator] {len(affected_assets)} downstream assets affected")

    # 3. Act: notify owners + open a ticket
    owners_notified = []
    for asset in affected_assets:
        for owner in asset.get("owners", []):
            slack.send_incident_alert(
                owner_email=owner["email"],
                asset_name=asset["name"],
                root_cause=root_cause,
            )
            owners_notified.append(owner["email"])

    jira.create_incident_ticket(
        origin_asset=origin_urn,
        root_cause=root_cause,
        affected_assets=affected_assets,
    )

    # 4. Write back: tag affected assets + log incident note in DataHub
    for asset in affected_assets:
        tag_incident_active(datahub, asset["urn"], incident_id)

    log_incident_note(
        datahub,
        origin_urn=origin_urn,
        root_cause=root_cause,
        affected_assets=affected_assets,
        owners_notified=owners_notified,
    )

    print(f"[orchestrator] Incident {incident_id} handled and written back to DataHub.")
