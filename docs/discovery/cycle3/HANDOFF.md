# Cycle 3 · Local review handoff

28 December 2026 UTC. [Scientific decision](../CYCLE3.md#L116) · [checks and exceptions](../VERIFY.md#L10) ·
[56-file change inventory](../../../manifests/discovery/cycle3.sha256#L1). The inventory excludes
itself. There are **eight modified paths and 49 additions** including that receipt.
The audit branch contains the reviewed work and two supporting documents from the original handoff.

## Review the actual changes

| Area | Change and review point |
|---|---|
| Discovery | [catalog](../../../retina_discovery/catalog.py#L43) verifies the older seven-event head and the new ten-event head. D04 events 8–10 document retrospective exposure, without simulating a prior registration. [Cycle 3](../../../retina_discovery/cycle3.py#L1) checks the annex and publishes only aggregate records through the existing authenticated dossier. E2–E4 stay post hoc. |
| Integrity | [revision](../../../retina_discovery/revision.py#L125) pins the consultation receipt alongside previous inventories. Seven previously inventoried paths have explicit replacements. The eighth changed path, [the consultation exporter](../../../scripts/consultation_export.py#L28), enters this inventory for the first time. The guide allowlist stays closed. [Matrix](../../../retina_matrix/release.py#L63) also inventories nested Discovery CSV and Markdown. |
| UI | [Discovery module](../../../retina_matrix/web/discovery.js) and [styles](../../../retina_matrix/web/style.css) add one data-driven tab. From a local project environment run `python3 -m retina_matrix serve --port 3000`, then open `http://127.0.0.1:3000/#discovery` and choose **Cycle 3**. No new route, upload, private ledger access or live search. Published data sources open only on explicit selection. |
| Regression | [Earlier overlay test](../../../tests/discovery/test_revision.py#L54) checks the exact first consultation layer. [New tests](../../../tests/discovery/test_cycle3.py#L50) check the complete overlay and rejection of invalid changes. [Browser checks](../../../tests/matrix/browser.py#L104) check individual history milestones, E4, 16 cohort records, charts and navigation. |
| Added files | New modules, local replay scripts, tests, protocols, aggregates, reports and the appended D04 history are listed individually in the receipt. The source index contains URLs and digests only. The [Portuguese brief](audit/Summary-for-Daniel.pt-BR.pdf) and [selected command outputs](audit/RUNS.txt) are included. Raw inputs, barcode lists and per-animal expression remain external. |

## Decision for the owner

1. Audit the [narrow failed predictions](DISCORDANCE.md#L98) before extrapolating the panel result.
   Prefer the explicit within-cone falsifier [H01](HYPOTHESES.md#L38). No label rule is validated here.
2. Decide whether to authorize the [unsent acquisition request](AMBIENT.md#L46). The direct
   reanalysis remains exploratory even if original backgrounds arrive. A fresh prospective
   evaluation needs a separately governed, verified and unexposed animal cohort.
3. Keep GSE281959 outcomes closed. Recheck animal overlap by aliases and projects. Use the
   [D02 evidence map](D02.md#L96) for new acquisition and [cohort decisions](COHORTS.md#L17)
   for existing leads. Record new amendments with new IDs. Never overwrite the historical negatives.

The review used three delegated workers plus the lead, combining roles. A single-cell analyst
and the design analyst cross-checked each other's computations. A separate metadata analyst
screened cohorts. The lead coordinated, analyzed regional geometry and label subsets, checked
primary sources and integrated the software. Distinct implementations in a shared workspace
do not supply independent biological replication. No outside adjudicator or timestamp.
