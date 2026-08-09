
import uuid

from src.agent.reasoning import summarize_root_cause
from src.datahub.client import DataHubClient
from src.datahub.lineage import compute_blast_radius
from src.datahub.writeback import tag_incident_active, log_incident_note
from src.integrations.jira import JiraTicketer
from src.integrations.slack import SlackNotifier


def handle_incident(origin_urn: str, error_message: str) -> None:
    incident_id = str(uuid.uuid4())
    print(f"[orchestrator] New incident {incident_id} at {origin_urn}")

    client = DataHubClient()

    # 1. Read DataHub: compute blast radius (downstream assets + owners)
    print("[orchestrator] Computing blast radius via DataHub lineage...")
    affected_assets = compute_blast_radius(client, origin_urn)
    print(f"[orchestrator] {len(affected_assets)} downstream assets affected:")
    for asset in affected_assets:
        owner_names = ", ".join(o["name"] for o in asset["owners"]) or "no owner"
        print(f"    - {asset['name']} ({asset['type']}), owner: {owner_names}")

    # 2. Reason: turn the raw error into a clear root cause summary
    root_cause = summarize_root_cause(origin_urn, error_message, affected_assets)
    print(f"[orchestrator] Root cause: {root_cause}")

    # 3. Act: notify owners via Slack
    slack = SlackNotifier()
    owners_notified = []
    for asset in affected_assets:
        for owner in asset.get("owners", []):
            slack.send_incident_alert(
                owner_email=owner["email"],
                asset_name=asset["name"],
                root_cause=root_cause,
            )
            owners_notified.append(owner["email"])

    # Open a Jira ticket with full context
    jira = JiraTicketer()
    jira.create_incident_ticket(
        origin_asset=origin_urn,
        root_cause=root_cause,
        affected_assets=affected_assets,
    )

    # 4. Write back: tag affected assets + log incident note in DataHub
    print("[orchestrator] Writing incident tags back to DataHub...")
    for asset in affected_assets:
        tag_incident_active(client, asset["urn"], incident_id)

    log_incident_note(
        client,
        origin_urn=origin_urn,
        root_cause=root_cause,
        affected_assets=affected_assets,
        owners_notified=owners_notified,
    )

    print(f"[orchestrator] Incident {incident_id} handled and written back to DataHub.")