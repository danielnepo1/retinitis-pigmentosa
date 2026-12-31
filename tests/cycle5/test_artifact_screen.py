"""The screen of public bulk retina data reads design fields only and gives a reason for every exclusion."""

import csv
import gzip
from hashlib import sha256
import json
import unittest

from retina_cycle5 import ROOT, artifact_screen as screen

PACKAGE = """<Package><Project><Project><ProjectID>
<ArchiveID accession="PRJNA900001" archive="NCBI" id="900001"/>
</ProjectID><ProjectDescr><Name>Mus musculus</Name>
<Title>Retinal transcriptome of rd10 mice</Title>
<Description>Whole retina of rd10 and wild type mice at P21 &amp; P28.</Description>
<ExternalLink label=""><dbXREF db="GEO">
  <ID>GSE900001</ID></dbXREF></ExternalLink>
<Publication date="2020-03-04T00:00:00Z" id="12345678" status="ePublished"><DbType>ePubmed</DbType></Publication>
</ProjectDescr>
<ProjectType><ProjectTypeSubmission><Target capture="eWhole" material="eTranscriptome">
<Organism species="10090" taxID="10090"><OrganismName>Mus musculus</OrganismName></Organism></Target>
<Method method_type="eArray"/><Objectives><Data data_type="eExpression"/></Objectives>
<ProjectDataTypeSet><DataType>Transcriptome or Gene expression</DataType></ProjectDataTypeSet>
</ProjectTypeSubmission></ProjectType></Project>
<Submission last_update="2020-02-01" submission_id="SUB1" submitted="2020-01-02"><Description>
<Organization role="owner" type="institute"><Name>An institute</Name></Organization></Description></Submission>
</Project></Package>"""


def matrix(series, samples, table=True):
    """A GEO series matrix with a header of the given fields and a table that must never be read."""
    lines = [f'!Series_{key}\t"{value}"' for key, values in series.items() for value in values]
    lines.append("")
    for key in samples[0]:
        if key == "characteristics":
            for row in range(max(len(s[key]) for s in samples)):
                cells = [s[key][row] if row < len(s[key]) else "" for s in samples]
                lines.append("!Sample_characteristics_ch1\t" + "\t".join(f'"{c}"' for c in cells))
        else:
            lines.append(f"!Sample_{key}\t" + "\t".join(f'"{s[key]}"' for s in samples))
    if table:
        lines += ["!series_matrix_table_begin", '"ID_REF"\t"GSM1"', '"1415670_at"\t7.25',
                  "!series_matrix_table_end"]
    return "\n".join(lines) + "\n"


def sample(gsm, genotype, age="P21", tissue="retina", organism="Mus musculus", **extra):
    return dict(title=f"{genotype} {gsm}", geo_accession=gsm, source_name_ch1=tissue, organism_ch1=organism,
                characteristics=[f"genotype: {genotype}", f"age: {age}", f"tissue: {tissue}"], **extra)


BULK = dict(title=["Retina of rd10 mice"], geo_accession=["GSE900001"],
            type=["Expression profiling by array"], pubmed_id=["12345678"],
            relation=["BioProject: https://www.ncbi.nlm.nih.gov/bioproject/PRJNA900001"])


class Catalogue(unittest.TestCase):
    def test_reads_the_design_fields_of_a_project(self):
        record = screen.package(PACKAGE)
        self.assertEqual(
            {k: record[k] for k in ("project", "series", "method", "release", "pubmed")},
            dict(project="PRJNA900001", series="GSE900001", method="eArray", release="2020-01-02",
                 pubmed=["12345678"]))
        self.assertIn("P21 & P28", record["text"])

    def test_reads_a_series_named_by_its_submitting_centre(self):
        block = PACKAGE.replace('<ExternalLink label=""><dbXREF db="GEO">\n  <ID>GSE900001</ID></dbXREF></ExternalLink>',
                                "").replace("</ProjectID>", '<CenterID center="GEO">GSE900002</CenterID></ProjectID>')
        self.assertEqual(screen.package(block)["series"], "GSE900002")

    def test_a_project_without_a_series_has_none(self):
        block = PACKAGE.replace("GSE900001", "SRP900001").replace('db="GEO"', 'db="SRA"')
        self.assertEqual(screen.package(block)["series"], "")

    def test_the_text_of_a_project_leaves_the_submitter_out(self):
        self.assertNotIn("institute", screen.package(PACKAGE)["text"])

    def test_a_project_of_another_organism_is_not_a_record(self):
        self.assertIsNone(screen.package(PACKAGE.replace('taxID="10090"', 'taxID="9606"')))

    def test_keeps_a_retina_project_that_names_a_genetic_model(self):
        self.assertTrue(screen.wanted(screen.package(PACKAGE)))

    def test_drops_a_retina_project_without_a_model_or_the_disease(self):
        plain = PACKAGE.replace("rd10", "adult").replace("Retinal transcriptome", "Retinal development")
        self.assertFalse(screen.wanted(screen.package(plain)))

    def test_keeps_a_project_that_names_the_disease_without_a_model(self):
        named = PACKAGE.replace("rd10", "adult").replace("Whole retina", "Retinitis pigmentosa, whole retina")
        self.assertTrue(screen.wanted(screen.package(named)))

    def test_drops_a_model_project_outside_the_retina(self):
        other = PACKAGE.replace("Retinal", "Hepatic").replace("Whole retina", "Liver")
        self.assertFalse(screen.wanted(screen.package(other)))


class Header(unittest.TestCase):
    def test_stops_at_the_table_and_never_reads_a_value(self):
        text = matrix(BULK, [sample("GSM1", "rd10"), sample("GSM2", "WT")])
        seen = []

        def lines():
            for line in text.splitlines():
                seen.append(line)
                yield line

        screen.header(lines())
        self.assertEqual(seen[-1], "!series_matrix_table_begin")
        self.assertFalse(any("1415670_at" in line for line in seen))

    def test_reads_a_compressed_file_that_was_cut_after_the_header(self):
        text = matrix(BULK, [sample("GSM1", "rd10"), sample("GSM2", "WT")])
        cut = gzip.compress(text.encode())[:-12]
        self.assertEqual(screen.header(screen.lines(cut))["samples"][1]["gsm"], "GSM2")

    def test_gives_each_sample_its_own_characteristics(self):
        parsed = screen.header(matrix(BULK, [sample("GSM1", "rd10", "P21"), sample("GSM2", "WT", "P28")]).splitlines())
        self.assertEqual(parsed["series"]["type"], ["Expression profiling by array"])
        self.assertEqual(parsed["projects"], ["PRJNA900001"])
        self.assertEqual([s["characteristics"]["genotype"] for s in parsed["samples"]], [["rd10"], ["WT"]])
        self.assertEqual([s["characteristics"]["age"] for s in parsed["samples"]], [["P21"], ["P28"]])

    def test_reports_whether_a_table_follows(self):
        samples = [sample("GSM1", "rd10"), sample("GSM2", "WT")]
        self.assertTrue(screen.header(matrix(BULK, samples).splitlines())["table"])
        self.assertFalse(screen.header(matrix(BULK, samples, table=False).splitlines())["table"])


class FirstPass(unittest.TestCase):
    def series(self, samples, **changes):
        return screen.header(matrix({**BULK, **changes}, samples).splitlines())

    def six(self, **extra):
        return [sample(f"GSM{i}", "rd10" if i < 3 else "WT", **extra) for i in range(6)]

    def test_a_bulk_retina_series_with_a_model_passes_to_review(self):
        self.assertEqual(screen.first_pass(self.series(self.six())), [])

    def test_another_assay_is_excluded(self):
        got = screen.first_pass(self.series(self.six(), type=["Genome binding/occupancy profiling by high throughput sequencing"]))
        self.assertEqual(got, ["NOT_EXPRESSION"])

    def test_another_organism_is_excluded(self):
        self.assertEqual(screen.first_pass(self.series(self.six(organism="Rattus norvegicus"))), ["NOT_MOUSE"])

    def test_single_cell_libraries_are_excluded(self):
        got = screen.first_pass(self.series(self.six(library_source="transcriptomic single cell")))
        self.assertEqual(got, ["SINGLE_CELL"])

    def test_single_cell_named_only_in_the_design_text_is_excluded(self):
        got = screen.first_pass(self.series(self.six(), overall_design=["10x Chromium libraries of dissociated retina"]))
        self.assertEqual(got, ["SINGLE_CELL"])

    def test_fewer_than_six_retina_samples_cannot_hold_three_per_group(self):
        self.assertEqual(screen.first_pass(self.series(self.six()[1:])), ["FEWER_THAN_3_PER_GROUP"])

    def test_samples_of_another_tissue_do_not_count(self):
        samples = self.six()[:5] + [sample("GSM9", "WT", tissue="liver")]
        self.assertEqual(screen.first_pass(self.series(samples)), ["FEWER_THAN_3_PER_GROUP"])

    def test_a_tissue_stated_only_for_the_whole_series_counts_for_every_sample(self):
        samples = [sample(f"GSM{i}", "rd10" if i < 3 else "WT", tissue="neural tissue") for i in range(6)]
        self.assertEqual(screen.first_pass(self.series(samples)), [])
        self.assertEqual(screen.first_pass(self.series(samples, title=["Brain of rd10 mice"])), ["FEWER_THAN_3_PER_GROUP"])

    def test_a_series_that_names_the_disease_without_a_listed_model_goes_to_review(self):
        samples = [sample(f"GSM{i}", "Rho Q344X" if i < 3 else "control") for i in range(6)]
        named = self.series(samples, title=["Retina of a new model"], summary=["A model of retinitis pigmentosa."])
        self.assertEqual(screen.first_pass(named), [])

    def test_a_series_without_a_genetic_model_is_excluded(self):
        samples = [sample(f"GSM{i}", "light damage" if i < 3 else "WT") for i in range(6)]
        self.assertEqual(screen.first_pass(self.series(samples, title=["Light damage in the retina"])), ["NO_RP_MODEL_ARM"])


class Manifest(unittest.TestCase):
    def good(self):
        return dict(id=screen.ID, rows=[
            dict(id="GSE1", project="PRJNA1", status="EXCLUDED", reasons=["SINGLE_CELL"], decided_by="rule"),
            dict(id="GSE2", project="PRJNA2", status="ELIGIBLE", reasons=[], decided_by="review",
                 contrasts=[dict(name="rd10 vs WT at P21", case=["GSM1", "GSM2", "GSM3"],
                                 control=["GSM4", "GSM5", "GSM6"], stage=dict(source="KAR-06", tier="REPORTED"))],
                 table=dict(url="https://ftp.ncbi.nlm.nih.gov/geo/series/GSE2nnn/GSE2/matrix/GSE2_series_matrix.txt.gz",
                            bytes=10, sha256="a" * 64)),
        ], reserved=["PRJNA3"])

    def test_a_complete_screen_has_no_problem(self):
        self.assertEqual(screen.problems(self.good()), [])

    def test_an_exclusion_needs_a_known_reason(self):
        bad = self.good()
        bad["rows"][0]["reasons"] = []
        self.assertIn("GSE1: excluded without a reason", screen.problems(bad))
        bad["rows"][0]["reasons"] = ["BECAUSE"]
        self.assertIn("GSE1: unknown reason BECAUSE", screen.problems(bad))

    def test_an_eligible_group_needs_three_samples(self):
        bad = self.good()
        bad["rows"][1]["contrasts"][0]["case"] = ["GSM1", "GSM2"]
        self.assertIn("GSE2: rd10 vs WT at P21 has a group below 3", screen.problems(bad))

    def test_a_sample_cannot_sit_in_both_groups(self):
        bad = self.good()
        bad["rows"][1]["contrasts"][0]["control"] = ["GSM3", "GSM5", "GSM6"]
        self.assertIn("GSE2: rd10 vs WT at P21 repeats a sample", screen.problems(bad))

    def test_an_eligible_series_needs_a_pinned_table_and_a_stage_source(self):
        bad = self.good()
        del bad["rows"][1]["table"]["sha256"]
        bad["rows"][1]["contrasts"][0]["stage"] = {}
        found = screen.problems(bad)
        self.assertIn("GSE2: table is not pinned", found)
        self.assertIn("GSE2: rd10 vs WT at P21 has no stage source", found)

    def test_a_reserved_cohort_cannot_be_eligible(self):
        bad = self.good()
        bad["reserved"] = ["PRJNA2"]
        self.assertIn("GSE2: reserved cohort is not excluded as RESERVED", screen.problems(bad))

    def test_an_identifier_appears_once(self):
        bad = self.good()
        bad["rows"].append(dict(bad["rows"][0]))
        self.assertIn("GSE1: listed twice", screen.problems(bad))

    def test_the_review_can_name_a_narrow_platform_and_an_unstated_control_age(self):
        for code in ("PLATFORM_NOT_GENOME_WIDE", "CONTROL_AGE_NOT_STATED", "HELD_FOR_OWNER"):
            self.assertIn(code, screen.REASONS)

    def test_a_series_held_for_the_owner_is_blocked_and_keeps_its_pin(self):
        held = self.good()
        held["rows"][1].update(status="BLOCKED", reasons=["HELD_FOR_OWNER"])
        self.assertEqual(screen.problems(held), [])
        held["rows"][1]["status"] = "EXCLUDED"
        self.assertIn("GSE2: held for the owner but not BLOCKED", screen.problems(held))
        held["rows"][1].update(status="BLOCKED", table={})
        self.assertIn("GSE2: table is not pinned", screen.problems(held))


class Committed(unittest.TestCase):
    """The screen that is in the repository."""

    @classmethod
    def setUpClass(cls):
        cls.screen = json.loads(screen.SCREEN.read_text(encoding="utf-8"))

    def test_has_no_problem(self):
        self.assertEqual(screen.problems(self.screen), [])

    def test_counts_match_the_rows(self):
        rows = self.screen["rows"]
        self.assertEqual(self.screen["counts"]["screened"], len(rows))
        for status in ("ELIGIBLE", "EXCLUDED", "BLOCKED"):
            self.assertEqual(self.screen["counts"][status.lower()], sum(r["status"] == status for r in rows))

    def test_every_reserve_mark_of_the_cycle_is_honoured(self):
        with (screen.DATA / "COHORT_ELIGIBILITY.csv").open(encoding="utf-8", newline="") as handle:
            marked = {v for r in csv.DictReader(handle) if r["reserve"] for v in (r["id"], r["project"]) if v}
        self.assertLessEqual(marked, set(self.screen["reserved"]))

    def test_the_table_is_the_manifest(self):
        with screen.TABLE.open(encoding="utf-8", newline="") as handle:
            table = list(csv.DictReader(handle))
        self.assertEqual([r["id"] for r in table], [r["id"] for r in self.screen["rows"]])
        self.assertEqual([r["status"] for r in table], [r["status"] for r in self.screen["rows"]])
        self.assertEqual([r["reasons"] for r in table], [";".join(r["reasons"]) for r in self.screen["rows"]])

    def test_no_outcome_was_opened_by_the_screen(self):
        self.assertEqual(self.screen["outcomes_opened"], 0)

    def test_a_series_that_an_earlier_cycle_opened_or_closed_is_not_eligible(self):
        status = {row["id"]: row["status"] for row in self.screen["rows"]}
        for name in ("GSE169527", "GSE334684", "GSE281959"):
            self.assertIn(name, status)
            self.assertNotEqual(status[name], "ELIGIBLE", name)

    def test_every_block_names_its_evidence(self):
        self.assertTrue(self.screen["blocks"])
        for block in self.screen["blocks"]:
            self.assertTrue(block["what"] and block["evidence"] and block["consequence"], block)

    def test_every_review_decision_carries_a_note(self):
        for row in self.screen["rows"]:
            if row["decided_by"] == "review":
                self.assertTrue(row.get("note"), row["id"])

    def test_the_inventory_matches_the_files_of_the_study(self):
        inventory = screen.DATA / "artifact/artifact.sha256"
        self.assertTrue(inventory.exists(), "no inventory")
        listed = dict(reversed(line.split("  ", 1)) for line in inventory.read_text(encoding="utf-8").splitlines())
        for path in ("manifests/cycle5/artifact/screen.json", "manifests/cycle5/artifact/SCREEN.csv",
                     "retina_cycle5/artifact_screen.py", "tests/cycle5/test_artifact_screen.py"):
            self.assertIn(path, listed)
        for path, digest in listed.items():
            self.assertEqual(sha256((ROOT / path).read_bytes()).hexdigest(), digest, path)


if __name__ == "__main__":
    unittest.main()
