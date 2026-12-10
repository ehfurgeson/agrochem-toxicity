"""Use expanded aquatic series in the existing protected Daphnia model specification."""

import argparse
import json
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import Crippen

from daphnia_transfer import _fit, scores
from data_sprint import read_csv, sha256, write_csv
from evidence_models import merged_groups
from evidence_release import FEATURES
from toxicity_expansion import DAPHNIA
from toxicity_expansion_models import AQUATIC


def numeric(row):
    return {**row, **{f: float(row[f]) for f in [*FEATURES, 'target']},
            'logp': Crippen.MolLogP(Chem.MolFromSmiles(row['smiles']))}


def as_series(row):
    return numeric({**row, 'observation_id': 'expanded:' + row['study'] + ':' + row['full_key'],
                    'source_lineage_id': row['study']})


def protect(cohort, test):
    groups = merged_groups([*cohort, *test])
    reserved = set(groups[len(cohort):])
    studies = {r['source_lineage_id'] for r in test}
    return [r for r, group in zip(cohort, groups[:len(cohort)], strict=True)
            if group not in reserved and r['source_lineage_id'] not in studies]


def run(cohorts, output, baseline=AQUATIC):
    baseline, output = Path(baseline), Path(output)
    paths = [Path(cohorts), *(baseline / n for n in [
        'study_series.csv', 'memberships.csv', 'external_holdout.csv'])]
    before = {str(p): sha256(p) for p in paths}
    frozen = [numeric(r) for r in read_csv(paths[1])]
    external = [numeric(r) for r in read_csv(paths[3])]
    by_series = {(r['source_lineage_id'], r['full_key'], r['basis']): r for r in frozen}
    for row in read_csv(cohorts):
        if row['endpoint'] == DAPHNIA:
            key = row['study'], row['full_key'], row['basis']
            if key not in by_series:
                by_series[key] = as_series(row)
    expanded = list(by_series.values())
    output.mkdir(parents=True, exist_ok=False)
    predictions, support, inventory = [], [], []
    memberships = read_csv(paths[2])
    for basis in sorted({r['basis'] for r in expanded}):
        old = [r for r in frozen if r['basis'] == basis]
        wide = [r for r in expanded if r['basis'] == basis]
        inventory.append({'basis': basis, 'original_series': len(old), 'expanded_series': len(wide),
                          'original_compounds': len({r['full_key'] for r in old}),
                          'expanded_compounds': len({r['full_key'] for r in wide}),
                          'new_series': len(wide)-len(old)})
        if basis == 'unknown':
            continue
        assignments = [r for r in memberships if r['basis'] == basis and r['protocol'] == 'joint']
        for scenario, panel in [('baseline_reproduced', old), ('expanded', wide)]:
            for fold in sorted({int(r['fold']) for r in assignments}):
                ids = {r['observation_id'] for r in assignments if int(r['fold']) == fold}
                test = [r for r in old if r['observation_id'] in ids]
                # External chemical groups/study are reserved in every training run as well.
                train = protect(protect(panel, external), test)
                result = _fit(train, test, basis, 'frozen_joint', fold) if test else []
                predictions.extend({**r, 'scenario': scenario} for r in result)
                support.append({'basis': basis, 'scenario': scenario, 'protocol': 'frozen_joint',
                                'fold': fold, 'train_n': len(train), 'test_n': len(test),
                                'protected_overlap': 0, 'fit': bool(result)})
            if basis == 'nominal':
                train = protect(panel, external)
                result = _fit(train, external, basis, 'external_study_and_scaffold', 0)
                predictions.extend({**r, 'scenario': scenario} for r in result)
                support.append({'basis': basis, 'scenario': scenario,
                                'protocol': 'external_study_and_scaffold', 'fold': 0,
                                'train_n': len(train), 'test_n': len(external),
                                'protected_overlap': 0, 'fit': bool(result)})
    metrics = [{**r, 'scenario': scenario}
               for scenario in ['baseline_reproduced', 'expanded']
               for r in scores([p for p in predictions if p['scenario'] == scenario])]
    for name, rows in [('expanded_series', expanded), ('metrics', metrics),
                       ('predictions', predictions), ('support', support), ('inventory', inventory)]:
        fields = list(dict.fromkeys(k for r in rows for k in r))
        write_csv(output / (name + '.csv'), rows, fields)
    if before != {str(p): sha256(p) for p in paths}:
        raise ValueError('Frozen aquatic input changed')
    manifest = {'inputs': before, 'inventory': inventory,
                'policy': 'Frozen joint-fold and external-study targets unchanged. Existing static '
                          '48h immobilization model profiles and inverse compound weights reused. '
                          'Study lineage and transitive scaffold/connectivity protected. '
                          'Nominal, measured and unknown basis remain separate. No promotion.',
                'products': {p.name: sha256(p) for p in output.iterdir()}}
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return inventory


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cohorts', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--baseline', type=Path, default=AQUATIC)
    print(json.dumps(run(**vars(parser.parse_args())), indent=2))
