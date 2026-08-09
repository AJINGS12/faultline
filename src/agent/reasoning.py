
import os
from anthropic import Anthropic


def summarize_root_cause(origin_urn: str, error_message: str, affected_assets: list[dict] | None = None) -> str:
    """
    Use Claude to turn a raw error message + lineage context into a clear,
    human-readable root cause explanation suitable for a Slack alert.
    """
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        # Fallback if no API key is configured
        return f"Pipeline feeding `{origin_urn}` failed: {error_message}"

    client = Anthropic(api_key=api_key)

    affected_summary = ""
    if affected_assets:
        names = ", ".join(a["name"] for a in affected_assets)
        affected_summary = f"\nDownstream assets affected: {names}"

    prompt = (
        f"A data pipeline just failed. Write a single, clear, plain-English "
        f"sentence (under 30 words) explaining what broke and its likely impact, "
        f"suitable for a Slack alert to a data engineer. No preamble, just the sentence.\n\n"
        f"Origin asset: {origin_urn}\n"
        f"Error: {error_message}"
        f"{affected_summary}"
    )

    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=150,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text.strip()


def prioritize_affected_assets(affected_assets: list[dict]) -> list[dict]:
    """
    Optionally rank affected assets by importance. Simple pass-through for now.
    """
    return affected_assets