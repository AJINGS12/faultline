# Faultline

**Find the fault before it spreads.**

Faultline is an AI agent that watches for data pipeline failures, traces the exact
blast radius of the break through [DataHub](https://datahub.io)'s lineage graph,
automatically alerts the real owners of every affected downstream asset, and
writes an incident record back into DataHub — so the next engineer (or the next
run of the agent) inherits the knowledge instead of re-investigating from scratch.

Built for the **Build with DataHub: The Agent Hackathon** — Agents That Do Real Work category.

---

## The Problem

When a pipeline breaks, nobody downstream finds out until a dashboard looks wrong
or someone escalates. Engineers then spend hours manually tracing lineage to figure
out what's affected and who to tell. That knowledge is thrown away the moment the
incident is resolved — the next failure starts the investigation from zero.

## What Faultline Does

1. **Trigger** — A pipeline job or data quality check fails (simulated for demo, but
   designed to hook into real triggers like Airflow/dbt/Great Expectations).
2. **Read DataHub** — Faultline queries DataHub via the MCP Server to walk the lineage
   graph downstream from the failed asset, identifying every affected table, dashboard,
   or model — and who owns each one.
3. **Take Action** — Faultline sends targeted Slack alerts to the actual owners of
   affected assets (not a generic broadcast), and opens a Jira ticket with full
   lineage context and error details attached.
4. **Write Back** — Faultline tags every affected downstream asset in DataHub with an
   `[INCIDENT: ACTIVE]` warning, and logs a structured incident note (root cause,
   affected assets, owners notified, resolution) on the origin asset's timeline —
   so the graph gets smarter with every incident.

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

```bash
git clone https://github.com/<your-username>/faultline.git
cd faultline
pip install -r requirements.txt
cp .env.example .env   # fill in DataHub, Slack, Jira credentials
python -m src.triggers.simulate_failure
```

## Example Outputs

See the [`examples/`](examples) folder for sample Slack alerts, Jira tickets, and
DataHub incident tags produced by Faultline.

## Demo

[Link to demo video] — see [`demo/demo_script.md`](demo/demo_script.md) for the walkthrough script.

## License

Apache 2.0 — see [LICENSE](LICENSE).
