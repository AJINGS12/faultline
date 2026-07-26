"""
Simulates a pipeline/data-quality failure so Faultline can be demoed without
needing a live Airflow/dbt/Great Expectations setup.

Run with:
    python -m src.triggers.simulate_failure
"""

from src.agent.orchestrator import handle_incident

# In a real deployment, this URN and error message would come from an
# Airflow failure callback, a dbt test failure webhook, or a Great
# Expectations validation result. For the hackathon demo, we hardcode
# a plausible failure so the full pipeline can be shown end-to-end.

SIMULATED_FAILURE = {
    "origin_urn": "urn:li:dataset:(urn:li:dataPlatform:snowflake,analytics.stg_orders,PROD)",
    "error_message": "dbt test 'not_null_order_id' failed on stg_orders: 214 null values found",
}


def main():
    print(f"[simulate_failure] Triggering incident for {SIMULATED_FAILURE['origin_urn']}")
    handle_incident(
        origin_urn=SIMULATED_FAILURE["origin_urn"],
        error_message=SIMULATED_FAILURE["error_message"],
    )


if __name__ == "__main__":
    main()
