# Faultline — 3-Minute Demo Script

**Goal:** show the full Read → Act → Write-Back loop happening live, in under 3 minutes.

## Beat-by-beat

1. **(0:00–0:20) The problem.** "A pipeline breaks. Nobody downstream finds out
   until someone notices a broken dashboard — hours or days later. Faultline
   fixes that."

2. **(0:20–0:40) Show DataHub before.** Show the catalog looking normal — a
   dataset, a dashboard downstream, no incident tags anywhere.

3. **(0:40–1:00) Trigger the failure.** Run `python -m src.triggers.simulate_failure`
   in a terminal — narrate: "This simulates a dbt test failing in production."

4. **(1:00–1:40) Watch Faultline work.** Show the terminal output:
   computing blast radius → root cause identified → owners found.
   Cut to Slack: a targeted message appears in the (simulated/real) owner's DMs.
   Cut to Jira: a new ticket appears with lineage context pre-filled.

5. **(1:40–2:10) Show DataHub after.** Switch back to the DataHub catalog —
   the downstream dashboard now has an `[INCIDENT: ACTIVE]` tag, and the
   origin dataset has a structured incident note on its timeline.

6. **(2:10–2:40) Why it matters.** "This is the part most agents skip — writing
   back to the graph. The next time something breaks near this asset, whoever
   investigates it inherits this context instead of starting from zero."

7. **(2:40–3:00) Close.** Recap: reads DataHub lineage, acts on real systems,
   writes back to the graph. Point to the repo/README for setup.

## Notes for recording

- Keep terminal font large and readable.
- Have DataHub, Slack, and Jira windows pre-arranged so cuts are fast.
- If any integration isn't fully live by demo time, use the pre-generated
  samples in `examples/` and narrate it as "here's what that looks like."
