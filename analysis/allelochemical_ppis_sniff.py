"""Review PPIS sole-listed ingredients as inferred commercial-reference memberships."""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from allelochemical_ppis import HERBICIDE_TYPES
from allelochemical_release import verify_products
from allelochemical_source_import import publish
from data_sprint import read_csv, sha256

POLICY = Path(__file__).with_name('resources') / 'allelochemical_classification_policy_v5.json'
SOURCE = 'US-EPA-PPIS:2026-12-07:Section3'
URL = 'https://www.epa.gov/ingredients-used-pesticide-products/ppis-download-product-information-data'


def candidates(inventory):
    """One listed PC code is context, never proof of marketing or biological activity."""
    inventory = Path(inventory).resolve()
    manifest = verify_products(inventory)
    for path, digest in manifest['inputs'].items():
        if sha256(path) != digest:
            raise ValueError('PPIS inventory raw source hash mismatch')
    rows = read_csv(inventory / 'ingredient_registration_leads.csv')
    vocabulary = {r['pc_code']: r for r in read_csv(inventory / 'pc_code_vocabulary.csv')}
    products, by_pc = defaultdict(set), defaultdict(list)
    for row in rows:
        products[(row['archive_member'], row['registration'])].add(row['pc_code'])
        if not set(json.loads(row['type_codes'])) & set(HERBICIDE_TYPES):
            raise ValueError('Non-herbicide product in scoped PPIS inventory')
    for row in rows:
        if len(products[(row['archive_member'], row['registration'])]) == 1:
            by_pc[row['pc_code']].append(row)
    result = []
    for pc, evidence in sorted(by_pc.items()):
        names = json.loads(vocabulary[pc]['source_names'])
        display = [r for r in names if r['display']]
        selected = display[0] if len(display) == 1 else None
        preferred = min(evidence, key=lambda r: (r['registration_status'] != 'ACTIVE',
                                                r['archive_member'], r['registration']))
        result.append({
            'pc_code': pc, 'compound_name': selected['name'] if selected else 'EPA PC ' + pc,
            'name_locator': selected['source_locator'] if selected else 'CHEMNAME PC ' + pc,
            'source_names': names, 'source_cas_numbers': json.loads(vocabulary[pc]['source_cas_numbers']),
            'sole_ingredient_registration': preferred,
            'registration_counts': dict(Counter(r['registration_status'] for r in evidence)),
        })
    return result, manifest


def prepare(inventory, review):
    inventory = Path(inventory).resolve()
    if review['inventory_manifest_sha256'] != sha256(inventory / 'manifest.json'):
        raise ValueError('PPIS reviewed inventory mismatch')
    rows, manifest = candidates(inventory)
    mappings = review['identities']
    if set(mappings) != {r['pc_code'] for r in rows}:
        raise ValueError('PPIS review must account for every sole-ingredient PC code')
    for path, digest in review.get('snapshots', {}).items():
        if sha256(path) != digest:
            raise ValueError('PPIS identity snapshot mismatch')
    raw = {Path(p).name: p for p in manifest['inputs']}
    source = raw[review['xml_basename']]
    records, audit, context = [], [], []
    for row in rows:
        mapping = mappings[row['pc_code']]
        if mapping['compound_name'] != row['compound_name'] or not mapping.get('rationale'):
            raise ValueError('PPIS source name or mapping rationale missing')
        if any(review.get('snapshots', {}).get(p) != h
               for p, h in mapping.get('snapshots', {}).items()):
            raise ValueError('Unpinned PPIS identity snapshot')
        if mapping.get('scope') == 'reference_preparation_only':
            if mapping.get('full_key') or mapping.get('canonical_smiles'):
                raise ValueError('Do not assign a constituent to a source preparation')
            context.append({**row, 'scope': mapping['scope'], 'reason': mapping['rationale']})
            continue
        product = row['sole_ingredient_registration']
        key = mapping.get('full_key')
        record = {
            'evidence_id': 'ppis:sniff-v5:Section3:PC:' + row['pc_code'],
            'compound_name': row['compound_name'], 'full_key': key,
            'canonical_smiles': mapping.get('canonical_smiles'),
            'identity_status': 'source_form_mapped' if key else 'unresolved',
            'identity_resolution_rationale': mapping['rationale'], 'identity_mapping': mapping,
            'source_id': SOURCE, 'source_url': URL,
            'source_locator': f'{product["archive_member"]} PRODUCT {product["registration"]}; '
                              f'{product["source_locator"]}; {row["name_locator"]}',
            'source_snapshot': str(Path(source).resolve()), 'source_sha256': sha256(source),
            'source_quote': f'PPIS codes registration {product["registration"]} as a herbicide; '
                            f'its exported formulation lists PC {row["pc_code"]} '
                            f'({row["compound_name"]}) as the sole listed ingredient.',
            'source_quote_kind': 'faithful_paraphrase',
            'evidence_tier': 'C1', 'evidence_route': 'source_based_ppis_sole_ingredient_reference',
            'membership_verified': True, 'membership_group': 'commercial_herbicide',
            'membership_assertion': 'inferred',
            'membership_rationale': 'Sole listed ingredient of a source-classified herbicide '
                                    'registration reasonably implies commercial-reference membership. '
                                    'This regulatory proxy does not prove marketing or a pure-compound '
                                    'herbicidal assay; source miscoding and other pesticide roles remain possible.',
            'source_pc_code': row['pc_code'], 'source_names': row['source_names'],
            'source_cas_numbers': row['source_cas_numbers'],
            'source_registration': product, 'source_registration_counts': row['registration_counts'],
            'source_input_sha256': manifest['inputs'],
            'primary_status': 'reviewed_traceable_secondary', 'protected_source_ids': [SOURCE],
            'source_lineage_id': None, 'lineage_verified': False,
            'original_review_disposition': 'source_membership_review',
            'reviewer': 'Codex source review; not human attestation', 'review_date': review['review_date'],
            'license': 'Official US EPA public data; derived reference review, no raw export redistribution',
            'uncertainty': 'PPIS product categories can be noisy and other pesticidal roles can coexist. '
                           'Registration bucket and dates are native source metadata, not current '
                           'marketing certification. Many-to-many CAS and source-form differences '
                           'are preserved. No counterion, constituent or stereoisomer is invented.',
        }
        records.append(record)
        audit.append({'evidence_id': record['evidence_id'], 'pc_code': row['pc_code'],
                      'compound_name': row['compound_name'], 'source_locator': record['source_locator'],
                      'registration_status': product['registration_status'],
                      'representation_status': 'source_mapped' if key else 'unresolved',
                      'identity_rationale': mapping['rationale']})
    return records, audit, context, manifest


def run(inventory, base, identity_review, output):
    review = json.loads(Path(identity_review).read_text())
    records, audit, context, manifest = prepare(inventory, review)
    return publish(base, records, audit, output, review['review_date'],
                   [Path(inventory) / 'manifest.json', identity_review,
                    *manifest['inputs'], *review.get('snapshots', {})], {
                       'source_id': SOURCE, 'sole_ingredient_pc_codes_reviewed': len(review['identities']),
                       'preparation_context_only': context,
                       'interpretation': 'Inferred regulatory-reference membership; source category '
                                         'noise retained. Multi-ingredient-only roles remain separate.',
                   }, policy_path=POLICY)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('inventory', 'base', 'identity_review', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.inventory, args.base, args.identity_review, args.output), indent=2))
