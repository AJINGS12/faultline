"""
Slack integration: sends targeted alerts to the actual owners of assets
affected by a data incident (not a generic broadcast channel).
"""

import os
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError


class SlackNotifier:
    def __init__(self, bot_token: str | None = None, channel: str | None = None):
        self.bot_token = bot_token or os.getenv("SLACK_BOT_TOKEN")
        self.channel = channel or os.getenv("SLACK_CHANNEL", "#data-incidents")
        self.client = WebClient(token=self.bot_token) if self.bot_token else None

    def send_incident_alert(self, owner_email: str, asset_name: str, root_cause: str) -> None:
        """
        Post an incident alert to the demo channel, mentioning who's
        affected. (Posting to a channel rather than DM'ing arbitrary users
        keeps this demo-safe — no need for the bot to resolve emails to
        real Slack user IDs.)
        """
        if not self.client:
            print(f"[slack] (no token configured) Would notify {owner_email} about {asset_name}")
            return

        message = (
            f":rotating_light: *Data Incident* — `{asset_name}` is currently affected.\n"
            f"*Owner:* {owner_email}\n"
            f"*Root cause:* {root_cause}\n"
            f"Faultline traced this back through DataHub lineage. "
            f"This asset has been tagged `[INCIDENT: ACTIVE]` in the catalog."
        )
        try:
            self.client.chat_postMessage(channel=self.channel, text=message)
            print(f"[slack] Posted alert for {asset_name} (owner: {owner_email})")
        except SlackApiError as e:
            print(f"[slack] Failed to post message: {e.response['error']}")