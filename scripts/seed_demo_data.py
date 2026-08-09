"""
Lightweight seed script for Faultline demo data.
"""
from datahub.metadata.schema_classes import InputFieldsClass, EdgeClass
from datahub.emitter.mce_builder import make_dataset_urn, make_dashboard_urn, make_user_urn
from datahub.emitter.mcp import MetadataChangeProposalWrapper
from datahub.emitter.rest_emitter import DatahubRestEmitter
from datahub.metadata.schema_classes import (
    DatasetPropertiesClass,
    UpstreamLineageClass,
    UpstreamClass,
    OwnershipClass,
    OwnerClass,
    OwnershipTypeClass,
    DashboardInfoClass,
    ChangeTypeClass,
)

GMS_SERVER = "http://localhost:8080"

STG_ORDERS = make_dataset_urn(platform="snowflake", name="analytics.stg_orders", env="PROD")
ORDERS_CLEAN = make_dataset_urn(platform="snowflake", name="analytics.orders_clean", env="PROD")
REVENUE_DASHBOARD = make_dashboard_urn(platform="looker", name="q3_revenue")

JANE = make_user_urn("jane.doe")
DATA_ENG = make_user_urn("data-eng-team")


def emit(emitter, urn, aspect, aspect_name):
    mcp = MetadataChangeProposalWrapper(
        entityUrn=urn,
        aspect=aspect,
        changeType=ChangeTypeClass.UPSERT,
    )
    emitter.emit(mcp)
    print(f"  emitted {aspect_name} for {urn}")


def main():
    emitter = DatahubRestEmitter(gms_server=GMS_SERVER)
    emitter.test_connection()
    print(f"Connected to DataHub at {GMS_SERVER}\n")

    print("Creating stg_orders...")
    emit(emitter, STG_ORDERS, DatasetPropertiesClass(
        name="stg_orders",
        description="Staging table for raw order events, before cleaning.",
    ), "DatasetProperties")
    emit(emitter, STG_ORDERS, OwnershipClass(
        owners=[OwnerClass(owner=DATA_ENG, type=OwnershipTypeClass.TECHNICAL_OWNER)]
    ), "Ownership")

    print("Creating orders_clean...")
    emit(emitter, ORDERS_CLEAN, DatasetPropertiesClass(
        name="orders_clean",
        description="Cleaned, deduplicated order records used for analytics.",
    ), "DatasetProperties")
    emit(emitter, ORDERS_CLEAN, UpstreamLineageClass(
        upstreams=[UpstreamClass(dataset=STG_ORDERS, type="TRANSFORMED")]
    ), "UpstreamLineage")
    emit(emitter, ORDERS_CLEAN, OwnershipClass(
        owners=[OwnerClass(owner=DATA_ENG, type=OwnershipTypeClass.TECHNICAL_OWNER)]
    ), "Ownership")

    print("Creating Revenue Dashboard...")
    emit(emitter, REVENUE_DASHBOARD, DashboardInfoClass(
        title="Q3 Revenue Dashboard",
        description="Executive dashboard tracking quarterly revenue.",
        charts=[],
        datasets=[ORDERS_CLEAN],
        lastModified={"time": 0, "actor": JANE},
    ), "DashboardInfo")
    emit(emitter, REVENUE_DASHBOARD, OwnershipClass(
        owners=[OwnerClass(owner=JANE, type=OwnershipTypeClass.BUSINESS_OWNER)]
    ), "Ownership")

    print("\nDone. Seeded:")
    print(f"  {STG_ORDERS}")
    print(f"  {ORDERS_CLEAN}")
    print(f"  {REVENUE_DASHBOARD}")
    print("\nSearch for 'orders' or 'revenue' in the DataHub UI to see them.")


if __name__ == "__main__":
    main()