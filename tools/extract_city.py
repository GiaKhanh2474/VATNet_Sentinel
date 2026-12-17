"""Stream the synthetic invoice CSV to a new file for inspection or import."""
import argparse,hashlib,lzma,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.vatnet.city.ingest import CITY,manifest,file_hash

def extract(target):
    src=CITY/'invoices.csv.xz'
    expected=manifest()
    if file_hash(src)!=expected['xz_sha256']:raise ValueError('Damaged Metro archive.')
    h=hashlib.sha256()
    with target.open('xb') as out:
        try:
            with lzma.open(src,'rb') as f:
                for b in iter(lambda:f.read(1024**2),b''):
                    h.update(b)
                    out.write(b)
            if h.hexdigest()!=expected['csv_sha256']:raise ValueError('CSV checksum mismatch.')
        except BaseException:
            out.close()
            target.unlink(missing_ok=True)
            raise
    return target

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path,nargs='?',default=Path('metro_invoices.csv'))
    try:print('Verified CSV:',extract(parser.parse_args().output).resolve())
    except (OSError,ValueError,lzma.LZMAError) as e:parser.error(str(e))

