# Sample Slack Alert (produced by Faultline)

**Channel:** DM to `jane.doe@company.com`

> :rotating_light: **Data Incident** — `Q3 Revenue Dashboard` is currently affected.
>
> **Root cause:** Pipeline feeding `analytics.stg_orders` failed: dbt test
> `not_null_order_id` failed — 214 null values found.
>
> Faultline traced this back through DataHub lineage. This asset has been
> tagged `[INCIDENT: ACTIVE]` in the catalog.
>
> Origin: `urn:li:dataset:(urn:li:dataPlatform:snowflake,analytics.stg_orders,PROD)`
