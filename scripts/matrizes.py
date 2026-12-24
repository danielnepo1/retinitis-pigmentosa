"""Baixa as versões congeladas do CELLxGENE sem guardar dados individuais no Git."""
import hashlib
import shutil
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from ampliar import CACHE, BASE, rows, save

MATRIZES=BASE/'expressao-genica/matrizes.csv'


def obter(item):
    path=CACHE/item['arquivo']
    size=int(item['bytes'])
    if not path.exists() or path.stat().st_size!=size:
        tmp=path.with_suffix('.part')
        with urllib.request.urlopen(item['url'], timeout=180) as src,tmp.open('wb') as f:
            shutil.copyfileobj(src,f)
        if tmp.stat().st_size!=size:
            raise ValueError('Tamanho inesperado em '+item['arquivo'])
        tmp.replace(path)
    control=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(2**20),b''):
            control.update(chunk)
    if control.hexdigest()!=item.get('sha256',control.hexdigest()):
        raise ValueError('Conteúdo alterado em '+item['arquivo'])
    print(item['arquivo'],size,flush=True)
    return dict(item,sha256=control.hexdigest())


if __name__=='__main__':
    with ThreadPoolExecutor(3) as pool:
        save(MATRIZES,pool.map(obter,rows(MATRIZES)))
