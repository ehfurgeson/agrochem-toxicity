"""Unsupervised PCA/UMAP exploration of explicit, versioned membership cohorts."""

import argparse
import importlib.metadata
import json
from pathlib import Path

import altair as alt
import numpy as np
from scipy.spatial.distance import pdist, squareform
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.manifold import trustworthiness
from sklearn.preprocessing import StandardScaler

from allelochemical_release import dump, release, table, verify_products
from allelochemical_splits import read_targets
from data_sprint import read_csv
from formula import FORMULA_FEATURES
from structure import DESCRIPTORS, FINGERPRINT_SIZE, structure_features
from structure_models import feature_matrix

CLASSES = ['Allelochemical', 'Herbicide comparator', 'Natural comparator']
COLORS = ['#007F78', '#B34C9B', '#DC8118']
REPRESENTATIONS = ('morgan', 'descriptors', 'combined')
TITLES = {
    'morgan': 'Molecular fingerprints',
    'descriptors': 'Physicochemical descriptors',
    'combined': 'Combined model features',
}


def prepare_matrix(features, representation):
    """Use the model's chemistry allowlists, without identifiers or target columns."""
    raw = feature_matrix(features, representation)
    missing = int(np.isnan(raw).sum())
    filled = SimpleImputer(strategy='median', keep_empty_features=True).fit_transform(raw)
    active = np.ptp(filled, axis=0) > 0
    x = filled[:, active]
    # Unscaled binary fingerprints preserve ordinary fingerprint variance in PCA.
    # Descriptors and combined model features use the classifiers' unit scaling.
    if representation != 'morgan':
        x = StandardScaler().fit_transform(x)
    columns = []
    if representation == 'combined':
        columns.extend(FORMULA_FEATURES)
    if representation in ('combined', 'descriptors'):
        columns.extend(DESCRIPTORS)
    if representation in ('combined', 'morgan'):
        columns.extend(f'morgan_bit_{i:04d}' for i in range(FINGERPRINT_SIZE))
    metric = 'jaccard' if representation == 'morgan' else 'euclidean'
    # Constant-on bits still contribute to Tanimoto's intersection and union.
    # Keep the complete fingerprint for distance even when PCA drops constants.
    distances = squareform(pdist(filled.astype(bool) if metric == 'jaccard' else x, metric))
    return x, distances, {
        'input_columns': raw.shape[1], 'variable_columns': int(active.sum()),
        'imputed_cells': missing, 'distance_metric': metric,
        'scaling': 'center only for PCA; binary Jaccard for UMAP' if representation == 'morgan'
        else 'median imputation, constant removal, unit standard deviation',
        'feature_names': [c for c, keep in zip(columns, active, strict=True) if keep],
    }


def embed(x, distances, neighbors=15, seed=42):
    """Fit both reductions on chemistry only. No labels are accepted by this function."""
    from umap import UMAP

    if x.shape[0] <= max(neighbors, 20) or x.shape[1] < 2:
        raise ValueError('Need > max(neighbors, 20) compounds and two varying features')
    pca = PCA(n_components=2, svd_solver='full')
    pc = pca.fit_transform(x)
    um = UMAP(n_components=2, metric='precomputed', n_neighbors=neighbors,
              min_dist=.1, random_state=seed, n_jobs=1, init='spectral').fit_transform(distances)
    if not all(np.isfinite(z).all() and z.shape == (len(x), 2) for z in (pc, um)):
        raise ValueError('Invalid embedding coordinates')
    return {'PCA': pc, 'UMAP': um}, {
        'pca_variance_ratio': pca.explained_variance_ratio_.tolist(),
        'pca_variance_ratio_sum': float(pca.explained_variance_ratio_.sum()),
        'pca_components': pca.components_.tolist(),
        'trustworthiness_k10': {
            name: float(trustworthiness(distances, z, n_neighbors=10, metric='precomputed'))
            for name, z in [('PCA', pc), ('UMAP', um)]
        },
        'n_neighbors': neighbors, 'min_dist': .1, 'seed': seed,
    }


def cohort(labels, task):
    verify_products(labels)
    targets = read_targets(labels / 'compound_labels.csv')
    selected = sorted((r for r in targets if r[task + '_target'] is not None),
                      key=lambda r: r['full_key'])
    if len({r['full_key'] for r in selected}) != len(selected):
        raise ValueError('Duplicate full InChIKey in task cohort')
    names = {}
    for row in read_csv(labels / 'evidence_ledger.csv'):
        if row.get('compound_name'):
            names.setdefault(row['full_key'], row['compound_name'])
    valid, excluded, features = [], [], []
    for row in selected:
        f = structure_features(row['canonical_smiles'])
        record = {
            'task': task, 'full_key': row['full_key'],
            'name': names.get(row['full_key'], row['full_key']),
            'target': row[task + '_target'], 'canonical_smiles': row['canonical_smiles'],
            'class': CLASSES[0] if row[task + '_target'] == 1 else
            CLASSES[1 if task == 'model_1' else 2],
            'structure_status': f['structure_status'], 'label_release': str(labels.resolve()),
        }
        if f['structure_status'] != 'valid':
            excluded.append(record)
            continue
        if f['structure_inchikey'] != row['full_key']:
            raise ValueError(f"Structure/key mismatch: {row['full_key']}")
        valid.append(record)
        features.append(f)
    if {r['target'] for r in valid} != {0, 1}:
        raise ValueError('Both task classes must have supported features')
    return valid, features, excluded


def panel(points, task, method, representation, result):
    variance = result['pca_variance_ratio']
    x_title = f'PC1 ({variance[0]:.1%} of variance)' if method == 'PCA' else 'UMAP 1'
    y_title = f'PC2 ({variance[1]:.1%} of variance)' if method == 'PCA' else 'UMAP 2'
    rows = [r for r in points if r['task'] == task and r['method'] == method
            and r['representation'] == representation]
    positive = sum(r['target'] for r in rows)
    negative = len(rows) - positive
    comparator = 'herbicides' if task == 'model_1' else 'natural comparators'
    details = [f'{positive} allelochemicals · {negative} {comparator}']
    details += ([f'First two PCs: {sum(variance):.1%} of total variance'] if method == 'PCA'
                else [f"{result['distance_metric'].capitalize()} distance · neighbors=15 · min_dist=0.1 · seed=42"])
    chart = alt.Chart(alt.Data(values=rows)).mark_point(
        filled=True, size=68, opacity=.73, stroke='white', strokeWidth=.5,
    ).encode(
        x=alt.X('x:Q', title=x_title, scale=alt.Scale(zero=False)),
        y=alt.Y('y:Q', title=y_title, scale=alt.Scale(zero=False)),
        color=alt.Color('class:N', scale=alt.Scale(domain=CLASSES, range=COLORS), title=None),
        shape=alt.Shape('class:N', scale=alt.Scale(domain=CLASSES,
                        range=['circle', 'triangle-up', 'diamond']), title=None),
        tooltip=['name:N', 'class:N', 'full_key:N', 'canonical_smiles:N',
                 alt.Tooltip('x:Q', format='.3f'), alt.Tooltip('y:Q', format='.3f')],
    ).properties(width=470, height=350, title=alt.Title(
        f"Model {task[-1]} · {method}", subtitle=details, anchor='start',
    ))
    return chart.interactive(name=f'zoom_{task}_{method}_{representation}')


def figure(points, representation, results):
    rows = []
    for task in ('model_1', 'model_2'):
        rows.append(alt.hconcat(*(panel(points, task, method, representation,
                                        results[task][representation])
                                  for method in ('PCA', 'UMAP')), spacing=40))
    return alt.vconcat(*rows, spacing=45).properties(title=alt.Title(
        TITLES[representation] + ' | PCA and UMAP', anchor='start', fontSize=23,
        subtitle=['Unsupervised fits; compound types are used only for color and shape.',
                  'Each model is embedded separately; coordinates cannot be compared across models.',
                  'Natural comparator membership does not establish inactivity or safety.'],
        subtitleFontSize=12, offset=20,
    )).configure_axis(
        gridColor='#e9edf1', labelFontSize=11, titleFontSize=12, titlePadding=12,
    ).configure_legend(orient='top', labelFontSize=12, symbolSize=90).configure_title(
        font='Arial', fontSize=17, subtitleFont='Arial', subtitleFontSize=11,
        subtitleColor='#536477', offset=12,
    ).configure_view(stroke='#dbe2ea').configure(background='white', padding=25)


def sensitivity_figure(points, sensitivity):
    defaults = [dict(r, n_neighbors=15, seed=42) for r in points
                if r['representation'] == 'morgan' and r['method'] == 'UMAP']
    all_rows = defaults + sensitivity
    rows = []
    for task in ('model_1', 'model_2'):
        panels = []
        for neighbors, seed in ((5, 42), (15, 42), (30, 42), (15, 7), (15, 123)):
            data = [r for r in all_rows if r['task'] == task
                    and r['n_neighbors'] == neighbors and r['seed'] == seed]
            panels.append(alt.Chart(alt.Data(values=data)).mark_point(
                filled=True, size=28, opacity=.7,
            ).encode(
                x=alt.X('x:Q', title='UMAP 1', scale=alt.Scale(zero=False)),
                y=alt.Y('y:Q', title='UMAP 2', scale=alt.Scale(zero=False)),
                color=alt.Color('class:N', title=None,
                                scale=alt.Scale(domain=CLASSES, range=COLORS)),
                tooltip=['name:N', 'class:N', 'full_key:N'],
            ).properties(width=225, height=230, title=alt.Title(
                f'Model {task[-1]} · n={neighbors} · seed={seed}', fontSize=12)))
        rows.append(alt.hconcat(*panels, spacing=20))
    return alt.vconcat(*rows, spacing=35).properties(title=alt.Title(
        'Fingerprint UMAP: prespecified layout sensitivity', anchor='start', fontSize=22,
        subtitle=['Jaccard distance · min_dist=0.1 · independent fit in each panel.',
                  'Axes and distances between separated groups are not comparable across panels.'],
    )).configure_legend(orient='top').configure_view(stroke='#dbe2ea').configure(
        background='white', padding=20,
    )


def run(model1_labels, model2_labels, output):
    paths = {'model_1': Path(model1_labels), 'model_2': Path(model2_labels)}
    inputs = [p / name for p in paths.values()
              for name in ('manifest.json', 'compound_labels.csv', 'evidence_ledger.csv')]
    points, all_members, exclusions, loadings, sensitivity = [], [], [], [], []
    results, counts = {}, {}
    for task, path in paths.items():
        valid, features, excluded = cohort(path, task)
        all_members.extend(valid)
        exclusions.extend(excluded)
        counts[task] = {'plotted': len(valid), 'excluded': len(excluded),
                        'allelochemicals': sum(r['target'] for r in valid),
                        'comparators': sum(1 - r['target'] for r in valid),
                        'label_release': str(path.resolve())}
        results[task] = {}
        for representation in REPRESENTATIONS:
            x, distances, preprocessing = prepare_matrix(features, representation)
            embeddings, info = embed(x, distances)
            components = info.pop('pca_components')
            columns = preprocessing.pop('feature_names')
            results[task][representation] = {**preprocessing, **info}
            for method, xy in embeddings.items():
                points.extend({**r, 'representation': representation, 'method': method,
                               'x': float(z[0]), 'y': float(z[1])}
                              for r, z in zip(valid, xy, strict=True))
            for i, component in enumerate(components):
                loadings.extend({'task': task, 'representation': representation, 'pc': i + 1,
                                 'feature': column, 'component_weight': weight}
                                for column, weight in zip(columns, component, strict=True))
            if representation == 'morgan':
                # Prespecified layout checks; no label-based parameter/seed selection.
                for neighbors, seed in ((5, 42), (30, 42), (15, 7), (15, 123)):
                    extra, diagnostic = embed(x, distances, neighbors, seed)
                    sensitivity.extend({**r, 'n_neighbors': neighbors, 'seed': seed,
                                        'x': float(z[0]), 'y': float(z[1]),
                                        'trustworthiness_k10': diagnostic['trustworthiness_k10']['UMAP']}
                                       for r, z in zip(valid, extra['UMAP'], strict=True))
            print(f'{task} / {representation}: complete', flush=True)
    versions = {name: importlib.metadata.version(name) for name in
                ('numpy', 'scipy', 'scikit-learn', 'umap-learn', 'numba', 'llvmlite',
                 'pynndescent', 'rdkit', 'altair', 'vl-convert-python')}
    with release(output, inputs) as dest:
        table(dest / 'embedding_coordinates.csv', points)
        table(dest / 'cohort_membership.csv', all_members + exclusions)
        table(dest / 'excluded_compounds.csv', exclusions)
        table(dest / 'pca_component_weights.csv', loadings)
        table(dest / 'umap_sensitivity_coordinates.csv', sensitivity)
        dump(dest / 'summary.json', {'cohorts': counts, 'embeddings': results,
                                    'versions': versions,
                                    'scope': 'Full-cohort unsupervised exploration; no classifier refit'})
        for representation in REPRESENTATIONS:
            chart = figure(points, representation, results)
            for extension in ('png', 'svg', 'html'):
                kwargs = {'inline': True} if extension == 'html' else {}
                chart.save(dest / f'{representation}.{extension}', **kwargs)
        stability = sensitivity_figure(points, sensitivity)
        for extension in ('png', 'svg', 'html'):
            kwargs = {'inline': True} if extension == 'html' else {}
            stability.save(dest / f'umap_sensitivity.{extension}', **kwargs)
        items = ''.join(f'<li><a href="{r}.html">{TITLES[r]}: interactive plots</a> '
                        f'(<a href="{r}.png">PNG</a>, <a href="{r}.svg">SVG</a>)</li>'
                        for r in REPRESENTATIONS)
        cohort_text = ' '.join(
            f"Model {task[-1]}: {count['allelochemicals']} allelochemicals + "
            f"{count['comparators']} feature-supported comparators; "
            f"{count['excluded']} compounds excluded."
            for task, count in counts.items())
        diagnostic_rows = ''.join(
            f'<tr><td>Model {task[-1]}</td><td>{TITLES[rep]}</td>'
            f"<td>{info['pca_variance_ratio_sum']:.1%}</td>"
            f"<td>{info['trustworthiness_k10']['PCA']:.3f}</td>"
            f"<td>{info['trustworthiness_k10']['UMAP']:.3f}</td></tr>"
            for task, representations in results.items() for rep, info in representations.items())
        (dest / 'index.html').write_text(
            '<!doctype html><html lang="en"><meta charset="utf-8">'
            '<title>Model 1 and 2: PCA and UMAP</title>'
            '<style>body{font:17px/1.6 system-ui;max-width:1050px;margin:3rem auto;'
            'padding:0 1.5rem;color:#233044}img{max-width:100%}a{color:#007f78}'
            'table{border-collapse:collapse;font-size:15px}td,th{padding:8px 12px;'
            'border-bottom:1px solid #ddd;text-align:left}</style>'
            '<h1>Model 1 and 2: PCA and UMAP</h1>'
            '<p>Teal circles: allelochemicals. Purple triangles: herbicide comparators. '
            'Orange diamonds: natural comparators.</p>'
            '<p>' + cohort_text + ' The two label releases are supplied explicitly '
            'and hashed; see the membership table for exact provenance.</p>'
            '<ul>' + items + '</ul><img src="morgan.png" alt="PCA and UMAP for both models">'
            '<p>PCA axes are the first two components, ordered by explained variance. '
            'UMAP axes have no variance ordering: they are a two-dimensional neighborhood '
            'layout. Each task is fitted separately, without class labels. All inputs '
            'are molecular structure features; identifiers and evidence fields are excluded.</p>'
            '<p>The fingerprint view uses 2,048-bit chiral Morgan fingerprints (radius 2); '
            'PCA centers the bits and UMAP uses Jaccard distance (1 minus binary Tanimoto '
            'similarity). Descriptor and combined views use standardized model features '
            'and Euclidean UMAP. Combined features include formula, descriptors and bits.</p>'
            '<p>UMAP: 15 neighbors, min_dist 0.1, seed 42. Additional prespecified seeds '
            'and neighbor counts are in the <a href="umap_sensitivity.html">sensitivity '
            'plots</a>. Projections use the '
            'whole development cohort, so these plots do not evaluate predictive performance. '
            'Natural comparator membership does not establish plant inactivity or safety.</p>'
            '<h2>Projection diagnostics</h2><table><tr><th>Cohort</th><th>Features</th>'
            '<th>Variance in first 2 PCs</th><th>PCA trustworthiness</th>'
            '<th>UMAP trustworthiness</th></tr>' + diagnostic_rows + '</table>'
            '<p>Trustworthiness measures preservation of the original feature-space '
            '10-neighbor structure (0–1, higher is better); it does not use class labels. '
            'Combined features include many rare fingerprint bits that receive unit '
            'scaling. Check the diagnostics before interpreting apparent clusters in '
            'that view. UMAP gaps and cluster areas do not measure class differences '
            'or statistical significance.</p>'
            '<p><a href="embedding_coordinates.csv">All plotted coordinates</a> · '
            '<a href="excluded_compounds.csv">Excluded compounds</a> · '
            '<a href="summary.json">Parameters, variance and package versions</a> · '
            '<a href="pca_component_weights.csv">PCA component weights</a> · '
            '<a href="umap_sensitivity_coordinates.csv">UMAP sensitivity coordinates</a></p></html>'
        )
    return {'cohorts': counts, 'embeddings': results, 'versions': versions}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model1-labels', type=Path, required=True)
    parser.add_argument('--model2-labels', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.model1_labels, args.model2_labels, args.output), indent=2))
