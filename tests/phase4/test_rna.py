"""Unittest invariants for RNA units, filters, abduction and scales."""
import importlib.util
from pathlib import Path
import unittest
import numpy as np

SPEC=importlib.util.spec_from_file_location('rna',Path(__file__).resolve().parents[2]/'scripts/phase4/rna.py')
rna=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(rna)

class RnaMethods(unittest.TestCase):
    def test_cpm_full_library_not_panel_denominator(self):
        np.testing.assert_allclose(rna.cpm([10,20],[1000,2000]),[10000,10000])
        with self.assertRaises(ValueError):rna.cpm([1],[0])
        with self.assertRaises(ValueError):rna.cpm([-1],[10])
        with self.assertRaises(ValueError):rna.cpm([np.nan],[10])

    def test_target_genes_cannot_assign_cells(self):
        self.assertFalse({'CLRN1','STAT3'}&set(sum(rna.MARKERS.values(),[])))
        np.testing.assert_array_equal(rna.classify(np.array([[1000,1000]]),['CLRN1','STAT3']),['Nao_classificada'])

    def test_annotation_requires_two_markers_and_margin(self):
        genes=['NRL','GNAT1','GNGT1','ARR3','GNAT2','GUCA1C']
        data=np.array([[100,100,100,0,0,0],[100,100,100,100,100,100],[100,0,0,0,0,0],[0,0,0,0,0,0]])
        self.assertEqual(list(rna.classify(data,genes)),['Bastonetes','Nao_classificada','Nao_classificada','Nao_classificada'])

    def test_direction_does_not_average_away_disagreement(self):
        self.assertEqual(rna.direction_status([.1,-.001]),'divergente')
        self.assertEqual(rna.direction_status([.1,.2]),'consistente')
        self.assertEqual(rna.direction_status([]),'insufficient')

    def test_module_requires_three_eligible_genes(self):
        common=dict(dataset='x',etiology='x',type='bulk',time=1,filter='x',floor=1,scale='CPM')
        records=[dict(common,gene=g,effect=i,eligible=1) for i,g in enumerate(['BSG','SLC2A1'])]
        m=[x for x in rna.module_summary(records) if x['module']=='metabolism'][0]
        self.assertEqual(m['status'],'insuficiente_cobertura');self.assertEqual(m['median_effect'],'')
        self.assertEqual(m['p'],'');self.assertEqual(m['q'],'')

    def test_lodo_omits_whole_datasets_and_preserves_vst(self):
        data=[]
        for d,e,scale in [('GSE148300',.4,'log2_CPM_mais1'),('GSE206529',.5,'log2_CPM_mais1'),('RDH12_deduplicado',-.6,'delta_VST')]:
            data.append(dict(dataset=d,type='bulk',gene='CLRN1',floor='NA' if 'RDH' in d else 1,eligible=1,effect=e,scale=scale))
        result=[r for r in rna.lodo(data) if r['gene']=='CLRN1']
        self.assertEqual(result[0]['status_global'],'divergente')
        self.assertEqual(result[-1]['status_global'],'consistente')
        self.assertEqual(result[-1]['n_datasets'],2)

class RnaOutputs(unittest.TestCase):
    def setUp(self):
        if not (rna.OUT/'execution.csv').exists():self.skipTest('Run analysis first')

    def test_rdh12_identity(self):
        r=rna.rows(rna.OUT/'rdh12_duplicates.csv')[0]
        self.assertEqual((r['columns_common'],r['columns_second'],r['genes_common']),('20','24','21862'))
        self.assertEqual(r['values_identical'],'1')

    def test_composition_and_units(self):
        rows=rna.rows(rna.OUT/'composition.csv')
        for s in rna.SC:
            for filt in ['primary','strict']:
                group=[r for r in rows if r['sample']==s[0] and r['filter']==filt]
                self.assertAlmostEqual(sum(float(r['fraction']) for r in group),1)
        units=rna.rows(rna.MAN/'rna_units_sc.csv')
        self.assertEqual(len(units),4)
        self.assertEqual(len({r['donor'] for r in units}),2)

    def test_sc_contrasts_have_no_cell_pvalues(self):
        for r in rna.rows(rna.OUT/'contrasts_sc.csv'):
            self.assertEqual((r['n_units_a'],r['n_units_b']),('1','1'))
            self.assertEqual((r['p'],r['q']),('',''))
            if float(r['floor'])>min(float(r['control']),float(r['affected'])):
                self.assertEqual(r['eligible'],'0')

    def test_no_mixed_units_in_module_summary(self):
        for r in rna.rows(rna.OUT/'modules.csv'):
            self.assertIn(r['scale'],['log2_CPM_mais1','delta_VST'])
            self.assertEqual((r['p'],r['q']),('',''))



class MissingSeries(unittest.TestCase):
    def test_missing_series_is_not_independent_replication(self):
        result = rna.lodo([dict(dataset='GSE148300', type='bulk', gene='CLRN1',
                                floor=1, eligible=1, effect=.2)])
        self.assertEqual(result[0]['n_datasets'], 1)
        self.assertEqual(result[0]['status_global'], 'insufficient')


if __name__ == "__main__":
    unittest.main()
