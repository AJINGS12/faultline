"""
LLM reasoning layer: turns raw lineage + error data into a human-readable
root cause summary and a prioritized notification plan.
"""

import os


def summarize_root_cause(origin_urn: str, error_message: str) -> str:
    """
    Use an LLM to turn a raw error message into a clear, human-readable
    root cause explanation.

    TODO: replace with a real call to the Anthropic API (client.messages.create).
    For now, returns a simple templated summary so the rest of the pipeline
    can be built and tested independently.
    """
    return f"Pipeline feeding `{origin_urn}` failed: {error_message}"


def prioritize_affected_assets(affected_assets: list[dict]) -> list[dict]:
    """
    Optionally rank affected assets by importance (e.g. dashboards viewed by
    execs, or ML models in production) so the most critical owners are
    notified first. Simple pass-through for now.
    """
    return affected_assets
