"""Render the accepted experimental outcomes, evidence intersections and candidate screen."""

import argparse
import html
import json
import shutil
from pathlib import Path

import altair as alt

from data_sprint import read_csv, sha256, write_csv
from sprint_report import verify_bundle


def table(rows, fields):
    return '<table><thead><tr>' + ''.join(f'<th>{html.escape(k.replace("_", " "))}</th>' for k in fields) + (
        '</tr></thead><tbody>') + ''.join('<tr>' + ''.join(
            f'<td>{html.escape(str(r.get(k, "")))}</td>' for k in fields) + '</tr>' for r in rows) + (
                '</tbody></table>')


def run(accepted, output):
    accepted, output = Path(accepted), Path(output)
    names = ['toxicity-v1', 'toxicity-models-v1', 'plant-v1', 'plant-models-v2',
             'integrated-screen-v2', 'uncertainty-v1']
    manifests = {name: verify_bundle(accepted / name) for name in names}
    before = {str(accepted / name / 'manifest.json'): sha256(accepted / name / 'manifest.json')
              for name in names}
    toxicity = read_csv(accepted / 'toxicity-models-v1/metrics.csv')
    plant = read_csv(accepted / 'plant-models-v2/metrics.csv')
    intervals = read_csv(accepted / 'uncertainty-v1/paired_cluster_intervals.csv')
    screen = read_csv(accepted / 'integrated-screen-v2/candidate_screen.csv')
    profiles = read_csv(accepted / 'integrated-screen-v2/natural_toxicity_summary.csv')
    tm, pm, sm = [manifests[name] for name in ['toxicity-v1', 'plant-v1', 'integrated-screen-v2']]
    if (tm['scenarios']['all_accepted']['exact_structures'] != 8381 or pm['observations'] != 2260 or
            sm['all_three_structures'] != 120):
        raise ValueError('This dated report requires the 17 November accepted experimental release')
    output.mkdir(parents = True, exist_ok = False)
    figures = output / 'figures'
    figures.mkdir()
    training_names = {'frozen_A': 'Original A', 'source_asserted': 'Source asserted',
                      'all_accepted': 'All accepted'}
    tox_display = [{'training': training_names[r['scenario']], 'macro_f1': float(r['macro_f1'])}
                   for r in toxicity if r['evaluation_stratum'] == 'frozen_A' and
                   r['task'] == 'classification' and r['profile'] == 'forest']
    chart = alt.Chart(alt.Data(values = tox_display)).mark_bar(color = '#247d91').encode(
        x = alt.X('training:N', title = None, sort = list(training_names.values()),
                  axis = alt.Axis(labelAngle = 0)),
        y = alt.Y('macro_f1:Q', scale = alt.Scale(domain = [0, 1]), title = 'Held-out macro-F1')
    ).properties(width = 500, height = 240, title = 'Same 4,234 A outcomes; matched chemical holdouts')
    chart.save(figures / 'matched_toxicity.png')
    chart.save(figures / 'matched_toxicity.svg')
    split_names = {'random_row': 'Random rows', 'publication': 'Publication holdout',
                   'chemical_group': 'Chemical holdout'}
    plant_display = [{'split': split_names[r['protocol']], 'profile': r['profile'].title(),
                      'macro_f1': float(r['macro_f1'])}
                     for r in plant if r['scenario'] == 'with_accepted_categories' and
                     r['source'] == 'all_sources' and r['weighting'] == 'equal_structure']
    chart = alt.Chart(alt.Data(values = plant_display)).mark_bar().encode(
        x = alt.X('split:N', title = None, sort = list(split_names.values()),
                  axis = alt.Axis(labelAngle = 0)),
        xOffset = 'profile:N', color = alt.Color('profile:N', title = None),
        y = alt.Y('macro_f1:Q', scale = alt.Scale(domain = [0, 1]), title = 'Equal-structure macro-F1')
    ).properties(width = 530, height = 240, title = 'Pooled plant response: 2,260 accepted observations')
    chart.save(figures / 'plant_holdouts.png')
    chart.save(figures / 'plant_holdouts.svg')
    plot_rows = []
    for i, r in enumerate(screen):
        # Deterministic plot thinning affects only the picture, never the table or front.
        if i % 3 == 0 or r['exploratory_prediction_pareto_front'] == 'True' or r['selection_ids']:
            plot_rows.append({'name': r['compound_name'], 'predicted_log10_ld50': float(r['predicted_log10_ld50']),
                              'plant_probability': float(r['predicted_high_plant_response_probability']),
                              'front': 'Prediction front' if r['exploratory_prediction_pareto_front'] == 'True'
                                       else 'Other candidates',
                              'measured_toxicity': bool(r['accepted_exact_log10_ld50'])})
    chart = alt.Chart(alt.Data(values = plot_rows)).mark_circle(size = 28, opacity = .55).encode(
        x = alt.X('predicted_log10_ld50:Q', title = 'Full-fit predicted log10(LD50, mg/kg)'),
        y = alt.Y('plant_probability:Q', title = 'Full-fit high plant-response probability',
                  scale = alt.Scale(domain = [0, 1])),
        color = alt.Color('front:N', title = 'Prediction Pareto front'),
        tooltip = ['name:N', 'predicted_log10_ld50:Q', 'plant_probability:Q', 'measured_toxicity:N']
    ).properties(width = 530, height = 300, title = 'Experimental screen; includes in-sample compounds')
    chart.save(figures / 'experimental_screen.png')
    chart.save(figures / 'experimental_screen.svg')
    write_csv(output / 'toxicity_comparison.csv', [r for r in toxicity if r['evaluation_stratum'] == 'frozen_A'],
              list(toxicity[0]))
    write_csv(output / 'plant_comparison.csv', [r for r in plant if r['source'] == 'all_sources'], list(plant[0]))
    original = [r for r in screen if r['selection_ids']]
    original.sort(key = lambda r: -float(r['predicted_high_plant_response_probability']))
    write_csv(output / 'original_selection_screen.csv', original, list(screen[0]))
    text = f'''# Accepted-data experimental results — 17 November 2026

The user explicitly accepted all acquired data and authorized full experimental
freedom. These experiments implement that instruction, retaining original fields,
prior holds, named acceptance assumptions and separate frozen historical releases.

## Data expansion and integration

Frozen A has 4,234 exact structures. The source-asserted expansion has 4,679 exact
structures (+445); the all-accepted expansion has **8,381 (+4,147)**. Classification
also uses unambiguous censored intervals: **9,526 structures**, including 1,145
censored-only additions. Censored doses never become regression targets. NPASS's
missing acute/oral/experimental context and ChemIDplus's experimental flag are
accepted assumptions in the broader scenario, while original source fields persist.

The plant pool contains **{pm['observations']:,} observations / {pm['full_structures']}
structures / {pm['references']} references**, with 1,099 high and 1,161 low responses.
Low inhibition includes stimulation; it does not imply universal inactivity.
There are 118 structures with different responses in different assay contexts.
The combined evidence has **{sm['all_three_structures']} structures** with accepted
natural-catalog membership, exact toxicity and observed plant response. Catalog
membership + exact toxicity covers {sm['natural_catalog_exact_toxicity']:,} structures.
The source-annotated plant-protein table has 469 records, including 40 Kd/Ki records;
enzyme/IC50 effects remain distinct from binding affinities.

## What the fixed models show

All toxicity models share the same five scaffold/connectivity partitions on the
widest cohort. On unchanged A outcomes, forest macro-F1 is **0.4235 → 0.4355 →
0.4396** for original A, source-asserted and all-accepted training. Log-dose MAE is
**0.6342 → 0.6305 → 0.6263**. The broad expansion's paired macro-F1 difference is
+0.0161; its conditional chemical-cluster bootstrap 95% interval is approximately
−0.0080 to +0.0363. Its MAE difference is −0.0079, interval −0.0171 to +0.0018.
Those intervals include zero. They condition on fixed held-out predictions and
do not include model-refitting or study-independence uncertainty.

The pooled plant forest has equal-structure macro-F1 **0.6816** with random rows,
**0.5211** with publication holdout and **0.5154** with chemical-group holdout.
The quantitative-only sensitivity is 0.6935 / 0.5211 / 0.5237. More accepted labels
make the experiment possible, while protected holdouts still show weak transfer.
Logistic coefficients, per-class support, fold overlaps, and OOB permutation
stability remain in the model bundles. OOB is a separate unweighted observation
diagnostic because inverse-frequency bootstrap weights can eliminate OOB votes
for rare records; OOB repeat SD is not statistical significance.

## Experimental candidate screen

The screen contains **{sm['candidate_structures']:,} structures** and a
**{sm['pareto_prediction_front']}-member prediction Pareto front**, maximizing
predicted LD50 and predicted high-response probability. Original selection names
and IDs are retained; {sm['unscorable_selection_rows']} structurally unscorable
selection rows remain in an audit file. Full-data predictions are separate from
observed LD50, observed response fractions and held-out evaluation. Some candidates
are in the training data. Descriptor distances show representation coverage, not
calibrated chemical similarity or uncertainty. Use this as an experimental research
queue rather than a validated efficacy or safety ranking.

Accepted catalog chemicals have median log10 LD50 3.1647 (n=2,637); remaining or
unknown-origin chemicals 2.9345 (n=5,744). The source-selected groups are unmatched,
so this descriptive difference is not a causal natural-versus-synthetic safety effect.

## Reproduction

Canonical local bundles are listed in this report's manifest. Inputs and outputs
are hashed; code snapshots are retained. The maintained workflow is
`analysis/docs/accepted-sprint.md`. No teacher-derived B values entered the
experimental outcome targets. No prior frozen evidence or dependency edits were
rewritten, and all commits remain local.
'''
    (output / 'RESULTS.md').write_text(text)
    rendered = ''.join((figures / f'{name}.svg').read_text() for name in
                       ['matched_toxicity', 'plant_holdouts', 'experimental_screen'])
    selected_table = table([{**r, 'predicted_high_plant_response_probability': round(float(
        r['predicted_high_plant_response_probability']), 3), 'predicted_log10_ld50': round(float(
            r['predicted_log10_ld50']), 3)} for r in original[:15]],
        ['compound_name', 'accepted_exact_log10_ld50', 'plant_observations',
         'predicted_log10_ld50', 'predicted_high_plant_response_probability'])
    page = f'''<!doctype html><html><meta charset="utf-8"><title>Accepted-data experiments</title>
<style>body{{max-width:1100px;margin:40px auto;padding:0 22px;font:17px system-ui;color:#243e46}}
h1,h2{{color:#174f61}}svg{{max-width:100%;height:auto}}table{{border-collapse:collapse;font-size:13px}}
td,th{{padding:9px;border-bottom:1px solid #ccd4d7;text-align:left;max-width:260px;overflow-wrap:anywhere}}
section{{background:#edf5f5;padding:20px;margin:24px 0}}pre{{white-space:pre-wrap;font:15px system-ui;line-height:1.5}}</style>
<h1>Accepted-data experimental results</h1><p>17 November 2026 · local research</p>
<section><strong>8,381 exact toxicity structures · 2,260 plant observations · 120 three-axis structures</strong>
<p>All acquired data is accepted under the user's experimental instruction. Raw context and assumptions
remain explicit. Predicted scores are separate from observed evidence and held-out results.</p></section>
{rendered}<h2>Original selection: experimental screening scores</h2>{selected_table}
<h2>Methods, findings and interpretation</h2><pre>{html.escape(text)}</pre></html>'''
    (output / 'walkthrough.html').write_text(page)
    write_csv(output / 'paired_cluster_intervals.csv', intervals, list(intervals[0]))
    write_csv(output / 'natural_toxicity_summary.csv', profiles, list(profiles[0]))
    if before != {p: sha256(p) for p in before}:
        raise ValueError('Results inputs changed')
    rep = output / 'reproduction'
    rep.mkdir()
    shutil.copyfile(__file__, rep / Path(__file__).name)
    result = {'inputs': before, 'canonical_bundles': names,
              'products': {str(p.relative_to(output)): sha256(p)
                           for p in output.rglob('*') if p.is_file()}}
    (output / 'manifest.json').write_text(json.dumps(result, indent = 2) + '\n')
    return {'report': str(output / 'RESULTS.md'), 'walkthrough': str(output / 'walkthrough.html')}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description = __doc__)
    parser.add_argument('--accepted', type = Path, required = True)
    parser.add_argument('--output', type = Path, required = True)
    args = parser.parse_args()
    print(json.dumps(run(args.accepted, args.output), indent = 2))
