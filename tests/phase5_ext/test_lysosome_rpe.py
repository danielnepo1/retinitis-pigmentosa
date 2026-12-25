import csv
import io
import tempfile
import unittest
from pathlib import Path

from scripts.phase5_ext import lysosome_rpe


def matrix(linhas):
    file = io.StringIO()
    escritor = csv.writer(file)
    escritor.writerow((*lysosome_rpe.METADADOS, *lysosome_rpe.GENES, "OUTRO"))
    escritor.writerows(linhas)
    file.seek(0)
    return file


def line(barcode="c1", region="macula", idua=1):
    return [barcode, region, 12, f"donor_1_{region}", idua, *[0] * (len(lysosome_rpe.GENES) - 1), 9]


def sample(nuclei, idua):
    contagens = dict.fromkeys(lysosome_rpe.GENES, 1)
    contagens["IDUA"] = idua
    return lysosome_rpe.Amostra(nuclei, 100_000, contagens, contagens)


class TestMatriz(unittest.TestCase):
    def test_biblioteca_exclui_metadados_e_inclui_genes_fora_painel(self):
        genes, amostra_epr = lysosome_rpe.ler_matriz(matrix([line(), line("c2", idua=0)]), 1, "macula")
        self.assertEqual(len(genes), len(lysosome_rpe.GENES) + 1)
        self.assertEqual(amostra_epr.library, 19)
        self.assertEqual(amostra_epr.cpm("IDUA"), 1_000_000 / 19)
        self.assertEqual(amostra_epr.deteccoes["IDUA"], 1)
        self.assertEqual(amostra_epr.nuclei, 2)

    def test_rejeita_regiao_divergente(self):
        with self.assertRaisesRegex(ValueError, "Region or library"):
            lysosome_rpe.ler_matriz(matrix([line(region="peripheral")]), 1, "macula")

    def test_reject_fractional_or_negative_counts(self):
        for invalida in (0.5, -1):
            with self.subTest(invalida=invalida), self.assertRaisesRegex(ValueError, "non-negative integers"):
                lysosome_rpe.ler_matriz(matrix([line(idua=invalida)]), 1, "macula")

    def test_reject_duplicate_nucleus(self):
        with self.assertRaisesRegex(ValueError, "duplicate nucleus"):
            lysosome_rpe.ler_matriz(matrix([line(), line()]), 1, "macula")


class TestContraste(unittest.TestCase):
    def test_usa_pares_e_sinal_sem_fundir_bibliotecas(self):
        maca = sample(30, 4)
        perif = sample(60, 0)
        data = {(1, "macula"): maca, (1, "peripheral"): perif, (2, "peripheral"): perif}
        pairs = lysosome_rpe.pares_elegiveis(data, 20)
        self.assertEqual(pairs, [(maca, perif)])
        self.assertEqual(lysosome_rpe.pares_elegiveis(data, 50), [])
        valores = lysosome_rpe.contrast(pairs + [(perif, perif), (perif, maca)], "IDUA", 1)
        self.assertEqual(valores['median_log2_macula_periphery'], 0)
        self.assertEqual(valores['pairs_detection_bilateral'], 0)
        self.assertEqual(valores['pairs_equal'], 1)

    def test_regras_falham_quando_deteccao_ou_pares_faltam(self):
        data = {
            (donor, region): sample(nuclei, idua)
            for donor in range(1, 5)
            for region, nuclei, idua in (("macula", 55, 1), ("peripheral", 49, int(donor < 3)))
        }
        saida = lysosome_rpe.analyze(data, 16)
        self.assertEqual(saida['summary'][0]['detection_bilateral_idua'], "nao_sustentada")
        self.assertEqual(saida['summary'][0]['bias_regional_consistent_idua'], "indeterminado")
        self.assertEqual([c['pairs'] for c in saida["cobertura"]], [4, 0, 4])
        self.assertFalse(any('donor' in line for line in saida["contrastes"]))

    def test_regra_regional_exige_direcao_e_magnitude_nas_sensibilidades(self):
        def compor(inverter=False):
            linhas = []
            for minimum, pseudo in lysosome_rpe.CENARIOS:
                for gene, role in lysosome_rpe.GENES.items():
                    periferico = role == "controle_periferico_RNA" or (inverter and gene == "IDUA" and minimum == 50)
                    linhas.append({
                        "gene": gene, 'role': role, 'minimum_nuclei': minimum,
                        'pseudocount_cpm': pseudo, 'pairs': 4, 'pairs_detection_bilateral': 4,
                        'pairs_greater_macula': 0 if periferico else 4,
                        'pairs_greater_periphery': 4 if periferico else 0,
                        'median_log2_macula_periphery': -1.5 if periferico else 1.5,
                    })
            return linhas

        self.assertEqual(
            lysosome_rpe.classificar(compor())['bias_regional_consistent_idua'], "macula"
        )
        self.assertEqual(
            lysosome_rpe.classificar(compor(inverter=True))['bias_regional_consistent_idua'], "nao_sustentado"
        )

    def test_hash_incorreto_interrompe_antes_da_leitura(self):
        with tempfile.TemporaryDirectory() as pasta:
            tar = Path(pasta) / lysosome_rpe.ARQUIVO
            tar.write_bytes(b"teste")
            with self.assertRaisesRegex(ValueError, "version fixed in the manifest"):
                lysosome_rpe.verify(tar, {"bytes": "5", "sha256": "0" * 64})


if __name__ == "__main__":
    unittest.main()
