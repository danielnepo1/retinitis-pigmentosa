import importlib.util
from pathlib import Path
import unittest
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('metabolismo',ROOT/'scripts/fase4/metabolismo.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class MetabolismoTest(unittest.TestCase):
    def test_mass_and_nonnegative_even_large_step(self):
        for model in m.MODELS:
            for scenario in m.SCENARIOS:
                r=m.simulate(m.sample(24),model,scenario,dt=.2)
                self.assertLess(r['balance_error'],1e-12)
                for key in ('G','L','P','C','N','H','A','D'):
                    self.assertTrue(np.all(r[key]>=-1e-12))
    def test_no_carbon_or_reduced_pool_no_production(self):
        p=m.sample(6);p['G']*=0;p['L']*=0
        # Empty precursor is not configurable; eliminate metabolic capacities instead.
        p['vG']*=0;p['vL']*=0;p['vO']*=0
        r=m.simulate(p,'M3')
        expected=.4*(1-.02*p['demand'])**200
        np.testing.assert_allclose(r['A'],expected,rtol=1e-12)
    def test_null_and_reduced_models_ignore_missing_mechanism(self):
        p=m.sample(12)
        for model,scenario in [('M0','substratos'),('M0','NAD'),('M1','NAD'),('M2','substratos')]:
            np.testing.assert_array_equal(m.simulate(p,model)['A'],m.simulate(p,model,scenario)['A'])
        np.testing.assert_array_equal(m.simulate(p,'M3')['A'],m.simulate(p,'M4')['A'])
    def test_numerical_refinement_and_synthetic_null(self):
        p=m.sample(24)
        for model in m.MODELS:
            self.assertLess(np.max(abs(m.simulate(p,model)['A']-m.simulate(p,model,dt=.01)['A'])),.01)
        for row in m.synthetic():
            if row['dados']=='nulo_constante':self.assertLess(row['mae_holdout'],1e-12)
    def test_capacity_is_confounded_with_rates(self):
        p=m.sample(12);q={k:v.copy() for k,v in p.items()}
        q['vL']*=2;q['vO']*=2
        np.testing.assert_array_equal(m.simulate(p,'M3','capacidade')['A'],m.simulate(q,'M3')['A'])
    def test_invalid(self):
        with self.assertRaises(ValueError):m.simulate(m.sample(2),dt=0)
        p=m.sample(2);p['G'][0]=-1
        with self.assertRaises(ValueError):m.simulate(p)

if __name__=='__main__':unittest.main()
