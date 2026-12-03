#!/usr/bin/env python3
"""Compile earliest decision-preserving prefix stops on a declared finite support.

This is a static, fixed-order observation-table compiler, not a target-truth
oracle, fitted probability model, support-completeness proof or field controller.
"""
import argparse
from fractions import Fraction
import json
from math import lcm
import re
from pathlib import Path
import sys

MAX_TRACES = 4096
MAX_HORIZON = 64
MAX_SYMBOL_LENGTH = 256


def nonblank(x):
    return isinstance(x, str) and bool(x.strip()) and len(x) <= MAX_SYMBOL_LENGTH


def validate(data):
    if not isinstance(data, dict) or not {'scope','support_complete','traces'} <= data.keys() or data.keys() - {'scope','support_complete','traces','min_reads'}:
        raise ValueError('expected scope, support_complete, traces and optional min_reads only')
    if not nonblank(data['scope']) or type(data['support_complete']) is not bool:
        raise ValueError('scope must be nonblank and support_complete must be boolean')
    rows = data['traces']
    if not isinstance(rows, list) or not 1 <= len(rows) <= MAX_TRACES:
        raise ValueError(f'traces must contain 1..{MAX_TRACES} rows')
    paths = {}
    masses = {}
    horizon = None
    has_masses = None
    common_denominator = 1
    for row in rows:
        if not isinstance(row, dict) or not {'observations','decision'} <= row.keys() or row.keys() - {'observations','decision','mass'}:
            raise ValueError('each row requires observations, decision and optional mass only')
        obs = row['observations']
        if not isinstance(obs, list) or len(obs) > MAX_HORIZON or not all(nonblank(v) for v in obs):
            raise ValueError('observations must be a bounded list of nonblank categorical strings')
        if not nonblank(row['decision']):
            raise ValueError('decision must be a nonblank categorical string')
        if horizon is None:
            horizon = len(obs)
        if len(obs) != horizon:
            raise ValueError('all full observation histories must have equal length')
        w = tuple(obs)
        if w in paths:
            raise ValueError('duplicate observable history; aggregate equal labels, or resolve conflicting terminal decisions')
        paths[w] = row['decision']
        if has_masses is None:
            has_masses = 'mass' in row
        if ('mass' in row) != has_masses:
            raise ValueError('masses must be supplied for every trace or none')
        if has_masses:
            if not isinstance(row['mass'], str) or not re.fullmatch(r'[0-9]{1,64}(?:/[1-9][0-9]{0,63})?', row['mass']):
                raise ValueError('mass must be a nonnegative integer or numerator/denominator string (64 digits per component)')
            try:
                mass = Fraction(row['mass'])
            except (ValueError, ZeroDivisionError):
                raise ValueError('invalid rational mass') from None
            if mass < 0 or mass > 1:
                raise ValueError('mass must be in [0,1]')
            common_denominator = lcm(common_denominator, mass.denominator)
            if common_denominator.bit_length() > 4096:
                raise ValueError('common mass denominator exceeds 4096-bit limit')
            masses[w] = mass
    if has_masses and sum(masses.values()) != 1:
        raise ValueError('joint masses must sum exactly to 1')
    minimum = data.get('min_reads', 0)
    if type(minimum) is not int or not 0 <= minimum <= horizon:
        raise ValueError('min_reads must be an integer in [0,horizon]')
    return paths, masses, horizon, minimum


def compile_policy(data):
    paths, masses, horizon, minimum = validate(data)
    result = {'scope':data['scope'], 'horizon':horizon, 'min_reads':minimum,
              'trace_count':len(paths), 'stops':[]}
    if not data['support_complete']:
        result.update(status='INCOMPLETE_SUPPORT', guarantee='No policy certified; unseen completions can change the decision.')
        return result
    # Record representatives of each label at every observable prefix.
    nodes = {}
    for word, label in paths.items():
        for t in range(horizon+1):
            nodes.setdefault(word[:t], {}).setdefault(label, word)
    stops = {}
    lengths = {}
    for word, label in paths.items():
        for t in range(minimum, horizon+1):
            prefix = word[:t]
            if len(nodes[prefix]) == 1:
                lengths[word] = t
                if prefix not in stops:
                    # At a non-mandatory stop the immediate parent must be mixed.
                    conflict = None
                    if t > minimum:
                        reps = list(nodes[prefix[:-1]].items())[:2]
                        assert len(reps) == 2
                        conflict = [{'decision':y, 'observations':list(w)} for y,w in reps]
                    stops[prefix] = {'prefix':list(prefix), 'decision':label,
                                     'parent_conflict':conflict}
                break
    result.update(status='EXACT_ON_DECLARED_SUPPORT',
                  guarantee='Earliest allowed prefix preserving the supplied full decision on every supplied history; support completeness and unchanged prefixes are caller assumptions, not verified physical facts.',
                  worst_case_reads=max(lengths.values()),
                  stops=[stops[p] for p in sorted(stops, key=lambda p:(len(p),p))])
    if masses:
        hist = {}
        for w,t in lengths.items():
            hist[t] = hist.get(t, Fraction(0)) + masses[w]
        result['probability_by_reads'] = {str(t):str(hist[t]) for t in sorted(hist)}
        mean = sum((Fraction(t)*p for t,p in hist.items()), Fraction(0))
        result['expected_reads'] = str(mean)
        result['expected_reads_saved'] = str(horizon-mean)
    return result


def reject_duplicate_keys(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError(f'duplicate JSON key: {key}')
        out[key] = value
    return out


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path)
    args=p.parse_args(argv)
    try:
        data=json.loads(args.input.read_text(encoding='utf-8'),object_pairs_hook=reject_duplicate_keys)
        result=compile_policy(data)
    except (ValueError, OSError, UnicodeError) as exc:
        print(f'INVALID_INPUT: {exc}',file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2,ensure_ascii=False))
    return 0 if result['status']=='EXACT_ON_DECLARED_SUPPORT' else 3

if __name__=='__main__':
    raise SystemExit(main())
