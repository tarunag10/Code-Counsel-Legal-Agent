"""Validate recorded decisions about proposed changes without asserting authority."""
import re


def _text(item, field):
    value = item.get(field) if isinstance(item, dict) else None
    if not isinstance(value, str) or not value.strip(): raise ValueError(field + ' is required')
    return value


def check_decision_history(record):
    _text(record, 'matter_id')
    changes=record.get('changes'); decisions=record.get('decisions')
    if not isinstance(changes,list) or not isinstance(decisions,list): raise ValueError('changes and decisions must be lists')
    indexed={}; blockers=[]
    for change in changes:
        key=_text(change,'id')
        if key in indexed: raise ValueError('duplicate change ID')
        for field in ('issue_id','document_id','source_version','target_version','source_locator','scope'):
            _text(change,field)
        digest=_text(change,'source_sha256')
        if not re.fullmatch(r'[0-9a-f]{64}',digest): raise ValueError('invalid source SHA-256')
        if type(change.get('incorporated')) is not bool: raise ValueError('incorporated must be boolean')
        indexed[key]=change
    seen={}; superseded=set()
    for decision in decisions:
        key=_text(decision,'id'); change_id=_text(decision,'change_id')
        if key in seen: raise ValueError('duplicate decision ID')
        if change_id not in indexed: raise ValueError('unknown change ID')
        for field in ('owner','scope','source_version','source_sha256','target_version','disposition'):
            _text(decision,field)
        disposition=decision['disposition']
        if disposition not in ('pending','approve_wording','reject','withdraw','accept_risk'):
            raise ValueError('invalid disposition')
        if disposition != 'pending':
            _text(decision,'evidence_reference')
            if disposition in ('reject','withdraw','accept_risk'): _text(decision,'rationale')
        predecessor=decision.get('supersedes')
        if predecessor is not None:
            if predecessor not in seen or seen[predecessor]['change_id'] != change_id or predecessor in superseded:
                raise ValueError('invalid superseded decision')
            superseded.add(predecessor)
        seen[key]=decision
    active={key:[] for key in indexed}
    for key, decision in seen.items():
        if key not in superseded: active[decision['change_id']].append(decision)
    for key, change in indexed.items():
        choices=active[key]
        if len(choices) != 1:
            blockers.append(('no active decision: ' if not choices else 'conflicting active decisions: ')+key); continue
        decision=choices[0]
        if decision['source_version'] != change['source_version'] or decision['source_sha256'] != change['source_sha256'] or decision['target_version'] != change['target_version'] or decision['scope'] != change['scope']:
            blockers.append('decision source or scope changed: '+key)
        if decision['disposition'] == 'pending': blockers.append('decision pending: '+key)
        if change['incorporated'] and decision['disposition'] != 'approve_wording': blockers.append('incorporated wording lacks approval: '+key)
        if decision['disposition'] == 'approve_wording' and not change['incorporated']: blockers.append('approved wording not recorded as incorporated: '+key)
    return {'result':'blocked' if blockers else 'no structural blockers found','blockers':blockers,
            'limitation':'Recorded decisions and authority are not authenticated; actual draft content is not inspected.'}


def check_matter_decisions(matter, history):
    """Check decision references against current matter inventory and issue records."""
    from .matter import validate_matter
    summary=validate_matter(matter)
    result=check_decision_history(history)
    if matter['matter_id'] != history['matter_id']: raise ValueError('matter IDs differ')
    issues=matter.get('issues')
    if not isinstance(issues,list): raise ValueError('matter issues must be a list')
    issue_map={}
    for issue in issues:
        key=_text(issue,'id');document_id=_text(issue,'document_id')
        if key in issue_map: raise ValueError('duplicate issue ID')
        issue_map[key]=document_id
    documents={d['id']:d for d in matter['documents']}
    if any(doc_id not in documents for doc_id in issue_map.values()): raise ValueError('issue references unknown document')
    blockers=list(result['blockers'])
    blockers.extend('matter source outstanding: '+doc_id for doc_id in summary['outstanding'])
    for change in history['changes']:
        key=change['id'];doc=documents.get(change['document_id'])
        if change['issue_id'] not in issue_map: raise ValueError('change references unknown issue')
        if issue_map[change['issue_id']] != change['document_id']: raise ValueError('change and issue documents differ')
        if doc is None or doc['status'] != 'received':
            blockers.append('change source unavailable: '+key);continue
        if doc['current_version'] != change['source_version']:
            blockers.append('change source is not current: '+key);continue
        version=next(v for v in doc['versions'] if v['id']==doc['current_version'])
        if version['sha256'] != change['source_sha256']:
            blockers.append('change source hash differs: '+key)
    return {'result':'blocked' if blockers else 'no structural blockers found','blockers':blockers,
            'limitation':'All records are caller supplied; draft contents, identity, authority and legal approval are not verified.'}


def check_text_changes(history, source_bytes, target_bytes):
    """Check recorded exact text against two UTF-8 snapshots, without interpreting meaning."""
    import hashlib
    if not isinstance(source_bytes, bytes) or not isinstance(target_bytes, bytes): raise ValueError('source and target must be bytes')
    if max(len(source_bytes),len(target_bytes)) > 5 * 1024 * 1024: raise ValueError('text exceeds 5 MiB limit')
    source=source_bytes.decode('utf-8'); target=target_bytes.decode('utf-8')
    source_hash=hashlib.sha256(source_bytes).hexdigest();target_hash=hashlib.sha256(target_bytes).hexdigest()
    base=check_decision_history(history); findings=[]
    superseded={d['supersedes'] for d in history['decisions'] if d.get('supersedes') is not None}
    active={d['change_id']:d for d in history['decisions'] if d['id'] not in superseded and d['disposition'] == 'approve_wording'}
    for change in history['changes']:
        old=_text(change,'source_text');new=_text(change,'proposed_text');expected=_text(change,'target_sha256')
        if not re.fullmatch(r'[0-9a-f]{64}',expected): raise ValueError('invalid target SHA-256')
        flags=[]
        if source_hash != change['source_sha256']: flags.append('source_hash_mismatch')
        if target_hash != expected: flags.append('target_hash_mismatch')
        approval=active.get(change['id'])
        if approval is not None and approval.get('target_sha256') != expected: flags.append('approval_target_hash_missing_or_mismatch')
        if old == new: flags.append('identical_proposal')
        if source.count(old) != 1: flags.append('source_text_missing_or_ambiguous')
        count=target.count(new)
        if count > 1: flags.append('target_text_ambiguous')
        elif change['incorporated'] and count == 0: flags.append('claimed_incorporation_not_found')
        elif not change['incorporated'] and count == 1 and old != new: flags.append('unclaimed_proposal_present')
        findings.append({'change_id':change['id'],'flags':flags})
    return {'history':base,'changes':findings,'source_sha256':source_hash,'target_sha256':target_hash,
            'limitation':'Exact UTF-8 text matching only; does not verify clause context, unrelated edits, document formatting, authority or legal meaning.'}
