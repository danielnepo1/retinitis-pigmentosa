"""The gates of Cycle 6 in one place, so the report, the Explorer and the tests read the same table."""

GATES = [
    ("C6-0", "Base and scope", "PASS", "Two recorded deviations: CPython 3.12.3 in place of 3.12.14, and `retina_origins verify` already fails on main in this environment.", "BASELINE.md"),
    ("C6-1", "Custody", "PASS", "Exposure register written before the first fetch; 13 reserved identifiers and aliases refused by code.", "EXPOSURE_REGISTER.md"),
    ("C6-2", "Contracts", "PASS", "Eleven plans, each written before its analysis; post hoc items are marked as such.", "PROTOCOLS.md"),
    ("C6-3", "Audit", "PASS", "1498 of 1505 recorded values recomputed and matching, 0 mismatches. Three targets BLOCKED: the P23H execution and the Mueller report by access (7 values not recomputed), and CONE-M1/1 with its sealed seed by custody (not opened).", "AUDIT.md"),
    ("C6-4", "Robustness", "PASS", "F1 code checks pass. On the open data (F2) the functional level of O01 is BLOCKED: no light response in the same unit as the RNA.", "PANEL_SENSITIVITY.md"),
    ("C6-5", "Atlas", "PASS", "93 lines, eight relation types, events with censoring, recovery windows. Sex, region and uncertainty were not extracted by Cycle 5 and are UNKNOWN. Reservation: the atlas reads the seven papers of C5-MEASURES/3 and six project rows; the 40 evidence rows of the Observatory audit of an earlier cycle were checked for shared sources only and are not merged.", "EVIDENCE_ATLAS.md"),
    ("C6-6", "Models", "PASS", "Generator and evaluator are separate modules; new seeds; the worst scenario of each rule is reported.", "SIMULATION_REPORT.md"),
    ("C6-7", "Strategy", "PASS", "Ten path sheets, two queues, three contracts, access inventory. The expression tables of the human atlas were not read.", "PRIORITIES.md"),
    ("C6-8", "Product", "PASS", "Command line with profiles; Explorer opened in a headless browser at 390 px and at desktop width with no console error. Visual review by a person is pending.", "VERIFICATION.md"),
    ("C6-9", "Final review", "BLOCKED", "Protected inventory unchanged, tests and deterministic replay done by the same author. An independent audit has not happened and is pending.", "VERIFICATION.md"),
    ("C6-10", "Coverage of the deliverables", "PASS", "The ten products are accounted for: 6 VERIFIED and 4 PARTIAL, each partial one with its blocked component named. No blocked computation changes state by this gate.", "FINAL_REPORT.md"),
    ("C6-11", "Scientific communication", "PASS", "Recorded search, matrix, five sheets and one internal draft that passes the validator. Not released as ready: critical reading by a person is pending.", "NOVELTY.md"),
]
STATUSES = ("PASS", "FAIL", "BLOCKED", "NOT_RUN")
