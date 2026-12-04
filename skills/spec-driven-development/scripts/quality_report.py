"""Bounded acceptance predicate for the inventory-fixture-v1 report.

Trust boundary: the caller supplies the independently admitted contract and the
exit code and raw stdout of the actual attempt. This does not authenticate a
report, prove the scanner is correct, establish authority, or accept real inventory.
"""
import json
import re


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON key')
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError('nonstandard JSON constant')


def label(value):
    return isinstance(value, str) and bool(value.strip())


def assess(exit_code, raw, contract):
    """Return PASS / FAIL / HOLD for the supplied complete declared fixture.

    HOLD includes failed execution, invalid contract, wrong attempt/revision,
    malformed report and missing/extra/duplicate coverage. FAIL is a valid
    complete report violating the independently specified threshold.
    """
    required = {'scanner', 'rule', 'input_sha256', 'attempt', 'row_ids', 'max_high'}
    try:
        if type(exit_code) is not int or exit_code != 0:
            return 'HOLD'
        if not isinstance(contract, dict) or set(contract) != required:
            return 'HOLD'
        if contract['scanner'] != 'inventory-fixture-v1' or contract['rule'] != 'negative-stock-v1':
            return 'HOLD'
        if not label(contract['attempt']) or not isinstance(contract['input_sha256'], str) or not re.fullmatch(r'[0-9a-f]{64}', contract['input_sha256']):
            return 'HOLD'
        expected = contract['row_ids']
        threshold = contract['max_high']
        if not isinstance(expected, list) or not 1 <= len(expected) <= 1000 or not all(label(x) for x in expected) or len(set(expected)) != len(expected):
            return 'HOLD'
        if type(threshold) is not int or threshold < 0:
            return 'HOLD'
        if not isinstance(raw, bytes) or not raw or len(raw) > 2_000_000:
            return 'HOLD'
        report = json.loads(raw, object_pairs_hook=unique_object, parse_constant=reject_constant)
        if not isinstance(report, dict) or set(report) != {'schema', 'scanner', 'rule', 'input_sha256', 'attempt', 'rows', 'complete'}:
            return 'HOLD'
        if type(report['schema']) is not int or report['schema'] != 1 or report['complete'] is not True:
            return 'HOLD'
        for key in ('scanner', 'rule', 'input_sha256', 'attempt'):
            if report[key] != contract[key]:
                return 'HOLD'
        rows = report['rows']
        if not isinstance(rows, list) or len(rows) != len(expected):
            return 'HOLD'
        observed = set()
        high = 0
        for row in rows:
            if not isinstance(row, dict) or set(row) != {'id', 'severity'}:
                return 'HOLD'
            key, severity = row['id'], row['severity']
            if not label(key) or key in observed or severity not in ('NONE', 'HIGH'):
                return 'HOLD'
            observed.add(key)
            high += severity == 'HIGH'
        if observed != set(expected):
            return 'HOLD'
        return 'PASS' if high <= threshold else 'FAIL'
    except (ValueError, TypeError, KeyError, RecursionError, UnicodeError):
        return 'HOLD'
