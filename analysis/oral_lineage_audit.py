"""Audit frozen-A source lineage and prepare source-review cases, without changing targets."""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit

from rdkit import Chem

from data_sprint import read_csv, sha256, write_csv
from screening_oral_evidence import load_ice_records
from sprint_report import verify_bundle


def describe(cohort, records, cases=(), selected=()):
    keys = [r['full_key'] for r in cohort]
    if not keys or len(set(keys)) != len(keys):
        raise ValueError('A nonempty unique frozen cohort is required')
    by_key, by_reference = defaultdict(list), defaultdict(list)
    source_rows, seen = [], set()
    for record in records:
        if record['full_key'] not in keys or not record['native_source_cells_verified']:
            raise ValueError('Only native-verified records for frozen-A structures are allowed')
        identity = (record['snapshot_sha256'], record['source_locator'])
        if identity in seen:
            raise ValueError('Duplicate native source cells cannot add lineage support')
        seen.add(identity)
        raw = record['source_record_json']
        mol = Chem.MolFromSmiles(raw['SMILES'])
        if mol is None:
            raise ValueError('Source audit requires a valid source structure')
        charge = Chem.GetFormalCharge(mol)
        urls = {name: raw.get(name) or '' for name in ('URL', 'URL_CEBS', 'URL_CompTox')}
        row = {k: record[k] for k in (
            'full_key', 'source_record_id', 'source_locator', 'value', 'qualifier', 'sex',
            'provider_reference', 'snapshot_sha256', 'source_url')}
        row.update(formal_charge=charge, tested_form_review='required',
                   provider_urls=json.dumps(urls, sort_keys=True),
                   provider_url_hosts='|'.join(sorted({urlsplit(url).netloc for url in urls.values()
                                                      if url})),
                   original_study_lineage='unresolved', independent_study_count=None)
        source_rows.append(row)
        by_key[record['full_key']].append(row)
        by_reference[record['provider_reference']].append(row)
    compounds = []
    for row in sorted(cohort, key=lambda r: r['full_key']):
        members = by_key[row['full_key']]
        exact = [r for r in members if r['qualifier'] == '=']
        if not exact:
            raise ValueError('Every frozen target needs an exact provider source record')
        if not set(json.loads(row['source_record_ids'])) <= {r['source_record_id'] for r in exact}:
            raise ValueError('Frozen target record IDs are missing from verified exact source cells')
        compounds.append({
            'full_key': row['full_key'], 'frozen_target_log10_mg_kg': row['target_log10_mg_kg'],
            'exact_source_cells': len(exact), 'censored_source_cells': len(members) - len(exact),
            'exact_min_mg_kg': min(float(r['value']) for r in exact),
            'exact_max_mg_kg': max(float(r['value']) for r in exact),
            'provider_reference_labels': json.dumps(sorted({r['provider_reference'] for r in members})),
            'charged_source_structure': any(r['formal_charge'] != 0 for r in members),
            'verified_primary_studies': 0, 'independent_study_count': None,
            'study_holdout_status': 'unsupported_original_study_lineage',
        })
    references = [{'provider_reference': label, 'source_cells': len(members),
                   'exact_cells': sum(r['qualifier'] == '=' for r in members),
                   'structures': len({r['full_key'] for r in members}),
                   'interpretation': 'provider_reference_label_not_a_verified_primary_study'}
                  for label, members in sorted(by_reference.items())]
    reasons = defaultdict(set)
    for row in cases:
        if row['full_key'] not in by_key:
            raise ValueError('Agreement audit contains a structure outside frozen A')
        if str(row['both_models_high_ld50']) == 'True' and int(row['observed_bin']) == 0:
            reasons[row['full_key']].add('both_models_high_observed_low')
    for row in selected:
        if row['full_key'] not in by_key:
            raise ValueError('Review selection contains a structure outside frozen A')
        if int(row['observed_bin']) == 0:
            reasons[row['full_key']].add('selected_high_observed_low:' + row['policy'])
    queue = [{**row, 'review_reasons': '|'.join(sorted(reasons[row['full_key']])),
              'source_record_ids': '|'.join(sorted({r['source_record_id'] for r in by_key[row['full_key']]})),
              'required_review': 'Recover original report and test form/counterions; reconcile '
                                 'value, sex, formulation and source mirrors. Preserve frozen labels.',
              'queue_status': 'source_verification_only_not_screening_nomination'}
             for row in compounds if row['full_key'] in reasons]
    summary = {
        'status': 'unsupported_original_study_holdout', 'frozen_structures': len(compounds),
        'verified_source_cells': len(source_rows),
        'exact_cells': sum(r['qualifier'] == '=' for r in source_rows),
        'censored_cells': sum(r['qualifier'] != '=' for r in source_rows),
        'provider_reference_labels': len(references), 'verified_primary_studies': 0,
        'independent_study_count': None,
        'structures_with_multiple_provider_labels': sum(
            len(json.loads(r['provider_reference_labels'])) > 1 for r in compounds),
        'structures_with_charged_source_structure': sum(r['charged_source_structure'] for r in compounds),
        'source_review_compounds': len(queue),
        'review_reason_counts': dict(Counter(reason for items in reasons.values() for reason in items)),
    }
    return source_rows, compounds, references, queue, summary


def run(cohort_release, source_release, agreement, output):
    cohort_release, agreement = Path(cohort_release).resolve(), Path(agreement).resolve()
    verify_bundle(cohort_release)
    frozen = verify_bundle(agreement)
    if frozen.get('status') != 'oral_only_exploratory':
        raise ValueError('Use a verified oral agreement diagnostic bundle')
    paths = [cohort_release / 'manifest.json', cohort_release / 'frozen_A_compounds.csv',
             agreement / 'manifest.json', agreement / 'cases.csv', agreement / 'selected_review.csv']
    paths.extend(Path(__file__).with_name(name) for name in (
        'oral_lineage_audit.py', 'screening_oral_evidence.py', 'evidence_release.py',
        'collect_evidence_sources.py', 'data_sprint.py', 'sprint_report.py', 'uv.lock'))
    inputs = {str(p.resolve()): sha256(p) for p in paths}
    cohort = read_csv(cohort_release / 'frozen_A_compounds.csv')
    records, source_inputs = load_ice_records(source_release, {r['full_key'] for r in cohort})
    inputs.update(source_inputs)
    cases = read_csv(agreement / 'cases.csv')
    if len(cases) != len(cohort) or {r['full_key'] for r in cases} != {r['full_key'] for r in cohort}:
        raise ValueError('Source audit and agreement must cover the same complete frozen cohort')
    targets = {r['full_key']: float(r['target_log10_mg_kg']) for r in cohort}
    if any(float(r['observed_log10_mg_kg']) != targets[r['full_key']] for r in cases):
        raise ValueError('Source audit and agreement outcomes differ')
    results = describe(cohort, records, cases, read_csv(agreement / 'selected_review.csv'))
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    for name, rows in zip(('source_cells', 'compound_lineage', 'provider_references', 'source_review'),
                          results[:4], strict=True):
        write_csv(output / f'{name}.csv', rows, list(rows[0]) if rows else ['full_key', 'queue_status'])
    summary = results[-1]
    (output / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    if any(sha256(path) != digest for path, digest in inputs.items()):
        raise ValueError('Lineage audit input changed; no completion manifest written')
    manifest = {
        **summary, 'inputs': inputs,
        'limits': 'Provider labels and URL hosts are not original study IDs. No independent '
                  'study count or study split can be inferred from these fields. No primary '
                  'source matching, target correction, new training labels or model evaluation. '
                  'Charge describes the supplied structure, not confirmed test-material form. '
                  'Error-directed source review uses known outcomes and is not an untouched test.',
        'products': {p.name: sha256(p) for p in sorted(output.iterdir()) if p.is_file()},
    }
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cohort-release', type=Path, required=True)
    parser.add_argument('--source-release', type=Path, required=True)
    parser.add_argument('--agreement', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.cohort_release, args.source_release, args.agreement, args.output), indent=2))
