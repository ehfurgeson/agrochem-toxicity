"""Prioritize a bounded development-only source batch using existing retrieval."""

import argparse
import json
from pathlib import Path

from allelochemical_release import dump, release, table, verify_products
from literature_cache import LiteratureCache, ncbi_credentials
from plant_literature import run as retrieve
from structure import structure_features

QUERIES = Path(__file__).with_name('resources') / 'allelochemical_classification_queries_v1.json'


def prioritize(evidence, inventory, batch_size=20):
    """Rank information gaps, with chemistry diversity, without model errors.

    Deficits use the same five class-bearing group development requirement for
    both tasks. Unknown new-group yield remains unknown; diversity is only a
    review-effort heuristic and cannot establish independent support.
    """
    deficits = {task: {str(c): max(0, 5 - values['class_bearing_groups'][str(c)]) for c in (0, 1)}
                for task, values in inventory['tasks'].items()}
    candidates = {}
    for row in evidence:
        route = row.get('candidate_route', row['evidence_tier'])
        name = row.get('compound_name')
        if route not in {'N1', 'N2', 'P3'} or not name:
            continue
        key = row['full_key']
        tasks = ['model_1', 'model_2'] if route == 'P3' else ['model_1' if route == 'N1' else 'model_2']
        label = '1' if route == 'P3' else '0'
        score = sum(deficits[t][label] for t in tasks)
        feature = structure_features(row.get('canonical_smiles'))
        candidate = {'full_key': key, 'name': name, 'candidate_route': route,
                     'task_class_deficit_score': score, 'tasks': tasks,
                     'scaffold': feature['scaffold'], 'connectivity': key.split('-')[0],
                     'evidence_id': row['evidence_id'], 'expected_new_independent_groups': None,
                     'remaining_gap': 'designation/experimental support' if route == 'P3' else
                                      'commercial status and positive ascertainment' if route == 'N1'
                                      else 'positive ascertainment',
                     'qualification_role': 'development_only',
                     'review_status': 'not_reviewed'}
        if key not in candidates or candidate['task_class_deficit_score'] > candidates[key]['task_class_deficit_score']:
            candidates[key] = candidate
    chosen, families = [], set()
    while candidates and len(chosen) < batch_size:
        ordered = sorted(candidates.values(), key=lambda r: (
            -r['task_class_deficit_score'],
            (r['scaffold'] if r['scaffold'] not in (None, 'ACYCLIC') else r['connectivity']) in families,
            r['name'], r['full_key']))
        item = ordered[0]
        chosen.append(item)
        families.add(item['scaffold'] if item['scaffold'] not in (None, 'ACYCLIC') else item['connectivity'])
        candidates.pop(item['full_key'])
    return chosen


def run(inventory, output, *, cache_path=None, dotenv=None, offline=False):
    inventory = Path(inventory)
    verify_products(inventory)
    evidence_path, summary_path = inventory / 'candidate_evidence.json', inventory / 'inventory.json'
    evidence, summary = (json.loads(p.read_text()) for p in (evidence_path, summary_path))
    profile = json.loads(QUERIES.read_text())
    batch = prioritize(evidence, summary, profile['batch_size'])
    if not batch:
        raise ValueError('No prioritized source-recovery cases')
    queries = [{'id': f"case-{r['full_key']}", 'pubmed': profile['positive_search_template'].format(
                name=r['name'].replace('"', '').replace('[', '').replace(']', ''))} for r in batch]
    with release(output, [inventory / 'manifest.json', evidence_path, summary_path, QUERIES]) as dest:
        dump(dest / 'queries.json', queries)
        table(dest / 'acquisition_priorities.csv', batch)
        status = 'NOT_RUN'
        retrieval = None
        if cache_path is not None:
            cache = LiteratureCache(cache_path, credentials=ncbi_credentials(dotenv), offline=offline)
            retrieval = retrieve(dest / 'queries.json', cache, dest / 'retrieval',
                                 limit=profile['per_compound_search_cap'],
                                 fulltext_limit=profile['fulltext_cap'])
            # The existing retriever records absolute staging input paths. Rebind
            # only this new nested manifest to its final location before publication.
            retrieval['inputs'][str(Path(output).resolve() / 'queries.json')] = retrieval['inputs'].pop(
                str((dest / 'queries.json').resolve()))
            dump(dest / 'retrieval/manifest.json', retrieval)
            status = 'REVIEW_REQUIRED'
        result = {'status': status, 'batch_compounds': len(batch),
                  'negative_ascertainment_complete': False, 'labels_automatically_added': 0,
                  'sampling_role': 'development only; never select qualification by difficulty',
                  'retrieval': {k: retrieval[k] for k in ('publications_screened', 'fulltexts_retrieved',
                                                        'network_requests', 'candidate_response_tables')}
                                if retrieval else None,
                  'stop_reason': 'Scientific source and exact-form review required before a second batch; '
                                 'metadata/search hits do not establish any tier. Bounded searches do not '
                                 'establish exhaustive negative ascertainment.'}
        dump(dest / 'acquisition.json', result)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inventory', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--cache', type=Path, help='Omit to prepare queries without retrieval')
    parser.add_argument('--dotenv', type=Path, default=Path('.env'))
    parser.add_argument('--offline', action='store_true')
    args = parser.parse_args()
    print(json.dumps(run(args.inventory, args.output, cache_path=args.cache,
                         dotenv=args.dotenv, offline=args.offline), indent=2))
