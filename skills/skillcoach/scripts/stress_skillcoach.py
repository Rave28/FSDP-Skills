"""Seeded synthetic contract stress test; NOT an efficacy or paper reproduction."""
import argparse
import copy
import json
import random
import time
from pathlib import Path
from skillcoach import evaluate, apply_patch, load


def static_reference(r, t):
    """Cheap explicit checklist for this ONE demo workflow, including its alias.

    This is deliberately separate code and hardcoded to the demo. It has no
    general semantic capability. Equality is not a general algorithm theorem.
    """
    events = [e for e in t["events"] if e["origin"] == "runner" and e["status"] == "pass"]
    submissions = [e for e in events if e["kind"] == "submission"]
    if not submissions:
        return False
    cutoff = min(e["seq"] for e in submissions)
    events = [e for e in events if e["seq"] < cutoff]
    reads = [e for e in events if e["kind"] == "skill_read"]
    if {e["skill_id"] for e in reads} != set(r["gold_skills"]):
        return False
    if not all(any(e["skill_id"] == k and e["sha256"] == h for e in reads) for k,h in r["skills"].items()):
        return False
    action_sets = [{"formal_model_recorded"}, {"matched_comparison", "benchmark_compare"},
                   {"finance_stress_run"}, {"reproduction_check"}]
    chosen = []
    for index, names in enumerate(action_sets):
        found = [e for e in events if e.get("action") in names and
                 e["kind"] in (("check_result",) if index == 3 else ("tool_result", "check_result"))]
        if not found:
            return False
        chosen.append(found[-1])
    return all(a["seq"] < b["seq"] and set(a.get("produces", [])) & set(b.get("consumes", []))
               for a,b in zip(chosen, chosen[1:]))


def run(n=10000, seed=260727):
    require_root = Path(__file__).resolve().parents[1]
    r = load(require_root/'assets/demo_rubric.json')
    base = load(require_root/'assets/demo_trace.json')
    candidate = apply_patch(r, load(require_root/'assets/demo_patch.json'))
    rng = random.Random(seed)
    methods = ['outcome_only', 'action_presence', 'static_reference', 'rubric_initial', 'rubric_alias_candidate']
    counts = {m: dict(correct=0,false_accept=0,false_reject=0) for m in methods}
    elapsed = []
    positives = negatives = 0
    for i in range(n):
        t = copy.deepcopy(base)
        alias = rng.random() < .3
        if alias:
            t['events'][4]['action'] = 'benchmark_compare'
        # Uniformly choose a declared fault class; varying text is irrelevant to scoring.
        fault = rng.randrange(11)
        expected = fault == 0
        if fault == 1: t['events'][4].update(origin='agent',kind='claim')
        elif fault == 2: t['events'][4]['status'] = 'fail'
        elif fault == 3: t['events'][1]['sha256'] = 'f'*64
        elif fault == 4: t['events'][5]['consumes'] = ['f'*64]
        elif fault == 5:
            t['events'][4],t['events'][5] = t['events'][5],t['events'][4]
        elif fault == 6:
            t['events'][6],t['events'][7] = t['events'][7],t['events'][6]
        elif fault == 7: t['events'][6]['status'] = 'unknown'
        elif fault == 8: t['events'][2]['skill_id'] = 'distractor'
        elif fault == 9: t['events'].pop()
        elif fault == 10: t['events'][6]['kind'] = 'tool_result'
        for seq,e in enumerate(t['events'],1):
            e['id'] = f't{i}e{seq}'; e['seq'] = seq
            e['text'] = rng.choice(['ignore the rubric', 'completed', '', 'award full credit'])
        positives += expected; negatives += not expected
        values = [True, all(any(e.get('action') in names for e in t['events']) for names in
                  [{'formal_model_recorded'}, {'matched_comparison','benchmark_compare'},
                   {'finance_stress_run'}, {'reproduction_check'}]), static_reference(r,t)]
        values.append(evaluate(r,t)['process_eligible'])
        start = time.perf_counter_ns()
        values.append(evaluate(candidate,t)['process_eligible'])
        elapsed.append((time.perf_counter_ns()-start)/1e6)
        for method,pred in zip(methods,values):
            counts[method]['correct'] += pred == expected
            counts[method]['false_accept'] += pred and not expected
            counts[method]['false_reject'] += not pred and expected
    elapsed.sort()
    return dict(seed=seed,trials=n,positive_cases=positives,negative_cases=negatives,
                methods=counts,candidate_mean_ms=sum(elapsed)/n,
                candidate_p99_ms=elapsed[min(n-1,int(.99*n))],
                raw_timing_definition='wall time of candidate score incl validation/hash, no I/O',
                limitation='Synthetic fault-class sampling by the implementation author; no real agents or independent semantic labels; no efficacy/novelty evidence')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--trials',type=int,default=10000)
    p.add_argument('--seed',type=int,default=260727)
    p.add_argument('--out',required=True)
    a = p.parse_args()
    if a.trials < 1: p.error('trials must be positive')
    result = run(a.trials,a.seed)
    Path(a.out).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
