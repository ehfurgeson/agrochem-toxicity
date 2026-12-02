"""Preserve provider-reported plant 50-effect endpoints apart from percent responses."""

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

from accepted_plant import ecotox_detail_identity, finite
from accepted_sprint import rows
from data_sprint import read_csv, sha256, write_csv
from evidence_models import merged_groups
from sprint_report import verify_bundle
from sprint_toxval import identifier_crosswalk

POLICY = Path(__file__).with_name('resources') / 'ecotox_plant_potency_policy_v1.json'
CONTEXT = ('plant_species', 'endpoint', 'measurement', 'response_site', 'media_type',
           'organism_habitat', 'control_context', 'potency_unit', 'concentration_type',
           'chemical_analysis_method', 'effect_direction', 'duration', 'duration_unit',
           'exposure_duration', 'exposure_duration_unit')
FIELDS = ('observation_id', 'source_record_id', 'source_assay_id', 'reference_id',
          'source_chemical_id', 'dtxsid', 'chemical_name', 'full_key', 'connectivity', 'scaffold',
          'identity_basis', 'identity_source_sha256', 'provider_inchikey', *CONTEXT,
          'potency_value', 'relation', 'value_kind', 'dose_axis', 'native_concentration_slots',
          'chemical_analysis_comments', 'endpoint_assigned', 'source_locator',
          'evidence_class', 'primary_source_review', 'interpretation_limit')
AUDIT = ('source_record_id', 'endpoint', 'status', 'reason', 'full_key',
         'native_concentration_slots', 'source_locator')
SUPPORT = (*CONTEXT, 'rows', 'uncensored_rows', 'structures', 'provider_reference_ids',
           'proxy_chemical_groups', 'proxy_joint_groups', 'five_fold_proxy_status', 'strict_task_status')


def observations(native_rows, mapping, identities, metadata, policy):
    """One result produces at most one potency; secondary slots require review."""
    units = {}
    for axis, names in policy['dose_axes'].items():
        for unit in names:
            if unit in units:
                raise ValueError('Ambiguous unit policy')
            units[unit] = axis
    missing = set(policy['missing_codes'])
    retained, audit, seen = [], [], set()
    for row in native_rows:
        rid = row['source_record_id']
        if not rid or rid in seen:
            raise ValueError('Expected unique nonempty native result IDs')
        seen.add(rid)
        decision = {k: row.get(k, '') for k in ('source_record_id', 'endpoint', 'source_locator')}
        decision.update(full_key='', native_concentration_slots='')
        if row['endpoint'] not in policy['endpoints']:
            audit.append(decision | {'status': 'outside_frame', 'reason': 'outside_declared_50_endpoint_frame'})
            continue
        raw = json.loads(row['source_record_json'])
        native = raw['result']
        slots = [{field: native.get(f'conc{i}_{field}', '')
                  for field in ('mean', 'mean_op', 'unit', 'type', 'min', 'min_op', 'max', 'max_op', 'comments')}
                 for i in (1, 2, 3)]
        slot = slots[0]
        decision['native_concentration_slots'] = json.dumps(slots, sort_keys=True)
        reasons = []
        value = finite(slot['mean'])
        qualifier = slot['mean_op'] or '='
        if value is None or value <= 0:
            reasons.append('missing_or_nonpositive_scalar_concentration')
        if qualifier not in policy['qualifiers']:
            reasons.append('unsupported_concentration_qualifier')
        if slot['unit'] not in units:
            reasons.append('unresolved_native_dose_axis')
        if slot['type'] not in policy['concentration_types']:
            reasons.append('formulation_or_unresolved_concentration_role')
        if any(any(str(extra[field]).strip() not in missing for field in ('mean', 'unit', 'type'))
               for extra in slots[1:]):
            reasons.append('multiple_concentration_slots_require_role_review')
        meta = metadata.get(row['dtxsid'], {})
        keys = mapping.get(row['dtxsid'], set())
        if meta and meta['source_cas_digits'] != row['source_chemical_id']:
            keys = set()
        key = next(iter(keys)) if len(keys) == 1 else ''
        identity = identities.get(key)
        decision['full_key'] = key
        if not identity or identity.get('identity_status') != 'valid':
            reasons.append('unresolved_structure')
        if reasons:
            audit.append(decision | {'status': 'held', 'reason': ';'.join(reasons)})
            continue
        audit.append(decision | {'status': 'retained_provider_endpoint', 'reason': 'native_scalar_endpoint'})
        retained.append({
            **{k: row[k] for k in ('source_record_id', 'source_assay_id', 'source_chemical_id',
                'dtxsid', 'chemical_name', 'plant_species', 'endpoint', 'measurement', 'response_site',
                'media_type', 'organism_habitat', 'control_context', 'effect_direction', 'duration',
                'duration_unit', 'exposure_duration', 'exposure_duration_unit', 'source_locator')},
            'observation_id': f'ECOTOX_POTENCY:{rid}:conc1',
            'reference_id': (row['doi'] or 'ECOTOX_REF:' + raw['test']['reference_number']).lower(),
            'full_key': key, 'connectivity': identity['connectivity'], 'scaffold': identity['scaffold'],
            'identity_basis': 'verified_provider_pair' if meta else 'frozen_unique_crosswalk_assumption',
            'identity_source_sha256': meta.get('source_sha256', ''),
            'provider_inchikey': meta.get('provider_inchikey', ''),
            'potency_value': slot['mean'], 'potency_unit': slot['unit'], 'relation': qualifier,
            'value_kind': 'uncensored' if qualifier == '=' else 'approximate' if qualifier == '~' else 'censored',
            'dose_axis': units[slot['unit']], 'concentration_type': slot['type'],
            'chemical_analysis_method': native.get('chem_analysis_method', ''),
            'chemical_analysis_comments': native.get('chem_analysis_method_comments', ''),
            'endpoint_assigned': native.get('endpoint_assigned', ''),
            'native_concentration_slots': decision['native_concentration_slots'],
            'evidence_class': 'provider_reported_50_effect_endpoint',
            'primary_source_review': 'unverified',
            'interpretation_limit': 'Fit method/tested form/original lineage unverified; '
                                    'native direction retained; no percent-response or activity label',
        })
    return retained, audit


def context_support(records):
    groups = defaultdict(list)
    for row in records:
        groups[tuple(row[k] for k in CONTEXT)].append(row)
    support = []
    for key, members in sorted(groups.items()):
        exact = [r for r in members if r['relation'] == '=']
        chemical = merged_groups(exact)
        joint = merged_groups([{'connectivity': str(group), 'scaffold': row['reference_id']}
                               for row, group in zip(exact, chemical, strict=True)])
        support.append({**dict(zip(CONTEXT, key, strict=True)),
            'rows': len(members), 'uncensored_rows': len(exact),
            'structures': len({r['full_key'] for r in exact}),
            'provider_reference_ids': len({r['reference_id'] for r in exact}),
            'proxy_chemical_groups': len(set(chemical)), 'proxy_joint_groups': len(set(joint)),
            'five_fold_proxy_status': 'INFEASIBLE_SPLIT' if len(set(joint)) < 5 else 'provider_proxy_only',
            'strict_task_status': 'held_primary_context_tested_form_and_original_lineage'})
    return support


def run(inventory, frozen, identity_release, output, policy_path=POLICY):
    inventory, frozen, identity_release, output = map(Path, (inventory, frozen, identity_release, output))
    verify_bundle(inventory)
    prior = verify_bundle(identity_release)
    paths = [inventory / 'manifest.json', inventory / 'plant_activity_observations.csv.gz',
             identity_release / 'manifest.json', identity_release / 'identity_source_audit.csv',
             identity_release / 'ecotox_continuous.csv',
             Path(policy_path), *[frozen / n for n in ('chemical_identity.csv', 'A_observations.csv', 'B_predictions.csv')]]
    before = {str(p): sha256(p) for p in paths}
    for path in paths[-3:]:
        expected = prior['inputs'].get(str(path), prior['inputs'].get(str(path.resolve())))
        if expected != before[str(path)]:
            raise ValueError('Use the same frozen identity inputs as the reviewed provider view')
    policy = json.loads(Path(policy_path).read_bytes())
    mapping = identifier_crosswalk(frozen)
    identities = {r['full_key']: r for r in rows(frozen / 'chemical_identity.csv')
                  if r['identity_status'] == 'valid'}
    metadata = {}
    for row in read_csv(identity_release / 'identity_source_audit.csv'):
        if row['status'] != 'verified_provider_structure_not_primary_tested_form':
            continue
        path = Path(row['source_path'])
        payload = path.read_bytes()
        if hashlib.sha256(payload).hexdigest() != row['source_sha256']:
            raise ValueError('Reviewed chemical detail snapshot changed')
        before[str(path)] = row['source_sha256']
        identity, _ = ecotox_detail_identity(json.loads(payload)['response'], row['dtxsid'], row['source_cas_digits'])
        if not identity or identity['full_key'] != row['full_key']:
            raise ValueError('Reviewed provider identity no longer verifies')
        mapping[row['dtxsid']] = {row['full_key']}
        identities[row['full_key']] = identity
        metadata[row['dtxsid']] = row
    retained, audit = observations(rows(inventory / 'plant_activity_observations.csv.gz'),
                                   mapping, identities, metadata, policy)
    response_view = read_csv(identity_release / 'ecotox_continuous.csv')
    support = context_support(retained)
    output.mkdir(parents=True, exist_ok=False)
    write_csv(output / 'plant_potency.csv', retained, FIELDS)
    write_csv(output / 'plant_potency.audit.csv', audit, AUDIT)
    write_csv(output / 'source_context_support.csv', support, SUPPORT)
    result = {
        'schema_version': 1, 'policy': policy['version'], 'inputs': before,
        'native_inventory_records': len(audit),
        'endpoint_frame_records': sum(r['status'] != 'outside_frame' for r in audit),
        'dispositions': dict(Counter(r['status'] for r in audit)),
        'retained_provider_endpoints': len(retained),
        'endpoints': dict(Counter(r['endpoint'] for r in retained)),
        'value_kinds': dict(Counter(r['value_kind'] for r in retained)),
        'dose_axes': dict(Counter(r['dose_axis'] for r in retained)),
        'chemical_analysis_codes': dict(Counter(r['chemical_analysis_method'] for r in retained)),
        'structures': len({r['full_key'] for r in retained}),
        'provider_reference_ids': len({r['reference_id'] for r in retained}),
        'source_contexts': len(support),
        'contexts_with_five_proxy_joint_groups': sum(r['proxy_joint_groups'] >= 5 for r in support),
        'native_result_ID_overlap_with_percent_response_view': len(
            {r['source_record_id'] for r in retained} & {r['source_record_id'] for r in response_view}),
        'provider_reference_ID_overlap_with_percent_response_view': len(
            {r['reference_id'] for r in retained} & {r['reference_id'] for r in response_view}),
        'percent_response_rows_added': 0, 'strict_primary_admissions': 0, 'models_fitted': 0,
        'limits': policy['limits'],
        'code_hashes': {str(Path(__file__).with_name(n)): sha256(Path(__file__).with_name(n))
                        for n in ('ecotox_plant_potency.py', 'accepted_plant.py', 'evidence_models.py',
                                  'sprint_toxval.py', 'data_sprint.py')},
        'lock_hashes': {str(Path(__file__).with_name('uv.lock')): sha256(Path(__file__).with_name('uv.lock'))},
        'products': {p.name: sha256(p) for p in output.iterdir()},
    }
    if any(sha256(Path(p)) != digest for p, digest in before.items()):
        raise ValueError('Source changed during potency release')
    (output / 'manifest.json').write_text(json.dumps(result, indent=2) + '\n')
    return {k: v for k, v in result.items() if k not in {'inputs', 'products', 'code_hashes', 'lock_hashes'}}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('inventory', 'frozen', 'identity_release', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(run(**vars(args)), indent=2))
