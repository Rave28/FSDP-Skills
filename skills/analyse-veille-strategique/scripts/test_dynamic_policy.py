"""New, exposed development cases; no protected evaluation inputs."""
import copy
import itertools
import unittest
from dynamic_policy import solve, best_fixed, replay, check_projection, quotient_model


def resource(cost, time=1, load=0):
    return dict(cost=cost, time=time, load=load)


def state(terminal, **observe):
    return dict(terminal=terminal, observe=observe)


def maintenance_model():
    # Synthetic industrial-maintenance triage. A common first reading selects
    # the applicable specialist test. Either specialist may be unavailable.
    states = {}
    for area in ('pump', 'valve'):
        for condition in ('seal', 'drive'):
            name = area+'_'+condition
            states[name] = state(['defer', name],
                classify=[[area, name]], **{area: [[condition, name]]})
    return dict(states=states, initial=list(states),
                operations={'classify': resource(1, load=1), 'pump': resource(2, load=1), 'valve': resource(2, load=1)},
                terminals={**{s:resource(0) for s in states}, 'defer':resource(9)},
                deadline=3, capacity=2)


class DynamicPolicyTests(unittest.TestCase):
    def test_adaptive_routing_advantage(self):
        m = maintenance_model()
        self.assertEqual(solve(m, order=[])['cost'], 9)
        self.assertEqual(best_fixed(m)['cost'], 9)
        r = solve(m)
        self.assertEqual(r['cost'], 3)
        self.assertEqual(r['policy']['operation'], 'classify')
        self.assertEqual(replay(m, r['policy'])['worst_cost'], 3)

    def test_deadline_can_remove_the_advantage(self):
        m = maintenance_model(); m['deadline'] = 2
        self.assertEqual(solve(m)['cost'], 9)

    def test_capacity_is_shared_along_path(self):
        m = maintenance_model(); m['capacity'] = 1
        self.assertEqual(solve(m)['cost'], 9)

    def test_no_terminal_is_not_permission_to_hold(self):
        m = maintenance_model(); m['deadline'] = 1
        for s in m['states'].values(): s['terminal'].remove('defer')
        self.assertEqual(solve(m)['status'], 'INFEASIBLE_DECLARED_MODEL')

    def test_preparation_changes_future_action_set(self):
        m = dict(states={'before':state(['direct'], prepare=[['ok','after']]),
                         'after':state(['direct','specialist'])}, initial=['before'],
                 operations={'prepare':resource(1)}, terminals={'direct':resource(7),'specialist':resource(1)},
                 deadline=2, capacity=0)
        self.assertEqual(solve(m)['cost'], 2)
        self.assertEqual(solve(m,order=[])['cost'],7)
        m['deadline']=1
        self.assertEqual(solve(m)['cost'],7)

    def test_missing_observation_is_a_joint_branch(self):
        m=dict(states={'x':state(['a','hold'], probe=[['x','x'],['missing','x']]),
                       'y':state(['b','hold'], probe=[['y','y'],['missing','y']])},
               initial=['x','y'], operations={'probe':resource(1)},
               terminals={'a':resource(0),'b':resource(0),'hold':resource(4)}, deadline=2,capacity=0)
        self.assertEqual(solve(m)['policy'],{'terminal':'hold'})
        m['terminals'].pop('hold')
        for s in m['states'].values():s['terminal'].remove('hold')
        self.assertEqual(solve(m)['status'],'INFEASIBLE_DECLARED_MODEL')

    def test_missing_or_extra_policy_branch_rejected(self):
        m=maintenance_model(); p=solve(m)['policy']
        bad=copy.deepcopy(p); del bad['branches']['pump']
        with self.assertRaises(ValueError): replay(m,bad)
        bad=copy.deepcopy(p); bad['branches']['extra']={'terminal':'defer'}
        with self.assertRaises(ValueError): replay(m,bad)

    def test_wrong_action_or_fixed_order_rejected(self):
        m=maintenance_model(); p=solve(m)['policy']
        with self.assertRaises(ValueError): replay(m,p,order=['pump','classify','valve'])
        with self.assertRaises(ValueError): replay(m,{'terminal':'pump_seal'})

    def test_replay_checks_deadline(self):
        m=maintenance_model(); p=solve(m)['policy'];m['deadline']=2
        with self.assertRaises(ValueError): replay(m,p)

    def test_repeated_probe_rejected(self):
        m=maintenance_model(); m['deadline']=8; m['capacity']=8
        p={'operation':'classify','branches':{'pump':{'operation':'classify','branches':{}},'valve':{'terminal':'defer'}}}
        with self.assertRaises(ValueError):replay(m,p)

    def test_input_rejects_missing_world_or_boolean_cost(self):
        m=maintenance_model();m['initial']=['absent']
        with self.assertRaises(ValueError):solve(m)
        m=maintenance_model();m['operations']['classify']['cost']=True
        with self.assertRaises(ValueError):solve(m)

    def test_budget_limit_is_not_infeasibility(self):
        m=maintenance_model()
        self.assertEqual(solve(m,max_nodes=1)['status'],'LIMIT_EXCEEDED')
        self.assertEqual(best_fixed(m,max_orders=1)['status'],'LIMIT_EXCEEDED')

    def test_future_sensitive_reduction(self):
        m=dict(states={'s1':state(['direct'],prepare=[['ok','a']]),'s2':state(['direct'],prepare=[['ok','b']]),
                       'a':state(['direct','fast']), 'b':state(['direct'])}, initial=['s1','s2'],
               operations={'prepare':resource(1)},terminals={'direct':resource(7),'fast':resource(0)},deadline=2,capacity=0)
        mp={'s1':'S','s2':'S','a':'A','b':'B'}
        self.assertFalse(check_projection(m,mp)['valid'])
        with self.assertRaises(ValueError):quotient_model(m,mp)
        m['states']['b']['terminal'].append('fast');mp['b']='A'
        self.assertTrue(check_projection(m,mp)['valid'])
        self.assertEqual(solve(m)['cost'],solve(quotient_model(m,mp))['cost'])

    def test_shared_evidence_cost_must_include_joint_target(self):
        # A single site visit informs both inventory and power decisions.
        m=dict(states={'x':state(['manual','joint_x'],visit=[['x','x']]),
                       'y':state(['manual','joint_y'],visit=[['y','y']])},initial=['x','y'],
               operations={'visit':resource(3,load=1)},terminals={'manual':resource(10),'joint_x':resource(1),'joint_y':resource(1)},deadline=2,capacity=1)
        self.assertEqual(solve(m)['cost'],4)
        self.assertEqual(best_fixed(m)['cost'],4)

    def test_exhaustive_small_static_oracle(self):
        # Independent explicit two-state oracle for one probe with arbitrary
        # per-world terminal eligibility, cost and observation equality.
        checked=0
        for a,b,hold,price,distinct in itertools.product(range(3),range(3),range(4),range(3),(False,True)):
            m=dict(states={'x':state(['a','hold'],inspect=[['x','x']]),
                           'y':state(['b','hold'],inspect=[['y' if distinct else 'x','y']])},
                   initial=['x','y'],operations={'inspect':resource(price)},
                   terminals={'a':resource(a),'b':resource(b),'hold':resource(hold)},deadline=2,capacity=0)
            # If the observation is shared, only hold is common. With distinct
            # outcomes independently select the cheapest admissible terminal.
            oracle=min(hold,price+(max(min(a,hold),min(b,hold)) if distinct else hold))
            r=solve(m);self.assertEqual(r['cost'],oracle)
            self.assertEqual(replay(m,r['policy'])['worst_cost'],oracle);checked+=1
        self.assertEqual(checked,216)

if __name__=='__main__': unittest.main()
