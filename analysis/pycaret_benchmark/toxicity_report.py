"""Validate and summarize formula toxicity benchmarks without further fitting."""

import argparse
import csv
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from run_benchmark import digest, dump, release, table, verify
from toxicity_benchmark import load_task, metrics


def read(path):
    with Path(path).open(newline='') as stream:
        return list(csv.DictReader(stream))


def report(export, results, output):
    export, results = Path(export), Path(results)
    root = json.loads((export / 'design.json').read_text())
    all_metrics, failures, supports, comparisons, best, inputs = [], [], [], [], [], []
    prediction_count = 0
    for task_id in root['tasks']:
        source = results / task_id
        manifest = verify(source)
        data, _, y = load_task(export, task_id)
        saved = json.loads((source / 'design.json').read_text())
        if saved['export_manifest'] != digest(export / 'manifest.json'):
            raise ValueError('Model used a different export')
        rows = read(source / 'predictions.csv')
        lookup = {r['row_id']: i for i, r in enumerate(data['rows'])}
        expected = {(p['protocol'], p['fold'], data['rows'][i]['row_id'])
                    for p in data['partitions'] for i in p['test']}
        for representation, model in {(r['representation'], r['model']) for r in rows}:
            selected = [r for r in rows if r['representation']==representation and r['model']==model]
            tokens = [(r['protocol'], int(r['fold']), r['row_id']) for r in selected]
            if len(tokens) != len(set(tokens)) or set(tokens)-expected:
                raise ValueError('Duplicated or unknown evaluation case')
            for row in selected:
                if float(row['actual']) != y[lookup[row['row_id']]]:
                    raise ValueError('Frozen target changed in predictions')
        summaries = read(source / 'metrics.csv')
        for saved_metric in summaries:
            subset = [{**r,'actual':float(r['actual']),'predicted':float(r['predicted']),
                       'score':float(r['score']) if r['score'] else None} for r in rows
                      if all(r[k]==saved_metric[k] for k in ('protocol','representation','model'))]
            n = sum(len(p['test']) for p in data['partitions'] if p['protocol']==saved_metric['protocol'])
            if len(subset) != n:
                raise ValueError('Incomplete cases in a reported metric')
            for name, value in metrics(subset, data['kind']).items():
                if value is not None and not np.isclose(float(saved_metric[name]),value,atol=1e-10):
                    raise ValueError('Metric does not reproduce from predictions')
        all_metrics.extend(summaries)
        support = read(source / 'support.csv')
        assert all(r['protected_overlap']=='0' for r in support)
        assert all(int(r['feature_count'])==27 for r in support if r['representation']=='formula')
        supports.extend({**r,'task_id':task_id} for r in support)
        failures.extend({**r,'task_id':task_id} for r in read(source / 'failures.csv'))
        for protocol in sorted({r['protocol'] for r in summaries}):
            common = {'task_id':task_id,'endpoint':data['endpoint'],'condition':data['condition'],
                      'kind':data['kind'],'protocol':protocol,'unit':data['unit'],
                      'training_universe_rows':len(data['rows']),
                      'formula_missing_rows':data['formula_missing_rows']}
            a = next(r for r in summaries if r['protocol']==protocol and
                     r['representation']=='descriptors' and r['model']=='forest')
            b = next(r for r in summaries if r['protocol']==protocol and
                     r['representation']=='formula' and r['model']=='forest')
            metric = 'mae' if data['kind']=='regression' else 'macro_f1'
            candidates = [r for r in summaries if r['protocol']==protocol and
                          r['representation']=='formula' and r['model']!='dummy']
            chosen = (min if metric=='mae' else max)(candidates,key=lambda r:float(r[metric]))
            comparisons.append({**common,'n':a['n'],'metric':metric,
                'descriptor_forest':float(a[metric]),'formula_forest':float(b[metric]),
                'formula_minus_descriptor':float(b[metric])-float(a[metric]),
                'formula_forest_rmse':b.get('rmse'),'descriptor_forest_rmse':a.get('rmse'),
                'formula_forest_r2':b.get('r2'),'descriptor_forest_r2':a.get('r2')})
            best.append({**common,'n':chosen['n'],'best_observed_formula_model':chosen['model'],
                         'metric':metric,'value':float(chosen[metric]),
                         'rmse':chosen.get('rmse'),'r2':chosen.get('r2'),
                         'selection_scope':'Descriptive outer-score ranking, not independent model selection'})
        prediction_count += len(rows)
        inputs.extend([source / n for n in ('manifest.json','metrics.csv','predictions.csv',
                                            'support.csv','failures.csv')])
        if manifest['versions']['pycaret'] != '3.3.2':
            raise ValueError('Unexpected PyCaret environment')
    primary = [r for r in comparisons if (r['condition'] in {'expanded','legacy_and_current'}
              or r['kind']=='classification' and r['endpoint']!='rat_oral_ld50_bins')]
    regression = [r for r in primary if r['kind']=='regression']
    classification = [r for r in primary if r['kind']=='classification']
    labels = {'rat_oral_ld50':'Rat oral LD50','rat_oral_ld50_bins':'Oral LD50 categories',
              'rat_inhalation_lc50_4h':'Rat inhalation LC50','rat_dermal_ld50':'Rat dermal LD50',
              'mouse_llna_ec3':'Mouse LLNA EC3','rat_fetal_malformation_loel':'Rat malformation LOEL',
              'rabbit_fetal_malformation_loel':'Rabbit malformation LOEL',
              'daphnia_nominal':'Daphnia nominal', 'bacterial_mutagenicity':'Bacterial mutagenicity',
              'epiderm_skin_irritation':'EpiDerm irritation','human_maximization_sensitization':'Human maximization',
              'human_repeat_patch_sensitization':'Human repeat patch','rabbit_eye_irritation':'Rabbit eye irritation',
              'rat_feed_carcinogenic_activity':'Rat feed carcinogenicity',
              'rat_hershberger_antagonism':'Rat Hershberger antagonism'}
    with release(output, [export/'manifest.json',Path(__file__),*inputs]) as dest:
        for name, values in [('all_metrics',all_metrics),('matched_features',comparisons),
                             ('best_observed_formula',best),('fit_support',supports),('failures',failures)]:
            table(dest/(name+'.csv'), values)
        fig, axes = plt.subplots(1,2,figsize=(15,8))
        for axis, panel, title, xlabel in [
                (axes[0],regression,'Continuous toxicity: lower error is better','MAE, log10 native endpoint units'),
                (axes[1],classification,'Toxicity classifiers: higher F1 is better','Protected out-of-fold macro F1')]:
            y = np.arange(len(panel))
            axis.barh(y-.17,[r['descriptor_forest'] for r in panel],height=.3,color='#597b9a',label='Existing descriptors')
            axis.barh(y+.17,[r['formula_forest'] for r in panel],height=.3,color='#29966f',label='27 formula features')
            names=[labels[r['endpoint']]+(' (external)' if r['protocol']=='external_study_and_scaffold' else '') for r in panel]
            axis.set_yticks(y,labels=names);axis.invert_yaxis();axis.set_xlabel(xlabel);axis.set_title(title)
            axis.spines[['top','right']].set_visible(False);axis.grid(axis='x',alpha=.15)
        axes[1].set_xlim(0,1)
        fig.legend(*axes[0].get_legend_handles_labels(),loc='lower center',ncol=2,frameon=False)
        fig.suptitle('Same forest, same protected cases: changing only the feature inputs',fontsize=14)
        fig.tight_layout(rect=(0,.06,1,.95))
        fig.savefig(dest/'matched_feature_comparison.png',dpi=160)
        fig.savefig(dest/'matched_feature_comparison.svg');plt.close(fig)
        dump(dest/'verification.json',{'task_cohorts':len(root['tasks']),
            'endpoint_targets':len({r['endpoint'] for r in comparisons}),
            'fits':len(supports),'predictions':prediction_count,'failed_fits':len(failures),
            'formula_features':root['formula_columns'],'input_feature_count':27,
            'protected_overlap':0,'frozen_evaluation_targets_unchanged':True,
            'pycaret_training_target_max_rounding':max(float(r['pycaret_training_target_max_rounding']) for r in supports),
            'python_executable':sys.executable,
            'limits':'Fixed development cases; no hyperparameter search, independent qualification or promotion. '
                     'Best outer-score rankings have selection optimism. Formula inputs cannot distinguish isomers.'})
    return primary


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('export','results','output'):
        parser.add_argument(name,type=Path)
    print(json.dumps(report(**vars(parser.parse_args())),indent=2))
