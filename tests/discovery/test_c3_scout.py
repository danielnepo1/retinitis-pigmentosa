import unittest

from retina_discovery import read
from retina_discovery.c3_scout import verify


class CohortReview(unittest.TestCase):
    def test_technical_records_are_not_animals(self):
        data = read("cycle3/cohorts")
        verify(data)
        by_id = {r["id"]: r for r in data["candidates"]}
        self.assertEqual(by_id["PRJNA707351"]["runs"], 16)
        self.assertEqual(by_id["PRJNA707351"]["n_confirmed"], "4 per genotype")
        self.assertEqual(by_id["GSE281959"]["decision"], "BLOCKED_BY_DATA")
        self.assertEqual(by_id["GSE203481"]["decision"], "EXPLORATORY_REFERENCE")

    def test_fail_closed(self):
        for change in ({"decision": "ELIGIBLE_FOR_REGISTERED_TEST"}, {"sources": ["unknown"]},
                       {"n_confirmed": ""}, {"id": "GSE296646"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                data = read("cycle3/cohorts")
                data["candidates"][0].update(change)
                verify(data)
