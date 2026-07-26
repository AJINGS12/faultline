# Sample Jira Ticket (produced by Faultline)

**Project:** DATA
**Type:** Incident
**Summary:** [Faultline] stg_orders failure — 2 downstream assets affected

**Description:**

Faultline detected a failure originating at
`urn:li:dataset:(urn:li:dataPlatform:snowflake,analytics.stg_orders,PROD)`.

**Root cause:** Pipeline feeding `analytics.stg_orders` failed: dbt test
`not_null_order_id` failed — 214 null values found.

**Affected downstream assets (2):**
- Q3 Revenue Dashboard (`urn:li:dashboard:(looker,q3_revenue,PROD)`)
- Customer LTV Model (`urn:li:mlModel:(urn:li:dataPlatform:mlflow,customer_ltv,PROD)`)

**Owners notified:** jane.doe@company.com, ml-team@company.com
