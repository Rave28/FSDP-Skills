#!/usr/bin/env python3
"""Regression cases for the bundled arithmetic, not validation of a business."""
import json
from pathlib import Path
import unittest
from compare_metrics import compare
from finance_engine import scenario, sustained_payback, validate


class AuditTests(unittest.TestCase):
    def setUp(self):
        p = Path(__file__).resolve().parents[1] / 'references/finance-input-example.json'
        self.p = json.loads(p.read_text())

    def test_relative_is_not_percentage_points(self):
        r = compare(.2, .23, 'maximize')
        self.assertAlmostEqual(r['relative_gain'], .15)
        self.assertTrue(r['arithmetic_threshold_passed'])

    def test_threshold_is_strict(self):
        self.assertFalse(compare(100, 90, 'minimize')['arithmetic_threshold_passed'])
        self.assertTrue(compare(100, 89, 'minimize')['arithmetic_threshold_passed'])

    def test_nonpositive_baseline(self):
        for b in [0, -1]:
            self.assertIsNone(compare(b, 1, 'maximize')['relative_gain'])

    def test_nonfinite_rejected(self):
        with self.assertRaises(ValueError):
            compare(float('nan'), 1, 'maximize')
        self.p['churn_monthly'] = 2
        with self.assertRaises(ValueError):
            validate(self.p)

    def test_discount_and_horizon(self):
        n = scenario(self.p)
        self.assertAlmostEqual((1+n['monthly_discount_rate'])**12, 1.15)
        self.assertEqual(len(n['rows']), 36)

    def test_npv_against_constant_flow_closed_form(self):
        self.p.update(new_customers_monthly=0, initial_cash_cost=100,
                      initial_build_hours=0, fixed_cash_monthly=10, fixed_hours_monthly=0)
        s = scenario(self.p)
        r = s['monthly_discount_rate']
        expected = -100 - 10 * (1-(1+r)**-36)/r
        self.assertAlmostEqual(s['cash_npv_36m'], expected)
        self.assertAlmostEqual(s['economic_npv_36m'], expected)

    def test_hostile_price_and_churn(self):
        h = scenario(self.p, True)['rows']
        self.assertAlmostEqual(h[4]['recurring_revenue'], .25 * 1500 * .7)
        self.assertAlmostEqual(h[5]['expected_active_customers'], .25 * .94 + .25)

    def test_customer_cohort_and_acquisition_lag(self):
        n = scenario(self.p)['rows']
        self.assertEqual(n[0]['arrived'], 0)
        self.assertGreater(n[0]['nonlabor_cash_cost'], self.p['fixed_cash_monthly'])
        self.assertAlmostEqual(n[2]['expected_active_customers'], .5)
        self.assertAlmostEqual(n[3]['expected_active_customers'], .98)
        h = scenario(self.p, True)['rows']
        self.assertEqual(h[3]['arrived'], 0)
        self.assertAlmostEqual(h[4]['arrived'], .25)

    def test_stress_labour_no_double_count(self):
        self.p.update(new_customers_monthly=0, initial_cash_cost=0,
                      initial_build_hours=1, cash_hourly_rate=10,
                      opportunity_hourly_rate=20, fixed_cash_monthly=0,
                      fixed_hours_monthly=1)
        n, h = scenario(self.p), scenario(self.p, True)
        self.assertEqual(n['initial_cash_cost'], 10)
        self.assertEqual(h['initial_cash_cost'], 40)
        self.assertEqual(h['initial_economic_cost'], 80)
        self.assertEqual(h['rows'][0]['cash_flow'], -40)
        self.assertEqual(h['rows'][0]['economic_cash_flow'], -80)

    def test_payback_must_persist(self):
        self.assertEqual(sustained_payback(10, [20, -20, 20]), 3)
        self.assertIsNone(sustained_payback(10, [20, -30]))

    def test_capital_includes_initial_once(self):
        self.p.update(new_customers_monthly=0, initial_cash_cost=100,
                      initial_build_hours=0, fixed_cash_monthly=10,
                      fixed_hours_monthly=0)
        self.assertAlmostEqual(scenario(self.p)['capital_required_cash'], 460)

    def test_capacity_blocks_model_gate(self):
        self.p['available_delivery_hours_monthly'] = 0
        n = scenario(self.p)
        self.assertTrue(n['capacity_exceeded_months'])
        self.assertFalse(n['conditional_model_gates_passed'])

    def test_sales_and_total_capacity(self):
        for key in ('available_sales_hours_monthly', 'available_total_hours_monthly'):
            p = dict(self.p, **{key: 0})
            s = scenario(p)
            self.assertTrue(s['capacity_exceeded_months'])
            self.assertFalse(s['conditional_model_gates_passed'])


if __name__ == '__main__':
    unittest.main()
