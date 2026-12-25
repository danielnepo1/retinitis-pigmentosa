# Resilience of campaigns

The [end-to-end test](../../tests/campaigns/test_runner.py) creates temporary directories, runs the v1 engine and uses the same SQLite queue as the bench. Assay does not touch user history, does not require network and does not publish models. The reviewers written in the disposable database are test data.

At the root of the revision, on Linux with Python 3.12 and libseccommp.so.2, run

~~~sh
python -m unittest discover -s tests/campaigns -p test_runner.py -v
~~~

## What the nine tests check out

| Scenario | Acceptance criteria |
|---|---|
| Interruption after checkpoint | Interrupt the logical process in the measurement log after INSERT and before COMMIT. When the record is reopened, the design persists and the incomplete transaction does not enter the count. To prohibit any new biological step in recovering this measurement. Compare order, content of measurements, bytes accounted for and hash final with an execution in another folder. |
| Design or checkpoint changed | Separately change pending intent and execution hash. In each case, the resume must block without overwriting the checkpoint or publishing a result. |
| Competition and controls | Keep the lock occupied and check that the second executioner does not advance. Pause between assertions, resume, cancel and try to resume or export the cancelled campaign. |
| Budget | Insufficient disk reserve, simulate null free space and simulate CPU limit burst by the worker clock. None of these cases shall produce conclusive reports. Check also the refusal of budgets outside the range. |
| Integrity and recovery | Restore SQLite copy in another directory, compare string, simulate version change and separately change hashes from plan and an assay. |
| Reproduction and export | Retrace a campaign in the same environment, check the ZIP by reputation in temporary storage and reject seed, measurement or report change. Exported assay records exclude hidden status and individual readings. |
| Two-step review | Require prior technical advice and identity declared different in approval. Stop the promotion of refuted hypothesis. Check that new campaigns use the equation approved for comparison and that old campaigns keep their set frozen, including during replay. |
| Policy comparison | Accept equivalent plans with different strategies. Refuse seed exchange, environment, effective size or absence of report. |
| Test reserve | In Mission A, change all the means of maximum level 32, corresponding to increment 0.5. Recalculate every adaptive decision and every equation. Drawings and parameters must remain identical while evaluation errors change. |

## Verification limits

- A deliberate exception tests the transaction's border. Missing physical device failure assays, real power loss and remote file systems. The lock test uses two local descriptors.
- CPU cost varies by execution and is out of scientific hash. The test verifies the absence of duplicate confirmed steps. There is no guarantee of recovering the time spent by a dead process before continuing its accounting. Budget control per operation does not replace an external quota for the service.
- A SQLite copy retrieves the record. To also store pending cache and checkpoints, interrupt the worker between steps before copying the entire execution folder. The restoration of a ZIP requires the same engine, environment and sources.
- The declared identification of two persons in the local test checks the review flow. Authentication, governance of the responsible and protection of server permissions are distinct controls.
- The reserve of maximum intensity measures synthetic extrapolation capacity. See [Candidates](CANDIDATES.md) for grammar, limits and interpretation of errors.
