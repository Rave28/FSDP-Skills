"""Offline reference linkage under a declared document/version contract.

Checks bytes, exact reference spans, structured fields and supplied chronology.
Never authenticates official history, the supplied single-entry boundary, or
scientific priority. The caller must lawfully establish those dependencies.
"""
from __future__ import annotations

import hashlib
import re
import unicodedata
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

import fitz


DOI_TOKEN = re.compile(r"(?<![\w.])10\.\d{4,9}/[^\s<>\"\[\]{}]+", re.I)
ARXIV_CORE = r"(?:\d{4}\.\d{4,5}|[a-z-]+(?:\.[a-z-]+)?/\d{7})(?:v[1-9]\d*)?"
ARXIV_TOKEN = re.compile(
    r"(?:arxiv\s*:\s*|https?://arxiv\.org/(?:abs|pdf)/)(" + ARXIV_CORE
    + r")(?![\w/])", re.I,
)


def norm(s):
    base = unicodedata.normalize('NFKD', str(s or ''))
    return ''.join(c for c in base.casefold() if c.isalnum() and not unicodedata.combining(c))


def _text(s):
    """Normalize Unicode and layout whitespace, but retain punctuation."""
    return ' '.join(unicodedata.normalize('NFKC', s).split()).casefold()


def _phrase_in_text(phrase, text):
    return re.search(r'(?<!\w)' + re.escape(_text(phrase)) + r'(?!\w)', _text(text)) is not None


def _exact_span(reference, page):
    # Requiring a complete whitespace-delimited span prevents a truncated
    # identifier from being accepted inside a longer token on the actual page.
    return bool(_text(reference)) and (' ' + _text(reference) + ' ') in (' ' + _text(page) + ' ')


def _identifier(value, field):
    if not isinstance(value, str) or not value.strip():
        return None
    token = value.strip().casefold()
    if field == 'doi':
        token = re.sub(r'^(?:doi:\s*|https?://(?:dx\.)?doi\.org/)', '', token)
        return token if DOI_TOKEN.fullmatch(token) else None
    token = re.sub(r'^(?:arxiv:\s*|https?://arxiv\.org/(?:abs|pdf)/)', '', token)
    return token if re.fullmatch(ARXIV_CORE, token, re.I) else None


def _tokens(text, field):
    # Do not erase punctuation or accept identifier prefixes. A trailing DOI
    # punctuation ambiguity remains a conservative abstention; manual source
    # inspection is required. Explicit arXiv revisions are retained.
    regex = DOI_TOKEN if field == 'doi' else ARXIV_TOKEN
    return {m.group(0 if field == 'doi' else 1).casefold() for m in regex.finditer(text)}


def _year(value):
    if isinstance(value, bool):
        return None
    if isinstance(value, int) and 1000 <= value <= 9999:
        return value
    if isinstance(value, str) and re.fullmatch(r'[1-9]\d{3}', value):
        return int(value)
    return None


def _valid_identity(record):
    return (isinstance(record, dict)
            and isinstance(record.get('title'), str) and bool(norm(record['title']))
            and isinstance(record.get('authors'), (list, tuple)) and bool(record['authors'])
            and all(isinstance(a, str) and norm(a) for a in record['authors'])
            and _year(record.get('year')) is not None
            and all(record.get(f) in (None, '') or _identifier(record[f], f) is not None
                    for f in ('doi', 'arxiv_id')))


def _match_identity(raw, candidate, text):
    """Exact structured agreement plus a single caller-bounded reference span."""
    if not _valid_identity(raw) or not _valid_identity(candidate):
        return False, 'MISSING_OR_MALFORMED_BIBLIOGRAPHIC_FIELDS'
    if _text(raw['title']) != _text(candidate['title']):
        return False, 'TITLE_DISAGREEMENT'
    if _year(raw['year']) != _year(candidate['year']):
        return False, 'YEAR_DISAGREEMENT'
    # Surname-only matching silently conflates distinct authors. Abbreviated or
    # variant names require separate source review, not guessed expansion.
    if sorted(map(_text, raw['authors'])) != sorted(map(_text, candidate['authors'])):
        return False, 'AUTHOR_DISAGREEMENT'
    if not _phrase_in_text(raw['title'], text):
        return False, 'RAW_TITLE_NOT_IN_REFERENCE_TEXT'
    if not re.search(r'(?<!\d)' + str(_year(raw['year'])) + r'(?!\d)', text):
        return False, 'RAW_YEAR_NOT_IN_REFERENCE_TEXT'
    if any(not _phrase_in_text(a, text) for a in raw['authors']):
        return False, 'RAW_AUTHORS_NOT_IN_REFERENCE_TEXT'
    # A caller must review the actual entry boundary. Reject obvious joined
    # numbered entries; this is not a general bibliography segmenter.
    if len(re.findall(r'(?:^|\n)\s*(?:\[\d+\]|\d+[.)])\s+', text)) > 1:
        return False, 'AMBIGUOUS_REFERENCE_ENTRY_BOUNDARY'
    matched = []
    for field in ('doi', 'arxiv_id'):
        a, b = _identifier(raw.get(field), field), _identifier(candidate.get(field), field)
        found = _tokens(text, field)
        if len(found) > 1:
            return False, 'AMBIGUOUS_REFERENCE_IDENTIFIER'
        if a and a not in found:
            return False, 'RAW_IDENTIFIER_NOT_IN_REFERENCE_TEXT'
        if b and found and b not in found:
            return False, field.upper() + '_VISIBLE_CONFLICT'
        if a and b:
            if a != b:
                return False, field.upper() + '_CONFLICT'
            matched.append(field)
    if not matched:
        return False, 'NO_SHARED_STRONG_IDENTIFIER'
    return True, 'MATCHED_' + ','.join(matched)


def _read_pdf_and_validate(v):
    required = ('version_id', 'pdf_file', 'pdf_sha256', 'public_date_evidence', 'public_date')
    if any(not isinstance(v.get(k), str) or not v[k].strip() for k in required):
        return None, 'UNVERIFIED_VERSION'
    if not re.fullmatch(r'[0-9a-f]{64}', v['pdf_sha256']):
        return None, 'UNVERIFIED_VERSION'
    try:
        when = datetime.fromisoformat(v['public_date'].replace('Z', '+00:00'))
        url = urlparse(v['public_date_evidence'])
        if when.tzinfo is None or url.scheme != 'https' or not url.netloc:
            return None, 'UNVERIFIED_DATE'
        blob = Path(v['pdf_file']).read_bytes()
        if hashlib.sha256(blob).hexdigest() != v['pdf_sha256']:
            return None, 'PDF_HASH_MISMATCH'
        if not blob.startswith(b'%PDF'):
            return None, 'NOT_A_PDF'
        with fitz.open(stream=blob, filetype='pdf') as pdf:
            pages = [page.get_text() for page in pdf]
        if not pages or any(not x.strip() for x in pages):
            return None, 'PDF_TEXT_NOT_EXTRACTABLE'
        return pages, 'PDF_BYTES_MATCHED_AND_TEXT_EXTRACTED'
    except (OSError, ValueError, RuntimeError, KeyError, TypeError):
        return None, 'PDF_RETRIEVAL_OR_PARSE_FAILED'


def _possible_identifier_match(record, text):
    # A negative claim needs stronger caution than exact positive token matching.
    # Treat ambiguous citation punctuation and another revision of the same
    # arXiv work as possible evidence, without calling them exact matches.
    doi = _identifier(record.get('doi'), 'doi')
    if doi and any(t == doi or t.rstrip('.,;:)') == doi.rstrip('.,;:)')
                   for t in _tokens(text, 'doi')):
        return True
    arxiv = _identifier(record.get('arxiv_id'), 'arxiv_id')
    if arxiv:
        base = re.sub(r'v[1-9]\d*$', '', arxiv)
        # Also catch a bare exact base in a supplied page: it might be an
        # abbreviated reference, not an authenticated identifier match.
        if re.search(r'(?<![\w/])' + re.escape(base) + r'(?:v[1-9]\d*)?(?![\w/])', text, re.I):
            return True
    return False


def _number(label):
    if label == 'initial':
        return 1
    m = re.fullmatch(r'v([1-9]\d*)', label)
    return int(m.group(1)) if m else None


def assess_versions(candidate, versions, *, expected_target_id=None):
    """Assess the supplied sequence; external version history is a separate duty.

    expected_target_id binds all declared version records to a caller-pinned
    manuscript identifier. It does not authenticate that identifier or history.
    Legacy calls without this pin remain conditional, never source-certified.
    """
    bound = False
    def result(status, reason, link=False, initial=False, absence=None):
        return {'status': status, 'reason': reason,
                'candidate_bibliography_linkage_verified': link,
                'candidate_bibliography_linkage_verified_at_first_submission': initial,
                'declared_target_binding_matched': bound,
                'absence_scope': absence,
                'automatic_novelty_rejection': False, 'certified_priority': False,
                'historical_version_provenance_independently_verified': False}

    def hold(reason):
        return result('UNRETRIEVABLE_OR_UNVERIFIED', reason)

    if not isinstance(versions, (list, tuple)) or not versions:
        return hold('NO_VERSION_DOCUMENTS')
    if not _valid_identity(candidate) or not any(_identifier(candidate.get(f), f) for f in ('doi', 'arxiv_id')):
        return hold('MALFORMED_OR_UNPINNED_CANDIDATE')
    if not all(isinstance(v, dict) for v in versions):
        return hold('MALFORMED_VERSION_RECORD')
    if any(not isinstance(v.get('version_id'), str) or not v['version_id'].strip() for v in versions):
        return hold('UNVERIFIED_VERSION')
    labels = [v['version_id'].strip().casefold() for v in versions]
    if labels[0] not in ('v1', 'initial'):
        return hold('INITIAL_VERSION_NOT_ESTABLISHED')
    if len(set(labels)) != len(labels):
        return hold('DUPLICATE_VERSION_LABEL')
    numbers = [_number(l) for l in labels]
    if all(n is not None for n in numbers) and numbers != list(range(1, len(labels) + 1)):
        return hold('UNVERIFIED_VERSION_SEQUENCE')
    targets = [v.get('target_id') for v in versions]
    if expected_target_id is not None or any(t is not None for t in targets):
        if not all(isinstance(t, str) and t.strip() for t in targets):
            return hold('MISSING_TARGET_IDENTITY')
        if len(set(targets)) != 1:
            return hold('TARGET_IDENTITY_CONFLICT')
        if expected_target_id is not None:
            if not isinstance(expected_target_id, str) or targets[0] != expected_target_id:
                return hold('TARGET_IDENTITY_CONFLICT')
            bound = True
    last_date = None
    for v in versions:
        try:
            date = datetime.fromisoformat(str(v['public_date']).replace('Z', '+00:00'))
            if date.tzinfo is None:
                return hold('UNVERIFIED_VERSION_DATE')
            if last_date is not None and date <= last_date:
                return hold('UNVERIFIED_VERSION_ORDER')
            last_date = date
        except (ValueError, TypeError, KeyError):
            return hold('UNVERIFIED_VERSION_DATE')
    checked = []
    for i, v in enumerate(versions):
        pages, reason = _read_pdf_and_validate(v)
        if pages is None:
            return hold('UNVERIFIED_VERSION' if reason in ('UNVERIFIED_VERSION', 'UNVERIFIED_DATE') else reason)
        reference = v.get('raw_reference_text')
        if reference is not None and not isinstance(reference, str):
            return hold('MALFORMED_REFERENCE_TEXT')
        if reference and reference.strip():
            pg = v.get('reference_page')
            if type(pg) is not int or pg < 1 or pg > len(pages):
                return hold('REFERENCE_PAGE_NOT_VERIFIED')
            if not _exact_span(reference, pages[pg - 1]):
                return hold('RAW_REFERENCE_NOT_IN_PDF_PAGE')
            same, why = _match_identity(v.get('raw_reference_identity'), candidate, reference)
            if not same:
                return hold('IDENTITY_' + why)
            checked.append(('present', i))
        elif v.get('full_bibliography_checked') is True:
            all_text = '\n'.join(pages)
            if norm(candidate['title']) in norm(all_text):
                return hold('BIBLIOGRAPHY_INCOMPLETE_OR_UNCLEAR')
            if _possible_identifier_match(candidate, all_text):
                return hold('POSSIBLE_IDENTIFIER_MATCH_WITHOUT_BOUND_ENTRY')
            checked.append(('not_found_exact_title_and_identifier', i))
        else:
            return hold('BIBLIOGRAPHY_INCOMPLETE_OR_UNCLEAR')
    first = checked[0][0]
    present = [i for status, i in checked if status == 'present']
    if first == 'present':
        return result('CONFIRMED_ORIGINAL_CITATION_LINK', 'DOCUMENT_AND_STRONG_IDENTIFIER_MATCH_CONDITIONAL_ON_VERSION_HISTORY', True, True)
    absence = 'EXACT_TITLE_AND_IDENTIFIER_IN_SUPPLIED_PDFS_ONLY'
    if present:
        return result('LATER_REVISION_ONLY', 'FIRST_VERSION_EXACT_TITLE_AND_IDENTIFIER_NOT_FOUND_LATER_PDF_REFERENCE_MATCHED', True, False, absence)
    return result('NOT_FOUND_AFTER_EXHAUSTIVE_VERSION_CHECK', 'NO_EXACT_TITLE_OR_IDENTIFIER_IN_ALL_SUPPLIED_CHECKED_PDFS', absence=absence)
