"""Audit Section 3 herbicide registration leads; never infer commercial labels."""

import argparse
import json
import re
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

from allelochemical_commercial import cas_valid
from allelochemical_release import dump, release, table

HERBICIDE_TYPES = {'34': 'HERBICIDE', '39': 'HERBICIDE TERRESTRIAL', '40': 'HERBICIDE AQUATIC'}


def lines(archive, member):
    with zipfile.ZipFile(archive) as z, z.open(member) as raw:
        for number, line in enumerate(raw, 1):
            yield number, line.rstrip(b'\r\n')


def crosswalks(formula, chemcas, chemname):
    """EPA dictionary pp. 4, 5, 8: preserve fixed columns and many-to-many CAS."""
    forms, cas, names, holds = defaultdict(list), defaultdict(set), defaultdict(list), []
    for number, raw in lines(formula, 'formula.txt'):
        if len(raw) != 24 or not raw[:17].isdigit():
            raise ValueError('Unexpected FORMULA fixed-width record')
        text = raw.decode('ascii')
        native = text[17:24]
        pct = Decimal(native) / 10000 if native.isdigit() else None
        status = 'IMPLIED_FOUR_DECIMALS' if pct is not None and 0 <= pct <= 100 else 'HELD_SOURCE_ENCODING_OR_RANGE'
        forms[text[:11]].append({'pc_code': text[11:17], 'percentage_native': native,
                                'percentage': str(pct) if status == 'IMPLIED_FOUR_DECIMALS' else None,
                                'percentage_status': status,
                                'source_locator': f'formula.txt row {number}'})
    for number, raw in lines(chemcas, 'chemcas.txt'):
        # A small part of the live export violates the documented layout.
        # Never truncate such records into apparently valid different identities.
        if len(raw) != 16 or not raw.isdigit():
            holds.append({'source_locator': f'chemcas.txt row {number}',
                          'pc_code': raw[:6].decode('ascii', errors='backslashreplace'),
                          'native_record': raw.decode('ascii', errors='backslashreplace'),
                          'reason': 'INVALID_FIXED_WIDTH_OR_NONNUMERIC_CAS'})
            continue
        text = raw.decode('ascii')
        digits = text[6:].lstrip('0')
        value = digits[:-3] + '-' + digits[-3:-1] + '-' + digits[-1:] if len(digits) > 3 else ''
        if not cas_valid(value):
            holds.append({'source_locator': f'chemcas.txt row {number}',
                          'pc_code': text[:6], 'native_record': text, 'reason': 'INVALID_CAS_CHECKSUM'})
            continue
        cas[text[:6]].add(value)
    for number, raw in lines(chemname, 'chemname.txt'):
        if len(raw) != 297:
            raise ValueError('Unexpected CHEMNAME fixed-width record')
        if not raw[:6].isdigit():
            holds.append({'source_locator': f'chemname.txt row {number}',
                          'pc_code': raw[:6].decode('ascii', errors='backslashreplace'),
                          'native_record': raw.decode('ascii', errors='backslashreplace'),
                          'reason': 'INVALID_CHEMICAL_PC_CODE'})
            continue
        # Preserve exceptional bytes visibly; do not guess a legacy character set.
        names[raw[:6].decode('ascii')].append({'name_type': raw[6:26].decode('ascii', errors='backslashreplace').strip(),
            'name': raw[26:296].decode('ascii', errors='backslashreplace').strip(),
            'display': raw[296:297] == b'Y', 'encoding_status': 'ascii' if raw.isascii() else 'UNRESOLVED_ENCODING',
            'source_locator': f'chemname.txt row {number}'})
    return forms, cas, names, holds


def product_rows(stream):
    """Stream actual XML, without claiming conformance to the stale public XSD."""
    events = ET.iterparse(stream, events=('start', 'end'))
    _, root = next(events)
    if root.tag != 'EPAPRODUCTIONINFORMATION':
        raise ValueError('Unexpected PPIS XML root')
    for event, node in events:
        if event != 'end' or node.tag != 'PRODUCT':
            continue
        types = [(r.findtext('TYPECODE', '').strip(), r.findtext('TYPEDESCRIPTION', '').strip())
                 for r in node.findall('TYPESLIST/TYPES')]
        for code, description in types:
            if code in HERBICIDE_TYPES and description != HERBICIDE_TYPES[code]:
                raise ValueError('PPIS herbicide type code/description conflict')
        yield {'registration': node.findtext('EPAREGISTRATIONNUMBER', '').strip(),
               'product_name': node.findtext('PRODUCTNAME', '').strip(),
               'approved_date': node.findtext('APPROVEDDATE', '').strip(),
               'cancel_transfer_date': node.findtext('CANCELTRANSFERDATE', '').strip(),
               'type_codes': [c for c, _ in types],
               'xml_ingredient_rows': len(node.findall('FORMULATIONLIST/FORMULATION'))}
        root.clear()


def run(xml, formula, chemcas, chemname, output, review=None):
    xml, formula, chemcas, chemname = map(Path, (xml, formula, chemcas, chemname))
    forms, cas, names, holds = crosswalks(formula, chemcas, chemname)
    bad_cas_codes = {r['pc_code'] for r in holds}
    known = defaultdict(list)
    if review:
        for r in json.loads(Path(review).read_text())['compounds']:
            known[r['CAS RN']].append({'name': r['Name'], 'full_key': r['full_key']})
    counts, by_pc, matches, missing = Counter(), defaultdict(list), [], []
    inputs = [xml, formula, chemcas, chemname] + ([Path(review)] if review else [])
    with zipfile.ZipFile(xml) as archive:
        members = sorted(n for n in archive.namelist() if re.fullmatch(
            r'PPIS-SEC3-(?:ACTIVE|CANCELLED)-\d\d-\d\d-\d{4}\.xml', n))
        if not members:
            raise ValueError('Section 3 XML members required')
        for member in members:
            status = 'CANCELLED' if '-CANCELLED-' in member else 'ACTIVE'
            with archive.open(member) as raw:
                for row in product_rows(raw):
                    counts[status + '_products'] += 1
                    if not set(row['type_codes']) & set(HERBICIDE_TYPES):
                        continue
                    counts[status + '_herbicide_products'] += 1
                    counts[status + '_XML_ingredient_rows'] += row['xml_ingredient_rows']
                    if not re.fullmatch(r'\d{1,6}-\d{1,5}', row['registration']):
                        raise ValueError('Unexpected Section 3 registration number')
                    company, product = row['registration'].split('-')
                    ingredients = forms[company.zfill(6) + product.zfill(5)]
                    counts[status + '_products_with_ASCII_ingredients'] += bool(ingredients)
                    counts[status + '_ASCII_ingredient_rows'] += len(ingredients)
                    if not ingredients:
                        missing.append({**row, 'archive_member': member, 'registration_status': status,
                                        'reason': 'NO_MATCHING_ASCII_FORMULATION'})
                    for ingredient in ingredients:
                        pc = ingredient['pc_code']
                        entry = {**row, **ingredient, 'archive_member': member, 'registration_status': status,
                                 'source_cas_numbers': sorted(cas[pc]),
                                 'cas_mapping_status': 'SOURCE_ERRORS' if pc in bad_cas_codes else
                                                       'UNIQUE' if len(cas[pc]) == 1 else
                                                       'MISSING' if not cas[pc] else 'MULTIPLE',
                                 'review_status': 'REGISTRATION_LEAD_NOT_TRAINING'}
                        by_pc[pc].append(entry)
                        for value in sorted(cas[pc]):
                            for match in known[value]:
                                matches.append({**match, 'cas_number': value, 'pc_code': pc,
                                    'registration': row['registration'], 'registration_status': status,
                                    'cas_mapping_status': entry['cas_mapping_status'],
                                    'source_locator': f'{member} PRODUCT {row["registration"]}; '
                                                      f'{ingredient["source_locator"]}',
                                    'interpretation': 'CAS-linked registration evidence lead; exact active role and '
                                                      'commercialization are not automatically certified'})
    with release(output, inputs) as dest:
        table(dest / 'ingredient_registration_leads.csv', [r for pc in sorted(by_pc) for r in by_pc[pc]])
        table(dest / 'pc_code_vocabulary.csv', [{'pc_code': pc, 'source_cas_numbers': sorted(cas[pc]),
                                               'source_names': names[pc]} for pc in sorted(by_pc)])
        table(dest / 'reviewed_commercial_matches.csv', matches)
        table(dest / 'crosswalk_holds.csv', holds)
        table(dest / 'missing_formulation_products.csv', missing)
        dump(dest / 'summary.json', {'counts': dict(counts), 'unique_pc_codes': len(by_pc),
            'source_percentage_status': dict(Counter(r['percentage_status'] for rows in forms.values() for r in rows)),
            'matched_reviewed_full_keys': len({r['full_key'] for r in matches}),
            'crosswalk_holds': len(holds), 'training_additions': 0,
            'scope': 'Section 3 only. Section 24(c) members remain unprocessed.',
            'limitations': 'Registration does not establish marketing or individual herbicidal role. '
                          'Many-to-many CAS mappings are unresolved. No source structure or model label is inferred.'})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('xml', 'formula', 'chemcas', 'chemname', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--commercial-review', type=Path)
    args = parser.parse_args()
    run(args.xml, args.formula, args.chemcas, args.chemname, args.output, args.commercial_review)
