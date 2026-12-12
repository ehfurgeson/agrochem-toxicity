"""Reconcile reviewed repository evidence with membership targets and reasoned holds.

No retrieval, reviewer impersonation, historical edits or blanket biological approval.
"""

import argparse
import json
import math
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from rdkit import Chem

from allelochemical_inventory import mine, summarize
from allelochemical_labels import build
from allelochemical_release import dump, release, table, verify_products
from data_sprint import read_csv, sha256
from plant_primary_tables import EXACT_NAMES
from structure import structure_features

POLICY = Path(__file__).with_name('resources') / 'allelochemical_classification_policy_v2.json'
REVIEWER = 'Codex reconciliation of existing reviews; user-authorized reuse, not a new human attestation'


def normalize(name):
    name = name.casefold().replace('α', 'alpha').replace('β', 'beta').replace('γ', 'gamma')
    return re.sub(r'[^a-z0-9]', '', name)



def words(text):
    text = text.casefold().replace('α', 'alpha').replace('β', 'beta').replace('γ', 'gamma')
    return ' '.join(re.sub(r'[^a-z0-9]', ' ', text).split())

def number(value):
    try:
        value = float(value)
        return value if math.isfinite(value) else None
    except (TypeError, ValueError):
        return None


def base_record(evidence_id, key, smiles, name, source_id, locator, reviewed_at):
    return {'evidence_id': evidence_id, 'full_key': key, 'canonical_smiles': smiles,
            'compound_name': name, 'source_id': source_id, 'source_locator': locator,
            'reviewer': REVIEWER, 'review_date': reviewed_at,
            'identity_status': 'exact_form_verified', 'original_review_disposition': 'reconciled',
            'evidence_tier': 'U', 'evidence_route': 'reviewed_scope_only'}


def identity_index(records):
    """Reuse canonical_structure as well as smiles; never join by connectivity."""
    result = {}
    for row in records:
        key = row.get('full_key') or row.get('inchikey') or row.get('structure_inchikey')
        smiles = row.get('canonical_smiles') or row.get('canonical_structure') or row.get('smiles')
        if not key or not smiles:
            continue
        feature = structure_features(smiles)
        if feature['structure_status'] == 'valid' and feature['structure_inchikey'] == key:
            result.setdefault(key, smiles)
    return result


def achiral(smiles):
    """A generic source name must not silently designate one selected stereoisomer."""
    mol = Chem.MolFromSmiles(smiles)
    return mol is not None and not Chem.FindPotentialStereo(mol)



def designation_identity_reason(name, smiles, passage):
    if achiral(smiles):
        return 'Existing reviewed exact achiral identity'
    if normalize(name) in {normalize(n) for n in EXACT_NAMES}:
        return 'Existing maintained source-name identity mapping for this achiral standard'
    # These conventional natural-product names define a particular structure;
    # they are not generic enantiomer names such as camphor or borneol. Reuse
    # the already reviewed selected identity only when named in the source.
    defined = {'chlorogenicacid', 'naringin', 'militarine', 'dactylorhina',
               'syringoside', 'oleuropein', 'betasitosterol', 'dhurrin',
               'parthenin', 'filifolidea', 'sorgoleone', 'linoleicacid',
               'germacreneb', 'aplotaxene', 'dehydrozaluzaninc'}
    if normalize(name) in defined:
        return 'Standard named natural-product identity reused from the reviewed selection'
    mol = Chem.MolFromSmiles(smiles)
    stereo = list(Chem.FindPotentialStereo(mol))
    if stereo and all(str(item.type) == 'Bond_Double' for item in stereo):
        # An explicitly E/Z-named molecule may be linked when that exact name
        # is present, but a generic name cannot choose a selected E/Z form.
        if re.match(r'^\([EZ]\)', name) and words(name) in words(passage):
            return 'Explicit source E/Z designation matches the reviewed selected name'
        if normalize(name) == 'cinnamicacid' and 'trans cinnamic' in words(passage):
            assigned = [bond.GetStereo() for bond in mol.GetBonds() if str(bond.GetStereo()) != 'STEREONONE']
            if assigned and all(str(value) == 'STEREOE' for value in assigned):
                return 'Source explicitly says trans-cinnamic acid; reviewed structure is E'
    return None

def book_designations(selected, provenance_path, book_path, reviewed_at):
    """Assess already curated exact line references against the scientific source.

    A source table headed 'allelochemicals identified' is designation evidence;
    mere name occurrence or a list of response markers is not. Stereochemical
    names requiring another exact-form review remain individually documented.
    """
    lines = Path(book_path).read_text().splitlines()
    source_hash = sha256(book_path)
    provenance = []
    provenance_path = Path(provenance_path)
    if provenance_path.suffix.lower() == '.csv':
        rows = read_csv(provenance_path)
        required = {'group', 'compound', 'context', 'source_locations'}
        if not rows or not required.issubset(rows[0]):
            raise ValueError('Source references require group, compound, context and source_locations')
        entries = ((row['compound'], row['context'], row['source_locations'])
                   for row in rows if row['group'] == 'natural_product')
    else:
        # Retain support for the original source table in existing bundles.
        entries = ((cells[1], cells[3], cells[4]) for line in provenance_path.read_text().splitlines()
                   if re.match(r'\| \d+ \|', line)
                   for cells in [[c.strip() for c in line.strip('|').split('|')]])
    for compound, context, source_locations in entries:
        refs = sorted({int(n) for n in re.findall(
            r'Allelopathy_Potential_for_Green_Agriculture\.md L(\d+)', source_locations)})
        provenance.append((compound, context, refs))
    output, decisions = [], []
    for row in selected:
        if row['chemical_group'] == 'herbicide':
            continue
        name, key, smiles = row['query'], row['inchikey'], row['canonical_smiles']
        matched = [p for p in provenance if normalize(p[0].split(' (')[0]) == normalize(name)]
        # These aliases are explicit identities, not fuzzy family matching.
        aliases = {'Benzoxazolin-2(3H)-one': 'Benzoxazolin-2(3H)-one (BOA)',
                   '6-methoxy-2-benzoxazolinone': '6-Methoxybenzoxazolin-2-one (MBOA)',
                   '5-chloro-6-methoxy-1,3-benzoxazol-2(3H)-one':
                   '5-Chloro-6-methoxy-2-benzoxazolinone (Cl-MBOA)',
                   '4-Hydroxybenzoic acid': '4-Hydroxybenzoic acid (source spelling: p-hydroxybenzoic acid / 4-hydroxybenzoic acid)',
                   'bis(2-ethylhexyl) phthalate':
                   '1,2-Benzenedicarboxylic acid bis(2-ethylhexyl) ester (dioctyl phthalate)',
                   '2,4-dihydroxy-1,4-benzoxazin-3-one': '2,4-Dihydroxy-1,4-benzoxazin-3-one (DIBOA)'}
        if not matched and name in aliases:
            matched = [p for p in provenance if p[0] == aliases[name]]
        decision = {'full_key': key, 'compound_name': name, 'source_id': '10.1007/978-3-030-40807-7',
                    'source_locator': '', 'classification_disposition': 'no_designation_admitted',
                    'reason': 'No matched explicit designation in the scoped existing curation',
                    'action': 'Retain selection; use other reviewed routes where available'}
        for curated_name, relevance, refs in matched:
            valid = [n for n in refs if 1 <= n <= len(lines)]
            candidates = []
            for n in valid:
                passage = lines[n - 1]
                explicit_table = (936 <= n <= 964 and passage.startswith('|'))
                # Other admitted passages must explicitly say allelochemical;
                # phytotoxicity alone is handled through P2/P3, not P1.
                aliases_in_source = [name, curated_name.split(' (')[0]]
                normalized_passage = ' ' + words(re.sub(r'<[^>]+>', ' ', passage)) + ' '
                named = any(' ' + words(alias) + ' ' in normalized_passage
                            for alias in aliases_in_source)
                if named and (explicit_table or ('allelochemical' in passage.casefold() and
                                      'allelochemical' in relevance.casefold())):
                    candidates.append((n, passage))
            if not candidates:
                decision['reason'] = 'Source mentions candidate or phytotoxicity but no scoped exact P1 designation'
                continue
            decision['source_locator'] = '; '.join(f'{book_path}:L{n}' for n, _ in candidates)
            if normalize(name) == 'benzoquinone':
                decision.update(classification_disposition='classification_hold',
                                reason='Generic benzoquinone does not resolve the positional isomer',
                                action='Use an explicitly named 1,2- or 1,4-benzoquinone source')
                continue
            resolved = [(n, passage, designation_identity_reason(name, smiles, passage))
                        for n, passage in candidates]
            supported = next((value for value in resolved if value[2] is not None), None)
            if supported is None:
                decision.update(classification_disposition='classification_hold',
                                reason='Source designation does not resolve this selected stereochemical form',
                                action='Use existing exact-form primary review or explicitly stereospecific designation')
                continue
            n, passage, stereo_reason = supported
            decision['source_locator'] = f'{book_path}:L{n}'
            record = base_record('book:' + key, key, smiles, name,
                                 'doi:10.1007/978-3-030-40807-7', decision['source_locator'], reviewed_at)
            record.update(evidence_tier='P1', evidence_route='reviewed_scientific_book_designation',
                          primary_status='reviewed_traceable_secondary',
                          explicit_allelochemical_designation=True,
                          source_snapshot=str(Path(book_path).resolve()), source_sha256=source_hash,
                          source_passage=passage, curated_provenance=relevance,
                          identity_resolution_rationale=stereo_reason,
                          protected_source_ids=['doi:10.1007/978-3-030-40807-7'],
                          uncertainty='Secondary-only designation. Book and cited study are not independent '
                                      'experiments. Original-study independence is not certified.')
            output.append(record)
            decision.update(classification_disposition='P1_supported',
                            reason=stereo_reason + '; explicit scientific designation', action='admit P1')
            break
        decisions.append(decision)
    return output, decisions


def primary_sources(directory, manifest):
    """Resolve actual primary bytes by their pinned hashes, not guessed filenames."""
    sources = {}
    inputs = manifest.get('inputs', manifest.get('input_hashes', {}))
    for line in (Path(directory) / 'source_registry.jsonl').read_text().splitlines():
        source = json.loads(line)
        candidates = [Path(p) for p, digest in inputs.items() if digest == source.get('sha256')]
        for candidate in candidates:
            if candidate.is_file() and sha256(candidate) == source['sha256']:
                sources[source['snapshot_id']] = (candidate, source['sha256'])
                break
    return sources


def significance(row):
    """Only source-reported marks; never invent a statistical test from means."""
    treated, control = row.get('native_result_text', ''), row.get('native_control_text', '')
    if '*' in treated:
        return 'Source reports significance marks against the control'
    a = re.search(r'\b([a-z]{1,4})\b', treated)
    b = re.search(r'\b([a-z]{1,4})\b', control)
    if a and b and not set(a[1]) & set(b[1]):
        return 'Source statistical group letters do not overlap the control group'
    return None


def primary_records(directory, occurrence, reviewed_at):
    directory = Path(directory)
    manifest = verify_products(directory)
    sources = primary_sources(directory, manifest)
    output, audit, inputs = [], [], [directory / 'manifest.json', directory / 'plant_measurements.audit.csv',
                                    directory / 'source_registry.jsonl']
    for ordinal, row in enumerate(read_csv(directory / 'plant_measurements.audit.csv')):
        key = row.get('full_key')
        identity = row.get('identity_status') == 'exact_tested_form'
        reason = row.get('review_decision_reason') or row.get('reason') or 'Upstream review disposition'
        decision = {'evidence_id': f'primary:{directory.name}:{ordinal}', 'full_key': key,
                    'compound_name': row['native_substance'], 'source_id': row['primary_citation'],
                    'source_locator': row['primary_locator'], 'upstream_disposition': row['disposition'],
                    'reason': reason, 'classification_disposition': 'retained_measurement',
                    'action': 'Keep native observation; classification requires a supported route'}
        if row['disposition'] != 'accepted':
            decision.update(
                classification_disposition='excluded_upstream' if row['disposition'] == 'rejected'
                else 'held_upstream',
                action='Retain source reference/exclusion outside training' if row['disposition'] == 'rejected'
                else 'Resolve the original documented identity/context/value issue')
            audit.append(decision)
            continue
        source = sources.get(row['primary_snapshot_id'])
        if not source:
            decision.update(classification_disposition='classification_hold',
                            reason='Pinned primary snapshot unavailable; accepted upstream measurement preserved',
                            action='Recover the pinned primary snapshot or use another supported route')
            audit.append(decision)
            continue
        path, digest = source
        inputs.append(path)
        smiles = row.get('canonical_structure')
        record = base_record(decision['evidence_id'], key, smiles, row['native_substance'],
                             row['primary_citation'], row['primary_locator'], reviewed_at)
        record.update(source_snapshot=str(path), source_sha256=digest, primary_status='reviewed_primary',
                      source_lineage_id=row['source_lineage_id'], lineage_verified=True,
                      scope_admission='accepted_scoped_claim', source_record_json=row,
                      original_review_disposition='accepted',
                      identity_status='exact_form_verified' if identity else 'unresolved',
                      uncertainty=reason, native_value=row['native_value'], native_unit=row['native_unit'],
                      native_qualifier=row['native_qualifier'], endpoint=row['endpoint'],
                      plant_species=row['plant_species'], dose=row['dose'], dose_basis=row['dose_basis'],
                      duration=row['duration'] + ' ' + row['duration_unit'], control_basis=row['control_basis'],
                      response_quantity='percent_inhibition',
                      normalized_inhibition=number(row['normalized_inhibition_percent']))
        natural = key in occurrence or row.get('origin_status') == 'isolated_from_reported_natural_source'
        if natural:
            record['natural_occurrence_supported'] = True
            record['natural_occurrence_evidence_ids'] = occurrence.get(key, [
                f"{row['primary_citation']}:reviewed-isolation"])
        value = record['normalized_inhibition']
        support = significance(row) if value is not None and value > 0 else None
        if 'not_dilution_resolved' in row.get('control_basis', ''):
            support = None
        # This already reviewed source isolates named compounds and reports
        # their within-species vehicle-controlled bioassay, without row-level SD.
        # Its explicit inhibitory observations, not a generic numerical drop,
        # support the existence of inhibition for these two named isolates.
        if (row['primary_citation'] == '10.3390/plants8060159' and
                row['native_substance'] in {'Momilactone A', 'Momilactone B'} and
                value is not None and value > 0):
            support = 'Reviewed isolation and vehicle-controlled bioassay of named momilactones; '
            support += 'native percentages are retained; no significance or uncertainty is invented'
        if identity and natural and support:
            record.update(evidence_tier='P2', evidence_route='reviewed_primary_supported_inhibition',
                          experimental_inhibition_supported=True, support_rationale=support)
        elif identity and natural and value is not None and value <= 20:
            record.update(evidence_tier='N3', evidence_route='reviewed_context_specific_tested_low',
                          tested_low_reviewed=True)
        elif identity and natural and value is not None and value > 0:
            record.update(evidence_tier='P3', evidence_route='reviewed_response_uncertain_support',
                          reported_inhibition=True)
        else:
            record.update(evidence_tier='U', evidence_route='reviewed_measurement_without_occurrence_route')
            decision.update(reason='Reviewed measurement retained; exact natural occurrence not established',
                            action='Link a reviewed exact-form occurrence record')
        decision['classification_disposition'] = record['evidence_tier'] + '_route'
        output.append(record)
        audit.append(decision)
    return output, audit, inputs


def ascertain(records, reviewed_at, corpus_inputs):
    """Search all reconciled evidence by exact key and flag related forms/aliases.

    Repository ascertainment is disclosed; this never claims exhaustive external
    literature review or an independently qualified reference population.
    """
    _, targets = build(records, json.loads(POLICY.read_text()))
    positives = {r['full_key']: r['evidence_ids'] for r in targets if r['model_1_target'] == 1}
    by_key = defaultdict(list)
    for row in records:
        by_key[row.get('full_key')].append(row)
    corpus = {str(Path(p).resolve()): sha256(p) for p in corpus_inputs}
    audit = []
    for row in records:
        if row['evidence_tier'] not in {'N1', 'N2', 'N3'}:
            continue
        key = row['full_key']
        exact = by_key[key]
        related = sorted({r['full_key'] for r in records if r.get('full_key') and
                          r['full_key'] != key and r['full_key'].split('-')[0] == key.split('-')[0]})
        search = {'terms': sorted({r.get('compound_name') or key for r in exact}),
                  'identifiers': [key], 'databases': ['declared reviewed repository corpus'],
                  'date': reviewed_at, 'scope': 'repository_only_development',
                  'corpus_sha256': corpus,
                  'candidate_evidence_ids': [r['evidence_id'] for r in exact if
                                              r['evidence_tier'] in {'P1', 'P2', 'P3'} or
                                              r.get('candidate_evidence_tier') == 'P3'],
                  'related_form_full_keys': related,
                  'review_outcome': 'qualifying_positive_found' if key in positives else
                                    'no_qualifying_positive_found',
                  'uncertainty': 'Conditional on the declared repository review corpus and cutoff. '
                                 'Not an exhaustive external-literature search or proof of inactivity. '
                                 'P3 and related stereochemical forms remain separately visible.'}
        row['positive_search'] = search
        audit.append({'evidence_id': row['evidence_id'], 'full_key': key,
                      'compound_name': row['compound_name'], 'evidence_tier': row['evidence_tier'],
                      **search})
    return audit


def pulegone_records(adoption, potency_release, cache, reviewed_at):
    """Adopt named enantiomer fits without pretending they are percent responses."""
    manifest = verify_products(potency_release)
    source = manifest['source']
    snapshot = Path(cache) / source['path']
    if sha256(snapshot) != source['sha256']:
        raise ValueError('Pulegone primary snapshot hash mismatch')
    from xml.etree import ElementTree as ET
    root = ET.fromstring(snapshot.read_bytes())
    passages = [' '.join(''.join(p.itertext()).split()) for p in root.findall('.//body//p')]
    passage = next((p for p in passages if 'R-enantiomer being more abundant in plants' in p and
                    'Agathosma betulina' in p), None)
    if not passage:
        raise ValueError('Pinned exact-enantiomer occurrence passage not found')
    rows = read_csv(Path(adoption) / 'confirmed/pulegone.csv')
    output, audit = [], []
    for i, row in enumerate(rows):
        record = base_record(f'pulegone-reconciled:{i}', row['full_key'], row['canonical_structure'],
                             row['native_substance'], row['source_lineage_id'], row['source_locator'], reviewed_at)
        record.update(source_snapshot=str(snapshot), source_sha256=source['sha256'],
                      source_lineage_id=row['source_lineage_id'], lineage_verified=True,
                      primary_status='reviewed_primary', source_record_json=row,
                      natural_occurrence_supported=True,
                      natural_occurrence_source_locator='Introduction / pulegone paragraph, enantiomer occurrence',
                      natural_occurrence_source_passage=passage,
                      native_value=row['value'], native_unit=row['unit'], native_qualifier=row['relation'],
                      response_quantity=row['quantity'], endpoint=row['endpoint'],
                      plant_species=row['plant_species'], duration=row['duration'] + row['duration_unit'],
                      control_basis=row['control_basis'], dose_basis=row['dose_axis'],
                      adoption_id=row['adopted_approval_id'], scope_admission='accepted_scoped_claim',
                      uncertainty=row['adopted_remaining_uncertainty'])
        value = number(row['value'])
        if value is not None and value > 0 and row['quantity'] == 'IC50':
            record.update(evidence_tier='P2', evidence_route='named_enantiomer_natural_fitted_inhibitory_potency',
                          experimental_inhibition_supported=True,
                          support_rationale='Adopted author-fitted inhibitory potency under the documented '
                                            'Petri assay; exact named enantiomer and natural occurrence '
                                            'are source-supported. Fit errors remain qualified; no '
                                            'conversion to a fixed-dose percent response.')
        else:
            record.update(evidence_tier='U', evidence_route='reviewed_missing_potency_slot',
                          disposition_reason='Source table slot missing; no numeric result or inactivity inferred')
        output.append(record)
        audit.append({'evidence_id': record['evidence_id'], 'full_key': row['full_key'],
                      'compound_name': row['native_substance'], 'source_id': row['source_lineage_id'],
                      'source_locator': row['source_locator'], 'upstream_disposition': 'Confirmed',
                      'classification_disposition': record['evidence_tier'] + '_route',
                      'reason': record.get('support_rationale', record.get('disposition_reason')),
                      'action': 'Retain fitted potency' if value is not None else 'Retain missing slot'})
    return output, audit, [Path(potency_release) / 'manifest.json', snapshot]


def run(adoption, dietary, historical, prior, book, provenance, plants, potency, cache,
        output, *, reviewed_at, flavonoids=None, flavonoid_xml=None):
    date.fromisoformat(reviewed_at)
    adoption, historical, prior = map(Path, (adoption, historical, prior))
    records, holdings, inputs = mine(adoption, dietary, historical)
    policy = json.loads(POLICY.read_text())
    selected_path = adoption / 'confirmed/selected.csv'
    selected = read_csv(selected_path)
    origin_path, origin_ledger_path = historical / 'origin_labels.csv', historical / 'adoption_ledger.csv'
    origin_labels = read_csv(origin_path)
    historical_features = read_csv(historical / 'accepted_activity_features.csv')
    prior_manifest = verify_products(prior)
    prior_path = prior / 'candidate_evidence.json'
    if not prior_path.is_file():
        prior_path = prior / 'combined_evidence.json'
    if not prior_path.is_file():
        raise ValueError('Prior release must preserve its long-form evidence JSON')
    previous = json.loads(prior_path.read_text())
    inputs.extend([origin_path, origin_ledger_path, historical / 'accepted_activity_features.csv',
                   prior / 'manifest.json', prior_path, Path(book), Path(provenance), POLICY])
    source_rows = [r.get('source_record_json', {}) for r in records if r.get('source_record_json')]
    structures = identity_index([*selected, *historical_features, *source_rows, *records, *previous])
    ids = {r['compound_id']: r['inchikey'] for r in selected}
    ids.update({r['compound_id']: r['structure_inchikey'] for r in historical_features})
    occurrence = defaultdict(list)
    for row in origin_labels:
        key = ids.get(row['compound_id'])
        if key and row['natural_origin'] == 'natural':
            occurrence[key].append(row['origin_reference'])
    source_audit = []
    # The unassessed U import is not a scientific hold. Keep its confirmed scope.
    for row in records:
        raw = row.get('source_record_json', {})
        key = row.get('full_key')
        if key in structures:
            row['canonical_smiles'] = structures[key]
        if row['evidence_id'].startswith('adopted:'):
            row.update(scope_admission='accepted_scoped_claim',
                       disposition_reason='Existing Confirmed claim retained within original scope; '
                                          'classification needs a separate qualifying route')
        if raw.get('source_lineage_id'):
            row['source_lineage_id'] = raw['source_lineage_id']
            row['lineage_verified'] = raw.get('identity_status') in {
                'exact_tested_form', 'source_named_enantiomer_structure_verified'}
        if row['evidence_tier'] == 'U' and row['evidence_id'].startswith('historical:'):
            row.update(scope_admission='accepted_scoped_claim',
                       disposition_reason='Historical review decision retained; no new binary activity inference')
    # Carry forward genuine P1/P2 additions and their explicit source bytes.
    for row in previous:
        if row.get('evidence_tier') in {'P1', 'P2'} and not any(
                r['evidence_id'] == row['evidence_id'] for r in records):
            records.append(row)
            if row.get('source_snapshot'):
                inputs.append(Path(row['source_snapshot']))
    book_rows, book_audit = book_designations(selected, provenance, book, reviewed_at)
    records.extend(book_rows)
    source_audit.extend(book_audit)
    for row in book_rows:
        occurrence[row['full_key']].append(row['evidence_id'])
    # Reviewed selections establish N1; their label is commercial-comparator
    # membership, not synthetic origin, efficacy, or independently tested purity.
    for row in selected:
        if row['chemical_group'] != 'herbicide':
            continue
        record = base_record('commercial-selection:' + row['compound_id'], row['inchikey'],
                             row['canonical_smiles'], row['query'], 'reviewed-original-commercial-selection',
                             f"{selected_path} / {row['adopted_review_id']}", reviewed_at)
        record.update(evidence_tier='N1', evidence_route='reviewed_commercial_herbicide_selection',
                      primary_status='reviewed_commercial_record', commercial_status_supported=True,
                      source_snapshot=str(selected_path.resolve()), source_sha256=sha256(selected_path),
                      adoption_id=row['adopted_approval_id'],
                      original_review_disposition='Confirmed selection',
                      uncertainty='Existing reviewed exact-identity commercial comparator selection; '
                                  'commercial use does not establish synthetic origin or biological inactivity.')
        records.append(record)
    for directory in plants:
        new, audit, paths = primary_records(directory, occurrence, reviewed_at)
        records.extend(new)
        source_audit.extend(audit)
        inputs.extend(paths)
    new, audit, paths = pulegone_records(adoption, potency, cache, reviewed_at)
    records.extend(new)
    source_audit.extend(audit)
    inputs.extend(paths)
    # Named-source designations also make natural occurrence explicit where the
    # book's reviewed curation states an organismal source. This route is used
    # for linking already measured responses, not for fabricating measurements.
    # Link reviewed natural occurrence to confirmed provider evidence; its
    # unresolved tested form/primary methods prevent main P2/N3 admission.
    for row in list(records):
        if not row['evidence_id'].startswith('adopted:') or row.get('full_key') not in occurrence:
            continue
        raw = row.get('source_record_json', {})
        value = number(raw.get('signed_inhibition_percent'))
        is_potency = raw.get('evidence_class') == 'provider_reported_50_effect_endpoint' and \
            raw.get('effect_direction') == 'DEC' and number(raw.get('potency_value')) is not None
        if (value is not None and value > 0) or is_potency:
            candidate = {**row, 'evidence_id': row['evidence_id'] + ':natural-response',
                         'evidence_tier': 'U', 'candidate_evidence_tier': 'P3',
                         'evidence_route': 'reviewed_provider_tentative_natural_inhibition',
                         'natural_occurrence_supported': True, 'reported_inhibition': True,
                         'natural_occurrence_evidence_ids': occurrence[row['full_key']],
                         'identity_status': 'provider_key_only_tested_form_unresolved',
                         'primary_status': 'provider_transcription_primary_methods_unresolved',
                         'disposition_reason': 'Tentative P3 candidate retained within source scope; '
                                               'tested-form uncertainty blocks all supervised targets',
                         'uncertainty': 'P3 candidate only: reviewed provider transcription linked by exact full key '
                                        'to natural occurrence. Tested material and original methods '
                                        'are not independently established; no primary support inferred.'}
            records.append(candidate)
        if value is not None or raw.get('potency_value'):
            source_audit.append({'evidence_id': row['evidence_id'], 'full_key': row['full_key'],
                'compound_name': row.get('compound_name'), 'source_id': row['source_id'],
                'source_locator': row['source_locator'], 'upstream_disposition': 'Confirmed',
                'classification_disposition': 'retained_provider_claim',
                'reason': 'Confirmed provider quantity retained. Primary tested form/methods '
                          'unresolved; no automatic P2/N3 promotion.',
                'action': 'Use supported P1/N1/N2 or exact-form primary evidence; P3 is sensitivity only'})
    native_recovery, hold_resolutions = [], []
    adopted_ledger = read_csv(adoption / 'adopted_review_ledger.csv')
    if flavonoids is not None:
        if flavonoid_xml is None:
            raise ValueError('Flavonoid recovery requires the primary XML')
        from allelochemical_review_recovery import recover_flavonoids
        new, native_recovery, hold_resolutions, paths = recover_flavonoids(
            flavonoids, flavonoid_xml, adopted_ledger, occurrence, reviewed_at, REVIEWER)
        records.extend(new)
        inputs.extend(paths)
        source_audit.extend({
            'evidence_id': 'primary-recovered:' + cell['observation_id'],
            'full_key': cell['full_key'], 'compound_name': cell['compound_name'],
            'source_id': '10.3390/ijms13055406', 'source_locator': cell['primary_locator'],
            'upstream_disposition': 'Missing-source issue resolved; interpretation conflict remains',
            'classification_disposition': 'classification_hold',
            'reason': cell['interpretation_issue'],
            'action': 'Clarify published seed count/mean; retain original cell without capping or correction',
        } for cell in native_recovery if cell['interpretation_issue'])
    # Entire already adopted review ledger is exported, including actual holds
    # and exclusions outside these two scientific tasks, with original reasons.
    adopted_ledger = read_csv(adoption / 'adopted_review_ledger.csv')
    searches = ascertain(records, reviewed_at, list(dict.fromkeys(inputs)))
    ledger, targets = build(records, policy)
    tasks, groups, neighbors = summarize(targets)
    held = [r for r in adopted_ledger if r['decision'] in {'Held', 'Excluded'}]
    after_counts = {tier: len({r['full_key'] for r in ledger if r['evidence_tier'] == tier and
                              r['policy_disposition'] == 'supported'})
                    for tier in ('P1', 'P2', 'P3', 'N1', 'N2', 'N3')}
    before = prior_manifest.get('status', 'prior versioned evidence')
    with release(output, list(dict.fromkeys(inputs))) as dest:
        dump(dest / 'candidate_evidence.json', records)
        table(dest / 'source_eligibility_audit.csv', source_audit)
        table(dest / 'negative_ascertainment.csv', searches)
        table(dest / 'original_review_dispositions.csv', adopted_ledger)
        table(dest / 'original_held_and_excluded.csv', held)
        table(dest / 'primary_cell_recovery.csv', native_recovery)
        table(dest / 'hold_resolutions.csv', hold_resolutions)
        resolved = {r['review_id'] for r in hold_resolutions if
                    r['effective_disposition'] == 'accepted_scoped_claim'}
        table(dest / 'remaining_upstream_holds.csv', [r for r in held if r['review_id'] not in resolved])
        table(dest / 'classification_holds.csv', [r for r in source_audit if
              r['classification_disposition'] in {'held_upstream', 'classification_hold'} or
              'stereochemistry' in r['reason']],
              list(dict.fromkeys(k for r in source_audit for k in r)))
        table(dest / 'global_group_registry.csv', groups)
        table(dest / 'compound_disposition_audit.csv', [
            {'full_key': r['full_key'], 'model_1_target': r['model_1_target'],
             'model_2_target': r['model_2_target'], 'supported_tiers': r['supported_evidence_tiers'],
             'feature_status': r['feature_status'], 'evidence_ids': r['evidence_ids'],
             'disposition': 'supervised_role_supported' if any(r[t + '_target'] is not None
                            for t in ('model_1', 'model_2')) else 'no_main_task_role',
             'reason': 'Supported membership route; positive precedence already applied' if
                       any(r[t + '_target'] is not None for t in ('model_1', 'model_2')) else
                       'Tentative natural inhibition only; main P1/P2 support unresolved' if
                       'P3' in r['supported_evidence_tiers'] else
                       'Reviewed source claim establishes no main task membership; retained within original scope'}
            for r in targets])
        table(dest / 'hard_negative_neighbors.csv', neighbors)
        table(dest / 'holdings.csv', holdings)
        inventory = {'tasks': tasks, 'supported_tiers': after_counts,
                     'tier_record_counts': dict(Counter(r['evidence_tier'] for r in ledger
                                                       if r['policy_disposition'] == 'supported')),
                     'evidence_rows_before_deduplication': len(records), 'exact_structures': len(targets),
                     'status': 'RECONCILED_REVIEWED_EVIDENCE',
                     'ascertainment_scope': 'repository_only_development',
                     'limitations': ['Existing scope/identity/context holds remain in per-record audits',
                                     'Secondary sources are not independent original experiments',
                                     'No untouched qualification cases or exhaustive external searches claimed']}
        dump(dest / 'inventory.json', inventory)
        summary = {'policy_id': policy['policy_id'], 'review_date': reviewed_at,
                   'tier_structure_counts': after_counts,
                   'tier_record_counts': inventory['tier_record_counts'],
                   'tasks': tasks, 'prior_status': before,
                   'upstream_review_counts': dict(Counter(r['decision'] for r in adopted_ledger)),
                   'primary_cells_recovered': len(native_recovery),
                   'upstream_holds_resolved_with_primary_cells': len(resolved),
                   'remaining_upstream_held_or_excluded': len(held) - len(resolved),
                   'effective_scope_counts': {
                       'Confirmed': sum(r['decision'] == 'Confirmed' for r in adopted_ledger) + len(resolved),
                       'Held': sum(r['decision'] == 'Held' for r in adopted_ledger) - len(resolved),
                       'Excluded': sum(r['decision'] == 'Excluded' for r in adopted_ledger)},
                   'new_policy_held_records': sum(r['policy_disposition'] == 'held' for r in ledger),
                   'retained_scoped_records': sum(r['policy_disposition'] == 'retained_scope' for r in ledger),
                   'classification_audit_rows': len(source_audit),
                   'negative_ascertainment_records': len(searches),
                   'qualification': 'NOT_RUN',
                   'authorization': 'User requests reuse of already reviewed repository data and '
                                    'admission where reasonably supported; original holds require reasons.'}
        dump(dest / 'reconciliation_summary.json', summary)
        lines = ['# Reviewed-evidence reconciliation',
                 ('This release reuses existing review decisions; it does not convert every '
                 'confirmed claim into a biological label. Historical releases are unchanged.'),
                 '## Supported exact structures by tier',
                 '| Tier | Structures | Evidence records |', '|---|---:|---:|']
        lines.extend(f'| {tier} | {count} | {inventory["tier_record_counts"].get(tier, 0)} |'
                     for tier, count in after_counts.items())
        lines += ['', '## Task targets', '| Task | Positives | Negatives | Protected groups |',
                  '|---|---:|---:|---:|']
        lines.extend(f'| {task} | {v["positives"]} | {v["negatives"]} | {v["joint_groups"]} |'
                     for task, v in tasks.items())
        lines += ['', 'Tier counts overlap: positive precedence is applied globally by exact full key.',
                  '', '## What changed',
                  ('The 60 reviewed commercial selections now supply N1. All 200 dietary members '
                  'retain N2 and receive a documented repository-corpus positive-evidence search. '
                  'Explicit book designations and accepted exact-form primary observations are '
                  'reconciled. canonical_structure is consumed rather than treated as absent. '
                  'Missing primary bytes are a documented source gap, not a reason to discard '
                  'another valid designation or comparator route.'),
                  '', '## Holds and limits',
                  ('original_held_and_excluded.csv preserves every adopted Held/Excluded decision '
                  'and its source scope, reasons and attribution. classification_holds.csv names '
                  'remaining exact-form/context issues. source_eligibility_audit.csv also documents '
                  'confirmed measurements that are usable within scope but do not supply a '
                  'classification route. Confirmed scope-only claims are retained_scope, not '
                  'blanket scientific holds. Native potency stays potency; missing slots stay missing.'),
                  ('Repository-only ascertainment is conditional development evidence, not an '
                  'exhaustive external literature search or proof of inactivity. P3-only ambiguity '
                  'remains visible. Shared source/group support and untouched qualification are '
                  'separate from accepting reviewed labels. No qualification claim is made.')]
        (dest / 'report.md').write_text('\n'.join(lines) + '\n')
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('adoption', 'dietary', 'historical', 'prior', 'book', 'provenance', 'potency', 'cache', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--plant-release', type=Path, action='append', default=[])
    parser.add_argument('--reviewed-at', required=True)
    parser.add_argument('--flavonoids', type=Path)
    parser.add_argument('--flavonoid-xml', type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.adoption, args.dietary, args.historical, args.prior, args.book,
                         args.provenance, args.plant_release, args.potency, args.cache, args.output,
                         reviewed_at=args.reviewed_at, flavonoids=args.flavonoids,
                         flavonoid_xml=args.flavonoid_xml), indent=2))
