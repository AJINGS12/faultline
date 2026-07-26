"""
Slack integration: sends targeted alerts to the actual owners of assets
affected by a data incident (not a generic broadcast channel).
"""

import os


class SlackNotifier:
    def __init__(self, bot_token: str | None = None):
        self.bot_token = bot_token or os.getenv("SLACK_BOT_TOKEN")

    def send_incident_alert(self, owner_email: str, asset_name: str, root_cause: str) -> None:
        """
        Send a direct message (or channel post) to the owner of an affected
        asset, explaining what broke and why it affects them.
        """
        message = (
            f":rotating_light: *Data Incident* — `{asset_name}` is currently affected.\n"
            f"*Root cause:* {root_cause}\n"
            f"Faultline traced this back through DataHub lineage. "
            f"This asset has been tagged `[INCIDENT: ACTIVE]` in the catalog."
        )
        raise NotImplementedError(
            f"Wire this up to the Slack Web API (chat.postMessage). Draft message: {message}"
        )
