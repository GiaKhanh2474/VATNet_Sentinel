#!/usr/bin/env python3
"""VATNet Sentinel | Handoff item 17 | Offline development/demo fixture generator.

Implements Synthetic_Data_Specification.md (1.0.0-proposed), sections 2–6.
Python 3.10+; exact interpreter version recorded; no third-party dependencies.
Example: python 03_data/generate_fixtures.py --seed 20261216 --version 1.0.0-proposed
    --fixture-id fixture-demo-v1 --fixture-version v1 --profile mixed
    --output-dir build/fixtures/fixture-demo-v1
Use a new directory for every run. Not an admission validator or held-out runner.
No actual records, legal classifications, private evaluation parameters or labels.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import random
import re
import shutil
import sys
import tempfile
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP, localcontext
from collections import Counter

VERSION = '1.0.0-proposed'
DEFAULT_SEED = 20261216
START, END = date(2026, 1, 1), date(2026, 12, 31)
N, M = 200, 2000
SECTORS = ('MANUFACTURING', 'WHOLESALE', 'RETAIL', 'SERVICES', 'LOGISTICS', 'OTHER')
RATES = ('0.0000', '0.0500', '0.1000')
COMPANY_FIELDS = ('company_id', 'sector_code')
INVOICE_FIELDS = ('invoice_id', 'seller_id', 'buyer_id', 'issue_date', 'net_amount',
                  'vat_amount', 'gross_amount', 'currency', 'vat_rate', 'record_status')
STREAMS = ('registry-sectors', 'registry-permutation', 'dense-pairs', 'background-pairs',
           'contrast-pairs', 'dates', 'net-cents', 'rates', 'overlay-selection')
CENT = Decimal('0.01')
ID_PATTERN = re.compile(r'[a-z0-9][a-z0-9-]{0,63}\Z')
NS_PATTERN = re.compile(r'[A-Z0-9]{1,20}\Z')


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical(obj: object) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=False,
                      allow_nan=False).encode('utf-8')


def csv_bytes(fields: tuple, rows: list[dict]) -> bytes:
    out = io.StringIO(newline='')
    writer = csv.DictWriter(out, fieldnames=fields, lineterminator='\n', extrasaction='raise')
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode('utf-8')


def money(value: Decimal) -> str:
    return f'{value:.2f}'


def configuration(seed: int, version: str, profile: str, fixture_id: str,
                  fixture_version: str, namespace: str) -> dict:
    if type(seed) is not int or not 0 <= seed < 2**64:
        raise ValueError('Seed must be an unsigned 64-bit integer.')
    if version != VERSION:
        raise ValueError(f'Unsupported generator version; expected {VERSION}.')
    if profile not in ('clean', 'mixed'):
        raise ValueError('Only clean and mixed development profiles are supported.')
    if not ID_PATTERN.fullmatch(fixture_id) or not ID_PATTERN.fullmatch(fixture_version):
        raise ValueError('Invalid fixture identity or version.')
    if not NS_PATTERN.fullmatch(namespace):
        raise ValueError('Namespace must contain 1–20 uppercase ASCII letters/digits.')
    reserved = {'fixture-demo-v1': 'mixed', 'fixture-demo-clean-v1': 'clean'}
    if fixture_id in reserved and (profile != reserved[fixture_id] or seed != DEFAULT_SEED
                                  or namespace != 'DEMO' or fixture_version != 'v1'):
        raise ValueError('Reserved demo identity requires its documented profile, seed, namespace and v1.')
    return {'seed': seed, 'generator_version': version, 'schema_version': VERSION,
            'fixture_id': fixture_id, 'fixture_version': fixture_version, 'profile': profile,
            'namespace': namespace, 'company_count': N, 'invoice_count': M,
            'period': {'start': START.isoformat(), 'end': END.isoformat()},
            'sectors': list(SECTORS), 'rates': list(RATES), 'currency': 'CNY',
            'net_cents_inclusive': [10000, 5000000], 'rounding': 'ROUND_HALF_UP',
            'gross_tolerance': '0.01', 'decimal_precision': 40,
            'streams': list(STREAMS), 'allocation': [240, 60, 1700],
            'control_sizes': [20, 10], 'overlay_revision': 'mixed-21-v1' if profile == 'mixed' else 'none',
            'wire_format': 'UTF-8,no BOM,comma,LF,terminal LF'}


def generate(config: dict) -> tuple[list[dict], list[dict]]:
    seed, version, ns = config['seed'], config['generator_version'], config['namespace']
    rng = {name: random.Random(int.from_bytes(hashlib.sha256(
        f'vatnet|{version}|{seed}|{name}'.encode('utf-8')).digest(), 'big')) for name in STREAMS}
    ids = [f'FIRM-{ns}-{i:04d}' for i in range(1, N + 1)]
    companies = [dict(company_id=i, sector_code=SECTORS[rng['registry-sectors'].randrange(len(SECTORS))]) for i in ids]
    perm = ids.copy()
    rng['registry-permutation'].shuffle(perm)

    def distinct_pairs(members: list[str], n: int, stream: str) -> list[tuple[str, str]]:
        pairs = sorted((a, b) for a in members for b in members if a != b)
        return rng[stream].sample(pairs, n)

    pairs = distinct_pairs(perm[:20], 240, 'dense-pairs')
    pairs.extend(distinct_pairs(perm[20:30], 60, 'contrast-pairs'))
    for _ in range(1700):
        a = rng['background-pairs'].randrange(N)
        b = rng['background-pairs'].randrange(N-1)
        pairs.append((ids[a], ids[b + (b >= a)]))
    invoices = []
    with localcontext() as ctx:
        ctx.prec = 40
        for i, (seller, buyer) in enumerate(pairs, 1):
            day = START + timedelta(days=rng['dates'].randrange((END-START).days+1))
            net = Decimal(rng['net-cents'].randrange(10000, 5000001)).scaleb(-2)
            rate = RATES[rng['rates'].randrange(len(RATES))]
            vat = (net * Decimal(rate)).quantize(CENT, rounding=ROUND_HALF_UP)
            invoices.append(dict(invoice_id=f'INV-{ns}-{i:06d}', seller_id=seller,
                                 buyer_id=buyer, issue_date=day.isoformat(), net_amount=money(net),
                                 vat_amount=money(vat), gross_amount=money(net+vat), currency='CNY',
                                 vat_rate=rate, record_status='ACTIVE'))
        if config['profile'] == 'mixed':
            by_id = {r['invoice_id']: r for r in invoices[300:]}
            selected = rng['overlay-selection'].sample(sorted(by_id), 21)
            for pos, inv_id in enumerate(selected):
                row = by_id[inv_id]
                if pos < 4: row['record_status'] = 'VOID'
                elif pos < 6: row['record_status'] = 'CORRECTED'
                elif pos < 8: row['record_status'] = 'CREDIT_NOTE'
                elif pos < 12: row['issue_date'] = ''
                elif pos < 14: row['buyer_id'] = ''
                elif pos < 16: row['issue_date'] = '2025-12-31'
                elif pos < 18: row['gross_amount'] = money(Decimal(row['gross_amount']) + Decimal('0.02'))
                elif pos == 18: row['buyer_id'] = row['seller_id']
                elif pos == 19: row['buyer_id'] = f'FIRM-{ns}-9999'
                else: row['gross_amount'] = money(Decimal(row['gross_amount']) + CENT)
    return companies, invoices


def verify_generated(companies: list[dict], invoices: list[dict], profile: str) -> dict:
    """Internal generation invariants only; production admission remains separate."""
    def require(condition: bool, message: str) -> None:
        if not condition:
            raise ValueError(message)
    registry = {r['company_id'] for r in companies}
    require(len(companies) == len(registry) == N, 'Registry count or uniqueness mismatch.')
    require(len(invoices) == len({r['invoice_id'] for r in invoices}) == M, 'Invoice count or uniqueness mismatch.')
    require(all(tuple(r) == COMPANY_FIELDS and r['sector_code'] in SECTORS and
                re.fullmatch(r'FIRM-[A-Z0-9]+(?:-[A-Z0-9]+)*', r['company_id']) for r in companies), 'Registry format mismatch.')
    require(list(sorted(registry)) == [r['company_id'] for r in companies], 'Registry order mismatch.')
    reasons = Counter()
    accepted = rejected = warnings = 0
    with localcontext() as ctx:
        ctx.prec = 40
        for row in invoices:
            require(tuple(row) == INVOICE_FIELDS, 'Invoice header mismatch.')
            require(bool(re.fullmatch(r'INV-[A-Z0-9]+(?:-[A-Z0-9]+)*',row['invoice_id'])), 'Invalid invoice identifier.')
            require(row['currency'] == 'CNY' and row['vat_rate'] in RATES, 'Currency/rate mismatch.')
            require(all(re.fullmatch(r'(?:0|[1-9][0-9]{0,15})\.[0-9]{2}', row[k]) for k in ('net_amount','vat_amount','gross_amount')), 'Amount format mismatch.')
            require(row['seller_id'] in registry, 'Unknown seller.')
            net, vat, gross = (Decimal(row[k]) for k in ('net_amount','vat_amount','gross_amount'))
            require(Decimal('100.00') <= net <= Decimal('50000.00'), 'Net amount outside generator range.')
            require(vat == (net * Decimal(row['vat_rate'])).quantize(CENT, rounding=ROUND_HALF_UP), 'VAT mismatch.')
            residual = abs(gross - net - vat)
            require(residual in (Decimal(0), CENT, Decimal('0.02')), 'Unexpected gross residual.')
            status = row['record_status']
            require(status in ('ACTIVE','VOID','CORRECTED','CREDIT_NOTE'), 'Invalid status.')
            defects = []
            if status != 'ACTIVE': defects.append('STATUS_EXCLUDED')
            if not row['issue_date']: defects.append('MISSING_DATE')
            elif not START <= date.fromisoformat(row['issue_date']) <= END: defects.append('DATE_OUT_OF_PERIOD')
            if not row['buyer_id']: defects.append('MISSING_BUYER')
            elif row['buyer_id'] not in registry: defects.append('PARTY_NOT_FOUND')
            elif row['buyer_id'] == row['seller_id']: defects.append('SELF_INVOICE_EXCLUDED')
            if residual > CENT: defects.append('GROSS_MISMATCH')
            require(len(defects) <= 1, 'Unexpected overlapping overlay defects.')
            if defects:
                rejected += 1
                reasons.update(defects)
            else:
                accepted += 1
                warnings += int(residual == CENT)
    expected = Counter({'STATUS_EXCLUDED':8,'MISSING_DATE':4,'MISSING_BUYER':2,
                        'DATE_OUT_OF_PERIOD':2,'PARTY_NOT_FOUND':1,'SELF_INVOICE_EXCLUDED':1,'GROSS_MISMATCH':2}) if profile == 'mixed' else Counter()
    require(reasons == expected and warnings == (1 if profile == 'mixed' else 0)
            and accepted + rejected == M, 'Unexpected overlay or row accounting.')
    require([r['invoice_id'] for r in invoices] == sorted(r['invoice_id'] for r in invoices), 'Invoice order mismatch.')
    return {'registry_count': len(registry), 'input_invoice_count': M,
            'accepted_by_internal_checks': accepted, 'excluded_by_internal_checks': rejected,
            'gross_tolerance_warnings': warnings}


def publish(config: dict, output_dir: Path) -> tuple[dict, dict]:
    output_dir = output_dir.absolute()
    if os.path.lexists(output_dir):
        raise FileExistsError('Output directory already exists; choose a new directory.')
    companies, invoices = generate(config)
    stats = verify_generated(companies, invoices, config['profile'])
    payloads = {'companies.csv': csv_bytes(COMPANY_FIELDS, companies),
                'invoices.csv': csv_bytes(INVOICE_FIELDS, invoices)}
    files = {name: {'sha256': sha256(data), 'rows': len(companies) if name == 'companies.csv' else len(invoices)}
             for name, data in payloads.items()}
    identity = {'fixture_id': config['fixture_id'], 'fixture_version': config['fixture_version'],
                'schema_version': VERSION, 'files': files, 'observation_period': config['period']}
    manifest = {**identity, 'manifest_version': VERSION, 'generator_version': VERSION,
                'generator_code_sha256': sha256(Path(__file__).read_bytes()),
                'generation_config_sha256': sha256(canonical(config)), 'synthetic_only': True,
                'provenance': 'offline fictional generator; no external or real records',
                'seed': config['seed'], 'python_version': platform.python_version(),
                'dataset_hash': sha256(canonical(identity))}
    payloads['fixture_manifest.json'] = canonical(manifest) + b'\n'
    output_dir.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive sibling lock prevents concurrent invocations from publishing the same path.
    lock = output_dir.parent / ('.' + output_dir.name + '.generation.lock')
    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(fd)
    stage = None
    try:
        if os.path.lexists(output_dir):
            raise FileExistsError('Output directory already exists.')
        stage = Path(tempfile.mkdtemp(prefix='.vatnet-stage-', dir=output_dir.parent))
        for name, data in payloads.items():
            path = stage / name
            with path.open('xb') as stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            if path.read_bytes() != data:
                raise OSError(f'Write verification failed for {name}.')
        for name, fields in [('companies.csv', COMPANY_FIELDS), ('invoices.csv', INVOICE_FIELDS)]:
            with (stage / name).open(encoding='utf-8', newline='') as stream:
                reader = csv.reader(stream, strict=True)
                if tuple(next(reader)) != fields:
                    raise ValueError('Serialized header mismatch.')
                count = 0
                for row in reader:
                    if len(row) != len(fields):
                        raise ValueError('Serialized row width mismatch.')
                    count += 1
                if count != files[name]['rows']:
                    raise ValueError('Serialized row count mismatch.')
        if os.path.lexists(output_dir):
            raise FileExistsError('Output directory appeared during generation.')
        stage.rename(output_dir)  # same-filesystem atomic publication; cooperative writer lock
        stage = None
    finally:
        if stage is not None:
            shutil.rmtree(stage, ignore_errors=True)
        lock.unlink(missing_ok=True)
    return manifest, {**stats, 'manifest_sha256': sha256(payloads['fixture_manifest.json'])}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--seed', type=int, default=DEFAULT_SEED)
    parser.add_argument('--version', default=VERSION, help='Generator version, not fixture version.')
    parser.add_argument('--fixture-id', help='Default: profile-specific demo ID; changed seed requires new identity.')
    parser.add_argument('--fixture-version', default='v1')
    parser.add_argument('--profile', choices=('clean', 'mixed'), default='mixed')
    parser.add_argument('--namespace', default='DEMO', help='Fictional uppercase alphanumeric ID namespace.')
    parser.add_argument('--output-dir', type=Path, required=True, help='New offline destination directory.')
    args = parser.parse_args(argv)
    fixture_id = args.fixture_id or ('fixture-demo-v1' if args.profile == 'mixed' else 'fixture-demo-clean-v1')
    try:
        config = configuration(args.seed, args.version, args.profile, fixture_id, args.fixture_version, args.namespace)
        manifest, stats = publish(config, args.output_dir)
    except (ValueError, OSError) as exc:
        print(f'Generation failed: {exc}', file=sys.stderr)
        return 1
    print(json.dumps({'fixture_id': fixture_id, 'dataset_hash': manifest['dataset_hash'],
                      'files': manifest['files'], **stats,
                      'status': 'generated; owner approval and runtime validation pending'}, indent=2, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
