"""Entry contracts, additive identities and audit of aggregates."""
import csv
import io
from pathlib import Path
import struct
import sys
from unittest import TestCase
from unittest.mock import patch
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts/phase5'))
import glia_rds
from glia_fetch import OUT
from glia_organoids import decompose
from glia_prox1 import detect, GENES, interactions


def table(name):
    with (OUT / (name + '.csv')).open() as f:
        return list(csv.DictReader(f))


class RdsTest(TestCase):
    def sparse(self, row_ids, values, n):
        # Three genes × two columns. The middle gene should integrate the denominator.
        stream = io.BytesIO(struct.pack('>II4d', 14, 4, *values))
        with patch.object(glia_rds, 'NONZERO', 4):
            return glia_rds.subset_counts(stream, np.array(row_ids), np.array([0, 2, 4]),
                                          np.array(['A', 'B', 'C']), {'A', 'C'}, n)

    def test_boundaries_and_full_library(self):
        for n in [1, 2]:
            x, genes, lib = self.sparse([0, 1, 0, 2], [2, 7, 4, 5], n)
            self.assertEqual(genes.tolist(), ['A', 'C'])
            self.assertEqual(x.tolist(), [[2, 0], [4, 5]][:n])
            self.assertEqual(lib.tolist(), [9] * n)

    def test_duplicate_coordinates_and_invalid_counts(self):
        with self.assertRaises(ValueError):
            self.sparse([0, 0, 1, 2], [1, 1, 1, 1], 2)
        with self.assertRaises(ValueError):
            self.sparse([0, 1, 0, 1], [1, 1, -1, 1], 2)
        with self.assertRaises(ValueError):
            glia_rds.vector(io.BytesIO(struct.pack('>II', 13, 45)), 14, 45)


class MixtureTest(TestCase):
    def fixture(self, n=30):
        return [dict(etiology='X', day=100, gene='Y', annotation='test', **{"class": cell}, condition=cond,
                     cells=n if cell == 'A' else 30, library=depth, umi_pool=1000000,
                     fraction_umi=depth/1000000, count=count, cpm=count*1000000/depth)
                for cell, cond, depth, count in [('A', 'affected', 750000, 30), ('A', 'control', 250000, 10),
                                                ('B', 'affected', 250000, 2), ('B', 'control', 750000, 6)]]

    def test_mixture_only_and_small_class(self):
        _, (s,) = decompose(self.fixture())
        self.assertAlmostEqual(s['composition'], 16)
        self.assertAlmostEqual(s['expression'], 0)
        _, (s,) = decompose(self.fixture(19))
        self.assertAlmostEqual(s['coverage_insufficient'], 20)
        self.assertAlmostEqual(s['composition'], -4)

    def test_missing_or_repeated_class(self):
        rows = self.fixture()
        for bad in [rows[:-1], rows + rows[:1]]:
            with self.assertRaises(ValueError):
                decompose(bad)

    def test_no_duplicate_rpgr_library_and_balance(self):
        with (ROOT / 'manifests/phase5/glia_rpgr_units.csv').open() as f:
            metadata = list(csv.DictReader(f))
        self.assertEqual(len(metadata), 8)
        self.assertEqual(len({r['biosample'] for r in metadata}), 2)
        self.assertEqual({r['id_object']: int(r['cells']) for r in metadata}, glia_rds.SAMPLES)
        for r in table('organoids_composition'):
            total = sum(float(r[k]) for k in ('composition', 'expression', 'no_classified', 'coverage_insufficient'))
            self.assertAlmostEqual(total, float(r['delta_cpm']), places=8)

    def test_limit_and_independent_units(self):
        targets = table('targets_between_studies')
        self.assertEqual(len([r for r in targets if r['etiology'].startswith('RDH12')]), 8)
        for r in table('organoids_contrasts'):
            self.assertGreaterEqual(min(int(r['n_affected']), int(r['n_control'])), 20)
            self.assertEqual(int(r['eligible']), int(min(float(r['cpm_affected']), float(r['cpm_control'])) >= 1))


class ProxTest(TestCase):
    def test_joint_detection_and_strict_threshold(self):
        genes = {g: np.zeros(2) for g in GENES}
        genes['Mki67'] = np.array([2, 2])
        genes['Pcna'] = np.array([1, 2])
        self.assertEqual(detect(genes, 0)['ciclo'].tolist(), [True, True])
        self.assertEqual(detect(genes, 1)['ciclo'].tolist(), [False, True])
        self.assertFalse(detect(genes, 0)['ciclo_e_progenitor'].any())

    def test_equal_gsm_weights_and_unavailable(self):
        data = [dict(series='GSE290470', filter='p', selection='lin', marker='ciclo', day=day,
                     group=group, percentage=p) for day, group, p in [
                         (0, 'control', 0), (0, 'anti', 1), (4, 'control', 4), (4, 'control', 8), (4, 'anti', 7)]]
        self.assertAlmostEqual(next(interactions(data))['interaction_pp'], 0)
        data[0]['percentage'] = ''
        self.assertEqual(next(interactions(data))['interaction_pp'], '')
        with self.assertRaises(ValueError):
            list(interactions(data[:-1]))

    def test_captured_wells_and_unequal_followup(self):
        wells = [r for r in table('prox1_profiles') if r['series'] == 'GSE290470'
                 and r['filter'] == 'primary' and r['marker'] == 'ciclo']
        self.assertEqual(sum(int(r['total']) for r in wells), 5187)
        for row in table('prox1_acuity'):
            if int(row['lines_anti']) == 0:
                self.assertEqual(row['difference'], '')
