import csv
import io
import tempfile
import unittest
from pathlib import Path

from scripts.fase5_ext import liso_epr


def matriz(linhas):
    arquivo = io.StringIO()
    escritor = csv.writer(arquivo)
    escritor.writerow((*liso_epr.METADADOS, *liso_epr.GENES, "OUTRO"))
    escritor.writerows(linhas)
    arquivo.seek(0)
    return arquivo


def linha(barcode="c1", regiao="macula", idua=1):
    return [barcode, regiao, 12, f"donor_1_{regiao}", idua, *[0] * (len(liso_epr.GENES) - 1), 9]


def amostra(nucleos, idua):
    contagens = dict.fromkeys(liso_epr.GENES, 1)
    contagens["IDUA"] = idua
    return liso_epr.Amostra(nucleos, 100_000, contagens, contagens)


class TestMatriz(unittest.TestCase):
    def test_biblioteca_exclui_metadados_e_inclui_genes_fora_painel(self):
        genes, amostra_epr = liso_epr.ler_matriz(matriz([linha(), linha("c2", idua=0)]), 1, "macula")
        self.assertEqual(len(genes), len(liso_epr.GENES) + 1)
        self.assertEqual(amostra_epr.biblioteca, 19)
        self.assertEqual(amostra_epr.cpm("IDUA"), 1_000_000 / 19)
        self.assertEqual(amostra_epr.deteccoes["IDUA"], 1)
        self.assertEqual(amostra_epr.nucleos, 2)

    def test_rejeita_regiao_divergente(self):
        with self.assertRaisesRegex(ValueError, "Região ou biblioteca"):
            liso_epr.ler_matriz(matriz([linha(regiao="peripheral")]), 1, "macula")

    def test_rejeita_contagem_fracionaria_ou_negativa(self):
        for invalida in (0.5, -1):
            with self.subTest(invalida=invalida), self.assertRaisesRegex(ValueError, "inteiras"):
                liso_epr.ler_matriz(matriz([linha(idua=invalida)]), 1, "macula")

    def test_rejeita_nucleo_duplicado(self):
        with self.assertRaisesRegex(ValueError, "duplicado"):
            liso_epr.ler_matriz(matriz([linha(), linha()]), 1, "macula")


class TestContraste(unittest.TestCase):
    def test_usa_pares_e_sinal_sem_fundir_bibliotecas(self):
        maca = amostra(30, 4)
        perif = amostra(60, 0)
        dados = {(1, "macula"): maca, (1, "peripheral"): perif, (2, "peripheral"): perif}
        pares = liso_epr.pares_elegiveis(dados, 20)
        self.assertEqual(pares, [(maca, perif)])
        self.assertEqual(liso_epr.pares_elegiveis(dados, 50), [])
        valores = liso_epr.contraste(pares + [(perif, perif), (perif, maca)], "IDUA", 1)
        self.assertEqual(valores["mediana_log2_macula_periferia"], 0)
        self.assertEqual(valores["pares_deteccao_bilateral"], 0)
        self.assertEqual(valores["pares_iguais"], 1)

    def test_regras_falham_quando_deteccao_ou_pares_faltam(self):
        dados = {
            (doador, regiao): amostra(nucleos, idua)
            for doador in range(1, 5)
            for regiao, nucleos, idua in (("macula", 55, 1), ("peripheral", 49, int(doador < 3)))
        }
        saida = liso_epr.analisar(dados, 16)
        self.assertEqual(saida["resumo"][0]["deteccao_bilateral_idua"], "nao_sustentada")
        self.assertEqual(saida["resumo"][0]["vies_regional_consistente_idua"], "indeterminado")
        self.assertEqual([c["pares"] for c in saida["cobertura"]], [4, 0, 4])
        self.assertFalse(any("doador" in linha for linha in saida["contrastes"]))

    def test_regra_regional_exige_direcao_e_magnitude_nas_sensibilidades(self):
        def compor(inverter=False):
            linhas = []
            for minimo, pseudo in liso_epr.CENARIOS:
                for gene, papel in liso_epr.GENES.items():
                    periferico = papel == "controle_periferico_RNA" or (inverter and gene == "IDUA" and minimo == 50)
                    linhas.append({
                        "gene": gene, "papel": papel, "minimo_nucleos": minimo,
                        "pseudocontagem_cpm": pseudo, "pares": 4, "pares_deteccao_bilateral": 4,
                        "pares_maior_macula": 0 if periferico else 4,
                        "pares_maior_periferia": 4 if periferico else 0,
                        "mediana_log2_macula_periferia": -1.5 if periferico else 1.5,
                    })
            return linhas

        self.assertEqual(
            liso_epr.classificar(compor())["vies_regional_consistente_idua"], "macula"
        )
        self.assertEqual(
            liso_epr.classificar(compor(inverter=True))["vies_regional_consistente_idua"], "nao_sustentado"
        )

    def test_hash_incorreto_interrompe_antes_da_leitura(self):
        with tempfile.TemporaryDirectory() as pasta:
            tar = Path(pasta) / liso_epr.ARQUIVO
            tar.write_bytes(b"teste")
            with self.assertRaisesRegex(ValueError, "versão fixada"):
                liso_epr.verificar(tar, {"bytes": "5", "sha256": "0" * 64})


if __name__ == "__main__":
    unittest.main()
