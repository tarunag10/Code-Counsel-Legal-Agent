"""Deterministic structural checks for explicitly modelled, reviewed assumptions."""
import re


def _required(obj, fields):
    if not isinstance(obj, dict): raise ValueError('input must be a JSON object')
    for field in fields:
        if not isinstance(obj.get(field), str) or not obj[field].strip():
            raise ValueError(f'{field} must be a non-empty string')


def capped_claim(record):
    _required(record, ('document_id', 'document_version', 'clause_locator', 'source_excerpt', 'currency', 'interpretation', 'reviewer'))
    if not re.fullmatch(r'[A-Z]{3}', record['currency']): raise ValueError('currency must be a three-letter uppercase code')
    for key in ('claim_minor_units', 'cap_minor_units'):
        if type(record.get(key)) is not int or record[key] < 0: raise ValueError(f'{key} must be a non-negative integer')
    if record.get('cap_applicable') is not True: raise ValueError('explicit cap applicability is required; model unresolved')
    return {'modelled_amount_minor_units': min(record['claim_minor_units'], record['cap_minor_units']),
            'currency': record['currency'], 'document_id': record['document_id'], 'document_version': record['document_version'],
            'clause_locator': record['clause_locator'],
            'limitation': 'Arithmetic only; source, interpretation, applicability and legal outcome are not verified.'}


def check_handoff(record):
    _required(record, ('matter_id', 'originator', 'recipient', 'scope', 'review_mode'))
    if record['review_mode'] not in ('sequential', 'independent'):
        raise ValueError('review_mode must be sequential or independent')
    if record['review_mode'] == 'independent':
        _required(record, ('independent_reviewer', 'independent_review_evidence'))
        if record['independent_reviewer'] in (record['originator'], record['recipient']):
            raise ValueError('independent reviewer must be distinct from originator and recipient')
    sources = record.get('sources')
    if not isinstance(sources, list) or not sources: raise ValueError('at least one source record is required')
    ids = set()
    for source in sources:
        _required(source, ('id', 'version', 'locator', 'status'))
        if source['id'] in ids: raise ValueError('duplicate source id')
        ids.add(source['id'])
        if source['status'] not in ('NOT PROVIDED', 'UNREADABLE', 'ASSERTED', 'DOCUMENTED', 'CONFLICTING', 'CORROBORATED'):
            raise ValueError('invalid source status')
    findings = record.get('findings')
    if not isinstance(findings, list): raise ValueError('findings must be a list')
    seen = set()
    for finding in findings:
        _required(finding, ('id', 'source_id', 'summary', 'uncertainty', 'next_action'))
        if finding['id'] in seen: raise ValueError('duplicate finding id')
        seen.add(finding['id'])
        if finding['source_id'] not in ids: raise ValueError('finding references an unknown source')
    return {'result': 'structurally valid', 'limitation': 'Neither the evidence nor any independent review is verified.'}


TRANSITIONS = {'draft': 'agreed_subject_to_approval', 'agreed_subject_to_approval': 'approved_final',
               'approved_final': 'authorised_for_signature', 'authorised_for_signature': 'signed',
               'signed': 'human_execution_reviewed', 'human_execution_reviewed': 'effective'}


def check_transition(record):
    _required(record, ('current_state', 'proposed_state', 'evidence', 'decision_owner'))
    if TRANSITIONS.get(record['current_state']) != record['proposed_state']:
        raise ValueError('transition is not an allowed next step')
    return {'result': 'structurally allowed', 'limitation': 'Simulation only; evidence and decision authority have not been verified.'}


def check_intervals(record):
    """Check intersection of explicitly modelled integer intervals, not legal meaning."""
    _required(record, ('question', 'assumptions', 'reviewer'))
    intervals = record.get('intervals')
    if not isinstance(intervals, list) or not intervals: raise ValueError('intervals must be a non-empty list')
    bounds = []
    for item in intervals:
        _required(item, ('document_id', 'document_version', 'locator', 'interpretation'))
        lo, hi = item.get('minimum'), item.get('maximum')
        if type(lo) is not int or type(hi) is not int or lo > hi:
            raise ValueError('interval bounds must be integers with minimum <= maximum')
        bounds.append((lo, hi))
    lo, hi = max(x[0] for x in bounds), min(x[1] for x in bounds)
    return {'result': 'overlap' if lo <= hi else 'no overlap',
            'intersection': [lo, hi] if lo <= hi else None,
            'limitation': 'Modelled intervals only; translation, date conventions, exceptions and legal meaning are unverified.'}


def qa_check(record):
    """A blocking checklist, not a legal or independent-review certification."""
    _required(record, ('matter_id', 'scope', 'lead_reviewer'))
    docs = record.get('documents')
    if not isinstance(docs, list) or not docs: raise ValueError('documents must be a non-empty list')
    blockers, ids = [], set()
    for doc in docs:
        _required(doc, ('id', 'version', 'coverage'))
        if doc['id'] in ids: raise ValueError('duplicate document id')
        ids.add(doc['id'])
        if doc['coverage'] not in ('complete', 'partial', 'unreadable', 'not_provided'):
            raise ValueError('invalid document coverage')
        if doc['coverage'] != 'complete': blockers.append('incomplete source: ' + doc['id'])
    issues = record.get('issues')
    if not isinstance(issues, list): raise ValueError('issues must be a list')
    seen = set()
    for issue in issues:
        _required(issue, ('id', 'document_id', 'locator', 'status'))
        if issue['id'] in seen: raise ValueError('duplicate issue id')
        seen.add(issue['id'])
        if issue['document_id'] not in ids: raise ValueError('issue references unknown document')
        if issue['status'] not in ('open', 'unresolved_conflict', 'resolved', 'not_applicable'):
            raise ValueError('invalid issue status')
        if issue['status'] in ('open', 'unresolved_conflict'): blockers.append('unresolved issue: ' + issue['id'])
    qa = record.get('independent_qa')
    if not isinstance(qa, dict): raise ValueError('independent_qa must be an object')
    if qa.get('performed') is not True:
        blockers.append('independent QA not recorded')
    else:
        _required(qa, ('reviewer', 'evidence'))
        if qa['reviewer'].strip().casefold() == record['lead_reviewer'].strip().casefold(): raise ValueError('QA reviewer must differ from lead reviewer')
    return {'result': 'blocked' if blockers else 'no structural blockers found', 'blockers': blockers,
            'limitation': 'Reported fields are unverified; no legal approval, independent review or completeness is established.'}


def agent_plan(record):
    """Construct a host-neutral delegation plan; does not execute an agent."""
    _required(record, ('matter_id', 'scope', 'contract_type', 'user_role', 'jurisdiction'))
    supported = {'NDA', 'MSA', 'DPA', 'SPA', 'SHAREHOLDERS', 'LOAN', 'OTHER'}
    if record['contract_type'] not in supported: raise ValueError('unsupported contract_type')
    sources = record.get('sources')
    if not isinstance(sources, list) or not sources: raise ValueError('at least one source record is required')
    ids = set()
    for source in sources:
        _required(source, ('id', 'version', 'locator', 'status'))
        if source['id'] in ids: raise ValueError('duplicate source id')
        ids.add(source['id'])
        if source['status'] not in ('NOT PROVIDED', 'UNREADABLE', 'ASSERTED', 'DOCUMENTED', 'CONFLICTING', 'CORROBORATED'):
            raise ValueError('invalid source status')
    if type(record.get('independent_qa')) is not bool: raise ValueError('independent_qa must be true or false')
    warnings = ['Not executed: a host and authorised access are required.']
    if any(x['status'] in ('NOT PROVIDED', 'UNREADABLE', 'CONFLICTING') for x in sources):
        warnings.append('Coverage is incomplete or disputed; record limitations and resolve gaps before conclusions.')
    if not record['independent_qa']: warnings.append('Independent QA is not requested; do not label sequential review independent.')
    waves = [['contract-intake'], ['contract-risk'], ['contract-drafter', 'contract-execution']]
    if record['independent_qa']: waves.append(['contract-quality'])
    return {'matter_id':record['matter_id'], 'scope':record['scope'], 'contract_type':record['contract_type'], 'user_role':record['user_role'],
            'jurisdiction':record['jurisdiction'], 'sources':sources, 'waves':waves, 'warnings':warnings,
            'limitation':'Plan only; no agent, legal review, source verification or external action was performed.'}
