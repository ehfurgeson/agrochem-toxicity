"""Benchmark 48-hour Daphnia magna immobilization with protected holdouts."""

import argparse
import json
import math
import re
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path
from statistics import median
from xml.etree import ElementTree
from zipfile import ZipFile

import numpy as np
from agrotox.ecotox_inventory import REQUIRED, digest, keyed, members, rows
from agrotox.ecotox_selected import DICTIONARIES, normalize, policies_from, policy_reasons
from rdkit import Chem
from rdkit.Chem import Crippen
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from evidence_models import SEED, merged_groups, read, regression_metrics
from evidence_release import FEATURES, structure, write_csv
from plant_splits import freeze_splits

ROOT = Path(__file__).resolve().parent.parent
POLICIES = ROOT / 'pipeline/examples/ecotox_policies.yaml'
POLICY = 'daphnia_immobilization_ec50_48h'
EXTERNAL = Path(__file__).with_name('resources') / 'daphnia_kuster_holdout_v1.json'
TABLE = 'tb002'
BASES = {'M': 'measured', 'U': 'nominal'}


def _cas(value):
    return value.replace('-', '').strip().lstrip('0')


@cache
def _identity(smiles):
    values = structure(smiles)
    if values.get('identity_status') != 'valid':
        return None
    molecule = Chem.MolFromSmiles(smiles)
    if (not any(atom.GetAtomicNum() == 6 for atom in molecule.GetAtoms())
            or any(center.specified == Chem.StereoSpecified.Unspecified
                   for center in Chem.FindPotentialStereo(molecule))):
        return None
    return {**values, 'logp': Crippen.MolLogP(molecule)}


def _identity_catalog(catalog, wanted):
    candidates = defaultdict(dict)
    for row in catalog:
        if row['source'] != 'OPERA_CATMoS_bulk':
            continue
        source = json.loads(row['source_record_json'])
        key = (row['dtxsid'], _cas(source.get('CASRN', '')))
        if key in wanted and key[0] and key[1] and row['original_smiles']:
            original = structure(row['original_smiles'])
            candidates[key][original.get('full_key', '')] = row['original_smiles']
    accepted = {}
    for key, forms in candidates.items():
        if len(forms) == 1:
            full_key, smiles = next(iter(forms.items()))
            identity = _identity(smiles)
            if full_key and identity:
                accepted[key] = identity
    return accepted


def bulk_rows(archive, catalog, holdout, *, citation_audit=False):
    rule = policies_from(POLICIES)[POLICY]
    audit, admitted = Counter(), []
    with ZipFile(archive) as source:
        mapping = members(source)
        species = keyed(source, mapping['validation/species.txt'], REQUIRED['validation/species.txt'],
                        'species_number')
        chemicals = keyed(source, mapping['validation/chemicals.txt'],
                          REQUIRED['validation/chemicals.txt'], 'cas_number')
        references = keyed(source, mapping['validation/references.txt'],
                            REQUIRED['validation/references.txt'], 'reference_number')
        prefix = mapping['tests.txt'].rsplit('/', 1)[0]
        dictionaries = {
            name: {row['code'].strip(): row['description'] for _, row in rows(
                source, f'{prefix}/validation/{name}_codes.txt', {'code', 'description'},
            )} for name in DICTIONARIES
        }
        tests = {test['test_id']: (line, test)
                 for line, test in rows(source, mapping['tests.txt'], REQUIRED['tests.txt'])
                 if species[test['species_number']]['latin_name'].casefold() == 'daphnia magna'}
        tested = {test['test_cas'] for _, test in tests.values()}
        identity_keys = {cas: (chemicals[cas]['dtxsid'], _cas(cas)) for cas in tested}
        identities = _identity_catalog(catalog, set(identity_keys.values()))
        for line, result in rows(source, mapping['results.txt'], REQUIRED['results.txt']):
            if result['test_id'] not in tests or (result['endpoint'], result['effect'],
                                                 result['measurement']) != ('EC50', 'ITX', 'IMBL'):
                continue
            audit['native_endpoint_rows'] += 1
            test_line, test = tests[result['test_id']]
            ref = references[test['reference_number']]
            doi, year = ref['doi'].strip().casefold(), ref['publication_year'].strip()
            if ((bool(doi) if citation_audit else not doi.startswith('10.')) or not year.isdecimal()
                    or int(year) >= holdout['publication_year']):
                audit['held_study_identity_or_time'] += 1
                continue
            identity_key = identity_keys[test['test_cas']]
            identity = identities.get(identity_key)
            if not identity:
                audit['held_structure_identity'] += 1
                continue
            if test['exposure_type'] != 'S':
                audit['held_nonstatic'] += 1
                continue
            observation_id = 'ecotox:' + result['result_id']
            native = {
                'source_result_id': observation_id, 'source_chemical_id': test['test_cas'],
                **{name + '_json': json.dumps(value) for name, value in (
                    ('result', result), ('test', test), ('species', species[test['species_number']]),
                )},
            }
            usable = [slot for slot in normalize(native, dictionaries)
                      if not policy_reasons(slot, rule) and slot['concentration_type'] == 'A'
                      and slot['unit_raw'] in {'mg/L', 'ug/L'} and slot['qualifier'] == '='
                      and slot['value'] is not None and slot['exposure_hours'] in {None, 48}]
            if len(usable) != 1:
                audit['held_endpoint_context_or_multiple_slots'] += 1
                continue
            slot = usable[0]
            citation = {
                'citation_title': ref['title'], 'citation_author': ref['author'],
                'citation_source': ref['source'],
            } if citation_audit else {}
            admitted.append({
                **identity, 'observation_id': observation_id, 'source_lineage_id': doi,
                'reference_number': test['reference_number'], 'year': year,
                'source_locator': f"{mapping['results.txt']}:{line}:conc{slot['slot']}",
                'test_locator': f"{mapping['tests.txt']}:{test_line}",
                'cas': identity_key[1], 'dtxsid': identity_key[0],
                'basis': BASES[slot['chemical_analysis']], 'value_mg_l': slot['value'],
                'native_unit': slot['unit_raw'], 'exposure_hours_reported': slot['exposure_hours'],
                **citation,
            })
            status = 'needs_citation_' if citation_audit else 'admitted_'
            audit[status + BASES[slot['chemical_analysis']]] += 1
    return admitted, dict(audit)


def external_rows(path, review):
    if digest(path) != review['sha256']:
        raise ValueError('Expected the reviewed Küster JATS snapshot')
    table = ElementTree.parse(path).find(f".//table-wrap[@id='{TABLE}']")
    if table is None:
        raise ValueError('Reviewed Table 2 is missing')
    header = [''.join(cell.itertext()) for cell in table.findall('.//thead/tr/th')]
    if len(header) != 7 or not header[5].startswith('OECD202 standard (this study)'):
        raise ValueError('Unexpected conventional assay column')
    by_cas = {row['cas']: row for row in review['structures']}
    records = []
    for index, row in enumerate(table.findall('.//tbody/tr'), 1):
        fields = [' '.join(' '.join(cell.itertext()).split()) for cell in row]
        cas = fields[1].split()[0]
        if cas not in by_cas:
            continue
        identity = _identity(by_cas[cas]['smiles'])
        pattern = r'(\d+(?:\.\d+)?)\s+(\d+(?:\.\d+)?)'
        match = re.fullmatch(pattern, fields[5])
        if not identity or not match:
            raise ValueError(f'Nonexact reviewed holdout row: {cas}')
        value, molar = map(float, match.groups())
        if not math.isclose(1000 * value / identity['molecular_weight'], molar, rel_tol = 0.02):
            raise ValueError(f'Incorrect mass-unit column or test structure: {cas}')
        records.append({
            **identity, 'observation_id': 'kuster:' + cas, 'source_lineage_id': review['doi'],
            'source_locator': f'{TABLE}/tbody/row[{index}]/cell[6]', 'cas': _cas(cas),
            'basis': 'nominal', 'value_mg_l': value, 'year': review['publication_year'],
        })
    if {row['observation_id'] for row in records} != {'kuster:' + cas for cas in by_cas}:
        raise ValueError('Reviewed holdout structures are missing')
    return records


def study_points(records):
    """Collapse duplicate numerical values only within a study–structure series."""
    buckets = defaultdict(list)
    for row in records:
        if not row['source_lineage_id']:
            raise ValueError('A verified study lineage is required for aggregation')
        buckets[row['source_lineage_id'], row['full_key'], row['basis']].append(row)
    output = []
    for _, group in sorted(buckets.items()):
        representative = group[0]
        output.append({
            **representative,
            'observation_id': representative['observation_id'] + ':series',
            'target': median({math.log10(row['value_mg_l']) for row in group}),
            'source_observation_ids': '|'.join(sorted(row['observation_id'] for row in group)),
        })
    return output


def link_citations(rows, review, archive_digest):
    if review['archive_sha256'] != archive_digest:
        raise ValueError('Citation review is bound to a different archive snapshot')
    by_result = {row['observation_id']: row for row in rows}
    linked = []
    seen = set()
    for decision in review['links']:
        result = decision['observation_id']
        row = by_result.get(result)
        if (not row or result in seen or row['source_lineage_id']
                or row['reference_number'] != decision['reference_number']
                or row['basis'] != decision['basis'] or row['value_mg_l'] != decision['value_mg_l']
                or not decision['doi'].startswith('10.') or not decision['locator']):
            raise ValueError(f'Recovered citation does not match the reviewed archive result: {result}')
        seen.add(result)
        linked.append({**row, 'source_lineage_id': decision['doi'].casefold()})
    return linked


def external_split(cohort, holdout):
    if {row['source_lineage_id'] for row in cohort} & {row['source_lineage_id'] for row in holdout}:
        raise ValueError('External study lineage is present in training input')
    groups = merged_groups(cohort + holdout)
    reserved = set(groups[len(cohort):])
    return [row for row, group in zip(cohort, groups[:len(cohort)], strict = True)
            if group not in reserved]


def _fit(train, test, basis, protocol, fold):
    if len({row['full_key'] for row in train}) < 5:
        return []
    target = np.array([row['target'] for row in train])
    profiles = (
        ('median', DummyRegressor(strategy = 'median'), FEATURES),
        ('ridge', make_pipeline(StandardScaler(), Ridge(alpha = 1)), FEATURES),
        ('ridge_logp', make_pipeline(StandardScaler(), Ridge(alpha = 1)), [*FEATURES, 'logp']),
        ('forest_logp', RandomForestRegressor(n_estimators = 200, min_samples_leaf = 5,
                                             random_state = SEED, n_jobs = 2), [*FEATURES, 'logp']),
    )
    training_counts = Counter(row['full_key'] for row in train)
    weights = np.array([1 / training_counts[row['full_key']] for row in train])
    predictions = []
    for name, model, features in profiles:
        train_x = [[row[field] for field in features] for row in train]
        test_x = [[row[field] for field in features] for row in test]
        params = {'ridge__sample_weight': weights} if name.startswith('ridge') else {
            'sample_weight': weights,
        }
        model.fit(train_x, target, **params)
        predictions.extend({
            'basis': basis, 'protocol': protocol, 'fold': fold, 'profile': name,
            'observation_id': row['observation_id'], 'full_key': row['full_key'],
            'study': row['source_lineage_id'], 'observed': row['target'], 'predicted': float(value),
        } for row, value in zip(test, model.predict(test_x), strict = True))
    return predictions


def evaluate(cohort, holdout):
    assignments, predictions, support, audits = [], [], [], {}
    for basis in BASES.values():
        panel = [row for row in cohort if row['basis'] == basis]
        by_id = {row['observation_id']: row for row in panel}
        splits = freeze_splits(panel)
        audits[basis] = {'groups': splits['group_counts'], 'status': splits['status']}
        for protocol in ('scaffold_connectivity', 'study_lineage', 'joint'):
            folds = defaultdict(list)
            for member in splits['assignments']:
                if member['protocol'] == protocol:
                    folds[member['fold']].append(member['observation_id'])
            for fold, ids in sorted(folds.items()):
                test = [by_id[row_id] for row_id in ids]
                test_ids = set(ids)
                train = [row for key, row in by_id.items() if key not in test_ids]
                predictions.extend(_fit(train, test, basis, protocol, fold))
                support.append({'basis': basis, 'protocol': protocol, 'fold': fold,
                                'train_rows': len(train), 'test_rows': len(test)})
                assignments.extend({'basis': basis, 'protocol': protocol, 'fold': fold,
                                    'observation_id': row_id, 'role': 'test'} for row_id in ids)
        if basis == 'nominal':
            protocol = 'external_study_and_scaffold'
            train = external_split(panel, holdout)
            predictions.extend(_fit(train, holdout, basis, protocol, 0))
            support.append({'basis': basis, 'protocol': protocol, 'fold': 0,
                            'train_rows': len(train), 'test_rows': len(holdout)})
            assignments.extend({'basis': basis, 'protocol': protocol, 'fold': 0,
                                'observation_id': row['observation_id'], 'role': role}
                               for role, subset in (('train', train), ('test', holdout)) for row in subset)
    return assignments, predictions, support, audits


def scores(predictions):
    groups = defaultdict(list)
    for row in predictions:
        groups[row['basis'], row['protocol'], row['profile']].append(row)
    return [{
        'basis': basis, 'protocol': protocol, 'profile': profile,
        'rows': len(group), 'structures': len({row['full_key'] for row in group}),
        'studies': len({row['study'] for row in group}),
        **regression_metrics(np.array([row['observed'] for row in group]),
                             np.array([row['predicted'] for row in group])),
    } for (basis, protocol, profile), group in sorted(groups.items())]


def run(archive, catalog, external_jats, output, *, citation_review=None):
    paths = (archive, catalog, external_jats, POLICIES, EXTERNAL, Path(__file__),
             ROOT / 'analysis/plant_splits.py', ROOT / 'analysis/evidence_models.py',
             ROOT / 'analysis/evidence_release.py', ROOT / 'analysis/uv.lock',
             ROOT / 'pipeline/src/agrotox/ecotox_selected.py',
             ROOT / 'pipeline/src/agrotox/ecotox_inventory.py')
    if citation_review is not None:
        paths = (*paths, citation_review)
    inputs = {str(path.resolve()): digest(path) for path in paths}
    review = json.loads(EXTERNAL.read_bytes())
    literature = study_points(external_rows(external_jats, review))
    catalog_rows = read(catalog)
    admitted, audit = bulk_rows(archive, catalog_rows, review)
    recovered = []
    if citation_review is not None:
        missing, _ = bulk_rows(archive, catalog_rows, review, citation_audit=True)
        recovered = link_citations(missing, json.loads(citation_review.read_bytes()), inputs[str(archive.resolve())])
        admitted.extend({key: value for key, value in row.items() if not key.startswith('citation_')}
                        for row in recovered)
    study_series = study_points(admitted)
    assignments, predictions, support, groups = evaluate(study_series, literature)
    if any(digest(path) != expected for path, expected in inputs.items()):
        raise ValueError('A benchmark input changed during evaluation')
    output.mkdir(parents = True, exist_ok = False)
    tables = {
        'observations.csv': admitted, 'study_series.csv': study_series,
        'external_holdout.csv': literature, 'memberships.csv': assignments,
        'fold_support.csv': support, 'predictions.csv': predictions, 'metrics.csv': scores(predictions),
    }
    products = {}
    for filename, table in tables.items():
        if table:
            path = output / filename
            write_csv(path, table)
            products[filename] = digest(path)
    manifest = {
        'endpoint': POLICY, 'status': 'exploratory_no_promotion', 'target': 'log10(mg/L)',
        'bulk_audit': audit, 'study_series': dict(Counter(row['basis'] for row in study_series)),
        'groups': groups, 'external_studies': 1, 'external_observations': len(literature),
        'inputs': inputs, 'products': products,
    }
    if citation_review is not None:
        manifest['recovered_citation_rows'] = len(recovered)
    (output / 'manifest.json').write_text(json.dumps(manifest, indent = 2) + '\n', encoding = 'utf-8')
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description = __doc__)
    for arg in ('archive', 'catalog', 'external_jats', 'output'):
        parser.add_argument(arg, type = Path)
    parser.add_argument('--citation-review', type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.archive, args.catalog, args.external_jats, args.output,
                         citation_review=args.citation_review), indent = 2))
