# Faultline

**Find the fault before it spreads.**

Faultline is an AI agent that watches for data pipeline failures, traces the exact
blast radius of the break through [DataHub](https://datahub.com)'s lineage graph,
automatically alerts the real owners of every affected downstream asset, opens a
Jira ticket with full context, and writes an incident record back into DataHub —
so the next engineer (or the next run of the agent) inherits the knowledge instead
of re-investigating from scratch.

Built for the **Build with DataHub: The Agent Hackathon** — Agents That Do Real Work category.

📺 **[https://youtu.be/TmJ-Ci3n3uU]()**

---

## The Problem

When a pipeline breaks, nobody downstream finds out until a dashboard looks wrong
or someone escalates. Engineers then spend hours manually tracing lineage to figure
out what's affected and who to tell. That knowledge is thrown away the moment the
incident is resolved — the next failure starts the investigation from zero.

## What Faultline Does

1. **Trigger** — A pipeline job or data quality check fails (simulated for demo via
   `simulate_failure.py`, but designed to hook into real triggers like Airflow, dbt
   test failures, or DataHub's own Actions framework).
2. **Read DataHub** — Faultline uses the DataHub Python SDK (`DataHubGraph`) and
   GraphQL (`searchAcrossLineage`) to walk the lineage graph downstream from the
   failed asset, identifying every affected table, dashboard, or model — and who
   owns each one.
3. **Reason** — Faultline asks Claude (Anthropic API) to turn the raw error and
   lineage context into a clear, plain-English root cause summary.
4. **Take Action** — Faultline sends targeted Slack alerts to the actual owners of
   affected assets (not a generic broadcast), and opens a Jira ticket with full
   lineage context and error details attached.
5. **Write Back** — Faultline tags every affected downstream asset in DataHub with an
   `[INCIDENT: ACTIVE]` tag, and logs a structured incident note (root cause,
   affected assets, owners notified) on the origin asset's timeline — so the
   graph gets smarter with every incident.

## Architecture

See [`docs/architecture.md`](docs/architecture.md) for the full diagram and data flow.

```
Trigger (pipeline failure)
        │
        ▼
 Faultline Orchestrator
        │
        ├──▶ DataHub (MCP Server): read lineage + ownership
        │
        ├──▶ LLM reasoning: root cause + affected-asset summary
        │
        ├──▶ Slack: targeted alerts to owners
        ├──▶ Jira: incident ticket with context
        │
        └──▶ DataHub (MCP Server): write back incident tags + notes
```

## Setup

DataHub's local Docker stack (Kafka, OpenSearch, MySQL, GMS) needs meaningful
memory to run reliably — we recommend **GitHub Codespaces** (or any machine with
8GB+ RAM free for Docker) rather than a resource-constrained laptop.

```bash
# 1. Clone and open in a Codespace (or locally if you have the resources)
git clone https://github.com/AJINGS12/faultline.git
cd faultline

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start DataHub locally
pip install acryl-datahub
datahub docker quickstart

# 4. Seed lightweight demo data (creates stg_orders -> orders_clean -> Revenue Dashboard)
python scripts/seed_demo_data.py

# 5. Configure credentials
cp .env.example .env
# fill in ANTHROPIC_API_KEY, SLACK_BOT_TOKEN, JIRA_BASE_URL, JIRA_EMAIL, JIRA_API_TOKEN
export $(grep -v '^#' .env | xargs)

# 6. Run the full incident-response loop
python -m src.triggers.simulate_failure
```

Slack and Jira are optional — if credentials aren't configured, Faultline falls
back to logging what it *would* do, so the DataHub read/reason/write-back loop
still runs end-to-end without them.

## Example Outputs

See the [`examples/`](examples) folder for sample Slack alerts, Jira tickets, and
DataHub incident tags produced by Faultline.

## Demo

📺 **[https://youtu.be/TmJ-Ci3n3uU]()**  see [`demo/demo_script.md`](demo/demo_script.md)
for the walkthrough script.

## License

Apache 2.0 — see [LICENSE](LICENSE).