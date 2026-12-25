import unittest
import numpy as np

from scripts.phase4.rho_data import variant, collapse, background, read, OUT
from scripts.phase4.rho_validate import predict_grouped, by_position, evaluate, contrast
from scripts.phase4.rho_refitting import draw_indices


class SyntheticRho(unittest.TestCase):
    def test_hgvs(self):
        for tag in ('A2L', 'p.Ala2Leu', 'p.(Ala2Leu)'):
            self.assertEqual(variant(tag, 'MAQ'), 'A2L')
        for tag in ('M0L', 'A3L', 'A2A', 'A2*', 'Q3del', 'A02G', 'p.Ala2Valfs',
                    'p.(Ala2Leu', 'B2T', 'A2X', 'NM_000539.3:A2L', 'M400L', 'M1G;A2L'):
            with self.assertRaises(ValueError, msg=tag):
                variant(tag, 'MAQ')

    def test_missing_duplicates(self):
        rows = [('A2L', .1), ('p.Ala2Leu', .1), ('M1G', 'NA'), ('M1W', '')]
        self.assertEqual(collapse(rows, 'MA'), {'A2L': .1})
        for conflict in (.11, np.nan, np.inf):
            with self.assertRaises(ValueError):
                collapse(rows + [('A2L', conflict)], 'MA')

    def test_exclude_whole_target_set(self):
        ids = ['M1S', 'M1T', 'M1L', 'A2L']
        t = np.array([13., -9., .3, 1.])
        p = np.array([1,1,1,2])
        excluded = {'M1S', 'M1T', 'A2L'}
        f, n = background(ids, p, t, excluded)
        np.testing.assert_allclose(f[:3], .3)
        np.testing.assert_array_equal(n, [1,1,1,0])
        self.assertTrue(np.isnan(f[3]))
        t[[0,1,3]] *= -20
        np.testing.assert_allclose(background(ids, p, t, excluded)[0], f)

    def test_leakage(self):
        x = np.arange(16.).reshape(8,2)
        y = np.array([.2, .3, .5, .8, 1., .9, 1., .5])
        g = np.repeat([1,2,3,4], 2)
        for design in (x, x[:, :0]):
            pred = predict_grouped(design, y, g)
            for held in set(g):
                changed = y.copy()
                changed[g == held] = 1e7
                refit = predict_grouped(design, changed, g)
                np.testing.assert_array_equal(pred[g == held], refit[g == held])
        # Changing a covariate from another test exchange does not alter the training scale.
        x2 = x.copy()
        x2[0] = 1.e8
        self.assertEqual(predict_grouped(x,y,g)[1], predict_grouped(x2,y,g)[1])
        with self.assertRaises(ValueError):
            predict_grouped(x, y, np.ones(8))
        y[1] = np.nan
        with self.assertRaises(ValueError):
            predict_grouped(x, y, g)

    def test_null_and_position_weights(self):
        g = np.array([3,3,3,7,9])
        y = np.ones(5)
        x = np.arange(15).reshape(5,3)
        stats, loss = evaluate(y, predict_grouped(x,y,g), g)
        self.assertEqual(stats['mae'], 0)
        self.assertEqual(stats['spearman'], '')
        self.assertEqual(contrast(loss,loss,True)['ls_bonf'], 0.)
        np.testing.assert_equal(by_position(np.array([0,3,3,4,6]),g), [2,4,6])
        for seed in range(8):
            idx, w = draw_indices(g, np.random.default_rng(seed))
            self.assertEqual(sum(w), 3)
            np.testing.assert_equal(np.bincount(idx, minlength=5)[:3], np.full(3, sum(idx==0)))


class PublishedTables(unittest.TestCase):
    def test_predictions_and_folds(self):
        matrix = {r['substitution']: r for r in read(OUT/'matrix.csv')}
        self.assertEqual(len(matrix), 6612)
        excluded = [v for v in matrix.values() if v['Roushar_log10']]
        self.assertEqual(len(excluded), 119)
        for v in excluded:
            local = [float(x['Manian_T']) for x in matrix.values()
                     if v['position']==x['position'] and not x['Roushar_log10']]
            self.assertAlmostEqual(np.mean(local), float(v['background_without_Roushar']), places=8)
        results = read(OUT/'predictions.csv')
        for r in read(OUT/'performance.csv'):
            sub = [v for v in results if v['assay']==r['assay'] and v['subset']==r['subset']]
            self.assertEqual(len(sub), int(r['substitutions']))
            self.assertEqual(len({x['substitution'] for x in sub}), len(sub))
            self.assertEqual(len({(x['position'],x['fold']) for x in sub}), int(r['positions']))
            self.assertEqual(len({x['fold'] for x in sub}), int(r['folds']))
            if r['subset']=='segment':
                self.assertTrue(all(v['fold']==matrix[v['substitution']]['segment'] for v in sub))
            if r['assay']=='Manian':
                self.assertNotIn(r['model'], ['M3','F','D','S','M4'])
            ae = np.array([abs(float(v['observed'])-float(v[r['model']])) for v in sub])
            self.assertAlmostEqual(by_position(ae, [v['position'] for v in sub]).mean(),
                                   float(r['mae']), places=8)
