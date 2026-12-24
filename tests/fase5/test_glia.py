"""Contratos de entrada, identidades aditivas e auditoria dos agregados."""
import csv
import io
from pathlib import Path
import struct
import sys
from unittest import TestCase
from unittest.mock import patch
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts/fase5'))
import glia_rds
from glia_obter import OUT
from glia_organoides import decompose
from glia_prox1 import detect, GENES, interactions


def table(name):
    with (OUT / (name + '.csv')).open() as f:
        return list(csv.DictReader(f))


class RdsTest(TestCase):
    def sparse(self, row_ids, values, n):
        # Três genes × duas colunas. O gene do meio deve integrar o denominador.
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
        return [dict(etiologia='X', dia=100, gene='Y', anotacao='teste', classe=cell, condicao=cond,
                     celulas=n if cell == 'A' else 30, biblioteca=depth, umi_pool=1000000,
                     fracao_umi=depth/1000000, contagem=count, cpm=count*1000000/depth)
                for cell, cond, depth, count in [('A', 'afetada', 750000, 30), ('A', 'controle', 250000, 10),
                                                ('B', 'afetada', 250000, 2), ('B', 'controle', 750000, 6)]]

    def test_mixture_only_and_small_class(self):
        _, (s,) = decompose(self.fixture())
        self.assertAlmostEqual(s['composicao'], 16)
        self.assertAlmostEqual(s['expressao'], 0)
        _, (s,) = decompose(self.fixture(19))
        self.assertAlmostEqual(s['cobertura_insuficiente'], 20)
        self.assertAlmostEqual(s['composicao'], -4)

    def test_missing_or_repeated_class(self):
        rows = self.fixture()
        for bad in [rows[:-1], rows + rows[:1]]:
            with self.assertRaises(ValueError):
                decompose(bad)

    def test_no_duplicate_rpgr_library_and_balance(self):
        with (ROOT / 'manifests/fase5/glia_rpgr_unidades.csv').open() as f:
            metadata = list(csv.DictReader(f))
        self.assertEqual(len(metadata), 8)
        self.assertEqual(len({r['biosample'] for r in metadata}), 2)
        self.assertEqual({r['id_objeto']: int(r['celulas']) for r in metadata}, glia_rds.SAMPLES)
        for r in table('organoides_composicao'):
            total = sum(float(r[k]) for k in ('composicao', 'expressao', 'nao_classificadas', 'cobertura_insuficiente'))
            self.assertAlmostEqual(total, float(r['delta_cpm']), places=8)

    def test_limit_and_independent_units(self):
        targets = table('alvos_entre_estudos')
        self.assertEqual(len([r for r in targets if r['etiologia'].startswith('RDH12')]), 8)
        for r in table('organoides_contrastes'):
            self.assertGreaterEqual(min(int(r['n_afetada']), int(r['n_controle'])), 20)
            self.assertEqual(int(r['elegivel']), int(min(float(r['cpm_afetada']), float(r['cpm_controle'])) >= 1))


class ProxTest(TestCase):
    def test_joint_detection_and_strict_threshold(self):
        genes = {g: np.zeros(2) for g in GENES}
        genes['Mki67'] = np.array([2, 2])
        genes['Pcna'] = np.array([1, 2])
        self.assertEqual(detect(genes, 0)['ciclo'].tolist(), [True, True])
        self.assertEqual(detect(genes, 1)['ciclo'].tolist(), [False, True])
        self.assertFalse(detect(genes, 0)['ciclo_e_progenitor'].any())

    def test_equal_gsm_weights_and_unavailable(self):
        data = [dict(serie='GSE290470', filtro='p', selecao='lin', marcador='ciclo', dia=day,
                     grupo=group, percentual=p) for day, group, p in [
                         (0, 'controle', 0), (0, 'anti', 1), (4, 'controle', 4), (4, 'controle', 8), (4, 'anti', 7)]]
        self.assertAlmostEqual(next(interactions(data))['interacao_pp'], 0)
        data[0]['percentual'] = ''
        self.assertEqual(next(interactions(data))['interacao_pp'], '')
        with self.assertRaises(ValueError):
            list(interactions(data[:-1]))

    def test_captured_wells_and_unequal_followup(self):
        wells = [r for r in table('prox1_perfis') if r['serie'] == 'GSE290470'
                 and r['filtro'] == 'principal' and r['marcador'] == 'ciclo']
        self.assertEqual(sum(int(r['total']) for r in wells), 5187)
        for row in table('prox1_acuidade'):
            if int(row['linhas_anti']) == 0:
                self.assertEqual(row['diferenca'], '')
