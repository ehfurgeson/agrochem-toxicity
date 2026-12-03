"""Reconcile user-selected Tier A/B dossiers into the existing two target policies."""

import argparse
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET

from rdkit import Chem

from allelochemical_inventory import summarize
from allelochemical_labels import build
from allelochemical_reconcile import POLICY, designation_identity_reason, normalize, words
from allelochemical_release import dump, release, table, verify_products
from data_sprint import sha256
from structure import structure_features

# Conventional exact natural-product names, unlike generic camphor/pinene or
# glycoside shorthand. This map pins the imported identity rather than choosing
# a different enantiomer or parent to obtain more training cases.
NAMED_FORMS = {
    'carnosicacid': 'QRYRORQUOLYVBU-VBKZILBWSA-N',
    'quinicacid': 'AAWZDTNXLSGCEK-LNVDRNJUSA-N',
    'rosmarinicacid': 'DOUMFZQKYFQNTF-WUTVXBCWSA-N',
    'medicagenicacid': 'IDGXIXSKISLYAC-WNTKNEGGSA-N',
    'soyasaponini': 'PTDAHAWQAGSZDD-IOVCITQVSA-N',
}
NON_PLANTS = ('aphis', 'fusarium', 'sinorhizobium', 'myxococcus')
POTENCY = re.compile(r'\b(?:EC|IC|I)(?:g|r|s)?\s*50\b', re.IGNORECASE)


def verify_bundle(bundle):
    bundle = Path(bundle).resolve()
    declarations = json.loads((bundle / 'provenance/hashes.json').read_text())['files']
    inputs = [bundle / 'provenance/hashes.json']
    for entry in declarations:
        path = (bundle / entry['path']).resolve()
        if not path.is_relative_to(bundle) or not path.is_file():
            raise ValueError(f'Missing or external addition input: {entry["path"]}')
        if sha256(path) != entry['sha256']:
            raise ValueError(f'Addition input hash mismatch: {entry["path"]}')
        inputs.append(path)
    sources = {}
    for source in json.loads((bundle / 'provenance/sources.json').read_text()):
        paper = source['pmcid']
        snapshot = bundle / source['source_xml']
        if sha256(snapshot) != source['source_xml_sha256']:
            raise ValueError(f'Source XML hash mismatch: {paper}')
        validation = json.loads((bundle / source['validation_report']).read_text())
        if not all(validation['statuses'].get(k) is True for k in ('schema_valid', 'source_grounding_valid')):
            raise ValueError(f'Unvalidated extraction: {paper}')
        root = ET.fromstring(snapshot.read_bytes())
        article = root if root.tag == 'article' else root.find('.//article')
        sources[paper] = {**source, 'snapshot': snapshot, 'root': root,
                          'article_type': article.get('article-type') if article is not None else None,
                          'text': words(' '.join(root.itertext()))}
    return sources, inputs


def identity_reason(compound):
    identity = compound['identity']
    pc = identity.get('pubchem') or {}
    if not pc.get('smiles') or not pc.get('inchikey'):
        return None, 'missing_exact_structure'
    f = structure_features(pc['smiles'])
    if f['structure_status'] != 'valid' or f['structure_inchikey'] != pc['inchikey']:
        return None, 'structure_key_mismatch_or_unsupported'
    if identity.get('entity_kind') != 'individual_compound':
        return None, 'not_an_individual_compound'
    name = compound['name']
    if normalize(pc.get('name', '')) != normalize(name) and not pc.get('queried_as'):
        return None, 'name_lookup_selected_different_chemical_form'
    conventional = designation_identity_reason(name, pc['smiles'], '')
    if conventional and 'maintained source-name identity' in conventional:
        return conventional, None
    mol = Chem.MolFromSmiles(pc['smiles'])
    stereo = Chem.FindPotentialStereo(mol)
    if any(str(item.specified) == 'Unspecified' for item in stereo):
        return None, 'unresolved_source_stereochemistry'
    if not stereo:
        return 'Exact source name and achiral structure/key agreement', None
    if NAMED_FORMS.get(normalize(name)) == pc['inchikey']:
        return 'Pinned conventional natural-product form; source name and PubChem representation agree', None
    if re.search(r'\([0-9RSEZ, -]+\)', name) or name.startswith(('D-', 'L-')):
        return 'Explicit source stereochemical name retained in the matching structure lookup', None
    reason = designation_identity_reason(name, pc['smiles'], ' '.join(
        c['quote'] for c in compound['origins'] + compound['effects']))
    return reason, None if reason else 'source_name_does_not_resolve_selected_stereoisomer'


def grounded(claim, source):
    # Packet table separators and inline XML are formatting; the original quote
    # and native values are retained verbatim. Validation alone does not certify
    # the experimental interpretation or exact chemical form.
    quote = words(claim.get('quote', ''))
    if not quote:
        return False
    if quote in source['text'] or quote.replace(' ', '') in source['text'].replace(' ', ''):
        return True
    # Extracted table quotes may combine a treatment cell with its row/column
    # headers. Require every token in the specifically addressed source table,
    # rather than demanding those headers be adjacent to the native value.
    locator = claim.get('source_locator', '').split('/')[0]
    element = source['root'].find(f'.//*[@id="{locator}"]') if locator else None
    if element is not None and (element.tag in {'table-wrap', 'table'}):
        table_words = set(words(' '.join(element.itertext())).split())
        return set(quote.split()) <= table_words
    return False


def support(effect):
    if effect['preparation_type'] != 'pure_compound':
        return None, 'not_a_pure_compound_observation'
    if not effect.get('recipient_species') or any(n in effect['recipient_species'].lower() for n in NON_PLANTS):
        return None, 'nonplant_or_unresolved_recipient'
    if effect['effect_direction'] != 'inhibition':
        return None, 'noninhibitory_response_retained_without_positive_target'
    if re.search(r'conflict|contradict|inconsisten', effect.get('notes', ''), re.IGNORECASE):
        return None, 'source_observation_conflict'
    if POTENCY.search(effect['endpoint']):
        match = re.match(r'\s*([0-9]+(?:\.[0-9]+)?)', effect.get('native_value', ''))
        if match and float(match[1]) > 0:
            return 'P2', 'Source-defined inhibitory potency supports inhibition; remains a potency quantity'
        return 'P3', 'Inhibitory potency lacks a supported numeric estimate'
    persuasive = re.search(r'significant|dose.dependent|concentration.dependent|complete.*suppress|inhibit',
                           effect.get('quote', ''), re.IGNORECASE)
    contextual_mean = (effect.get('native_value') and effect.get('dose') and
                       (effect.get('uncertainty') or effect.get('replication')))
    if effect.get('control') and (persuasive or contextual_mean):
        return 'P2', 'Controlled primary plant inhibition with dose/response or source narrative context; missing duration remains unknown, not an automatic exclusion. No 40% cutoff or invented significance'
    return 'P3', 'Reported primary inhibition; control, direction magnitude or experimental support remains incomplete'


def prepare(compounds, sources, reviewed_at):
    additions, audits = [], []
    for ordinal, compound in enumerate(compounds, 1):
        pc = compound['identity'].get('pubchem') or {}
        reason, identity_hold = identity_reason(compound)
        natural = [c for c in compound['origins'] if c.get('in_scope') is True and
                   c['evidence_level'] == 'primary' and sources[c['paper_id']]['article_type'] == 'research-article'
                   and grounded(c, sources[c['paper_id']])]
        origin_ids = [f"tier-ab:{ordinal:03d}:origin:{i}" for i, c in enumerate(compound['origins'])
                      if c in natural]
        first = len(additions)
        for kind, claims in [('origin', compound['origins']), ('effect', compound['effects'])]:
            for i, claim in enumerate(claims):
                source = sources[claim['paper_id']]
                row = {'evidence_id': f'tier-ab:{ordinal:03d}:{kind}:{i}',
                    'full_key': pc.get('inchikey'), 'canonical_smiles': pc.get('smiles'),
                    'compound_name': compound['name'], 'evidence_tier': 'U',
                    'evidence_route': 'user_selected_tier_ab_' + kind,
                    'source_id': source.get('doi') or claim['paper_id'],
                    'source_snapshot': str(source['snapshot']), 'source_sha256': source['source_xml_sha256'],
                    'source_locator': claim['source_locator'], 'source_quote': claim['quote'],
                    'primary_status': 'reviewed_primary' if source['article_type'] == 'research-article' else 'unresolved',
                    'identity_status': 'exact_form_verified' if reason else 'unresolved',
                    'identity_resolution_rationale': reason,
                    'original_review_disposition': 'User-selected ' + compound['tier'],
                    'adoption_id': 'USER-TIER-AB-MODEL-ADDITION-2026-12-02',
                    'reviewer': 'Codex reconciliation of user-selected source-grounded dossiers; not independent chemical re-identification',
                    'review_date': reviewed_at, 'scope_admission': 'accepted_scoped_claim',
                    'bundle_tier': compound['tier'], 'source_record_json': claim,
                    'natural_occurrence_supported': bool(natural),
                    'natural_occurrence_evidence_ids': origin_ids,
                    'uncertainty': 'User-selected automated extraction, not a new human chemical re-identification. '
                                   'Name lookup is not spectral or tested-lot verification. Original source limits retained.'}
                if reason and grounded(claim, source) and source['article_type'] == 'research-article' and (
                        kind == 'origin' and claim.get('in_scope') is True and claim.get('evidence_level') == 'primary'
                        or kind == 'effect' and claim.get('preparation_type') == 'pure_compound' and
                        not any(n in claim.get('recipient_species', '').lower() for n in NON_PLANTS)):
                    row.update(source_lineage_id=row['source_id'], lineage_verified=True)
                if identity_hold:
                    row['policy_hold_reason'] = identity_hold
                elif not grounded(claim, source):
                    row['policy_hold_reason'] = 'source_quote_not_reconciled'
                if kind == 'effect':
                    row.update(native_value=claim['native_value'], native_unit=claim['unit'],
                        native_qualifier=claim['qualifier'], endpoint=claim['endpoint'],
                        plant_species=claim['recipient_species'], dose=claim['dose'],
                        dose_basis='source native dose string; no unit conversion', duration=claim['duration'],
                        control_basis=claim['control'], vehicle=claim['vehicle'],
                        replication=claim['replication'], native_uncertainty=claim['uncertainty'],
                        effect_direction=claim['effect_direction'])
                    tier, rationale = support(claim)
                    row['scope_reason'] = rationale
                    if not natural:
                        row['policy_hold_reason'] = row.get('policy_hold_reason') or 'natural_occurrence_not_supported_for_exact_form'
                    if tier and not row.get('policy_hold_reason'):
                        row.update(evidence_tier=tier, scope_admission='classification_route',
                            reported_inhibition=True, experimental_inhibition_supported=tier == 'P2',
                            support_rationale=rationale, response_quantity='inhibitory_potency' if
                            POTENCY.search(claim['endpoint']) else 'native_plant_response')
                        # Protect original experimental lineage, not aggregator transport.
                        row.update(source_lineage_id=row['source_id'], lineage_verified=True)
                if row.get('policy_hold_reason'):
                    row['scope_admission'] = 'requires_policy_review'
                additions.append(row)
        audits.append({'bundle_index': ordinal, 'name': compound['name'], 'bundle_tier': compound['tier'],
                       'full_key': pc.get('inchikey'), 'identity_rationale': reason,
                       'identity_hold': identity_hold, 'primary_origin_claims': len(natural),
                       'origin_records': len(compound['origins']), 'effect_records': len(compound['effects']),
                       'candidate_positive_records': sum(r['evidence_tier'] in ('P2', 'P3') for r in additions[first:])})
    return additions, audits


def run(bundle, base, output, reviewed_at):
    date.fromisoformat(reviewed_at)
    bundle, base = Path(bundle).resolve(), Path(base).resolve()
    verify_products(base)
    sources, inputs = verify_bundle(bundle)
    compounds = json.loads((bundle / 'compounds.json').read_text())['compounds']
    prior = json.loads((base / 'candidate_evidence.json').read_text())
    policy = json.loads(POLICY.read_text())
    _, old_targets = build(prior, policy)
    additions, audit = prepare(compounds, sources, reviewed_at)
    evidence = prior + additions
    # Refresh repository-corpus ascertainment on the combined reviewed routes.
    preliminary, _ = build(evidence, policy)
    positives = {}
    for row in preliminary:
        if row['policy_disposition'] == 'supported' and row['evidence_tier'] in ('P1', 'P2'):
            positives.setdefault(row['full_key'], []).append(row['evidence_id'])
    corpus = {str(base / 'candidate_evidence.json'): sha256(base / 'candidate_evidence.json'),
              str(bundle / 'compounds.json'): sha256(bundle / 'compounds.json'),
              str(bundle / 'provenance/hashes.json'): sha256(bundle / 'provenance/hashes.json')}
    for row in evidence:
        if row['evidence_tier'] in ('N1', 'N2', 'N3') and row.get('positive_search'):
            old_search = row['positive_search']
            row['prior_positive_search'] = old_search
            candidates = positives.get(row['full_key'], [])
            row['positive_search'] = {**old_search, 'date': reviewed_at, 'corpus_sha256': corpus,
                 'scope': 'repository_only_development', 'candidate_evidence_ids': candidates,
                 'review_outcome': 'qualifying_positive_found' if candidates else 'no_qualifying_positive_found',
                 'uncertainty': 'Exact-key reconciliation of prior reviewed corpus plus user-selected Tier A/B dossiers. '
                                'Not an exhaustive external search or qualification reference certification.'}
    ledger, targets = build(evidence, policy)
    current = {r['full_key']: r for r in targets}
    old = {r['full_key']: r for r in old_targets}
    for row in audit:
        key = row['full_key']
        after, before = current.get(key, {}), old.get(key, {})
        row.update(model_1_before=before.get('model_1_target'), model_1_after=after.get('model_1_target'),
                   model_2_before=before.get('model_2_target'), model_2_after=after.get('model_2_target'))
        row['disposition'] = ('HELD_IDENTITY' if row['identity_hold'] else
             'NEW_POSITIVE' if after.get('model_1_target') == 1 and before.get('model_1_target') != 1 else
             'REINFORCED_POSITIVE' if after.get('model_1_target') == 1 else
             'SENSITIVITY_ONLY' if after.get('model_1_permissive_target') == 1 else 'RETAINED_WITHOUT_NEW_TARGET')
    tasks, _, _ = summarize(targets)
    with release(output, [*inputs, base / 'manifest.json', base / 'candidate_evidence.json', POLICY]) as dest:
        dump(dest / 'candidate_evidence.json', evidence)
        table(dest / 'compound_addition_audit.csv', audit)
        table(dest / 'addition_evidence_audit.csv', [r for r in ledger if r['evidence_id'].startswith('tier-ab:')])
        dump(dest / 'inventory.json', {'tasks': tasks,
            'supported_tiers': {tier: len({r['full_key'] for r in ledger if r['policy_disposition'] == 'supported'
                                       and r['evidence_tier'] == tier}) for tier in ('P1', 'P2', 'P3', 'N1', 'N2', 'N3')}})
        result = {'bundle_compounds': len(compounds), 'source_papers': len(sources),
                  'verified_bundle_files': len(inputs) - 1, 'addition_claims': len(additions),
                  'dispositions': dict(Counter(r['disposition'] for r in audit)),
                  'identity_holds': dict(Counter(r['identity_hold'] for r in audit if r['identity_hold'])),
                  'tasks': {t: {'positives': sum(r[t + '_target'] == 1 for r in targets),
                               'negatives': sum(r[t + '_target'] == 0 for r in targets)}
                            for t in ('model_1', 'model_2')},
                  'qualification': 'NOT_RUN', 'label_policy': policy['policy_id'],
                  'limits': 'Tier A/B is not a binary target. Missing structures, ambiguous stereochemistry '
                            'and source/context conflicts retain named holds. All added cases are development.'}
        dump(dest / 'addition_summary.json', result)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('bundle', 'base', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--reviewed-at', required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.bundle, args.base, args.output, args.reviewed_at), indent=2))
