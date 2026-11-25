import csv
import json
import sys
from itertools import count
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from allelopathy_plant_review import CALLUS_SNAPSHOT, CALLUS_TABLE, FOLIAR, callus_rows, foliar_rows
from plant_evidence_release import curate


def test_foliar_review_keeps_stimulation_and_withholds_mortality_as_growth():
    candidates = list(foliar_rows(json.loads(FOLIAR.read_bytes())))
    snapshot = candidates[0]['snapshot_id']
    source = {'status': 'retrieved', 'source_database': 'fixture', 'release': '1',
              'sha256': snapshot, 'path': 'fixture.pdf'}
    audit = curate(candidates, {snapshot: source}, high = 40, low = 20)
    assert len(audit) == 18
    assert sum(row['disposition'] == 'accepted' for row in audit) == 17
    poppy, = [row for row in audit if row['disposition'] == 'quarantined']
    assert poppy['plant_species'] == 'Papaver rhoeas'
    assert poppy['normalized_inhibition_percent'] is None
    barley, = [row for row in audit if row['plant_species'] == 'Hordeum vulgare'
               and row['dose'] == '1.15']
    assert barley['normalized_inhibition_percent'] < 0


def test_callus_preserves_separate_assay_context_and_holds_conflicts():
    locators = count(1)

    def row(*values):
        return {'cells': [{'text': value, 'locator': str(next(locators))} for value in values]}

    body = []
    for compound in ('Salicylic acid', 'Syringic acid', 'Ferulic acid', 'Vanillic acid',
                     'p-Coumaric acid', 'p-Hydroxybenzoic acid'):
        fields = ('20 ± 1 a', '20 ± 1 a', '30 ± 2 b', '30 ± 2 b', '120 ± 3 c', '120 ± 3 c')
        body.append(row(compound, '10−5', *fields))
        body.append(row('10−3', *fields))
        body.append(row('10−2', *fields[:-1], '10 ± 1 d'))
    article = {'snapshot_sha256': CALLUS_SNAPSHOT, 'tables': [{'locator': CALLUS_TABLE, 'rows': [
        row('Chemical', 'Concentration', 'Portulaca oleracea', 'Chenopodium album', 'Pinellia ternata'),
        row(), *body, row('Control', '-', '100 ± 1 z', '-', '100 ± 1 z', '', '100 ± 1 z', ''),
    ]}]}
    candidates = list(callus_rows(article, '2026-11-25'))
    assert len(candidates) == 54
    assert {row['assay_context_id'] for row in candidates} == {'callus_ms_agar_fresh_weight'}
    assert {row['endpoint'] for row in candidates} == {'fresh_biomass'}
    conflicts = [row for row in candidates if 'paired fresh-weight' in row['review_decision_reason']]
    assert len(conflicts) == 6
    assert all(row['review_decision'] == 'quarantine' for row in conflicts)
    assert all(row['review_decision'] == 'quarantine' for row in candidates
               if row['native_substance'] in {'Ferulic acid', 'p-Coumaric acid'})
    stimulation = [row for row in candidates if row['native_value'] == '120']
    assert all(row['direction'] == 'increase' for row in stimulation)
    with pytest.raises(ValueError, match = 'callus paper changed'):
        list(callus_rows({**article, 'snapshot_sha256': 'different'}, '2026-11-25'))


def test_hazard_ledger_preserves_sources_censoring_and_exact_task_boundaries():
    resources = FOLIAR.parent
    sources = json.loads((resources / 'allelopathy_hazard_sources_v1.json').read_bytes())
    with (resources / 'allelopathy_hazard_review_2026-11-25.csv').open(encoding = 'utf-8') as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 18
    assert all(None not in row and None not in row.values() for row in rows)
    assert all(row['source_id'] in sources and row['locator'] for row in rows)
    assert all(float(row['value']) > 0 and row['qualifier'] in {'=', '>'} for row in rows)
    targets = [row for row in rows if row['review_status'] == 'benchmark_candidate']
    assert {(row['compound'], row['effect'], row['statistic'], row['qualifier'], row['unit'])
            for row in targets} == {('Eugenol', 'immobilization', 'EC50', '=', 'mg/L'),
                                    ('Syringic acid', 'mortality', 'LD50', '>', 'mg/kg')}
    assert all(sources[row['source_id']]['source_type'] == 'primary_article' for row in targets)
