#!/usr/bin/env python3
"""Exhaust exact expressivity for a finite 2-input Boolean expression grammar.

Only leaf symbols x, y are admitted. Boolean gates are chosen from AND, OR,
NOT, XOR. The result says nothing about arbitrary physical implementations or
more expressive grammars. No network, model, subprocess, file or eval calls.
"""

from __future__ import annotations

import argparse
import json

VALID_OPERATORS = ('and', 'or', 'not', 'xor')
TARGET_TABLES = {
    'x': 0b1100,
    'y': 0b1010,
    'and': 0b1000,
    'or': 0b1110,
    'xor': 0b0110,
    'xnor': 0b1001,
    'notx': 0b0011,
    'noty': 0b0101,
    'zero': 0b0000,
    'one': 0b1111,
}


def eval_tree(tree):
    """Evaluate a structured expression to its four-row truth table."""
    if not isinstance(tree, (tuple, list)) or not tree:
        raise ValueError('Invalid expression node')
    op = tree[0]
    if op == 'var' and len(tree) == 2:
        if tree[1] == 'x':
            return 0b1100
        if tree[1] == 'y':
            return 0b1010
        raise ValueError('Unknown variable')
    if op == 'not' and len(tree) == 2:
        return eval_tree(tree[1]) ^ 0b1111
    if op in ('and', 'or', 'xor') and len(tree) == 3:
        a, b = eval_tree(tree[1]), eval_tree(tree[2])
        if op == 'and':
            return a & b
        if op == 'or':
            return a | b
        return a ^ b
    raise ValueError('Unknown or malformed expression node')


def render_tree(tree):
    if tree[0] == 'var':
        return tree[1]
    if tree[0] == 'not':
        return f'(NOT {render_tree(tree[1])})'
    return f'({render_tree(tree[1])} {tree[0].upper()} {render_tree(tree[2])})'


def analyze(operators, target):
    """Compute least fixed-point closure under the specified Boolean gates.

    For the *exact* grammar with leaves {x,y} and gates `operators`, the
    reachable set is mathematically exhaustive because truth tables form a
    finite set of size 16 and every finite syntax tree is built by closure.
    """
    if target not in TARGET_TABLES:
        raise ValueError(f'Unknown target: {target}')
    if isinstance(operators, str):
        raise ValueError('operators must be a list')
    operators = tuple(dict.fromkeys(operators))
    if any(op not in VALID_OPERATORS for op in operators):
        raise ValueError('Invalid operator in requested grammar')

    known = {
        0b1100: ('var', 'x'),
        0b1010: ('var', 'y'),
    }
    passes = 0
    while True:
        passes += 1
        snapshot = list(known.items())
        pending = {}
        if 'not' in operators:
            for v, tree in snapshot:
                w = v ^ 0b1111
                if w not in known and w not in pending:
                    pending[w] = ('not', tree)
        for op in operators:
            if op == 'not':
                continue
            for va, ta in snapshot:
                for vb, tb in snapshot:
                    if op == 'and':
                        w = va & vb
                    elif op == 'or':
                        w = va | vb
                    else:
                        w = va ^ vb
                    if w not in known and w not in pending:
                        pending[w] = (op, ta, tb)
        if not pending:
            break
        known.update(pending)
        if len(known) > 16:
            raise AssertionError('A two-bit truth-table domain has only 16 functions')

    target_code = TARGET_TABLES[target]
    witness = known.get(target_code)
    if witness is not None and eval_tree(witness) != target_code:
        raise AssertionError('Witness does not implement requested target')
    return {
        'domain': 'two Boolean inputs x,y with rows 00,01,10,11',
        'leaf_symbols': ['x', 'y'],
        'operators': list(operators),
        'target': target,
        'target_truth_table': ''.join(str((target_code >> i) & 1) for i in range(4)),
        'target_reachable': witness is not None,
        'reachable_count': len(known),
        'reachable_tables': sorted(''.join(str((v >> i) & 1) for i in range(4)) for v in known),
        'witness': render_tree(witness) if witness is not None else None,
        'witness_tree': witness,
        'exact_for_declared_grammar': True,
        'closure_passes': passes,
        'limits': 'Only two-input Boolean functions and specified gates/leaves; not a physical or general scientific feasibility certificate.',
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--operators', default='and,or', help='Comma-separated gates: and,or,not,xor; empty string means no gates')
    parser.add_argument('--target', required=True, choices=tuple(TARGET_TABLES))
    parser.add_argument('--json', action='store_true', help='Machine-readable output')
    args = parser.parse_args()
    ops = [s.strip() for s in args.operators.split(',') if s.strip()]
    result = analyze(ops, args.target)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"Target: {result['target']} ({result['target_truth_table']})")
        print(f"Operators: {', '.join(ops) or '(none)'}; reachable: {result['reachable_count']}/16")
        print('Reachable:', result['target_reachable'])
        print('Witness:', result['witness'] or '(none)')
        print('Scope:', result['limits'])


if __name__ == '__main__':
    main()
