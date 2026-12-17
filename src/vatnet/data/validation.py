"""Full-file validation precedes the inclusive window filter. Never impute a token."""
import csv
import io
import re
from datetime import date
from .admission import read_fixture
from ..core import require, Guard

PARTY=r'FIRM-[A-Z0-9]+(?:-[A-Z0-9]+)*'
RECORD=r'INV-[A-Z0-9]+(?:-[A-Z0-9]+)*'
SECTORS=set('MANUFACTURING WHOLESALE RETAIL SERVICES LOGISTICS OTHER'.split())
RATES={'0.0000':0,'0.0500':5,'0.1000':10}
COMPANY='company_id,sector_code'
HEADER='invoice_id,seller_id,buyer_id,issue_date,net_amount,vat_amount,gross_amount,currency,vat_rate,record_status'
def rows(data, header):
    require(data.endswith(b'\n') and b'\r' not in data and not data.startswith(b'\xef\xbb\xbf'),"Invalid CSV encoding or line endings.")
    try:
        reader=csv.reader(io.StringIO(data.decode("utf-8")),strict=True)
        fields=header.split(',')
        require(next(reader,None)==fields,"Unexpected columns. Restore the packaged files.")
        for row in reader:
            require(len(row)==len(fields) and all(re.fullmatch(r'[A-Za-z0-9_.-]{0,64}',v) for v in row),
                    "Invalid structure or unsafe token in the fixture.")
            yield row
    except (csv.Error,UnicodeError):
        raise Guard("Unable to parse the packaged CSV.") from None

def cents(s):
    if re.fullmatch(r'(?:0|[1-9][0-9]{0,15})\.[0-9]{2}',s):
        return int(s.replace('.',''))

def validate_bytes(manifest, companies, invoices):
    reg={}
    for key, sector in rows(companies,COMPANY):
        require(re.fullmatch(PARTY,key) and key not in reg and sector in SECTORS,"Invalid or duplicate registry entry.")
        reg[key]=sector
    require(len(reg)==manifest['files']['companies.csv']['rows'],"The registry count does not reconcile.")
    accepted=[]; rejected=[]; warnings=[]; seen=set(); n=0
    for n,row in enumerate(rows(invoices,HEADER),1):
        rid,s,b,dt,net,vat,gross,curr,rate,status=row
        errors=set()
        if '' in row: errors.add('REQUIRED_MISSING')
        if len(rid)<5 or not re.fullmatch(RECORD,rid):
            errors.add('INVOICE_ID_INVALID'); rid=None
        else:
            require(rid not in seen,"Duplicate invoice ID. No analysis was published.")
            seen.add(rid)
        if status in ('VOID','CORRECTED','CREDIT_NOTE'): errors.add('STATUS_EXCLUDED')
        elif status!='ACTIVE': errors.add('STATUS_INVALID')
        for party in [s,b]:
            if not re.fullmatch(PARTY,party): errors.add('PARTY_INVALID')
            elif party not in reg: errors.add('PARTY_NOT_FOUND')
        if s and s==b: errors.add('SELF_INVOICE_EXCLUDED')
        try:
            if date.fromisoformat(dt).isoformat()!=dt: raise ValueError
            if not "2026-01-01"<=dt<="2026-12-31": errors.add('DATE_OUT_OF_PERIOD')
        except ValueError: errors.add('DATE_INVALID')
        if curr!='CNY': errors.add('CURRENCY_INVALID')
        if rate not in RATES: errors.add('VAT_RATE_INVALID')
        m,t,g=map(cents,(net,vat,gross))
        if None in (m,t,g): errors.add('AMOUNT_INVALID')
        else:
            if rate in RATES and (m*RATES[rate]+50)//100!=t: errors.add('VAT_MISMATCH')
            delta=g-m-t
            if abs(delta)>1: errors.add('GROSS_MISMATCH')
        if errors:
            rejected.append(dict(id=rid,row=n,reasons=sorted(errors)))
        else:
            accepted.append(dict(id=rid,row=n,s=s,b=b,date=dt,net=m,vat=t,gross=g,rate=RATES[rate],delta=delta))
            if delta: warnings.append(rid)
    require(n==manifest['files']['invoices.csv']['rows']==len(rejected)+len(accepted),"Row counts do not reconcile.")
    return dict(manifest=manifest,registry=reg,total=n,records=accepted,rejected=rejected,warnings=warnings)

def validate_dataset(key):
    return validate_bytes(*read_fixture(key))
