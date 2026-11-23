"""Report observed crop and weed contrasts for explicitly reviewed assay pairs."""

import argparse
import json
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean

import polars as pl

from data_sprint import sha256
from plant_task_inventory import duration_hours, quantitative, reviewed_rows

CONTEXT = ('full_key', 'tested_form', 'endpoint', 'tissue', 'medium', 'dose_basis', 'dose_unit',
           'vehicle', 'control_basis')
PAIR_STATES = {'comparable', 'different_seed_pretreatment', 'unresolved_protocol'}


def compare(rows, pairs):
    accepted = [r for r in rows if r['disposition'] == 'accepted'
                and r['evidence_class'] in {'measured', 'derived_from_measured'}
                and r['identity_status'] == 'exact_tested_form' and quantitative(r)]
    ids = [r['observation_id'] for r in accepted]
    if len(set(ids)) != len(ids):
        raise ValueError('Duplicate accepted observations across selectivity inputs')
    results = []
    seen = set()
    for pair in sorted(pairs, key=lambda item: item['comparison_id']):
        review_id = pair['comparison_id']
        state = pair['protocol_review']
        if review_id in seen or state not in PAIR_STATES or not pair['review_locator'].strip():
            raise ValueError('Invalid or duplicate comparison review')
        seen.add(review_id)
        if pair['weed'] == pair['crop']:
            raise ValueError('Weed and crop must identify different reviewed assay contexts')
        matched = defaultdict(lambda: defaultdict(list))
        for role in ('weed', 'crop'):
            target = pair[role]
            for r in accepted:
                if (r['source_lineage_id'] != pair['study'] or r['assay_id'] != pair['assay_id']
                        or r['assay_context_id'] != target['context']
                        or r['plant_species'] != target['species']):
                    continue
                signature = tuple(r.get(field) or '' for field in CONTEXT)
                dose = format(Decimal(r['dose']).normalize(), 'f')
                hours = duration_hours(r)
                if hours is None:
                    raise ValueError('Reviewed selectivity observation lacks a compatible duration')
                matched[(*signature, dose, hours)][role].append(r)
        if not matched:
            results.append({
                'comparison_id': review_id, 'status': 'no_eligible_observations',
                'study': pair['study'], 'review_locator': pair['review_locator'],
            })
        for signature, groups in sorted(matched.items()):
            weed, crop = groups['weed'], groups['crop']
            comparable = state == 'comparable' and weed and crop and all(signature)
            status = ('matched_descriptive' if comparable else state if state != 'comparable'
                      else 'unmatched_context_or_missing_arm')
            w = mean(r['normalized_inhibition_percent'] for r in weed) if weed else None
            c = mean(r['normalized_inhibition_percent'] for r in crop) if crop else None
            results.append({
                'comparison_id': review_id, 'status': status, 'study': pair['study'],
                'review_locator': pair['review_locator'], 'weed_species': pair['weed']['species'],
                'crop_species': pair['crop']['species'], 'weed_context': pair['weed']['context'],
                'crop_context': pair['crop']['context'], **dict(zip((*CONTEXT, 'dose', 'duration_h'),
                                                                  signature, strict=True)),
                'weed_observations': len(weed), 'crop_observations': len(crop),
                'weed_mean_inhibition_pp': w, 'crop_mean_inhibition_pp': c,
                'weed_minus_crop_pp': w - c if comparable else None,
                'weed_observation_ids': '|'.join(sorted(r['observation_id'] for r in weed)),
                'crop_observation_ids': '|'.join(sorted(r['observation_id'] for r in crop)),
                'paired_interval_status': 'unavailable_joint_uncertainty',
                'hazard_evidence_status': 'unreviewed',
                'candidate_status': 'research_only',
            })
    return results


def run(releases, reviews, output):
    rows, inputs = reviewed_rows(releases)
    reviews = Path(reviews).resolve()
    for p in (reviews, Path(__file__), Path(__file__).with_name('plant_task_inventory.py')):
        inputs[str(p.resolve())] = sha256(p)
    spec = json.loads(reviews.read_text(encoding='utf-8'))
    results = compare(rows, spec)
    if not results:
        raise ValueError('Provide at least one reviewed comparison')
    if any(sha256(p) != digest for p, digest in inputs.items()):
        raise ValueError('Input changed during selectivity review')
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    product = output / 'selectivity_contrasts.csv'
    pl.from_dicts(results, infer_schema_length=None).write_csv(product)
    report = {'status': 'research_only', 'pairs_reviewed': len(spec),
              'evidence_counts': dict(Counter(r['status'] for r in results)),
              'inputs': inputs, 'products': {product.name: sha256(product)}}
    (output / 'manifest.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--release', action='append', type=Path, required=True)
    parser.add_argument('--reviews', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.release, args.reviews, args.output), indent=2))
