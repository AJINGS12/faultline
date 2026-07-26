# Faultline Architecture

## Overview

Faultline follows the **Read DataHub → Take Action → Write Back** loop.

```
        ┌────────────────────┐
        │   Trigger           │  (simulated failure, or real Airflow/dbt/GE hook)
        └─────────┬───────────┘
                  │
                  ▼
        ┌────────────────────┐
        │  Orchestrator        │  src/agent/orchestrator.py
        └─────────┬───────────┘
                  │
     ┌────────────┼─────────────────┐
     ▼            ▼                 ▼
┌─────────┐  ┌───────────┐   ┌──────────────┐
│ DataHub  │  │ Reasoning  │   │ Integrations  │
│ lineage  │  │ (LLM)      │   │ Slack / Jira  │
│ + owners │  │ root cause │   │ notify/ticket │
└─────────┘  └───────────┘   └──────────────┘
     │
     ▼
┌────────────────────┐
│ DataHub write-back   │  incident tags + structured note
└────────────────────┘
```

## Components

| Module | Responsibility |
|---|---|
| `src/triggers/simulate_failure.py` | Fires a fake pipeline failure event for demo purposes |
| `src/agent/orchestrator.py` | Coordinates the full incident-handling loop |
| `src/agent/reasoning.py` | Turns raw error text into a root cause summary (LLM) |
| `src/datahub/client.py` | Thin wrapper over the DataHub MCP Server |
| `src/datahub/lineage.py` | Computes downstream "blast radius" from an origin asset |
| `src/datahub/writeback.py` | Tags affected assets + logs incident notes back to DataHub |
| `src/integrations/slack.py` | Sends targeted alerts to real asset owners |
| `src/integrations/jira.py` | Opens an incident ticket with lineage context |

## Data Flow

1. A pipeline/DQ failure occurs at `origin_urn`.
2. Faultline asks DataHub: "what depends on this, and who owns it?"
3. Faultline asks an LLM to summarize the failure into plain language.
4. Faultline notifies every real owner via Slack and opens one Jira ticket
   with full context.
5. Faultline writes an `[INCIDENT: ACTIVE]` tag onto every affected asset
   and logs a structured note on the origin asset — so the next incident
   (or the next engineer) inherits this context instead of starting cold.

## Why this satisfies the "Agents That Do Real Work" challenge

- **Reads DataHub** via the MCP Server to understand what's connected to what.
- **Takes action** in external systems (Slack, Jira).
- **Writes results back** into DataHub so the next person or agent inherits
  the knowledge — not just a one-off alert that's forgotten.
