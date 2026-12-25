"""Resume expressão nuclear pareada no EPR de GSE220155, sem exportar doadores."""

import argparse
import csv
import gzip
import hashlib
import math
import statistics
import tarfile
import tempfile
import urllib.request
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARQUIVO = "GSE220155_RAW.tar"
MANIFESTO = ROOT / "manifests/fase5_ext/liso_fontes.csv"
LIMITE_BYTES = 250_000_000
REGIOES = ("macula", "peripheral")
METADADOS = ("barcode", "region", "new_cluster_number", "library")
MATRIZES = {
    f"GSM{6792819 + 2 * (doador - 1) + pos}_donor_{doador}_{regiao}_counts.csv.gz":
    (doador, regiao)
    for doador in range(1, 5)
    for pos, regiao in enumerate(REGIOES)
}
GENES = {
    "IDUA": "alvo",
    "CLN3": "lisossomo",
    "PPT1": "lisossomo",
    "GUSB": "lisossomo",
    "HEXA": "lisossomo",
    "TPP1": "lisossomo",
    "RPE65": "identidade_EPR",
    "BEST1": "identidade_EPR",
    "RLBP1": "identidade_EPR",
    "WFDC1": "controle_macular_RNA",
    "SULF1": "controle_macular_RNA",
    "ELN": "controle_periferico_RNA",
    "SLC4A5": "controle_periferico_RNA",
    "ALDH1A3": "referencia_ATAC",
    "RHO": "marcador_retina_neural",
    "ARR3": "marcador_retina_neural",
}
CENARIOS = ((20, 1.0), (50, 1.0), (20, 0.1))


@dataclass(frozen=True)
class Amostra:
    nucleos: int
    biblioteca: int
    contagens: dict[str, int]
    deteccoes: dict[str, int]

    def cpm(self, gene):
        return 1_000_000 * self.contagens[gene] / self.biblioteca


def ler_matriz(arquivo, doador, regiao):
    linhas = csv.reader(arquivo, strict=True)
    cabecalho = next(linhas, [])
    if tuple(cabecalho[:len(METADADOS)]) != METADADOS:
        raise ValueError("Cabeçalho inválido: esperada matriz de núcleos × genes.")
    genes = tuple(cabecalho[len(METADADOS):])
    if len(genes) != len(set(genes)) or not set(GENES) <= set(genes):
        raise ValueError("Genes esperados ausentes ou colunas duplicadas.")
    posicoes = {gene: coluna for coluna, gene in enumerate(cabecalho) if gene in GENES}

    biblioteca = 0
    barcodes = set()
    contagens = dict.fromkeys(GENES, 0)
    deteccoes = dict.fromkeys(GENES, 0)
    for linha in linhas:
        if len(linha) != len(cabecalho) or not linha[0] or linha[0] in barcodes:
            raise ValueError("Dimensões da matriz inválidas ou núcleo duplicado.")
        if linha[1] != regiao or linha[3] != f"donor_{doador}_{regiao}":
            raise ValueError("Região ou biblioteca diverge do metadado GEO.")
        barcodes.add(linha[0])
        valores = linha[len(METADADOS):]
        if not all(valor.isascii() and valor.isdecimal() for valor in valores):
            raise ValueError("Contagens de RNA devem ser inteiras não negativas.")
        biblioteca += sum(map(int, valores))
        for gene, coluna in posicoes.items():
            contagem = int(linha[coluna])
            contagens[gene] += contagem
            deteccoes[gene] += contagem > 0
    if biblioteca <= 0:
        raise ValueError("Biblioteca vazia ou sem contagens.")
    return genes, Amostra(len(barcodes), biblioteca, contagens, deteccoes)


def ler_tar(caminho):
    amostras = {}
    referencia = None
    with tarfile.open(caminho, mode="r:") as tar:
        membros = tar.getmembers()
        encontrados = {
            membro.name for membro in membros if membro.name.endswith("_counts.csv.gz")
            and not membro.name.endswith("_geneactivity_counts.csv.gz")
        }
        if encontrados != set(MATRIZES):
            raise ValueError("O conjunto de matrizes de RNA do TAR não é o esperado.")
        for membro in membros:
            if membro.name not in MATRIZES:
                continue
            chave = MATRIZES[membro.name]
            if not membro.isfile() or chave in amostras:
                raise ValueError("Matriz ausente, irregular ou duplicada.")
            with tar.extractfile(membro) as comprimido:
                with gzip.open(comprimido, mode="rt", encoding="utf-8", newline="") as arquivo:
                    genes, amostras[chave] = ler_matriz(arquivo, *chave)
            if referencia is None:
                referencia = genes
            elif genes != referencia:
                raise ValueError("Colunas de genes divergentes entre matrizes.")
    return amostras, len(referencia)


def pares_elegiveis(amostras, minimo):
    doadores = {doador for doador, _ in amostras}
    return [
        (amostras[doador, "macula"], amostras[doador, "peripheral"])
        for doador in sorted(doadores)
        if all(
            (doador, regiao) in amostras and amostras[doador, regiao].nucleos >= minimo
            for regiao in REGIOES
        )
    ]


def contraste(pares, gene, pseudocontagem):
    cpm = [(macula.cpm(gene), periferia.cpm(gene)) for macula, periferia in pares]
    log_razoes = [
        math.log2((macula + pseudocontagem) / (periferia + pseudocontagem))
        for macula, periferia in cpm
    ]
    return {
        "pares": len(pares),
        "pares_deteccao_bilateral": sum(a > 0 and b > 0 for a, b in cpm),
        "pares_maior_macula": sum(a > b for a, b in cpm),
        "pares_maior_periferia": sum(a < b for a, b in cpm),
        "pares_iguais": sum(a == b for a, b in cpm),
        "mediana_log2_macula_periferia": statistics.median(log_razoes),
    }


def classificar(contrastes):
    def deteccao(linha):
        return linha["pares_deteccao_bilateral"] / linha["pares"] >= 0.75

    def direcao(linha):
        valor = linha["mediana_log2_macula_periferia"]
        if valor >= 1 and linha["pares_maior_macula"] / linha["pares"] >= 0.75:
            return "macula"
        if valor <= -1 and linha["pares_maior_periferia"] / linha["pares"] >= 0.75:
            return "periferia"
        return None

    principal = [linha for linha in contrastes if
                 (linha["minimo_nucleos"], linha["pseudocontagem_cpm"]) == CENARIOS[0]]
    por_gene = {linha["gene"]: linha for linha in principal}
    identidade = sum(
        deteccao(linha) for linha in principal if linha["papel"] == "identidade_EPR"
    )
    controles_regionais = sum(
        linha["mediana_log2_macula_periferia"] > 0
        for linha in principal if linha["papel"] == "controle_macular_RNA"
    ) + sum(
        linha["mediana_log2_macula_periferia"] < 0
        for linha in principal if linha["papel"] == "controle_periferico_RNA"
    )

    idua = por_gene.get("IDUA")
    if idua is None or identidade < 2:
        det = "indeterminada"
    elif deteccao(idua):
        det = "sustentada"
    else:
        det = "nao_sustentada"
    cenarios_idua = [linha for linha in contrastes if linha["gene"] == "IDUA"]
    resultado_regional = "indeterminado"
    if det == "sustentada" and controles_regionais >= 3:
        sinal = direcao(idua)
        if sinal is None:
            resultado_regional = "nao_sustentado"
        elif len(cenarios_idua) == len(CENARIOS) and all(deteccao(l) for l in cenarios_idua):
            resultado_regional = (
                sinal if all(direcao(l) == sinal for l in cenarios_idua) else "nao_sustentado"
            )
    return {
        "marcadores_epr_bilaterais": identidade,
        "controles_regionais_na_direcao_publicada": controles_regionais,
        "deteccao_bilateral_idua": det,
        "vies_regional_consistente_idua": resultado_regional,
    }


def analisar(amostras, numero_genes):
    contrastes = []
    regioes = []
    cobertura = []
    for minimo, pseudo in CENARIOS:
        pares = pares_elegiveis(amostras, minimo)
        cobertura.append({"minimo_nucleos": minimo, "pseudocontagem_cpm": pseudo, "pares": len(pares)})
        if len(pares) < 3:
            continue
        for gene, papel in GENES.items():
            contrastes.append({
                "minimo_nucleos": minimo,
                "pseudocontagem_cpm": pseudo,
                "gene": gene,
                "papel": papel,
                **contraste(pares, gene, pseudo),
            })
        if pseudo != 1.0:
            continue
        for coluna, regiao in enumerate(("macula", "periferia_temporal")):
            grupo = [par[coluna] for par in pares]
            for gene, papel in GENES.items():
                regioes.append({
                    "minimo_nucleos": minimo,
                    "regiao": regiao,
                    "gene": gene,
                    "papel": papel,
                    "doadores": len(grupo),
                    "nucleos": sum(amostra.nucleos for amostra in grupo) if minimo == 20 else None,
                    "mediana_cpm": statistics.median(amostra.cpm(gene) for amostra in grupo),
                    "mediana_fracao_nucleos_detectados": statistics.median(
                        amostra.deteccoes[gene] / amostra.nucleos for amostra in grupo
                    ),
                })
    resumo = {
        "serie": "GSE220155",
        "matrizes_rna": len(amostras),
        "genes_por_matriz": numero_genes,
        "nucleos_total": sum(amostra.nucleos for amostra in amostras.values()),
        **classificar(contrastes),
    }
    return {"contrastes": contrastes, "regioes": regioes, "cobertura": cobertura, "resumo": [resumo]}


def sha256(caminho):
    with caminho.open("rb") as arquivo:
        return hashlib.file_digest(arquivo, "sha256").hexdigest()


def verificar(caminho, fonte):
    if caminho.stat().st_size != int(fonte["bytes"]) or sha256(caminho) != fonte["sha256"]:
        raise ValueError("O arquivo GEO não corresponde à versão fixada no manifesto.")


def obter(cache, fonte):
    cache.mkdir(parents=True, exist_ok=True)
    alvo = cache / ARQUIVO
    if alvo.exists():
        verificar(alvo, fonte)
        return
    arquivo_temporario = tempfile.NamedTemporaryFile(dir=cache, suffix=".tar.part", delete=False)
    temporario = Path(arquivo_temporario.name)
    try:
        with arquivo_temporario as arquivo, urllib.request.urlopen(fonte["url"], timeout=45) as resposta:
            total = 0
            while bloco := resposta.read(1 << 20):
                total += len(bloco)
                if total > min(LIMITE_BYTES, int(fonte["bytes"])):
                    raise ValueError("O download excedeu o tamanho autorizado para a fonte.")
                arquivo.write(bloco)
        verificar(temporario, fonte)
        temporario.replace(alvo)
    finally:
        temporario.unlink(missing_ok=True)


def escrever(destino, resultados):
    destino.mkdir(parents=True, exist_ok=True)
    for nome, linhas in resultados.items():
        caminho = destino / f"{nome}.csv"
        if not linhas:
            caminho.unlink(missing_ok=True)
            continue
        with caminho.open("w", encoding="utf-8", newline="") as arquivo:
            writer = csv.DictWriter(arquivo, fieldnames=list(linhas[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(
                {campo: f"{valor:.8f}" if isinstance(valor, float) else valor
                 for campo, valor in linha.items()}
                for linha in linhas
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=ROOT.parent / "scratch/liso")
    parser.add_argument("--saida", type=Path, default=ROOT / "resultados/fase5_ext/liso")
    parser.add_argument("--obter", action="store_true", help="Baixa o TAR público se ausente.")
    args = parser.parse_args()
    with MANIFESTO.open(encoding="utf-8", newline="") as arquivo:
        fonte = next(linha for linha in csv.DictReader(arquivo) if linha["artefato"] == ARQUIVO)
    caminho = args.cache / ARQUIVO
    if args.obter:
        obter(args.cache, fonte)
    if not caminho.is_file():
        parser.error("TAR GEO ausente. Informe o cache ou use --obter.")
    verificar(caminho, fonte)
    escrever(args.saida, analisar(*ler_tar(caminho)))


if __name__ == "__main__":
    main()
