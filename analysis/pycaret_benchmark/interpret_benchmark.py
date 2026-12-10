"""Descriptive logistic coefficients and formula-forest OOB permutation diagnostics."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from run_benchmark import SEED, input_files, load_export, metrics, pipeline, release, table

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from oob import oob_permutation


def run(export, output):
    design, x, y = load_export(export)
    frame = pd.DataFrame(x, columns=design['columns'])
    coefficients = []
    helper = Path(__file__).resolve().parents[1] / 'oob.py'
    with release(output, [*input_files(export), Path(__file__), helper]) as dest:
        for representation in ('formula', 'combined'):
            model = pipeline('logistic', design['feature_sets'][representation], y, [])
            model.fit(frame, y)
            classifier = model.named_steps['model']
            for name, weight in zip(design['feature_sets'][representation],
                                    classifier.coef_[0], strict=True):
                coefficients.append({'representation': representation, 'feature': name,
                                     'standardized_log_odds_coefficient': float(weight),
                                     'intercept': float(classifier.intercept_[0]),
                                     'positive_direction': 'allelochemical'})
        forest_pipeline = pipeline('random_forest', design['feature_sets']['formula'], y, [])
        forest_pipeline.set_params(model__oob_score=True)
        forest_pipeline.fit(frame, y)
        forest = forest_pipeline.named_steps['model']
        matrix = forest_pipeline[:-1].transform(frame)
        importance = oob_permutation(forest, matrix, y, design['feature_sets']['formula'],
                                     repeats=10, seed=SEED)
        probabilities = forest.oob_decision_function_[:, 1]
        rows = [{**row, 'actual': int(value), 'probability': float(p)} for row, value, p in
                zip(design['rows'], y, probabilities, strict=True)]
        assert np.all(np.isfinite(probabilities))
        table(dest / 'logistic_coefficients.csv', coefficients)
        table(dest / 'formula_forest_oob_importance.csv', importance)
        table(dest / 'formula_forest_oob_predictions.csv', rows)
        summary = {'scope': 'Additional full-cohort descriptive fits; no model promotion',
                   'formula_forest_oob_metrics': metrics(rows), 'repeats': 10,
                   'minimum_oob_votes': min(r['min_oob_votes'] for r in importance),
                   'importance_metric': 'Positive-class OOB F1 drop, existing binary oob.py API',
                   'limits': 'OOB does not hold out chemistry or studies. Preprocessing uses the '
                             'whole cohort. Permutation SD describes stability, not significance, '
                             'a confidence interval or a p-value. Coefficients condition on '
                             'correlated features and are not causal effects. Main protected '
                             'evaluation predictions remain frozen and unchanged.'}
        (dest / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('export', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.export, args.output), indent=2))
