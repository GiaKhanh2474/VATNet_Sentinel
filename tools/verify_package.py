"""Verify all shipped content against the included file manifest."""
from pathlib import Path
from hashlib import sha256
import sys
root=Path(__file__).resolve().parents[1]
def verify():
    manifest=root/'SHA256SUMS.txt'
    count=0
    for row in manifest.read_text(encoding='utf8').splitlines():
        expected,name=row.split('  ',1)
        p=(root/name).resolve()
        if root not in p.parents or not p.is_file() or sha256(p.read_bytes()).hexdigest()!=expected:
            raise ValueError('Changed or missing file: '+name)
        count+=1
    if count==0:raise ValueError("No files in the integrity manifest.")
    return count
if __name__=='__main__':
    try:print('OK -',verify(),'listed files match the SHA-256 manifest.')
    except (ValueError,OSError) as exc:sys.exit('Check failed. '+str(exc))
