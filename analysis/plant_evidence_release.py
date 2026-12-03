"""Publish a reviewed plant observation ledger from local source snapshots."""

import argparse
import hashlib
import json
import subprocess
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path

import polars as pl

from accepted_plant import finite, inhibition_label
from data_sprint import sha256
from evidence_release import structure

POLICY = Path(__file__).with_name('resources') / 'plant_evidence_policy_v1.json'
RECORD_FIELDS = (
    'raw_record_id', 'snapshot_id', 'source_locator', 'source_study_id', 'source_lineage_id',
    'assay_id', 'assay_context_id', 'result_slot', 'primary_snapshot_id', 'primary_citation',
    'primary_locator',
    'evidence_class', 'plant_species', 'cultivar', 'endpoint', 'tissue', 'medium',
    'control_basis', 'vehicle',
    'duration', 'duration_unit', 'dose', 'dose_unit', 'dose_basis', 'native_substance',
    'tested_form', 'full_key', 'connectivity', 'scaffold', 'canonical_structure',
    'identity_status', 'identity_locator', 'origin_status', 'response_availability',
    'native_value', 'native_qualifier', 'native_unit', 'native_result_text',
    'native_control_value', 'native_control_qualifier', 'native_control_unit',
    'native_control_text', 'control_locator', 'response_basis', 'direction',
    'replicate_count', 'reported_variance', 'variance_kind', 'reviewer', 'reviewed_at',
    'duplicate_of', 'review_decision', 'review_decision_reason',
)
REVIEW_FIELDS = (
    'source_study_id', 'source_lineage_id', 'assay_id', 'assay_context_id', 'result_slot',
    'primary_citation', 'primary_locator', 'plant_species', 'endpoint', 'tissue',
    'control_basis', 'dose_unit', 'dose_basis', 'duration_unit', 'reviewer', 'reviewed_at',
)
SOURCE_FIELDS = (
    'snapshot_id', 'source_database', 'release', 'retrieved_at', 'status',
    'path', 'sha256', 'url', 'access_status', 'failure_reason',
)
REVERSE = {'<': '>', '<=': '>=', '>': '<', '>=': '<=', '=': '='}
DOSE_AXES = {
    'molar': {'M', 'mM', 'uM', 'nM'},
    'mass_per_volume': {'g/L', 'mg/L', 'ug/L', 'ug/mL', 'mg/mL'},
    'volume_per_volume': {'uL/mL'},
    'mass_per_disc': {'ug/disc'},
    'mass_per_area': {'g/ha', 'kg/ha', 'mg/m2'},
    'mass_per_mass': {'mg/kg', 'ug/g'},
}
MEASUREMENT_FIELDS = {
    **dict.fromkeys(RECORD_FIELDS, pl.String),
    'observation_id': pl.String, 'disposition': pl.String, 'reason': pl.String,
    'raw_sha256': pl.String, 'raw_snapshot_path': pl.String, 'source_database': pl.String,
    'database_release': pl.String, 'primary_sha256': pl.String, 'normalized_inhibition_percent': pl.Float64,
    'normalized_qualifier': pl.String, 'transformation_id': pl.String, 'derived_band': pl.String,
}


def _text_record(row, keys):
    if unknown := row.keys() - set(keys):
        raise ValueError(f'Unknown fields: {sorted(unknown)}')
    if any(not isinstance(v, str) for v in row.values()):
        raise ValueError('Native and review fields must be strings')
    return {key: row.get(key, '') for key in keys}


def verify_sources(source_rows, root):
    sources, hashes = {}, {}
    for raw in source_rows:
        source = _text_record(raw, SOURCE_FIELDS)
        sid = source['snapshot_id']
        if not sid or sid in sources or not source['source_database'] or not source['retrieved_at']:
            raise ValueError('Source registry needs distinct IDs, providers and retrieval times')
        if source['status'] not in {'retrieved', 'failed'}:
            raise ValueError(f'Invalid source status: {sid}')
        if source['status'] == 'retrieved' and not all(
            source[key] for key in ('path', 'sha256', 'release', 'access_status')
        ):
            raise ValueError(f'Incomplete retrieved snapshot metadata: {sid}')
        if source['status'] == 'failed' and not source['failure_reason']:
            raise ValueError(f'Failed source has no reason: {sid}')
        if source['path'] or source['sha256']:
            path = (root / source['path']).resolve()
            if not path.is_relative_to(root) or not path.is_file() or sha256(path) != source['sha256']:
                raise ValueError(f'Snapshot missing or hash mismatch: {sid}')
            hashes[path.as_posix()] = source['sha256']
        sources[sid] = source
    return sources, hashes


def _normalize(row):
    value = finite(row['native_value'])
    qualifier = row['native_qualifier']
    if value is None:
        return 'missing_or_nonnumeric_response', None, '', ''
    if qualifier not in REVERSE:
        return 'unsupported_qualifier_or_response_unit', None, '', ''
    basis, direction = row['response_basis'], row['direction']
    if basis == 'treated_control_ratio':
        control = finite(row['native_control_value'])
        endpoint = row['endpoint']
        is_length = endpoint == 'root_length' and row['native_unit'] in {'cm', 'mm'}
        is_germination = (endpoint == 'germination_fraction' and row['native_unit'] == '%'
                          and value <= 100 and control is not None and control <= 100)
        if (not (is_length or is_germination)
                or row['native_unit'] != row['native_control_unit']
                or row['native_control_qualifier'] != '=' or not row['control_locator'].strip()
                or value < 0 or control is None or control <= 0):
            return 'missing_or_incompatible_native_control', None, '', ''
        tested = Decimal(row['native_value'])
        reference = Decimal(row['native_control_value'])
        inhibition = finite(100 * (reference - tested) / reference)
        if inhibition is None:
            return 'unsupported_native_ratio', None, '', ''
        transform = ('root_length_ratio_of_reported_means' if is_length
                     else 'germination_ratio_of_reported_percentages')
        return '', inhibition, REVERSE[qualifier], transform
    if row['native_unit'] != '%':
        return 'unsupported_qualifier_or_response_unit', None, '', ''
    if basis == 'percent_control' and value >= 0:
        expected = 'decrease' if value < 100 else 'increase' if value > 100 else 'unchanged'
        if direction == expected:
            return '', 100 - value, REVERSE[qualifier], 'percent_control_complement'
    if basis == 'percent_change' and direction == 'increase' and value >= 0:
        return '', -value, REVERSE[qualifier], 'percent_increase_negation'
    if basis == 'percent_change' and direction == 'decrease' and 0 <= value <= 100:
        return '', value, qualifier, 'percent_decrease_identity'
    if basis == 'percent_inhibition' and value <= 100:
        return '', value, qualifier, 'signed_inhibition_identity'
    return 'unresolved_response_basis_or_direction', None, '', ''


def _eligible(row, source, primary, *, strict=False):
    if row['review_decision'] in {'reject', 'quarantine'}:
        return {'reject': 'rejected', 'quarantine': 'quarantined'}[row['review_decision']], 'scientific_review_hold'
    if strict and row['review_decision'] != 'accept':
        return 'quarantined', 'explicit_acceptance_required'
    if source['status'] == 'failed':
        return 'quarantined', 'source_unavailable'
    if row['evidence_class'] in {'nonplant', 'predicted', 'inferred'}:
        return 'rejected', 'outside_measured_plant_scope'
    if row['response_availability'] == 'control_reference':
        return 'rejected', 'native_control_reference'
    if row['response_availability'] in {'not_tested', 'not_reported'}:
        return 'quarantined', row['response_availability']
    if primary.get('status') != 'retrieved':
        return 'quarantined', 'primary_source_unavailable'
    if (row['evidence_class'] != 'measured' or row['response_availability'] != 'observed'
            or not all(row[field].strip() for field in REVIEW_FIELDS)):
        return 'quarantined', 'incomplete_primary_review_or_context'
    if row['identity_status'] != 'exact_tested_form' or not all(
        row[field].strip() for field in ('tested_form', 'identity_locator', 'canonical_structure', 'scaffold')
    ):
        return 'quarantined', 'unresolved_exact_tested_form'
    identity = structure(row['canonical_structure'])
    if (identity['identity_status'] != 'valid'
            or (row['full_key'], row['connectivity'], row['scaffold']) !=
            (identity['full_key'], identity['connectivity'], identity['scaffold'])):
        return 'quarantined', 'unresolved_exact_tested_form'
    dose, duration = finite(row['dose']), finite(row['duration'])
    if (dose is None or dose <= 0 or duration is None or duration <= 0
            or row['dose_unit'] not in DOSE_AXES.get(row['dose_basis'], ())
            or row['duration_unit'] not in {'min', 'h', 'd'}):
        return 'quarantined', 'unresolved_scalar_dose_or_duration'
    return 'accepted', 'verified_quantitative_response'


def curate(candidates, sources, *, high, low, strict=False):
    """Preserve each native row with a disposition and traceable response transform."""
    records, slots = {}, set()
    for candidate in candidates:
        row = _text_record(candidate, RECORD_FIELDS)
        rid = row['raw_record_id']
        if not rid or rid in records or not row['source_locator'].strip():
            raise ValueError('Candidate needs a unique raw record ID and a native locator')
        if row['snapshot_id'] not in sources:
            raise ValueError(f'Unknown snapshot for {rid}')
        if row['primary_snapshot_id'] and row['primary_snapshot_id'] not in sources:
            raise ValueError(f'Unknown primary snapshot for {rid}')
        if (row['review_decision'] not in {'', 'accept', 'reject', 'quarantine'}
                or row['review_decision'] and not row['review_decision_reason'].strip()):
            raise ValueError(f'Invalid explicit review decision for {rid}')
        records[rid] = row

    audit = []
    for rid, row in sorted(records.items()):
        source = sources[row['snapshot_id']]
        primary = sources.get(row['primary_snapshot_id'], {})
        status, reason = _eligible(row, source, primary, strict=strict)
        observation_id, value, qualifier, transform, band = '', None, '', '', 'unknown'
        if target := row['duplicate_of']:
            canonical = records.get(target)
            if (not row['source_lineage_id'] or not canonical or target == rid
                    or canonical['duplicate_of']
                    or any(row[key] != canonical[key] for key in
                           ('source_lineage_id', 'assay_context_id', 'result_slot',
                            'full_key', 'plant_species', 'endpoint'))):
                raise ValueError(f'Invalid mirror link for {rid}')
            status, reason = 'rejected', 'mirrored_observation'
        elif status == 'accepted':
            error, value, qualifier, transform = _normalize(row)
            if error:
                status, reason = 'quarantined', error
            else:
                slot = tuple(row[name] for name in ('source_lineage_id', 'assay_context_id', 'result_slot'))
                if slot in slots:
                    raise ValueError(f'Duplicate primary observation slot requires an explicit mirror link: {rid}')
                slots.add(slot)
                observation_id = hashlib.sha256(json.dumps(slot).encode()).hexdigest()
                label = inhibition_label(value, qualifier, high = high, low = low)
                band = {0: 'low', 1: 'high', None: 'intermediate' if qualifier == '=' else 'unknown'}[label]
        audit.append({
            **row, 'observation_id': observation_id, 'disposition': status, 'reason': reason,
            'raw_sha256': source['sha256'], 'raw_snapshot_path': source['path'],
            'primary_sha256': primary.get('sha256', ''),
            'source_database': source['source_database'], 'database_release': source['release'],
            'normalized_inhibition_percent': value, 'normalized_qualifier': qualifier,
            'transformation_id': transform, 'derived_band': band,
        })
    return audit


def run(review, snapshot_root, output, *, strict=False):
    review, snapshot_root, output = (Path(p).resolve() for p in (review, snapshot_root, output))
    policy_path = POLICY.with_name('plant_evidence_policy_v2.json') if strict else POLICY
    review_bytes, policy_bytes = review.read_bytes(), policy_path.read_bytes()
    draft, policy = json.loads(review_bytes), json.loads(policy_bytes)
    sources, inputs = verify_sources(draft['sources'], snapshot_root)
    audit = curate(draft['candidates'], sources, **policy['descriptive_bands'], strict=strict)
    analysis_dir = Path(__file__).resolve().parent
    inputs.update({p.as_posix(): sha256(p) for p in [
        Path(__file__), analysis_dir / 'accepted_plant.py', analysis_dir / 'data_sprint.py',
        analysis_dir / 'evidence_release.py',
        analysis_dir / 'uv.lock', analysis_dir.parent / 'pipeline/uv.lock',
    ]})
    inputs[review.as_posix()] = hashlib.sha256(review_bytes).hexdigest()
    inputs[policy_path.as_posix()] = hashlib.sha256(policy_bytes).hexdigest()
    table = pl.DataFrame(audit, schema = MEASUREMENT_FIELDS)
    accepted = table.filter(pl.col('disposition') == 'accepted')
    studies = table.filter(pl.col('source_lineage_id') != '').select(
        'source_lineage_id', 'assay_context_id', 'primary_citation', 'source_study_id',
        'snapshot_id',
    ).group_by('source_lineage_id', 'assay_context_id').agg(
        pl.col('primary_citation', 'source_study_id', 'snapshot_id').unique().sort().str.join(' | '),
    ).sort('source_lineage_id', 'assay_context_id')
    output.mkdir(parents = True, exist_ok = False)
    (output / 'source_registry.jsonl').write_text(
        ''.join(json.dumps(sources[sid], sort_keys = True) + '\n' for sid in sorted(sources)),
        encoding = 'utf-8',
    )
    accepted.write_parquet(output / 'plant_measurements.parquet')
    table.write_csv(output / 'plant_measurements.audit.csv')
    studies.write_csv(output / 'plant_studies.csv')
    table.select('raw_record_id', 'observation_id', 'snapshot_id', 'source_locator', 'disposition',
                 'reason', 'duplicate_of', 'identity_status', 'identity_locator',
                 'reviewer', 'reviewed_at', 'review_decision',
                 'review_decision_reason').write_csv(output / 'plant_evidence_decisions.csv')
    if any(sha256(path) != digest for path, digest in inputs.items()):
        raise ValueError('An input changed during plant evidence publication')
    git_sha = subprocess.run(['git', '-C', str(analysis_dir), 'rev-parse', 'HEAD'],
                             capture_output = True, text = True, check = False).stdout.strip()
    manifest = {
        'schema_version': 1,
        'policy_version': policy['version'],
        'explicit_acceptance_required': strict, 'release': output.name,
        'policy_sha256': inputs[policy_path.as_posix()], 'git_sha': git_sha or None,
        'python': sys.version.split()[0], 'polars': pl.__version__,
        'command': ['plant_evidence_release.py', str(review), str(snapshot_root), str(output)],
        'inputs': inputs, 'candidate_rows': table.height, 'accepted_rows': accepted.height,
        'dispositions': dict(Counter(r['disposition'] for r in audit)),
        'reasons': dict(Counter(r['reason'] for r in audit)),
        'accepted_bands': dict(Counter(accepted['derived_band'])),
        'accepted_structure_count': accepted['full_key'].n_unique(),
        'accepted_lineage_count': accepted['source_lineage_id'].n_unique(),
        'products': {p.name: sha256(p) for p in sorted(output.iterdir())},
        'limits': 'Review assertions require source adjudication. Bands describe individual assay contexts.',
    }
    (output / 'manifest.json').write_text(json.dumps(manifest, indent = 2) + '\n', encoding = 'utf-8')
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description = __doc__)
    for name in ('review', 'snapshot_root', 'output'):
        parser.add_argument(name, type = Path)
    parser.add_argument('--strict', action='store_true', help='Version 2: require explicit acceptance')
    args = parser.parse_args()
    print(json.dumps(run(args.review, args.snapshot_root, args.output, strict=args.strict), indent = 2))
