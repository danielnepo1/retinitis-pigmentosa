"""Unittest invariants for RNA units, filters, abstention and scales."""
import importlib.util
from pathlib import Path
import unittest
import numpy as np

SPEC=importlib.util.spec_from_file_location('rna',Path(__file__).resolve().parents[2]/'scripts/fase4/rna.py')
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
        self.assertEqual(rna.direction_status([]),'insuficiente')

    def test_module_requires_three_eligible_genes(self):
        common=dict(dataset='x',etiologia='x',tipo='bulk',tempo=1,filtro='x',piso=1,escala='CPM')
        records=[dict(common,gene=g,efeito=i,elegivel=1) for i,g in enumerate(['BSG','SLC2A1'])]
        m=[x for x in rna.module_summary(records) if x['modulo']=='metabolismo'][0]
        self.assertEqual(m['status'],'insuficiente_cobertura');self.assertEqual(m['mediana_efeito'],'')
        self.assertEqual(m['p'],'');self.assertEqual(m['q'],'')

    def test_lodo_omits_whole_datasets_and_preserves_vst(self):
        data=[]
        for d,e,scale in [('GSE148300',.4,'log2_CPM_mais1'),('GSE206529',.5,'log2_CPM_mais1'),('RDH12_deduplicado',-.6,'delta_VST')]:
            data.append(dict(dataset=d,tipo='bulk',gene='CLRN1',piso='NA' if 'RDH' in d else 1,elegivel=1,efeito=e,escala=scale))
        result=[r for r in rna.lodo(data) if r['gene']=='CLRN1']
        self.assertEqual(result[0]['status_global'],'divergente')
        self.assertEqual(result[-1]['status_global'],'consistente')
        self.assertEqual(result[-1]['n_datasets'],2)

class RnaOutputs(unittest.TestCase):
    def setUp(self):
        if not (rna.OUT/'execucao.csv').exists():self.skipTest('Run analysis first')

    def test_rdh12_identity(self):
        r=rna.rows(rna.OUT/'rdh12_duplicatas.csv')[0]
        self.assertEqual((r['colunas_comuns'],r['colunas_segunda'],r['genes_comuns']),('20','24','21862'))
        self.assertEqual(r['valores_identicos'],'1')

    def test_composition_and_units(self):
        rows=rna.rows(rna.OUT/'composicao.csv')
        for s in rna.SC:
            for filt in ['principal','estrito']:
                group=[r for r in rows if r['amostra']==s[0] and r['filtro']==filt]
                self.assertAlmostEqual(sum(float(r['fracao']) for r in group),1)
        units=rna.rows(rna.MAN/'rna_unidades_sc.csv')
        self.assertEqual(len(units),4)
        self.assertEqual(len({r['doador'] for r in units}),2)

    def test_sc_contrasts_have_no_cell_pvalues(self):
        for r in rna.rows(rna.OUT/'contrastes_sc.csv'):
            self.assertEqual((r['n_unidades_a'],r['n_unidades_b']),('1','1'))
            self.assertEqual((r['p'],r['q']),('',''))
            if float(r['piso'])>min(float(r['controle']),float(r['afetado'])):
                self.assertEqual(r['elegivel'],'0')

    def test_no_mixed_units_in_module_summary(self):
        for r in rna.rows(rna.OUT/'modulos.csv'):
            self.assertIn(r['escala'],['log2_CPM_mais1','delta_VST'])
            self.assertEqual((r['p'],r['q']),('',''))



class MissingSeries(unittest.TestCase):
    def test_missing_series_is_not_independent_replication(self):
        result = rna.lodo([dict(dataset='GSE148300', tipo='bulk', gene='CLRN1',
                                piso=1, elegivel=1, efeito=.2)])
        self.assertEqual(result[0]['n_datasets'], 1)
        self.assertEqual(result[0]['status_global'], 'insuficiente')


if __name__ == "__main__":
    unittest.main()
