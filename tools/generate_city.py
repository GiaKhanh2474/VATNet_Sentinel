"""Generate the competition city fixture without external data or network access."""
from datetime import date,timedelta
from pathlib import Path
from random import Random
import lzma,hashlib,json,sys,os

SEED=20261216
SECTORS=['MANUFACTURING','RETAIL','SERVICES','LOGISTICS','WHOLESALE','OTHER']
def cents(n):
    return f'{n//100}.{n%100:02}'
def build(folder):
    folder.mkdir(exist_ok=False,parents=True)
    rng=Random(SEED)
    dates=[(date(2026,1,1)+timedelta(i)).isoformat() for i in range(365)]
    names=[f'FIRM-{i+1:05}' for i in range(20000)]
    keys=list(range(20000));rng.shuffle(keys)
    registry=folder/'companies.csv'
    registry.write_bytes(('company_id,sector_code\n'+''.join(f'{name},{rng.choice(SECTORS)}\n' for name in names)).encode())
    prices=[rng.randrange(1270,2400000) for _ in range(2400)]
    invoice=folder/'invoices.csv.xz'
    rows=accepted=net=warn=vat=gross=0
    h=hashlib.sha256()
    def send(blob):
        h.update(blob);out.write(blob)
    with invoice.open('xb') as sink, lzma.open(sink,mode='wb',preset=3) as out:
        send(b'invoice_id,seller_id,buyer_id,issue_date,net_amount,vat_amount,gross_amount,currency,vat_rate,record_status\n')
        for ix,sid in enumerate(keys):
            seller=names[sid]
            inside=ix//100*100
            offsets=[1,2,3]+rng.sample(range(4,100),6)
            buyers=[names[keys[inside+(ix+offset)%100]] for offset in offsets]
            outside=(ix//100+rng.randint(1,199))%200*100
            buyers.append(names[keys[outside+rng.randrange(100)]])
            # Neighbour pairs have complementary volumes. Total remains exactly 3,000,000.
            if ix%2==0: half=rng.randrange(65,236)
            count=half if ix%2==0 else 300-half
            basket=[rng.choice(prices) for _ in range(24)]
            rate=rng.choice((0,5,10,10,13,13))
            tokens=[]
            for j in range(count):
                rows+=1
                buyer=buyers[j%10 if j<10 else rng.randrange(10)]
                day=dates[rng.randrange(365)]
                amount=rng.choice(basket)*rng.choice((1,1,1,2,2,3,4,6,8,12))
                tax=(rate*amount+50)//100
                delta=0; status='ACTIVE'
                if rows%10007==0:status='VOID'
                elif rows%23497==0:delta=2
                elif rows%97531==0:delta=1 if (rows//97531)%2 else -1
                total=amount+tax+delta
                if status=='ACTIVE' and abs(delta)<=1:
                    accepted+=1; net+=amount;vat+=tax;gross+=total;warn+=int(delta!=0)
                tokens.append(f'INV-{rows:07},{seller},{buyer},{day},{cents(amount)},{cents(tax)},{cents(total)},CNY,{rate/100:.4f},{status}\n')
            send(''.join(tokens).encode())
    def digest(p):
        d=hashlib.sha256()
        with p.open('rb') as f:
            for part in iter(lambda:f.read(1048576),b''):d.update(part)
        return d.hexdigest()
    metadata=dict(name='Metro 2026',synthetic=True,seed=SEED,companies=20000,input_rows=rows,accepted=accepted,
        excluded=rows-accepted,warnings=warn,net_cents=net,vat_cents=vat,gross_cents=gross,registry_sha256=digest(registry),
        csv_sha256=h.hexdigest(),xz_sha256=digest(invoice),compression='xz',currency='CNY')
    (folder/'manifest.json').write_text(json.dumps(metadata,indent=2)+'\n',encoding='utf8')
    print(json.dumps(metadata,indent=2))
if __name__=='__main__':
    if len(sys.argv)!=2:sys.exit('Provide a new output folder.')
    build(Path(sys.argv[1]))
