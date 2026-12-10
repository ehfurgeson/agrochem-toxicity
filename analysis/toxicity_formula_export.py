"""Export exact classifier formula features and frozen toxicity partitions once."""

import argparse
import json
import re
import xml.etree.ElementTree as ET
import zipfile
from functools import cache
from pathlib import Path

import numpy as np
from rdkit import Chem
from rdkit.Chem import Crippen, rdMolDescriptors

from allelochemical_release import dump, release, table
from data_sprint import read_csv
from evidence_models import merged_groups
from evidence_release import FEATURES, ld50_bin
from formula import FORMULA_FEATURES, formula_features
from toxicity_expansion_aquatic import protect
from toxicity_expansion_models import (
    ACCEPTED,
    AQUATIC,
    IDENTITIES,
    OTHER,
    baseline,
    protected_training,
)

ROOT = Path(__file__).resolve().parents[1]
EXPANSION = ROOT / 'experiments/data_acquisition/toxicity-expansion-2026-12-09'
REFERENCE = [*FEATURES, 'logp']


def legacy_smiles(path, sheet):
    """Read only literal identity cells; unrelated descriptive cells are not inputs."""
    ns = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    with zipfile.ZipFile(path) as archive:
        book = ET.fromstring(archive.read('xl/workbook.xml'))
        rels = {r.attrib['Id']: r.attrib['Target'] for r in
                ET.fromstring(archive.read('xl/_rels/workbook.xml.rels'))}
        names = {s.attrib['name']: s.attrib[
            '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id']
            for s in book.find('m:sheets', ns)}
        target = rels[names[sheet]]
        member = target.lstrip('/') if target.startswith('/') else 'xl/' + target
        strings = []
        if 'xl/sharedStrings.xml' in archive.namelist():
            strings = [''.join(e.itertext()) for e in
                       ET.fromstring(archive.read('xl/sharedStrings.xml')).findall('m:si', ns)]
        column = None
        with archive.open(member) as stream:
            for _, row in ET.iterparse(stream, events=('end',)):
                if row.tag != '{' + ns['m'] + '}row':
                    continue
                values = {}
                for cell in row.findall('m:c', ns):
                    col = re.match(r'[A-Z]+', cell.attrib['r'])[0]
                    if column is not None and col != column:
                        continue
                    if cell.find('m:f', ns) is not None or cell.attrib.get('t') == 'e':
                        raise ValueError('Literal SMILES cells required')
                    value = cell.find('m:v', ns)
                    value = value.text if value is not None else None
                    if cell.attrib.get('t') == 's' and value is not None:
                        value = strings[int(value)]
                    elif cell.attrib.get('t') == 'inlineStr':
                        value = ''.join(cell.find('m:is', ns).itertext())
                    values[col] = value
                if column is None:
                    found = [col for col, value in values.items() if value == 'SMILES']
                    if len(found) != 1:
                        raise ValueError('One SMILES column required')
                    column = found[0]
                elif values.get(column):
                    yield values[column]
                row.clear()


@cache
def composition(smiles, full_key):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None or Chem.MolToInchiKey(mol) != full_key:
        raise ValueError('Formula identity differs from the frozen exact structure')
    formula = rdMolDescriptors.CalcMolFormula(mol)
    return formula, formula_features(formula), Crippen.MolLogP(mol)


def task(task_id, endpoint, cohort, parts, kind='regression', condition='current', unit='',
         reference_logp=False):
    rows = []
    for ordinal, r in enumerate(cohort):
        formula, values, logp = composition(r['smiles'], r['full_key'])
        rows.append({
            'row_id': r.get('observation_id') or r['full_key'], 'full_key': r['full_key'],
            'connectivity': r['connectivity'], 'scaffold': r['scaffold'],
            'study': r.get('source_lineage_id', ''), 'target': float(r['target']),
            'formula': formula, 'formula_status': values['formula_status'],
            'features': [values[f] for f in FORMULA_FEATURES] + [r[f] for f in FEATURES] + [logp],
        })
    if len({r['row_id'] for r in rows}) != len(rows):
        raise ValueError('Duplicate toxicity row identifiers')
    groups = merged_groups(cohort).tolist()
    for r, group in zip(rows, groups, strict=True):
        r['chemical_group'] = group
    for part in parts:
        a, b = part['train'], part['test']
        if (not a or not b or len(set(a)) != len(a) or len(set(b)) != len(b) or set(a) & set(b)
                or {groups[i] for i in a} & {groups[i] for i in b}):
            raise ValueError(f'Invalid membership or protected chemical overlap: {task_id} fold {part["fold"]}: '
                             f'{len(a)}/{len(b)}; groups { {groups[i] for i in a} & {groups[i] for i in b} }')
        if part.get('protect_study') and {rows[i]['study'] for i in a} & {
                rows[i]['study'] for i in b}:
            raise ValueError('Protected study overlap')
        if kind == 'classification' and len({rows[i]['target'] for i in a}) < 2:
            raise ValueError('A classification training fold has fewer than two classes')
    return {'task_id': task_id, 'endpoint': endpoint, 'kind': kind, 'condition': condition,
            'unit': unit, 'rows': rows, 'partitions': parts,
            'reference_columns': REFERENCE if reference_logp else FEATURES,
            'formula_columns': FORMULA_FEATURES,
            'formula_missing_rows': sum(r['formula_status'] != 'valid' for r in rows)}


def mammalian(expanded):
    frozen, fold_map, paths = baseline(extra_identities=expanded)
    result = []
    for endpoint in sorted({r['endpoint'] for r in frozen}):
        old = [r for r in frozen if r['endpoint'] == endpoint]
        current = [r for r in expanded if r['endpoint'] == endpoint]
        same = ({r['full_key']: float(r['target']) for r in old}
                == {r['full_key']: float(r['target']) for r in current})
        conditions = [('legacy_and_current', old)] if same else [('legacy', old), ('expanded', current)]
        for condition, panel in conditions:
            index = {r['full_key']: i for i, r in enumerate(panel)}
            parts = []
            for fold in sorted({fold_map[endpoint, r['full_key']] for r in old}):
                held = {r['full_key'] for r in old if fold_map[endpoint, r['full_key']] == fold}
                parts.append({'fold': fold, 'protocol': 'frozen_chemical',
                              'train': protected_training(old, panel, held),
                              'test': [index[r['full_key']] for r in old if r['full_key'] in held]})
            result.append(task(endpoint + '__' + condition, endpoint, panel, parts,
                               condition=condition, unit=old[0]['unit']))
            if endpoint == 'rat_oral_ld50':
                labels = {r['full_key']: int(r['ld50_bin']) for r in read_csv(
                    ACCEPTED / 'toxicity-v2/frozen_A_compounds.csv')}
                bins = [{**r, 'target': labels.get(r['full_key'], ld50_bin(float(r['target'])))}
                        for r in panel]
                result.append(task('rat_oral_ld50_bins__' + condition, 'rat_oral_ld50_bins',
                                   bins, parts, kind='classification', condition=condition,
                                   unit='fixed 1080/3400 mg/kg categories'))
    return result, paths


def legacy_binary(expanded):
    targets = [r for r in read_csv(OTHER / 'targets.csv') if r['unit'] == 'binary']
    predictions = read_csv(OTHER / 'held_out_predictions.csv')
    folds = {(r['endpoint'], r['full_key']): int(r['fold']) for r in predictions}
    identities = {r['full_key']: r for r in read_csv(IDENTITIES) if r['identity_status'] == 'valid'}
    identities.update({r['full_key']: r for r in expanded})
    wanted = {r['full_key'] for r in targets} - identities.keys()
    inputs = [OTHER / 'targets.csv', OTHER / 'held_out_predictions.csv', IDENTITIES]
    # No descriptor/fingerprint recomputation is needed merely to recover legacy identities.
    for name, sheet in [('skin_sensitization', 'Data_invivo'), ('cancer', 'Data'),
                        ('endocrine', 'Data_invivo'), ('endocrine', 'Data_invitro'),
                        ('eye_irritation', 'Data'), ('skin_irritation', 'Data_invitro')]:
        if not wanted:
            break
        path = ROOT / 'data_imports/NICE' / (name + '.xlsx')
        inputs.append(path)
        for smiles in legacy_smiles(path, sheet):
            mol = Chem.MolFromSmiles(smiles)
            if mol is None:
                continue
            key = Chem.MolToInchiKey(mol)
            if key in wanted:
                from evidence_release import structure
                identities[key] = structure(smiles)
                wanted.remove(key)
    if wanted:
        raise ValueError('Legacy structures not recoverable: ' + ';'.join(sorted(wanted)))
    result, no_fit = [], []
    for endpoint in sorted({r['endpoint'] for r in targets}):
        panel = [{**identities[r['full_key']], **r} for r in targets if r['endpoint'] == endpoint]
        if not all((endpoint, r['full_key']) in folds for r in panel):
            no_fit.append({'endpoint': endpoint, 'condition': 'legacy', 'rows': len(panel),
                           'reason': 'No historical accepted fit/folds; original AR agonist had '
                                     '14 positive cases, below its 15-case requirement.'})
            continue
        parts = [{'fold': fold, 'protocol': 'frozen_chemical',
                  'train': protected_training(panel, panel, {r['full_key'] for r in panel
                              if folds[endpoint, r['full_key']] == fold}),
                  'historical_train_n': sum(folds[endpoint, r['full_key']] != fold for r in panel),
                  'test': [i for i, r in enumerate(panel) if folds[endpoint, r['full_key']] == fold]}
                 for fold in sorted({folds[endpoint, r['full_key']] for r in panel})]
        result.append(task(endpoint + '__legacy', endpoint, panel, parts, kind='classification',
                           condition='legacy', unit='binary call'))
    return result, no_fit, inputs


def aquatic(expansion):
    current = read_csv(expansion / 'aquatic-models-v2/expanded_series.csv')
    frozen = read_csv(AQUATIC / 'study_series.csv')
    external = read_csv(AQUATIC / 'external_holdout.csv')
    members = read_csv(AQUATIC / 'memberships.csv')
    result, no_fit = [], []
    for basis in ('nominal', 'measured'):
        for condition, rows in [('legacy', frozen), ('expanded', current)]:
            panel = [r for r in rows if r['basis'] == basis] + (external if basis == 'nominal' else [])
            if basis != 'nominal':
                no_fit.append({'endpoint': 'daphnia_' + basis, 'condition': condition,
                               'rows': len(panel), 'reason': 'No saved original joint-fold '
                               'evaluation; original measured cohort has only three series.'})
                continue
            ids = {r['observation_id']: i for i, r in enumerate(panel)}
            cohort = [r for r in panel if r not in external]
            parts = []
            for fold in range(5):
                held_ids = {r['observation_id'] for r in members if r['basis'] == basis
                            and r['protocol'] == 'joint' and int(r['fold']) == fold}
                test = [r for r in frozen if r['observation_id'] in held_ids]
                train = protect(protect(cohort, external), test)
                parts.append({'fold': fold, 'protocol': 'frozen_joint',
                              'train': [ids[r['observation_id']] for r in train],
                              'test': [ids[r['observation_id']] for r in test],
                              'protect_study': True, 'inverse_compound_weight': True})
            parts.append({'fold': 0, 'protocol': 'external_study_and_scaffold',
                          'train': [ids[r['observation_id']] for r in protect(cohort, external)],
                          'test': [ids[r['observation_id']] for r in external],
                          'protect_study': True, 'inverse_compound_weight': True})
            result.append(task('daphnia_' + basis + '__' + condition, 'daphnia_' + basis, panel,
                               parts, condition=condition, unit='log10(mg/L)', reference_logp=True))
    no_fit.append({'endpoint': 'daphnia_unknown_basis', 'condition': 'expanded',
                   'rows': sum(r['basis'] == 'unknown' for r in current),
                   'reason': 'Evidence-only unknown basis is not pooled into trained endpoint cohorts.'})
    return result, no_fit, [expansion / 'aquatic-models-v2/expanded_series.csv',
                           *(AQUATIC / p for p in ('study_series.csv', 'external_holdout.csv',
                                                  'memberships.csv'))]


def run(output, expansion=EXPANSION):
    expansion = Path(expansion)
    input_cohort = expansion / 'mammalian-final-models-v1/expanded_cohorts.csv'
    expanded = read_csv(input_cohort)
    tasks, inputs = mammalian(expanded)
    other, no_fit, paths = legacy_binary(expanded)
    tasks.extend(other); inputs.extend(paths)
    water, excluded, paths = aquatic(expansion)
    tasks.extend(water); no_fit.extend(excluded); inputs.extend(paths)
    inputs.extend([input_cohort, Path(__file__), ROOT / 'analysis/formula.py',
                   ROOT / 'analysis/pycaret_benchmark/pyproject.toml',
                   ROOT / 'analysis/pycaret_benchmark/uv.lock'])
    inventory = []
    with release(output, sorted(set(inputs))) as dest:
        for data in tasks:
            folder = dest / data['task_id']; folder.mkdir()
            matrix = np.array([[float(v) if v is not None else np.nan for v in r.pop('features')]
                               for r in data['rows']], dtype=np.float64)
            np.savez_compressed(folder / 'features.npz', x=matrix,
                                y=np.array([r['target'] for r in data['rows']]))
            data['columns'] = [*FORMULA_FEATURES, *REFERENCE]
            dump(folder / 'design.json', data)
            inventory.append({'task_id': data['task_id'], 'endpoint': data['endpoint'],
                              'condition': data['condition'], 'kind': data['kind'],
                              'rows': len(data['rows']), 'partitions': len(data['partitions']),
                              'formula_missing_rows': data['formula_missing_rows'],
                              'scored_cases': len({i for p in data['partitions'] for i in p['test']})})
        table(dest / 'inventory.csv', inventory, list(inventory[0]))
        table(dest / 'no_fit.csv', no_fit, ['endpoint', 'condition', 'rows', 'reason'])
        dump(dest / 'design.json', {'tasks': [r['task_id'] for r in inventory],
                                   'formula_columns': FORMULA_FEATURES,
                                   'scope': 'Current and frozen numeric endpoints, legacy binary '
                                   'calls and fixed oral LD50 categories. No label changes, tuning '
                                   'or model promotion. Unsupported formulas are imputed in training.'})
    return inventory


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--expansion', type=Path, default=EXPANSION)
    print(json.dumps(run(**vars(parser.parse_args())), indent=2))
