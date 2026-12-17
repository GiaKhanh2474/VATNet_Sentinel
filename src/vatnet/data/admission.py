"""Read only the two immutable lab fixtures. No request controls a file path."""
from ..core import ROOT, require, digest, sha, Guard
import json

MANIFESTS={
    'mixed':'660a165b2c55233689c449f413180b41b831058dfdd87f058af7e371da75991c',
    'clean':'a0ba857722b3df062747a9b7b2745c25829bafb4f3ecb104b58385b18df41e10'
}
FAIL="The packaged dataset failed its identity check. Extract a fresh copy of the ZIP."

def read_fixture(key, base=ROOT/'data'):
    require(isinstance(key,str) and key in MANIFESTS, "Only packaged synthetic datasets are available.")
    try:
        directory=base/key
        raw=(directory/'fixture_manifest.json').read_bytes()
        require(sha(raw)==MANIFESTS[key],FAIL)
        manifest=json.loads(raw)
        identity={k:manifest[k] for k in ('fixture_id','fixture_version','schema_version','files','observation_period')}
        require(manifest['synthetic_only'] is True and digest(identity)==manifest['dataset_hash'],FAIL)
        blobs=[]
        for name in ('companies.csv','invoices.csv'):
            data=(directory/name).read_bytes()
            require(sha(data)==manifest['files'][name]['sha256'],FAIL)
            blobs.append(data)
        return manifest,*blobs
    except OSError:
        raise Guard(FAIL) from None
