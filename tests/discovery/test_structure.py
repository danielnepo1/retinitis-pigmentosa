"""Verify the published RHO trace against the earlier independent contact counts."""

import itertools
import math
import unittest
from unittest.mock import patch

from retina_discovery import structure
from scripts.phase4.rho_data import OUT, read


class Structure(unittest.TestCase):
    def test_identity_and_gaps(self):
        trace = structure.load()
        self.assertEqual((trace["pdb"], trace["chain"]), ("5W0P", "A"))
        self.assertIn("No P23H structure", trace["description"])
        omitted = {1, 2, 113, 257, 282, *range(325, 330), 336, 338, *range(344, 349)}
        self.assertEqual([p[0] for p in trace["points"]], sorted(set(range(1, 349)) - omitted))
        pro, = [p for p in trace["points"] if p[0] == 23]
        self.assertEqual(pro, [23, "P", -45.053, 15.535, 201.118])

    def test_phase_three_contacts_and_phase_four_degrees(self):
        points = structure.load()["points"]
        expected = {int(r["position"]): (r["substitution"][0], int(float(r["contacts_5W0P"])))
                    for r in read(OUT / "matrix.csv") if r["contacts_5W0P"]}
        self.assertEqual({p[0]: p[1] for p in points}, {i: x[0] for i, x in expected.items()})
        degrees = dict.fromkeys(expected, 0)
        for a, b in itertools.combinations(points, 2):
            if b[0] - a[0] > 6 and math.dist(a[2:], b[2:]) <= 10:
                degrees[a[0]] += 1
                degrees[b[0]] += 1
        self.assertEqual(sum(degrees.values()), 2 * 1168)
        self.assertEqual(degrees, {i: x[1] for i, x in expected.items()})

    def test_reject_drift_in_either_file(self):
        with patch.object(structure, "TRACE", OUT / "matrix.csv"):
            with self.assertRaisesRegex(ValueError, "trace mismatch"):
                structure.load()
        with self.assertRaisesRegex(ValueError, "Unexpected 5W0P"):
            structure.extract(structure.TRACE)
