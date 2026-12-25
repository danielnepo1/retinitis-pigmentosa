"""It contains paired nuclear expression in the GSE220155 RPE, without exporting donors."""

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
MANIFESTO = ROOT / 'manifests/phase5_ext/lysosome_sources.csv'
LIMITE_BYTES = 250_000_000
REGIOES = ("macula", "peripheral")
METADADOS = ("barcode", "region", "new_cluster_number", "library")
MATRIZES = {
    f"GSM{6792819 + 2 * (donor - 1) + pos}_donor_{donor}_{region}_counts.csv.gz":
    (donor, region)
    for donor in range(1, 5)
    for pos, region in enumerate(REGIOES)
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
    nuclei: int
    library: int
    contagens: dict[str, int]
    deteccoes: dict[str, int]

    def cpm(self, gene):
        return 1_000_000 * self.contagens[gene] / self.library


def ler_matriz(file, donor, region):
    linhas = csv.reader(file, strict=True)
    cabecalho = next(linhas, [])
    if tuple(cabecalho[:len(METADADOS)]) != METADADOS:
        raise ValueError("Invalid header: expected matrix of nuclei × genes.")
    genes = tuple(cabecalho[len(METADADOS):])
    if len(genes) != len(set(genes)) or not set(GENES) <= set(genes):
        raise ValueError("Expected genes missing or duplicate columns.")
    positions = {gene: column for column, gene in enumerate(cabecalho) if gene in GENES}

    library = 0
    barcodes = set()
    contagens = dict.fromkeys(GENES, 0)
    deteccoes = dict.fromkeys(GENES, 0)
    for line in linhas:
        if len(line) != len(cabecalho) or not line[0] or line[0] in barcodes:
            raise ValueError("Invalid matrix dimensions or duplicate nucleus.")
        if line[1] != region or line[3] != f"donor_{donor}_{region}":
            raise ValueError("Region or library differs from the GEO metadata.")
        barcodes.add(line[0])
        valores = line[len(METADADOS):]
        if not all(value.isascii() and value.isdecimal() for value in valores):
            raise ValueError("RNA counts should be non-negative integers.")
        library += sum(map(int, valores))
        for gene, column in positions.items():
            count = int(line[column])
            contagens[gene] += count
            deteccoes[gene] += count > 0
    if library <= 0:
        raise ValueError("Library empty or no counts.")
    return genes, Amostra(len(barcodes), library, contagens, deteccoes)


def ler_tar(caminho):
    amostras = {}
    reference = None
    with tarfile.open(caminho, mode="r:") as tar:
        membros = tar.getmembers()
        encontrados = {
            membro.name for membro in membros if membro.name.endswith("_counts.csv.gz")
            and not membro.name.endswith("_geneactivity_counts.csv.gz")
        }
        if encontrados != set(MATRIZES):
            raise ValueError("The set of RNA matrices of the TAR is not expected.")
        for membro in membros:
            if membro.name not in MATRIZES:
                continue
            chave = MATRIZES[membro.name]
            if not membro.isfile() or chave in amostras:
                raise ValueError("Absent, irregular or duplicate matrix.")
            with tar.extractfile(membro) as comprimido:
                with gzip.open(comprimido, mode="rt", encoding="utf-8", newline="") as file:
                    genes, amostras[chave] = ler_matriz(file, *chave)
            if reference is None:
                reference = genes
            elif genes != reference:
                raise ValueError("Columns of divergent genes between matrices.")
    return amostras, len(reference)


def pares_elegiveis(amostras, minimum):
    donors = {donor for donor, _ in amostras}
    return [
        (amostras[donor, "macula"], amostras[donor, "peripheral"])
        for donor in sorted(donors)
        if all(
            (donor, region) in amostras and amostras[donor, region].nuclei >= minimum
            for region in REGIOES
        )
    ]


def contrast(pairs, gene, pseudocontagem):
    cpm = [(macula.cpm(gene), periferia.cpm(gene)) for macula, periferia in pairs]
    log_razoes = [
        math.log2((macula + pseudocontagem) / (periferia + pseudocontagem))
        for macula, periferia in cpm
    ]
    return {
        'pairs': len(pairs),
        'pairs_detection_bilateral': sum(a > 0 and b > 0 for a, b in cpm),
        'pairs_greater_macula': sum(a > b for a, b in cpm),
        'pairs_greater_periphery': sum(a < b for a, b in cpm),
        'pairs_equal': sum(a == b for a, b in cpm),
        'median_log2_macula_periphery': statistics.median(log_razoes),
    }


def classificar(contrastes):
    def deteccao(line):
        return line['pairs_detection_bilateral'] / line['pairs'] >= 0.75

    def direcao(line):
        value = line['median_log2_macula_periphery']
        if value >= 1 and line['pairs_greater_macula'] / line['pairs'] >= 0.75:
            return "macula"
        if value <= -1 and line['pairs_greater_periphery'] / line['pairs'] >= 0.75:
            return "periferia"
        return None

    primary = [line for line in contrastes if
                 (line['minimum_nuclei'], line['pseudocount_cpm']) == CENARIOS[0]]
    por_gene = {line["gene"]: line for line in primary}
    identity = sum(
        deteccao(line) for line in primary if line['role'] == "identidade_EPR"
    )
    controles_regionais = sum(
        line['median_log2_macula_periphery'] > 0
        for line in primary if line['role'] == "controle_macular_RNA"
    ) + sum(
        line['median_log2_macula_periphery'] < 0
        for line in primary if line['role'] == "controle_periferico_RNA"
    )

    idua = por_gene.get("IDUA")
    if idua is None or identity < 2:
        det = "indeterminada"
    elif deteccao(idua):
        det = "sustentada"
    else:
        det = "nao_sustentada"
    cenarios_idua = [line for line in contrastes if line["gene"] == "IDUA"]
    resultado_regional = "indeterminado"
    if det == "sustentada" and controles_regionais >= 3:
        signal = direcao(idua)
        if signal is None:
            resultado_regional = "nao_sustentado"
        elif len(cenarios_idua) == len(CENARIOS) and all(deteccao(l) for l in cenarios_idua):
            resultado_regional = (
                signal if all(direcao(l) == signal for l in cenarios_idua) else "nao_sustentado"
            )
    return {
        'markers_rpe_bilateral': identity,
        'controls_regional_na_direction_published': controles_regionais,
        'detection_bilateral_idua': det,
        'bias_regional_consistent_idua': resultado_regional,
    }


def analyze(amostras, numero_genes):
    contrastes = []
    regioes = []
    cobertura = []
    for minimum, pseudo in CENARIOS:
        pairs = pares_elegiveis(amostras, minimum)
        cobertura.append({'minimum_nuclei': minimum, 'pseudocount_cpm': pseudo, 'pairs': len(pairs)})
        if len(pairs) < 3:
            continue
        for gene, role in GENES.items():
            contrastes.append({
                'minimum_nuclei': minimum,
                'pseudocount_cpm': pseudo,
                "gene": gene,
                'role': role,
                **contrast(pairs, gene, pseudo),
            })
        if pseudo != 1.0:
            continue
        for column, region in enumerate(("macula", "periferia_temporal")):
            group = [par[column] for par in pairs]
            for gene, role in GENES.items():
                regioes.append({
                    'minimum_nuclei': minimum,
                    'region': region,
                    "gene": gene,
                    'role': role,
                    'donors': len(group),
                    'nuclei': sum(sample.nuclei for sample in group) if minimum == 20 else None,
                    'median_cpm': statistics.median(sample.cpm(gene) for sample in group),
                    'median_fraction_nuclei_detected': statistics.median(
                        sample.deteccoes[gene] / sample.nuclei for sample in group
                    ),
                })
    summary = {
        'series': "GSE220155",
        'matrices_rna': len(amostras),
        'genes_by_matrix': numero_genes,
        'nuclei_total': sum(sample.nuclei for sample in amostras.values()),
        **classificar(contrastes),
    }
    return {"contrastes": contrastes, "regioes": regioes, "cobertura": cobertura, 'summary': [summary]}


def sha256(caminho):
    with caminho.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def verify(caminho, source):
    if caminho.stat().st_size != int(source["bytes"]) or sha256(caminho) != source["sha256"]:
        raise ValueError("The GEO file does not match the version fixed in the manifest.")


def obter(cache, source):
    cache.mkdir(parents=True, exist_ok=True)
    alvo = cache / ARQUIVO
    if alvo.exists():
        verify(alvo, source)
        return
    arquivo_temporario = tempfile.NamedTemporaryFile(dir=cache, suffix=".tar.part", delete=False)
    temporario = Path(arquivo_temporario.name)
    try:
        with arquivo_temporario as file, urllib.request.urlopen(source["url"], timeout=45) as response:
            total = 0
            while bloco := response.read(1 << 20):
                total += len(bloco)
                if total > min(LIMITE_BYTES, int(source["bytes"])):
                    raise ValueError("Downloading exceeded the authorized size for the source.")
                file.write(bloco)
        verify(temporario, source)
        temporario.replace(alvo)
    finally:
        temporario.unlink(missing_ok=True)


def escrever(destination, results):
    destination.mkdir(parents=True, exist_ok=True)
    for name, linhas in results.items():
        caminho = destination / f"{name}.csv"
        if not linhas:
            caminho.unlink(missing_ok=True)
            continue
        with caminho.open("w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=list(linhas[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(
                {campo: f"{value:.8f}" if isinstance(value, float) else value
                 for campo, value in line.items()}
                for line in linhas
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=ROOT.parent / "scratch/liso")
    parser.add_argument("--saida", type=Path, default=ROOT / 'results/phase5_ext/lysosome')
    parser.add_argument("--fetch", "--obter", dest="obter", action="store_true", help="Lower the public tar if you're absent.")
    args = parser.parse_args()
    with MANIFESTO.open(encoding="utf-8", newline="") as file:
        source = next(line for line in csv.DictReader(file) if line['artifact'] == ARQUIVO)
    caminho = args.cache / ARQUIVO
    if args.obter:
        obter(args.cache, source)
    if not caminho.is_file():
        parser.error("TAR GEO ausente. Informe o cache ou use --obter.")
    verify(caminho, source)
    escrever(args.saida, analyze(*ler_tar(caminho)))


if __name__ == "__main__":
    main()
