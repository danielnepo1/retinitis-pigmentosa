"""Testes offline de escolhas de unidade, transformação e interpretação da extensão de RNA."""
import itertools
import math
import sys
import unittest
from pathlib import Path
from statistics import median

import numpy as np
from scipy.sparse import csc_matrix

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts/fase5_ext"))
import rna_ext as r
import rna_matrizes as m
from rna_sensibilidade import two_or_more


class RNA(unittest.TestCase):
    def test_hto(self):
        counts = [[0, 0, 0], [29, 0, 0], [3, 30, 0], [100, 100, 0], [12, 12, 48]]
        np.testing.assert_array_equal(m.assignments(counts, False), [-1, -1, 1, -1, 2])
        np.testing.assert_array_equal(m.assignments(counts, True), [-1, -1, 1, -1, -1])
        self.assertEqual(m.assignments([[40, 10, 10, 10]], False)[0], -1)
        self.assertRaises(ValueError, m.assignments, [[-1, 1]], True)

    def test_umi_and_mito(self):
        x = csc_matrix([[6, 4], [92, 70], [2, 26]])
        select, totals, n, pct, mito = m.reduce_rna(["CLRN1", "AAA", "MT-ND1"], x, ["CLRN1"])
        self.assertEqual(mito, 1)
        np.testing.assert_array_equal(select.ravel(), [6, 4])
        np.testing.assert_array_equal(totals, [100, 100])
        np.testing.assert_array_equal(n, [3, 3])
        np.testing.assert_allclose(pct, [0.02, 0.26])
        self.assertRaises(ValueError, m.reduce_rna, ["CLRN1", "CLRN1", "BBB"], x, ["CLRN1"])
        self.assertRaises(ValueError, m.reduce_rna, ["AAA", "BBB", "CCC"], x, ["CLRN1"])
        self.assertRaises(ValueError, m.qc_counts, csc_matrix([[1, -1]]))
        self.assertRaises(ValueError, m.qc_counts, csc_matrix([[2.2]]))

    def test_quality(self):
        self.assertTrue(m.quality(500, 29999, 0.11999, True, False))
        self.assertFalse(m.quality(500, 30000, 0.1, True, True))
        self.assertFalse(m.quality(500, 1000, 0.12, True, False))
        self.assertTrue(m.quality(200, 500, 0.10, False, False))
        self.assertFalse(m.quality(499, 500, 0.05, False, True))

    def test_bulk(self):
        self.assertFalse(set(r.MARK) & {"CLRN1", "STAT3"})
        counts = np.zeros((21, len(r.ORGAN)), dtype=int)
        for g in ("RLBP1", "GLUL"):
            counts[:20, r.ORGAN.index(g)] = 3
        counts[0, r.ORGAN.index("CLRN1")] = 2
        bulk, composition, glia = r.aggregate({}, counts, np.array([200]*19+[1200, 200]))
        target = next(x for x in bulk if x["gene"] == "CLRN1" and x["classe"] == r.GLIA)
        self.assertEqual(target["cpm"], 400)
        self.assertEqual(target["detectadas"], 1)
        self.assertEqual(sum(glia), 20)
        self.assertEqual(sum(x["celulas"] for x in composition if x["classe"] != "Total"), 21)

    def test_piso(self):
        self.assertIsNone(r.ratio([2], [3, 5]))
        self.assertIsNone(r.ratio([0.95, 0.95], [2, 5]))
        self.assertEqual(r.ratio([1, 3, 50], [1, 1, 1]), 1)
        self.assertEqual(len(r.leave_one([1, 3, 50], [1, 1, 1])), 6)
        self.assertEqual(r.leave_one([2, 2], [3, 4]), [])

    def test_hipergeometrica(self):
        population = ["A", "A", "B", "C", "-", "-", "-"]
        for m0 in [1, 2, 4, 7]:
            truth = sum(len(set(x)-{"-"}) >= 2 for x in itertools.combinations(population, m0))
            p = two_or_more([[2, 1, 1], [0, 1, 0]], [7, 7], m0)
            self.assertAlmostEqual(p[0], truth / math.comb(7, m0), places=10)
            self.assertEqual(p[1], 0)
        self.assertRaises(ValueError, two_or_more, [[1, 1]], [2], 3)

    def test_estados(self):
        data = m.rows(m.OUT / "estados.csv")
        for unit, filt in {(d["unidade"], d["filtro"]) for d in data}:
            x = {d["painel"]: int(d["positivas"]) for d in data
                 if d["unidade"] == unit and d["filtro"] == filt}
            self.assertEqual(x["neuronal"], x["neuronal_suporte"] + x["neuronal_sem_suporte"])
            self.assertLessEqual(x["neuronal_ciclo"], x["ciclo"])

    def test_conservacao(self):
        units = m.rows(m.MAN / "rna_unidades.csv")
        self.assertEqual(len(units), len({(d["unidade"], d["filtro"]) for d in units}))
        self.assertEqual(len(units), 60)
        for row in m.rows(m.OUT / "cobertura.csv"):
            block = [u for u in units if u["filtro"] == row["filtro"] and u["geo"] == row["geo"]
                     and (u["unidade"] == row["arquivo"] or row["arquivo"] == "GSE290344")]
            self.assertEqual(int(row["retidas"]), sum(int(u["celulas"]) for u in block))
            self.assertEqual(int(row["passou_rna"]), int(row["retidas"])+int(row["excluidas_hto"]))

    def test_reconstrucao_clrn1(self):
        bulk = m.rows(m.OUT / "pseudobulk.csv")
        contrasts = [r0 for r0 in m.rows(m.OUT / "contrastes.csv") if
                     r0["gene"] == "CLRN1" and r0["classe"] == r.GLIA]
        self.assertEqual(len(contrasts), 8)
        for row in contrasts:
            vals = []
            for group in [row["grupo"], row["referencia"]]:
                vals.append([1e6*int(d["contagem"])/int(d["umi"]) for d in bulk if
                             d["grupo"] == group and d["filtro"] == row["filtro"]
                             and d["gene"] == "CLRN1" and d["classe"] == r.GLIA])
            a, b = map(median, vals)
            self.assertAlmostEqual(math.log2((1+a)/(1+b)), float(row["log2_razao"]), places=10)
            self.assertGreater(float(row["minimo"]), 0)
            self.assertEqual(int(row["omissoes_validas"]), sum(map(len, vals)))


if __name__ == "__main__":
    unittest.main()
