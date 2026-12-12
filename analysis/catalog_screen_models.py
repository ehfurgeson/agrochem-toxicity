"""Fit the repository's structure-only toxicity profiles for bulk prediction."""

import json
import pickle
from collections import Counter, defaultdict
from dataclasses import dataclass
from math import fsum
from pathlib import Path

import numpy as np
from rdkit import Chem, DataStructs
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.kernel_ridge import KernelRidge
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

import research_followup
from catalog_screen_features import MODEL1_FEATURES, MORGAN, TOX_FEATURES
from daphnia_natural_probe import MORGAN as DAPHNIA_MORGAN
from data_sprint import read_csv, sha256
from evidence_models import SEED
from evidence_release import FEATURES, structure, workbook_rows
from oral_fingerprint_regression import ALPHA
from oral_fingerprint_regression import features as oral_features
from toxicity_expansion import DAPHNIA, ORAL, UNITS
from toxicity_expansion_aquatic import numeric, protect

EXPERIMENTS = Path(__file__).resolve().parents[1] / 'experiments'
M1 = (EXPERIMENTS / 'data_acquisition/model1-expansion-2026-12-09/chembl-sniff-v1'
      / 'model_1_raw_development_candidate.pkl')
EXPANDED = EXPERIMENTS / 'data_acquisition/toxicity-expansion-2026-12-09'
LEGACY = EXPERIMENTS / 'import-expansion'
ACCEPTED = EXPERIMENTS / 'data_acquisition/2026-11-17-accepted-experiments/toxicity-v2'
DAPHNIA_ARCHIVE = (EXPERIMENTS / 'allelopathy-model-evidence-2026-11-25'
                   / 'daphnia-transfer-v2')
LATER_ORAL_SEED = 20261117
ORAL_UNIT = 'mg/kg'


@dataclass
class ScreenModel:
    name: str
    endpoint: str
    unit: str
    task: str
    columns: tuple
    representation: str
    model: object
    training_keys: frozenset
    source: tuple
    bounds: tuple | None = None

    def manifest(self):
        return {
            'model_id': self.name, 'endpoint': self.endpoint, 'task': self.task,
            'unit': self.unit, 'input_features': list(self.columns),
            'representation': self.representation, 'training_keys': len(self.training_keys),
            'source_inputs': [str(path.relative_to(EXPERIMENTS.parent)) for path in self.source],
            'estimator': repr(self.model),
        }


def matrix(rows, columns):
    return np.array([[float(row[k]) for k in columns] for row in rows], dtype=np.float64)


def forest(threads, *, classification=False, seed=SEED, morgan=False):
    factory = RandomForestClassifier if classification else RandomForestRegressor
    return factory(n_estimators=200, min_samples_leaf=5, random_state=seed,
                   n_jobs=threads, max_features='sqrt' if morgan else 1.,
                   **({'class_weight': 'balanced'} if classification else {}))


def ridge(alpha=1):
    return make_pipeline(StandardScaler(), Ridge(alpha=alpha))


def logistic(seed, max_iter):
    return make_pipeline(StandardScaler(), LogisticRegression(
        class_weight='balanced', max_iter=max_iter, random_state=seed))


def fit(name, endpoint, unit, task, estimator, rows, paths, *, columns=FEATURES,
        representation='numeric', target='target', x=None, weights=None):
    if representation == 'chemistry':
        x_numeric = x
    else:
        x_numeric = matrix(rows, columns) if columns else np.empty((len(rows), 0))
    x = x_numeric if x is None else x
    y = np.array([float(row[target]) for row in rows])
    if not np.isfinite(x_numeric).all() or not np.isfinite(y).all():
        raise ValueError(f'Nonfinite training inputs for {name}')
    estimator.fit(x, y, **(weights or {}))
    if hasattr(estimator, 'classes_'):
        expected = [0, 1] if task == 'binary' else [0, 1, 2]
        if list(estimator.classes_) != expected:
            raise ValueError(f'Unexpected class order for {name}')
    bounds = (x_numeric.min(axis=0), x_numeric.max(axis=0)) if columns else None
    print('Fitted', name, len(rows), flush=True)
    return ScreenModel(name, endpoint, unit, task, tuple(columns), representation, estimator,
                       frozenset(row['full_key'] for row in rows), tuple(paths), bounds)


def model_one():
    metadata = M1.with_suffix('.json')
    info = json.loads(metadata.read_text())
    if sha256(M1) != info['artifact_sha256']:
        raise ValueError('Model 1 checksum mismatch')
    with M1.open('rb') as stream:
        bundle = pickle.load(stream)
    model = bundle['model']
    if (bundle['profile']['features'] != 'combined'
            or model.n_features_in_ != len(MODEL1_FEATURES) + 2048
            or list(model.classes_) != [0, 1]
            or bundle['training_keys'] != info['training_keys']):
        raise ValueError('Model 1 has an unexpected feature or class contract')
    return ScreenModel('model1', 'allelochemical_membership', 'raw_positive_class_score',
                       'binary', tuple(MODEL1_FEATURES), 'model1_morgan', model,
                       frozenset(bundle['training_keys']), (M1, metadata))


def mammalian(threads):
    path = EXPANDED / 'mammalian-final-models-v1/expanded_cohorts.csv'
    by_endpoint = defaultdict(list)
    for row in read_csv(path):
        by_endpoint[row['endpoint']].append(row)
    for endpoint, rows in sorted(by_endpoint.items()):
        yield fit(f'mammalian_final__{endpoint}__forest', endpoint, UNITS[endpoint],
                  'log10_regression', forest(threads, seed=LATER_ORAL_SEED if endpoint == ORAL
                                              else SEED), rows, (path,))


def legacy_endpoints(threads):
    directory = LEGACY / 'other-toxicity-endpoints-v2'
    targets, metrics, observations = (directory / name for name in
                                      ('targets.csv', 'metrics.csv', 'observations.csv'))
    path = LEGACY / 'public-cohorts-v2/chemical_identity.csv'
    identities = {}
    for row in read_csv(path):
        if row['identity_status'] == 'valid':
            identities.setdefault(row['full_key'], row)
    workbooks = defaultdict(dict)
    nice = EXPERIMENTS.parent / 'data_imports/NICE'
    for row in read_csv(observations):
        if row['source_file'].endswith('.xlsx'):
            sheet, ordinal = row['source_locator'].split('!row')
            workbooks[nice / row['source_file'], sheet][int(ordinal)] = row['full_key']
    for (workbook, sheet), wanted in workbooks.items():
        matched = set()
        for ordinal, row in workbook_rows(workbook, sheet, descriptive=True):
            if ordinal in wanted:
                identity = structure(row['SMILES'])
                if identity.get('full_key') != wanted[ordinal]:
                    raise ValueError(f'Archived training identity changed in {workbook}:{ordinal}')
                identities[wanted[ordinal]] = identity
                matched.add(ordinal)
        if matched != wanted.keys():
            raise ValueError(f'Missing archived training rows in {workbook}:{sheet}')
    paths = (targets, metrics, observations, path, *sorted({p for p, _ in workbooks}))
    cohorts = defaultdict(list)
    for row in read_csv(targets):
        cohorts[row['endpoint']].append(row)
    for endpoint in sorted({r['endpoint'] for r in read_csv(metrics)}):
        cohort = [{**identities[r['full_key']], **r} for r in cohorts[endpoint]]
        unit = cohort[0]['unit']
        binary = unit == 'binary'
        descriptors = matrix(cohort, FEATURES)
        bits = np.array([
            MORGAN.GetFingerprintAsNumPy(Chem.MolFromSmiles(r['smiles'])) for r in cohort])
        for representation, x in [('numeric', descriptors),
                                  ('numeric_morgan', np.column_stack((descriptors, bits)))]:
            morgan = representation == 'numeric_morgan'
            profile = 'descriptors_morgan' if morgan else 'descriptors'
            yield fit(f'legacy__{endpoint}__{profile}', endpoint,
                      'raw_positive_class_score' if binary else unit,
                      'binary' if binary else 'log10_regression',
                      forest(threads, classification=binary, morgan=morgan),
                      cohort, paths, representation=representation, x=x)


def oral_public(threads):
    directory = LEGACY / 'public-cohorts-v2'
    for lane in ('A', 'B'):
        path = directory / f'{lane}_compounds.csv'
        rows = read_csv(path)
        for profile, estimator in [('ridge', ridge()), ('forest', forest(threads))]:
            yield fit(f'oral_public_{lane.lower()}__regression_{profile}', ORAL, ORAL_UNIT,
                      'log10_regression', estimator, rows, (path,), target='target_log10_mg_kg')
        for profile, estimator in [('logistic', logistic(SEED, 2000)),
                                   ('forest', forest(threads, classification=True))]:
            yield fit(f'oral_public_{lane.lower()}__class_{profile}', ORAL, 'class_scores',
                      'multiclass', estimator, rows, (path,), target='ld50_bin')
    path_a = directory / 'A_compounds.csv'
    path_npass = LEGACY / 'npass-label-trusted-v2/candidate_labels.csv'
    yield fit('oral_npass_augmented__class_forest', ORAL, 'class_scores', 'multiclass',
              forest(threads, classification=True), read_csv(path_a) + read_csv(path_npass),
              (path_a, path_npass), target='ld50_bin')


def oral_accepted(threads):
    for lane in ('frozen_A', 'source_asserted', 'all_accepted'):
        name = (f'{lane}_classification_compounds.csv' if lane != 'frozen_A'
                else 'frozen_A_compounds.csv')
        path = ACCEPTED / name
        rows = sorted(read_csv(path), key=lambda r: r['full_key'])
        exact = [r for r in rows if r['target_log10_mg_kg']]
        classifiers = [('logistic', logistic(LATER_ORAL_SEED, 3000)), (
            'forest', forest(threads, classification=True, seed=LATER_ORAL_SEED))]
        for profile, estimator in classifiers:
            yield fit(f'oral_accepted_{lane.lower()}__class_{profile}', ORAL, 'class_scores',
                      'multiclass', estimator, rows, (path,), target='ld50_bin')
        for profile, estimator in [('ridge', ridge()),
                                   ('forest', forest(threads, seed=LATER_ORAL_SEED))]:
            yield fit(f'oral_accepted_{lane.lower()}__regression_{profile}', ORAL, ORAL_UNIT,
                      'log10_regression', estimator, exact, (path,), target='target_log10_mg_kg')
        if lane == 'frozen_A':
            _, mx, _ = oral_features(exact)
            yield fit('oral_accepted_frozen_a__regression_descriptor_ridge_alpha10', ORAL,
                      ORAL_UNIT, 'log10_regression', ridge(ALPHA), exact, (path,),
                      target='target_log10_mg_kg')
            yield fit('oral_accepted_frozen_a__regression_morgan_ridge_alpha10', ORAL,
                      ORAL_UNIT, 'log10_regression', Ridge(alpha=ALPHA, solver='lsqr', tol=1e-6),
                      exact, (path,), target='target_log10_mg_kg', columns=(),
                      representation='morgan', x=mx)
        if lane == 'all_accepted':
            matrices, _ = research_followup.representations(rows)
            for profile in ['chemistry_logistic', 'chemistry_forest', 'morgan_logistic']:
                representation = 'morgan' if profile.startswith('morgan') else 'chemistry'
                model = research_followup.estimator(profile)
                if profile.endswith('forest'):
                    model.set_params(n_jobs=threads)
                columns = research_followup.CHEMISTRY if representation == 'chemistry' else ()
                yield fit(f'oral_accepted_all_accepted__class_{profile}', ORAL, 'class_scores',
                          'multiclass', model, rows, (path,), columns=columns,
                          representation=representation, x=matrices[representation],
                          target='ld50_bin')


def aquatic(threads):
    external_source = DAPHNIA_ARCHIVE / 'external_holdout.csv'
    external = [numeric(r) for r in read_csv(external_source)]
    for lane, source in [
        ('frozen', DAPHNIA_ARCHIVE / 'study_series.csv'),
        ('expanded', EXPANDED / 'aquatic-models-v2/expanded_series.csv'),
    ]:
        rows = protect([numeric(r) for r in read_csv(source) if r['basis'] == 'nominal'],
                       external)
        counts = Counter(r['full_key'] for r in rows)
        sample_weights = np.array([1 / counts[r['full_key']] for r in rows])
        for profile, model, columns in [
            ('ridge', ridge(), FEATURES), ('ridge_logp', ridge(), [*FEATURES, 'logp']),
            ('forest_logp', forest(threads), [*FEATURES, 'logp']),
        ]:
            yield fit(f'daphnia_nominal_{lane}__{profile}', DAPHNIA, 'mg/L', 'log10_regression',
                      model, rows, (source, external_source), columns=columns,
                      weights={('ridge__sample_weight' if profile.startswith('ridge')
                                else 'sample_weight'): sample_weights})


class DaphniaTanimotoRidge:
    """Use the monoterpene probe's unchiral Tanimoto kernel and weighted centering."""

    def __init__(self, rows):
        self.train_fps = [DAPHNIA_MORGAN.GetFingerprint(Chem.MolFromSmiles(row['smiles']))
                          for row in rows]
        counts = Counter(row['full_key'] for row in rows)
        weights = [1 / counts[row['full_key']] for row in rows]
        targets = np.array([float(row['target']) for row in rows])
        self.center = fsum(targets * weights) / fsum(weights)
        self.model = KernelRidge(alpha=1, kernel='precomputed').fit(
            self.kernel(self.train_fps), targets - self.center, sample_weight=weights)

    def kernel(self, fps):
        return [DataStructs.BulkTanimotoSimilarity(fp, self.train_fps) for fp in fps]

    def predict(self, molecules):
        fps = [DAPHNIA_MORGAN.GetFingerprint(mol) for mol in molecules]
        return self.model.predict(self.kernel(fps)) + self.center

    def __repr__(self):
        return repr(self.model)


def supplementary_models(threads):
    path = DAPHNIA_ARCHIVE.parent / 'daphnia-probe-v2/training.csv'
    rows = read_csv(path)
    yield ScreenModel('daphnia_nominal_monoterpene_probe__ridge_morgan', DAPHNIA, 'mg/L',
                      'log10_regression', (), 'daphnia_tanimoto', DaphniaTanimotoRidge(rows),
                      frozenset(row['full_key'] for row in rows), (path,))
    path_a = LEGACY / 'public-cohorts-v2/A_compounds.csv'
    path_npass = LEGACY / 'npass-label-trusted-v2/candidate_labels.csv'
    cohort = read_csv(path_a) + [row for row in read_csv(path_npass)
                                 if row['disposition'] == 'trusted_exact']
    yield fit('oral_npass_exact__class_forest', ORAL, 'class_scores', 'multiclass',
              forest(threads, classification=True), cohort, (path_a, path_npass),
              target='ld50_bin')


def fit_models(threads):
    if FEATURES != TOX_FEATURES:
        raise ValueError('Toxicity feature ordering differs from training')
    yield model_one()
    yield from mammalian(threads)
    yield from legacy_endpoints(threads)
    yield from oral_public(threads)
    yield from oral_accepted(threads)
    yield from aquatic(threads)
    yield from supplementary_models(threads)
