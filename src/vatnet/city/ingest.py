"""Streaming CSV import. SQLite owns the ledger and indexes, never the browser."""
import csv, hashlib, json, lzma, re, sqlite3, unicodedata, io
from functools import lru_cache
from collections import Counter
from datetime import date
from contextlib import closing
from pathlib import Path
from ..core import ROOT, Guard, require, digest, sha, money

CITY=ROOT/'data'/'city'
PIN='ae4992c2fc2861693f157266bda2d56535254f650353fd4fbf78a82c19fe0e9d'
FIELDS={
 'invoice_id':'invoice_no|invoice_number|bill_id|id|so_hoa_don|ma_hoa_don|发票号码',
 'seller_id':'seller|issuer_id|supplier_id|vendor_id|from_id|ma_nguoi_ban|nguoi_ban|销售方编号',
 'buyer_id':'buyer|customer_id|recipient_id|purchaser_id|to_id|ma_nguoi_mua|nguoi_mua|购买方编号',
 'issue_date':'date|invoice_date|ngay_lap|ngay_hoa_don|开票日期',
 'net_amount':'net|before_tax|amount_excl_vat|amount|tien_truoc_thue|金额',
 'vat_amount':'vat|tax|tax_amount|tien_thue|thue_gtgt|税额',
 'gross_amount':'gross|total|total_amount|amount_incl_vat|tong_tien|价税合计',
 'currency':'ccy|currency_code|loai_tien|币种',
 'vat_rate':'rate|tax_rate|thue_suat|税率',
 'record_status':'status|trang_thai|状态'}
DETAIL={
 'item_code':'product_code|sku|ma_hang',
 'quantity':'units|qty|so_luong',
 'contract_unit_net':'contract_price|contract_unit_price|don_gia_hop_dong',
 'acknowledged_units':'received_qty|received_quantity|delivered_units|so_luong_da_nhan',
 'lot_ref':'batch_ref|batch_id|lot_id|ma_lo'}
BASE=tuple(FIELDS)
FIELDS.update(DETAIL)
NEEDED={'seller_id','buyer_id','issue_date','net_amount'}
ID=re.compile(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,63}\Z')
AMOUNT=re.compile(r'[0-9]{1,10}(?:\.[0-9]{1,2})?\Z')
RATE=re.compile(r'[0-9]{1,3}(?:\.[0-9]{1,4})?%?\Z')
MAX_ROWS=None
MAX_FIRMS=None
MAX_BYTES=None
REGISTRY_BYTES=None
def upload_limit(part):return MAX_BYTES if part=='invoices' else REGISTRY_BYTES
def file_hash(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024**2),b''): h.update(block)
    return h.hexdigest()
def manifest():
    b=(CITY/'manifest.json').read_bytes()
    require(sha(b)==PIN,'The bundled manifest has changed. Extract a clean copy.')
    return json.loads(b)
def normalize(s):
    s=unicodedata.normalize('NFKD',s).lower().replace('đ','d')
    return re.sub(r'[\s./-]+','_', ''.join(c for c in s.strip() if not unicodedata.combining(c)))
def stream(path):
    return lzma.open(path,'rt',encoding='utf-8-sig',newline='') if path.suffix=='.xz' else path.open('r',encoding='utf-8-sig',newline='')
def header(path):
    with stream(path) as f:
        first=f.readline(8193)
    require(0<len(first)<=8192 and '\0' not in first,'The header must be a single UTF-8 row under 8 KiB.')
    sep=max([',',';','\t','|'],key=first.count)
    names=next(csv.reader([first],delimiter=sep,strict=True))
    keys=[normalize(k) for k in names]
    require(1<=len(keys)<=64 and all(keys) and len(set(keys))==len(keys) and all(len(k)<=100 for k in names),
            'Use 1–64 distinct, nonempty column names, up to 100 characters each.')
    mapping={}
    for field,options in FIELDS.items():
        for alt in [field]+options.split('|'):
            if alt in keys:
                mapping[field]=keys.index(alt);break
    return dict(names=names,delimiter=sep,mapping=mapping,fields=list(FIELDS),required=sorted(NEEDED))
def lines(f):
    while True:
        line=f.readline(262145)
        if not line:break
        require(len(line)<=262144 and '\x00' not in line,'A row is too long or contains a null byte.')
        yield line
def rows(f,info):
    it=csv.reader(lines(f),delimiter=info['delimiter'],strict=True)
    require(next(it,None)==info['names'],'The CSV header changed. Select the file again.')
    for i,row in enumerate(it,1):
        if MAX_ROWS is not None and i>MAX_ROWS:raise Guard(f'This copy accepts up to {MAX_ROWS:,} invoice rows.')
        if len(row)!=len(info['names']):raise Guard(f'CSV field count mismatch at data row {i:,}. Check delimiters and quoting.')
        yield i,row
def registry(path):
    if path is None:return {},{}
    info=header(path); keys=[normalize(k) for k in info['names']]
    require('company_id' in keys,'The optional registry needs a company_id column.')
    k=keys.index('company_id');sector=keys.index('sector_code') if 'sector_code' in keys else None
    codes={};sectors={}
    with stream(path) as f:
        for i,row in rows(f,info):
            code=row[k].strip()
            require(ID.fullmatch(code) and code not in codes,f'Invalid or duplicate registry code at row {i:,}.')
            if MAX_FIRMS is not None and i>MAX_FIRMS:raise Guard(f'This copy accepts up to {MAX_FIRMS:,} firms.')
            codes[code]=i
            if sector is not None and row[sector].strip():
                token=row[sector].strip()
                require(ID.fullmatch(token),f'Use a short sector code at registry row {i:,}.')
                sectors[code]=token
    require(codes,'The company registry is empty.')
    return codes,sectors

@lru_cache(maxsize=20000)
def amount(raw):
    if not AMOUNT.fullmatch(raw):return None
    whole,_,c=raw.partition('.')
    return int(whole)*100+int((c+'00')[:2])

@lru_cache(maxsize=1024)
def rate(raw):
    if not RATE.fullmatch(raw):return None
    main,_,frac=raw.rstrip('%').partition('.')
    units=int(main)*10000+int((frac+'0000')[:4])
    if raw.endswith('%') or units>10000:
        if units%100:return None
        units//=100
    return units if units<=10000 else None

@lru_cache(maxsize=20000)
def as_day(raw,fmt):
    try:
        if fmt=='DMY':
            d,m,y=raw.split('/')
            raw=f'{int(y):04d}-{int(m):02d}-{int(d):02d}'
        dt=date.fromisoformat(raw)
        return raw if dt.isoformat()==raw and 1900<=dt.year<=2100 else None
    except (ValueError,TypeError,OverflowError):return None

def connect(path,create=False):
    if create:db=sqlite3.connect(path.resolve().as_uri()+'?mode=rwc',uri=True)
    else:db=sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True)
    db.execute('pragma trusted_schema=off')
    db.execute('pragma cache_size=-49152')
    db.execute('pragma temp_store=FILE')
    if create:
        db.execute('pragma journal_mode=off')
        db.execute('pragma synchronous=off')
    return db
def quiet(*args):pass
def ingest(path,invoice_file,company_file=None,mapping=None,fmt='ISO',currency='CNY',progress=quiet,metro=False,demo=False):
    require(not path.exists(),'Choose a fresh database destination.')
    progress('Verifying input files',1)
    man=manifest() if metro else {}
    invhash=file_hash(invoice_file); reghash=file_hash(company_file) if company_file else None
    if demo:
        require(invhash=='e91e10b6659f5d643058fbe0f45c446676948181e4516ac24de0035dc08331e9' and
                reghash=='b23fcea2346354dffe0b8bd0638a1f7095e68d0662674472f0fa579f69380908',
                'The guided demo files have changed. Extract a clean copy.')
    if metro:require(invhash==man['xz_sha256'] and reghash==man['registry_sha256'],'Metro data failed SHA-256 verification.')
    info=header(invoice_file)
    mp=info['mapping'] if mapping is None else mapping
    require(isinstance(mp,dict) and NEEDED<=mp.keys()<=FIELDS.keys() and
            all(type(i) is int and 0<=i<len(info['names']) for i in mp.values()) and
            len(set(mp.values()))==len(mp),'Map the four required columns and use each source column only once.')
    require(fmt in ('ISO','DMY') and isinstance(currency,str) and re.fullmatch('[A-Z]{3}',currency),
            'Choose a supported date format and a three-letter currency code.')
    firms,sectors=registry(company_file)
    indices=[mp.get(k,-1) for k in BASE]
    di=[mp.get(k,-1) for k in DETAIL]
    extra=bool(set(DETAIL)&mp.keys())
    missing=Counter()
    def valid_or_none(x,k,parser):
        if not x:return None
        val=parser(x)
        if val is None:missing[k]+=1
        return val
    def units(x):
        return int(x) if x.isascii() and x.isdigit() and len(x)<=7 and int(x)<=1000000 else None
    def code(x):return x if ID.fullmatch(x) else None
    org=[]
    if company_file:
        hi=header(company_file)
        keys=[normalize(x) for x in hi['names']]
        def col(k):return keys.index(k) if k in keys else -1
        c1,c2,c3,c4=map(col,['company_id','registered_on','premises_ref','province_code' if 'province_code' in keys else 'district_code'])
        with stream(company_file) as file:
            for _,rec in rows(file,hi):
                rec.append('')
                c=rec[c1].strip()
                org.append((firms[c],valid_or_none(rec[c2].strip(),'registered_on',lambda x:as_day(x,'ISO')),
                            valid_or_none(rec[c3].strip(),'premises_ref',code),valid_or_none(rec[c4].strip(),'area',code)))
    why=Counter();net=vat=gross=warn=accepted=n=0;first='9999-12-31';last='0000-00-00'
    errors='';checked=0
    progress('Validating invoices',4)
    with closing(connect(path,True)) as db:
        db.executescript("""
        CREATE TABLE firms(k INTEGER PRIMARY KEY,code TEXT UNIQUE NOT NULL,sector TEXT NOT NULL);
        CREATE TABLE ledger(seq INTEGER PRIMARY KEY,ident TEXT UNIQUE,s INTEGER,b INTEGER,dt TEXT,net INTEGER,vat INTEGER,gross INTEGER,rate INTEGER,delta INTEGER,reason TEXT);
        CREATE TABLE detail(seq INTEGER PRIMARY KEY,item TEXT,q INTEGER,unit INTEGER,ack INTEGER,lot TEXT,tag INTEGER);
        CREATE TABLE profile(k INTEGER PRIMARY KEY,registered TEXT,site TEXT,area TEXT);
        CREATE TABLE meta(payload TEXT);
        """)
        insert='insert into ledger values(?,?,?,?,?,?,?,?,?,?,?)'
        db.executemany('insert into profile values(?,?,?,?)',org)
        batch=[];extras=[]
        def flush():
            db.executemany(insert,batch)
            if extras:db.executemany('insert into detail values(?,?,?,?,?,?,?)',extras)
            batch.clear();extras.clear()
        total_bytes=invoice_file.stat().st_size
        try:
            with stream(invoice_file) as f:
                for n,row in rows(f,info):
                    row.append('')
                    rid,s,b,dt,v,t,u,ccy,rt,st=(row[k].strip() for k in indices)
                    if 'invoice_id' not in mp:rid=f'ROW-{n:07d}'
                    fail=''
                    if not ID.fullmatch(rid):fail='INVALID_ID';rid=None
                    elif not ID.fullmatch(s) or not ID.fullmatch(b):fail='INVALID_PARTY'
                    elif s==b:fail='SELF_INVOICE'
                    elif company_file and (s not in firms or b not in firms):fail='UNKNOWN_PARTY'
                    elif 'record_status' in mp and st.upper()!='ACTIVE':fail='STATUS_EXCLUDED'
                    elif 'currency' in mp and ccy.upper()!=currency:fail='OTHER_CURRENCY'
                    datekey=as_day(dt,fmt)
                    a=amount(v);x=amount(t) if 'vat_amount' in mp else None
                    y=amount(u) if 'gross_amount' in mp else None
                    z=rate(rt) if 'vat_rate' in mp else None
                    if not fail:
                        if datekey is None:fail='INVALID_DATE'
                        elif a is None or ('vat_amount' in mp and x is None) or ('gross_amount' in mp and y is None):fail='INVALID_AMOUNT'
                        elif 'vat_rate' in mp and z is None:fail='INVALID_RATE'
                        elif x is not None and z is not None and (a*z+5000)//10000!=x:fail='VAT_MISMATCH'
                    residual=None
                    if not fail and x is not None and y is not None:
                        residual=y-a-x
                        if abs(residual)>1:fail='GROSS_MISMATCH'
                    if fail:
                        why[fail]+=1;batch.append((n,rid,None,None,None,None,None,None,None,None,fail))
                    else:
                        if not company_file:
                            if s not in firms:firms[s]=len(firms)+1
                            if b not in firms:firms[b]=len(firms)+1
                            if MAX_FIRMS is not None and len(firms)>MAX_FIRMS:raise Guard(f'This copy accepts up to {MAX_FIRMS:,} distinct firms.')
                        batch.append((n,rid,firms[s],firms[b],datekey,a,x,y,z,residual,None))
                        if extra:
                            it,qty,up,ack,lot=(row[k].strip() for k in di)
                            it=valid_or_none(it,'item_code',code)
                            qty=valid_or_none(qty,'quantity',units)
                            up=valid_or_none(up,'contract_unit_net',amount)
                            ack=valid_or_none(ack,'acknowledged_units',units)
                            lot=valid_or_none(lot,'lot_ref',code)
                            base=up*qty if up and qty else 0
                            tag=(1 if base and abs(a-base)*4>=base else 0)+(2 if qty and ack!=None and ack*2<=qty else 0)
                            extras.append((n,it,qty,up,ack,lot,tag))
                        net+=a;vat+=x or 0;gross+=y or 0;accepted+=1
                        warn+=int(bool(residual));checked+=int(residual is not None)
                        first=min(first,datekey);last=max(last,datekey)
                    if len(batch)==10000:
                        flush()
                        if metro: fraction=n/man['input_rows']
                        else:fraction=f.buffer.tell()/max(1,total_bytes)
                        progress(f'Validated {n:,} input rows',int(4+43*min(1,fraction)))
                if batch:flush()
        except sqlite3.IntegrityError:
            raise Guard(f'Duplicate invoice ID in the batch ending at row {n:,}. Use unique IDs across the full file.') from None
        require(n and n==accepted+sum(why.values()),'No invoice rows were found.')
        require(accepted>0,'No row passed validation. Check the map, date format and currency. '+', '.join(f'{k} ({v})' for k,v in why.most_common(4)))
        db.executemany('insert into firms values(?,?,?)',((i,code,sectors.get(code,'UNSPECIFIED')) for code,i in firms.items()))
        if metro:
            for k,v in [('input_rows',n),('companies',len(firms)),('net_cents',net),('accepted',accepted),('warnings',warn),('gross_cents',gross),('vat_cents',vat)]:
                require(man[k]==v,'City fixture reconciliation failed.')
        progress('Indexing directed pairs',48)
        db.execute('create index sellers on ledger(s,b) where reason is null')
        progress('Indexing buyers',56)
        db.execute('create index buyers on ledger(b) where reason is null')
        progress('Indexing exceptions and issue dates',61)
        db.executescript("""
        create index dates on ledger(dt) where reason is null;
        create index flags on ledger(seq) where delta!=0 and reason is null;
        create index excluded on ledger(seq) where reason is not null;
        """)
        if extra:
            progress('Indexing supporting records',64)
            db.executescript("""
              create index tagged on detail(seq) where tag>0;
              create index lots on detail(lot,item,q) where lot is not null and item is not null and q>0;
            """)
        spec=dict(invoice_sha256=invhash,registry_sha256=reghash,mapping=mp,date_format=fmt,currency=currency)
        meta=dict(unusable_fields=dict(missing),registered_count=sum(1 for _,reg,_,_ in org if reg),kind='Metro 2026' if metro else 'Guided demo' if demo else 'Imported CSV',companies=len(firms),count=n,accepted=accepted,
            reasons=dict(why),excluded=n-accepted,warnings=warn,checked=checked,net=money(net),
            first=first,last=last,registry=bool(company_file),identity=digest(spec),**spec)
        db.execute('insert into meta values(?)',(json.dumps(meta),)); db.commit()
    progress('Ledger ready',66)
    return meta

