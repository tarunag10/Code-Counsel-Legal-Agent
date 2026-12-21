"""Check references across a user-supplied evidence and decision record."""
import re


def _string(item, key):
    if not isinstance(item,dict) or not isinstance(item.get(key),str) or not item[key].strip():
        raise ValueError(f'{key} must be a non-empty string')
    return item[key]


def check_trace(record):
    _string(record,'matter_id')
    docs=record.get('documents'); issues=record.get('issues'); changes=record.get('changes'); decisions=record.get('decisions')
    if not isinstance(docs,list) or not docs: raise ValueError('documents must be a non-empty list')
    if not all(isinstance(v,list) for v in (issues,changes,decisions)): raise ValueError('issues, changes and decisions must be lists')
    blockers=[]; sources={}; issue_ids=set(); change_ids=set(); decision_ids=set()
    for doc in docs:
        key=_string(doc,'id');_string(doc,'version'); digest=_string(doc,'sha256');coverage=_string(doc,'coverage')
        if key in sources: raise ValueError('duplicate document id')
        if not re.fullmatch(r'[0-9a-f]{64}',digest): raise ValueError('invalid source SHA-256')
        if type(doc.get('page_count')) is not int or doc['page_count'] < 1: raise ValueError('invalid page count')
        if coverage not in ('outstanding','partial','reviewed'): raise ValueError('invalid coverage')
        if coverage!='reviewed': blockers.append('source coverage outstanding: '+key)
        else:
            _string(doc,'reviewer');_string(doc,'review_evidence')
        sources[key]=doc
    for issue in issues:
        key=_string(issue,'id');source=_string(issue,'document_id');status=_string(issue,'status')
        if key in issue_ids: raise ValueError('duplicate issue id')
        issue_ids.add(key)
        if source not in sources: raise ValueError('issue references unknown document')
        page=issue.get('page')
        if type(page) is not int or page < 1 or page > sources[source]['page_count']: raise ValueError('invalid issue page')
        if status not in ('open','resolved','not_applicable'): raise ValueError('invalid issue status')
        if status=='open': blockers.append('issue open: '+key)
    for change in changes:
        key=_string(change,'id'); linked=_string(change,'issue_id');_string(change,'draft_version');_string(change,'locator')
        if key in change_ids: raise ValueError('duplicate change id')
        change_ids.add(key)
        if linked not in issue_ids: raise ValueError('change references unknown issue')
    decided_issues=set()
    for decision in decisions:
        key=_string(decision,'id');linked=_string(decision,'issue_id');_string(decision,'owner');state=_string(decision,'status')
        if key in decision_ids: raise ValueError('duplicate decision id')
        decision_ids.add(key)
        if linked not in issue_ids: raise ValueError('decision references unknown issue')
        if state not in ('pending','approved','rejected'): raise ValueError('invalid decision status')
        if state=='pending': blockers.append('decision pending: '+key)
        else:
            _string(decision,'evidence_reference'); decided_issues.add(linked)
    for issue in issues:
        if issue['status']=='resolved' and issue['id'] not in decided_issues:
            blockers.append('resolved issue has no recorded decision: '+issue['id'])
    return {'result':'blocked' if blockers else 'no structural blockers found','blockers':blockers,
            'limitation':'User-supplied fields are not verified; no legal approval, source authenticity or completeness is established.'}


def check_extracted_evidence(record, reports):
    """Compare supplied issue quotations with supplied extraction reports, not original PDFs."""
    trace = check_trace(record)
    if not isinstance(reports, list): raise ValueError('extractions must be a list')
    by_id = {}
    for report in reports:
        doc_id = _string(report, 'document_id')
        if doc_id in by_id: raise ValueError('duplicate extraction document id')
        if not isinstance(report.get('pages'), list): raise ValueError('extraction pages must be a list')
        pages = {}
        for page in report['pages']:
            if not isinstance(page, dict) or type(page.get('page')) is not int or page['page'] < 1:
                raise ValueError('invalid extraction page')
            if page['page'] in pages: raise ValueError('duplicate extraction page')
            if not isinstance(page.get('text'), str) or not isinstance(page.get('status'), str):
                raise ValueError('invalid extraction page content')
            pages[page['page']] = page
        by_id[doc_id] = (report, pages)
    documents = {doc['id']: doc for doc in record['documents']}
    if set(by_id) - set(documents): raise ValueError('extraction references unknown document')
    coverage = []
    for doc in record['documents']:
        report, pages = by_id.get(doc['id'], (None, {}))
        if report is None: status = 'missing_extraction'
        elif report.get('source_sha256') != doc['sha256'] or type(report.get('page_count')) is not int or report['page_count'] != doc['page_count']:
            status = 'source_metadata_mismatch'
        elif any(number > doc['page_count'] for number in pages): status = 'page_out_of_range'
        elif any(number not in pages for number in range(1, doc['page_count'] + 1)): status = 'missing_page'
        elif any(pages[number]['status'] != 'text_extracted_unverified' for number in range(1, doc['page_count'] + 1)): status = 'page_requires_review'
        else: status = 'extraction_available_unverified'
        coverage.append({'document_id': doc['id'], 'status': status})
    results = []
    for issue in record['issues']:
        quote = _string(issue, 'quote')
        doc = documents[issue['document_id']]
        report, pages = by_id.get(issue['document_id'], (None, {}))
        page = pages.get(issue['page'])
        if report is None: status = 'missing_extraction'
        elif report.get('source_sha256') != doc['sha256'] or type(report.get('page_count')) is not int or report['page_count'] != doc['page_count']:
            status = 'source_metadata_mismatch'
        elif page is None: status = 'missing_page'
        elif page['status'] != 'text_extracted_unverified': status = 'page_requires_review'
        elif quote not in page['text']: status = 'quote_not_found'
        elif page['text'].count(quote) > 1: status = 'quote_ambiguous'
        else: status = 'quote_matches_extracted_text'
        results.append({'issue_id': issue['id'], 'document_id': doc['id'], 'page': issue['page'], 'status': status})
    return {'trace': trace, 'documents': coverage, 'issues': results,
            'limitation': 'Comparison uses caller-supplied extracted text and metadata, not original PDF bytes. Matches do not prove authenticity, completeness, legal correctness or human review.'}
