#!/usr/bin/env python3
"""Exact finite Bayesian experiment selection. No external calls or inference of priors."""
import argparse
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations
import json
from pathlib import Path
import re
import sys


class SearchLimit(Exception):
    pass


ZERO = F(0)
ONE = F(1)


def loads(s):
    def pairs(items):
        d = {}
        for k, v in items:
            if k in d:
                raise ValueError('duplicate JSON key: ' + k)
            d[k] = v
        return d
    def bad(x):
        raise ValueError('nonfinite number: ' + x)
    if len(s) > 262144:
        raise ValueError('JSON input exceeds 262144 characters')
    return json.loads(s, object_pairs_hook=pairs, parse_constant=bad)


def fields(x, keys):
    if type(x) is not dict or set(x) != set(keys):
        raise ValueError('expected object with fields: ' + ', '.join(keys))


def count(x, lo, hi, label):
    if type(x) is not int or not lo <= x <= hi:
        raise ValueError(f'{label}: expected integer in [{lo}, {hi}]')
    return x


def array(x, lo, hi, label):
    if type(x) is not list or not lo <= len(x) <= hi:
        raise ValueError(f'{label}: expected array of length {lo}..{hi}')
    return x


def identifier(x):
    if type(x) is not str or re.fullmatch(r'[A-Za-z0-9_.-]{1,64}', x) is None:
        raise ValueError('identifier must be 1..64 ASCII letters, digits, dot, underscore or hyphen')
    return x


def unique(xs):
    if len(set(xs)) != len(xs):
        raise ValueError('duplicate identifiers')
    return tuple(xs)


def rational(x):
    if type(x) is int:
        if not 0 <= x <= 10**6:
            raise ValueError('numeric input outside [0, 1000000]')
    elif type(x) is str:
        if re.fullmatch(r'(?:[0-9]{1,7}(?:\.[0-9]{1,7}|/[0-9]{1,7})?)', x) is None:
            raise ValueError('expected nonnegative bounded rational string or integer')
    else:
        raise ValueError('use an integer or exact rational string, not float or bool')
    try:
        q = F(x)
    except (ValueError, ZeroDivisionError) as e:
        raise ValueError('invalid rational') from e
    if not ZERO <= q <= 10**6 or q.denominator > 10**7:
        raise ValueError('rational outside input bounds')
    return q


def probability_row(row, n):
    a = tuple(rational(x) for x in array(row, n, n, 'probabilities'))
    if sum(a, ZERO) != ONE:
        raise ValueError('probabilities must sum exactly to one')
    return a


@dataclass(frozen=True)
class Experiment:
    id: str
    duration: int
    penalty: F
    outcomes: tuple
    likelihood: tuple


@dataclass(frozen=True)
class Model:
    worlds: tuple
    prior: tuple
    decisions: tuple
    losses: tuple
    experiments: tuple
    budget: int


def parse(m):
    fields(m, ('worlds', 'decisions', 'experiments', 'budget'))
    worlds = array(m['worlds'], 1, 12, 'worlds')
    for w in worlds:
        fields(w, ('id', 'prior'))
    ids = unique([identifier(w['id']) for w in worlds]); n = len(ids)
    prior = probability_row([w['prior'] for w in worlds], n)
    decisions = array(m['decisions'], 1, 12, 'decisions')
    for d in decisions:
        fields(d, ('id', 'loss'))
    dids = unique([identifier(d['id']) for d in decisions])
    losses = tuple(tuple(rational(x) for x in array(d['loss'], n, n, 'loss')) for d in decisions)
    experiments = []
    for e in array(m['experiments'], 0, 6, 'experiments'):
        fields(e, ('id', 'duration', 'penalty', 'outcomes', 'likelihood'))
        outcomes = unique([identifier(o) for o in array(e['outcomes'], 1, 4, 'outcomes')])
        like = tuple(probability_row(row, len(outcomes)) for row in array(e['likelihood'], n, n, 'likelihood'))
        experiments.append(Experiment(identifier(e['id']), count(e['duration'], 1, 30, 'duration'), rational(e['penalty']), outcomes, like))
    unique([e.id for e in experiments])
    return Model(ids, prior, dids, losses, tuple(experiments), count(m['budget'], 0, 30, 'budget'))


@dataclass(frozen=True)
class Node:
    terminal_loss: F
    expected_penalty: F
    expected_time: F
    choice: int
    optimal_decisions: tuple = ()
    branches: tuple = ()

    @property
    def value(self):
        return self.terminal_loss + self.expected_penalty

    @property
    def rank(self):
        return (self.value, self.expected_time)


class Planner:
    def __init__(self, model, state_limit):
        self.m = model
        self.limit = state_limit
        self.states = 0
        # Instance-local caches, not global caches retaining previous models.
        self.adaptive = lru_cache(None)(self._adaptive)
        self.fixed = lru_cache(None)(self._fixed)
        self.greedy = lru_cache(None)(self._greedy)

    def tick(self):
        self.states += 1
        if self.states > self.limit:
            raise SearchLimit('state limit reached before complete comparison')

    def stop(self, p):
        losses = [sum((x*y for x, y in zip(p, row)), ZERO) for row in self.m.losses]
        loss = min(losses)
        optimal = tuple(i for i, val in enumerate(losses) if val == loss)
        return Node(loss, ZERO, ZERO, -1, optimal)

    def branches(self, p, j):
        e = self.m.experiments[j]
        for i in range(len(e.outcomes)):
            joint = tuple(pi * row[i] for pi, row in zip(p, e.likelihood))
            mass = sum(joint, ZERO)
            if mass:
                yield i, mass, tuple(q/mass for q in joint)

    def measure(self, p, j, continuation):
        e = self.m.experiments[j]
        branches = tuple((i, m, continuation(post)) for i, m, post in self.branches(p, j))
        return Node(
            sum((m * a.terminal_loss for _, m, a in branches), ZERO),
            e.penalty + sum((m * a.expected_penalty for _, m, a in branches), ZERO),
            F(e.duration) + sum((m * a.expected_time for _, m, a in branches), ZERO),
            j, (), branches)

    def available(self, remaining, time):
        return tuple(j for j in remaining if self.m.experiments[j].duration <= time)

    def _adaptive(self, p, remaining, time):
        self.tick()
        best = self.stop(p)
        for j in self.available(remaining, time):
            tail = tuple(k for k in remaining if k != j)
            left = time - self.m.experiments[j].duration
            cand = self.measure(p, j, lambda post: self.adaptive(post, tail, left))
            if cand.rank < best.rank:
                best = cand
        return best

    def _fixed(self, p, seq):
        self.tick()
        best = self.stop(p)
        if seq:
            cand = self.measure(p, seq[0], lambda post: self.fixed(post, seq[1:]))
            if cand.rank < best.rank:
                best = cand
        return best

    def _greedy(self, p, remaining, time):
        self.tick()
        stop = self.stop(p)
        best_score = ZERO
        selected = None
        for j in self.available(remaining, time):
            one = self.measure(p, j, self.stop)
            score = (stop.value - one.value) / self.m.experiments[j].duration
            if score > best_score:
                best_score, selected = score, j
        if selected is None:
            return stop
        tail = tuple(k for k in remaining if k != selected)
        return self.measure(p, selected, lambda post: self.greedy(post, tail, time-self.m.experiments[selected].duration))

    def one_step(self, p, j):
        stop = self.stop(p)
        node = self.measure(p, j, self.stop)
        common = set(stop.optimal_decisions)
        for _, _, a in node.branches:
            common.intersection_update(a.optimal_decisions)
        gain = stop.terminal_loss - node.terminal_loss
        assert (gain == 0) == bool(common) and gain >= 0
        return {'experiment': self.m.experiments[j].id, 'evsi': str(gain),
                'net_gain': str(stop.value - node.value),
                'common_optimal_decisions': [self.m.decisions[i] for i in sorted(common)],
                'one_step_policy': self.render(node)}

    def render(self, node):
        out = {'value': str(node.value), 'terminal_loss': str(node.terminal_loss),
               'expected_penalty': str(node.expected_penalty), 'expected_time': str(node.expected_time)}
        if node.choice < 0:
            out.update(kind='stop', decision=self.m.decisions[node.optimal_decisions[0]],
                       optimal_decisions=[self.m.decisions[i] for i in node.optimal_decisions])
        else:
            e = self.m.experiments[node.choice]
            out.update(kind='experiment', experiment=e.id,
                       branches=[{'outcome':e.outcomes[i], 'probability':str(prob), 'next':self.render(a)} for i, prob, a in node.branches])
        return out

    def solve(self):
        p = self.m.prior; rem = tuple(range(len(self.m.experiments))); time = self.m.budget
        out = {'status':'SEARCH_LIMIT', 'budget':time, 'prior_stop':self.render(self.stop(p)),
               'one_step':[self.one_step(p,j) for j in self.available(rem,time)]}
        try:
            # Preserve completed stages if later stages run out of states.
            greedy = self.greedy(p, rem, time); out['greedy'] = self.render(greedy)
            adaptive = self.adaptive(p, rem, time); out['adaptive'] = self.render(adaptive)
            best = self.stop(p); seq_best = (); examined = 0
            for k in range(len(rem)+1):
                for seq in permutations(rem, k):
                    if sum(self.m.experiments[j].duration for j in seq) > time:
                        continue
                    cand = self.fixed(p, seq); examined += 1
                    if cand.rank < best.rank:
                        best, seq_best = cand, seq
            out.update(fixed=self.render(best), fixed_schedule=[self.m.experiments[j].id for j in seq_best],
                       fixed_schedules_examined=examined, adaptive_gain=str(best.value-adaptive.value),
                       greedy_gap=str(greedy.value-adaptive.value), status='EXACT_FINITE_OPTIMUM')
        except SearchLimit as e:
            out['reason'] = str(e)
        out['states_explored'] = min(self.states, self.limit)
        return out


def solve(model, state_limit=100000):
    return Planner(parse(model), count(state_limit, 1, 500000, 'state_limit')).solve()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('model', type=Path)
    ap.add_argument('--state-limit', type=int, default=100000)
    args = ap.parse_args()
    try:
        if args.model.stat().st_size > 262144:
            raise ValueError('model file exceeds 262144 bytes')
        result = solve(loads(args.model.read_text(encoding='utf-8')), args.state_limit)
    except (ValueError, OSError, RecursionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}, ensure_ascii=False))
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result['status'] == 'EXACT_FINITE_OPTIMUM' else 3


if __name__ == '__main__':
    sys.exit(main())
