"""Partial identification with aggregated margins. It does not generate records of participants."""
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parents[2]


def bounds(n, fst, tested, improved):
    if not (0 < fst < n and 0 <= improved <= tested <= n):
        raise ValueError("Incompatible name-calling agents")
    for unknown in range(n-tested+1):
        both_outcomes = improved+unknown
        low, high = max(0, fst+both_outcomes-n), min(fst,both_outcomes)

        def difference(overlap):
            return overlap/fst-(both_outcomes-overlap)/(n-fst)

        yield dict(improvements_hypothetical_between_no_evaluated=unknown,
                   total_tasks=both_outcomes,both_min=low,both_max=high,
                   difference_min_pp=round(100*difference(low),4),
                   difference_max_pp=round(100*difference(high),4))


def run():
    with (ROOT/'manifests/phase5_ext/pioneer.csv').open(encoding='utf8') as f:
        source, = csv.DictReader(f)
    n, fst, tested, improved = [int(source[k]) for k in
                                ('n','fst_cutoff','evaluated_tasks','improvement_tasks')]
    assert source['program']=='NCT03326336' and fst<=int(source['fst_improved'])<=n
    rows = list(bounds(n, fst, tested, improved))
    out = ROOT/'results/phase5_ext/clinical/limits.csv'
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open('w',encoding='utf8',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print('PIONEER · logical overlapping scenarios',[(r['both_min'],r['both_max']) for r in rows])


if __name__ == '__main__':
    run()
