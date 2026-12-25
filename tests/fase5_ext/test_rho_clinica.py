"""Controles sobre agregados versionados. Nenhum dado clínico individual."""
import itertools
import unittest

import numpy as np
from scripts.fase5_ext import rho
from scripts.fase5_ext.clinica import bounds


class FunctionalTests(unittest.TestCase):
    def setUp(self):
        self.rows = rho.read(rho.M/'rho_colonias.csv')

    def test_conflicting_duplicate(self):
        with self.assertRaises(ValueError):
            rho.colonies(self.rows + [dict(self.rows[-1],sinal='0')])

    def test_wt(self):
        with self.assertRaises(ValueError):
            rho.colonies([r for r in self.rows if r['troca']!='WT'])

    def test_vector_and_collapse(self):
        groups = rho.colonies(self.rows)
        self.assertNotIn('I256L',groups)
        self.assertNotIn('G106R',groups)
        self.assertEqual(len(groups['M216T']),2)
        self.assertEqual(groups['G188E'][0][1],4)
        self.assertAlmostEqual(groups['G188E'][0][5],(5.59+5.805)/2/7.71)
        self.assertAlmostEqual(groups['A164V'][0][6],(1.7-1.5)/(7.85-1.5))

    def test_position_holdout(self):
        direct = rho.read(rho.M/'rho_s2.csv')
        keys = [r['troca'] for r in direct]
        pos = np.array([int(k[1:-1]) for k in keys])
        x = rho.designs(keys,rho.reference()[1])['M3']
        y = np.array([float(r['resposta']) for r in direct])
        self.assertEqual(sum(pos==164),2)
        a = rho.predict_grouped(x,y,pos)
        y[pos==164] += 100
        b = rho.predict_grouped(x,y,pos)
        np.testing.assert_allclose(a[pos==164],b[pos==164],rtol=0,atol=1e-12)

    def test_transfer(self):
        rows = rho.read(rho.OUT/'predicoes.csv')
        direct = {r['posicao'] for r in rows if r['painel']=='dirigido'}
        test = {r['posicao'] for r in rows if r['particao']=='transferência'}
        self.assertFalse(direct & test)
        self.assertEqual((len(direct),len(test)), (33,20))

    def test_crosstab(self):
        pairs = [r for r in rho.read(rho.OUT/'pares.csv') if r['painel']=='dirigido']
        self.assertEqual(len(pairs),34)
        self.assertEqual(sum(float(r['T'])>=.7>float(r['resposta']) for r in pairs),9)
        self.assertNotIn('Q344-',[r['troca'] for r in pairs])

    def test_bounds(self):
        for n in range(2,9):
            for a,b in itertools.product(range(1,n),range(n+1)):
                out, = bounds(n,a,n,b)
                # Enumerar todas as tabelas 2×2 inteiras de margens compatíveis.
                valid = [k for k in range(n+1) if min(k,a-k,b-k,n-a-b+k)>=0]
                self.assertEqual((min(valid),max(valid)),(out['ambos_min'],out['ambos_max']))

    def test_missing(self):
        for r in bounds(10,6,8,4):
            self.assertLess(r['diferenca_min_pp'],0)
            self.assertGreater(r['diferenca_max_pp'],0)
        with self.assertRaises(ValueError):
            list(bounds(10,6,8,9))
