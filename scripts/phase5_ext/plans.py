"""It checks the public package of protocols and the sections that support the audit."""
from pathlib import Path
import argparse
import csv
import hashlib
import subprocess
import zipfile

from scripts.phase5_ext.rho import M, CACHE, source

URL = 'https://data.mendeley.com/public-api/zip/963bbxfx9s/download/1'
DIGEST = '968c9b2787e977e333d2e77fcf356192d54a9ac0934df5cec61cea98bb18bee4'
PHRASES = {
    'original': ['an increase by one of blue', 'at least 3.0 db', '10 % or more increase'],
    'final': ['a decrease by any one of blue', 'more than 3.0 db', '10 % or more increase',
              'two or more of the three tests', 'untreated eye showed worsening', 'graft area sensitivity'],
    'emendas': ['version 2.2 → 2.3', 'correction of error', 'fst test.'],
    'sap2': ['2022/09/06','microperimetry','no confidence interval calculations',
             'visual field improvement', 'increase in retinal thickness'],
    'sap1': ['2020/06/15','microperimetry', 'full-field stimulus threshold']
}


def main(fetch=False):
    path = CACHE/'hirami.zip'
    if fetch:
        source(path,URL,DIGEST)
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Different package from Mendeley v1")
    with (M/'plans.csv').open(encoding='utf8') as f:
        documents = list(csv.DictReader(f))
    with zipfile.ZipFile(path) as z:
        assert {r['type'] for r in documents} == set(PHRASES)
        for doc in documents:
            member, = [k for k in z.namelist() if k.split('/')[-1] == doc['file']]
            data = z.read(member)
            if hashlib.sha256(data).hexdigest()!=doc['sha256']:
                raise ValueError(member)
            text = subprocess.check_output(['pdftotext','-layout','-','-'],input=data).decode('utf8')
            normalized = ' '.join(text.lower().split())
            for phrase in PHRASES[doc['type']]:
                if phrase not in normalized:
                    raise ValueError((member,phrase))
            print(doc['type'], doc['version'], 'OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--obter',action='store_true')
    main(parser.parse_args().obter)
