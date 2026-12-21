"""Inventory and extract each PDF from the same bounded byte snapshot."""
from .pack_inventory import inspect_pack
from .pdf_ingest import extract_pdf_bytes, MAX_PAGES
import re


def reconcile_pack(manifest, source_root):
    snapshots = {}
    def extract(document, data):
        try:
            report = extract_pdf_bytes(data, document['id'])
        except (OSError, ValueError):
            document['flags'].append('extraction_failed'); return
        if report['source_sha256'] != document['sha256'] or report['page_count'] != document['page_count']:
            document['flags'].append('snapshot_mismatch'); return
        report['document_version'] = document['version']
        snapshots[document['id']] = report
    inventory = inspect_pack(manifest, source_root, on_snapshot=extract)
    extractions = [snapshots[d['id']] for d in inventory['documents'] if not d['flags'] and d['id'] in snapshots]
    return {'inventory': inventory, 'extractions': extractions,
            'limitation': 'Reported bytes and text are unverified for completeness or legal meaning; inspect originals.'}


def reconcile_ocr_batches(extraction, batches):
    """Compare OCR batches to a text extraction without selecting an authoritative reading."""
    if not isinstance(extraction, dict) or not isinstance(batches, list):
        raise ValueError('extraction and batches must be an object and a list')
    doc_id = extraction.get('document_id'); digest = extraction.get('source_sha256')
    count = extraction.get('page_count'); pages = extraction.get('pages')
    if not isinstance(doc_id, str) or not doc_id or not isinstance(digest, str) or not re.fullmatch(r'[0-9a-f]{64}', digest) or type(count) is not int or not 1 <= count <= MAX_PAGES or not isinstance(pages, list):
        raise ValueError('invalid extraction metadata')
    readings = {n: [] for n in range(1, count + 1)}
    seen_pages = set()
    for page in pages:
        if not isinstance(page, dict) or type(page.get('page')) is not int or page['page'] not in readings or page['page'] in seen_pages:
            raise ValueError('invalid or duplicate extraction page')
        if not isinstance(page.get('text'), str) or not isinstance(page.get('status'), str): raise ValueError('invalid extraction text')
        seen_pages.add(page['page'])
        readings[page['page']].append({'engine': extraction.get('extractor'), 'language': None, 'status': page['status'], 'text': page['text']})
    for batch in batches:
        if not isinstance(batch, dict) or batch.get('document_id') != doc_id or batch.get('source_sha256') != digest or type(batch.get('source_page_count')) is not int or batch['source_page_count'] != count:
            raise ValueError('OCR batch source does not match extraction')
        if not isinstance(batch.get('extractor'), str) or not isinstance(batch.get('language'), str) or not isinstance(batch.get('pages'), list):
            raise ValueError('invalid OCR batch metadata')
        page_range = batch.get('selected_page_range')
        if not isinstance(page_range, list) or len(page_range) != 2 or any(type(n) is not int for n in page_range) or not 1 <= page_range[0] <= page_range[1] <= count:
            raise ValueError('invalid OCR range')
        batch_pages = set()
        for page in batch['pages']:
            if not isinstance(page, dict) or type(page.get('page')) is not int or page['page'] not in range(page_range[0],page_range[1]+1) or page['page'] in batch_pages:
                raise ValueError('invalid or duplicate OCR page')
            if not isinstance(page.get('text'), str) or not isinstance(page.get('status'), str): raise ValueError('invalid OCR text')
            batch_pages.add(page['page'])
            readings[page['page']].append({'engine':batch['extractor'], 'language':batch['language'], 'status':page['status'], 'text':page['text']})
        if batch_pages != set(range(page_range[0],page_range[1]+1)): raise ValueError('OCR batch has missing pages')
    output=[]
    for number, items in readings.items():
        nonempty = {item['text'] for item in items if item['text'].strip()}
        status = 'conflicting_readings' if len(nonempty)>1 else 'review_required' if items else 'missing_page'
        output.append({'page':number, 'status':status, 'readings':items})
    return {'document_id':doc_id, 'source_sha256':digest, 'page_count':count, 'pages':output,
            'limitation':'All readings require review against the original; matching text does not prove correctness.'}


def revalidate_pack(manifest, source_root, prior):
    """Compare current files with a previously generated pack inventory."""
    if not isinstance(prior, dict) or not isinstance(prior.get('documents'), list):
        raise ValueError('prior inventory must contain documents')
    old = {}
    for doc in prior['documents']:
        if not isinstance(doc, dict) or not isinstance(doc.get('id'), str) or not doc['id'] or doc['id'] in old:
            raise ValueError('invalid or duplicate prior document ID')
        old[doc['id']] = doc
    current = inspect_pack(manifest, source_root)
    if set(old) != {d['id'] for d in current['documents']}:
        raise ValueError('prior and current document IDs differ')
    findings = []
    for doc in current['documents']:
        previous = old[doc['id']]
        flags = list(doc['flags'])
        if previous.get('version') != doc['version'] or previous.get('path') != doc['path']:
            flags.append('identity_changed')
        if not isinstance(previous.get('sha256'), str) or not re.fullmatch(r'[0-9a-f]{64}', previous['sha256']):
            flags.append('prior_hash_unavailable')
        elif previous['sha256'] != doc['sha256']:
            flags.append('source_changed')
        if type(previous.get('page_count')) is not int or previous['page_count'] < 1:
            flags.append('prior_page_count_unavailable')
        elif previous['page_count'] != doc['page_count']:
            flags.append('page_count_changed')
        findings.append({'document_id':doc['id'], 'version':doc['version'], 'flags':flags})
    return {'documents':findings, 'limitation':'Compares current bytes with supplied prior metadata; does not authenticate either source or prove legal review.'}
