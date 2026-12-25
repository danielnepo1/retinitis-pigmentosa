"""Regenerate the RNA and metabolism figures from tracked summary tables offline."""
import csv
from scripts.phase4 import rna
from scripts.phase5 import metab
from scripts.phase5_ext import energy


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            for key, value in row.items():
                try:
                    row[key] = float(value)
                except ValueError:
                    pass
            yield row


def main():
    rna.figures(list(rows(rna.OUT / 'contrasts_sc.csv')))
    metab.figure(*(list(rows(metab.OUT / file)) for file in (
        'lactate_chart.csv', 'atp_predictions.csv', 'feng_ratios.csv')))
    energy.figure(*(list(rows(energy.OUT / file)) for file in ('ratios.csv', 'markers.csv')))


if __name__ == "__main__":
    main()
