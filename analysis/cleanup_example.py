"""Recompute the public example's real potency count and synthetic held-card totals."""

import argparse
import json
import re
from pathlib import Path
from xml.etree import ElementTree as ET

from bundle_access import Resolver, inspect_bundle
from ensemble_review import read_csv, review


def check(root):
    root = Path(root).resolve()
    findings = inspect_bundle(root / 'manifest.json', Resolver(root))
    if any(r['status'] != 'verified' for r in findings):
        raise ValueError('Example hash verification failed')
    rows = read_csv(root / 'pulegone-table.csv')
    xml = ET.parse(root / 'PMC9143748.1.xml').getroot()
    table = xml.find(".//table-wrap[@id='plants-11-01296-t002']/table")
    native_rows = table.findall('.//tr')
    for row in rows:
        match = re.fullmatch(r'plants-11-01296-t002/tbody/row\[(\d+)\]/cell\[(\d+)\]', row['source_locator'])
        if match is None:
            raise ValueError('Unexpected source cell locator')
        cell = list(native_rows[int(match[1]) - 1])[int(match[2]) - 1]
        native = ' '.join(''.join(cell.itertext()).split())
        if native != row['native_result_text']:
            raise ValueError('Native source cell differs from portable table')
    totals = {'real_pulegone_slots': len(rows),
              'real_fitted_potencies': sum(r['status'] == 'source_reported_fitted_potency' for r in rows),
              'real_missing_slots': sum(r['status'] == 'not_reported' for r in rows),
              'real_dose_response_rows': sum(r['response_percent_eligible'] == 'true' for r in rows)}
    cards = review(read_csv(root / 'identities.csv'), read_csv(root / 'predictions.csv'),
                   read_csv(root / 'observations.csv'), json.loads((root / 'policy.json').read_text()))
    if cards != json.loads((root / 'candidate_cards.json').read_text()):
        raise ValueError('Recomputed synthetic cards differ from the frozen example')
    return {**totals, 'synthetic': cards['counts']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('example', type=Path)
    print(json.dumps(check(parser.parse_args().example), indent=2))
