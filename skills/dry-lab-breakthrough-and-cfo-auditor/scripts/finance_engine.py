#!/usr/bin/env python3
"""Explicitly limited expected-cohort cash/economic screen; not demand validation."""
import argparse
import json
import math

FIELDS = (
    'capital_ceiling', 'annual_discount_rate', 'initial_cash_cost',
    'initial_build_hours', 'cash_hourly_rate', 'opportunity_hourly_rate',
    'price_monthly', 'setup_fee', 'new_customers_monthly', 'sales_lag_months',
    'churn_monthly', 'cac_cash_per_customer', 'sales_hours_per_customer',
    'onboarding_cash_per_customer', 'onboarding_hours_per_customer',
    'tools_per_customer_monthly', 'support_hours_per_customer_monthly',
    'fixed_cash_monthly', 'fixed_hours_monthly', 'available_delivery_hours_monthly',
    'available_sales_hours_monthly', 'available_total_hours_monthly')


def validate(p):
    for k in FIELDS:
        if k not in p or isinstance(p[k], bool) or not isinstance(p[k], (int, float)):
            raise ValueError('Missing or nonnumeric input: ' + k)
        if not math.isfinite(p[k]) or p[k] < 0:
            raise ValueError('Nonfinite or negative input: ' + k)
    if p['churn_monthly'] > 1:
        raise ValueError('churn_monthly must be a fraction in [0,1]')
    if int(p['sales_lag_months']) != p['sales_lag_months']:
        raise ValueError('sales_lag_months must be an integer')
    if p['opportunity_hourly_rate'] < p['cash_hourly_rate']:
        raise ValueError('Total economic labour rate must include paid cash labour')
    if not isinstance(p.get('currency'), str) or not p['currency'].strip():
        raise ValueError('Declare currency')


def sustained_payback(initial, flows):
    cumulative = -initial
    history = [cumulative]
    for f in flows:
        cumulative += f
        history.append(cumulative)
    if history[-1] < 0:
        return None
    last_negative = max((i for i, x in enumerate(history) if x < 0), default=-1)
    return last_negative + 1


def scenario(p, hostile=False):
    validate(p)
    # Cost and time multiply independently: labour/task = 2 * 2 = 4 under stress.
    cost = 2 if hostile else 1
    hours_factor = 2 if hostile else 1
    price_factor = .7 if hostile else 1
    arrival_factor = .5 if hostile else 1
    churn = min(1, p['churn_monthly'] * (1.5 if hostile else 1))
    lag = int(p['sales_lag_months']) * (2 if hostile else 1)
    cash_rate = p['cash_hourly_rate'] * cost
    econ_rate = p['opportunity_hourly_rate'] * cost
    initial_cash = (p['initial_cash_cost'] * cost +
                    p['initial_build_hours'] * hours_factor * cash_rate)
    initial_econ = (p['initial_cash_cost'] * cost +
                    p['initial_build_hours'] * hours_factor * econ_rate)
    discount = (1 + p['annual_discount_rate']) ** (1/12) - 1
    active = 0.0
    rows = []
    cash_cumulative = -initial_cash
    cash_min = cash_cumulative
    cash_npv, econ_npv = -initial_cash, -initial_econ
    capacity_exceeded = []
    for month in range(1, 37):
        # Acquisition spend precedes customer billing by lag months.
        acquired = p['new_customers_monthly'] * arrival_factor
        arrived = acquired if month > lag else 0.0
        active = active * (1 - churn) + arrived
        recurring = active * p['price_monthly'] * price_factor
        setup = arrived * p['setup_fee'] * price_factor
        support_hours = active * p['support_hours_per_customer_monthly'] * hours_factor
        onboarding_hours = arrived * p['onboarding_hours_per_customer'] * hours_factor
        sales_hours = acquired * p['sales_hours_per_customer'] * hours_factor
        fixed_hours = p['fixed_hours_monthly'] * hours_factor
        delivery_hours = support_hours + onboarding_hours + fixed_hours
        total_hours = delivery_hours + sales_hours
        if (delivery_hours > p['available_delivery_hours_monthly'] or
                sales_hours > p['available_sales_hours_monthly'] or
                total_hours > p['available_total_hours_monthly']):
            capacity_exceeded.append(month)
        nonlabor = cost * (
            active * p['tools_per_customer_monthly'] + p['fixed_cash_monthly'] +
            acquired * p['cac_cash_per_customer'] +
            arrived * p['onboarding_cash_per_customer'])
        revenue = recurring + setup
        cash_cf = revenue - nonlabor - total_hours * cash_rate
        econ_cf = revenue - nonlabor - total_hours * econ_rate
        cash_cumulative += cash_cf
        cash_min = min(cash_min, cash_cumulative)
        cash_npv += cash_cf / (1 + discount)**month
        econ_npv += econ_cf / (1 + discount)**month
        recurring_econ = recurring - cost * (
            active * p['tools_per_customer_monthly'] + p['fixed_cash_monthly']) - (
                support_hours + fixed_hours) * econ_rate
        rows.append(dict(month=month, expected_active_customers=active,
                         acquired=acquired, arrived=arrived, recurring_revenue=recurring,
                         setup_revenue=setup, nonlabor_cash_cost=nonlabor,
                         delivery_hours=delivery_hours, sales_hours=sales_hours,
                         total_hours=total_hours, cash_flow=cash_cf,
                         economic_cash_flow=econ_cf, cumulative_cash=cash_cumulative,
                         recurring_economic_contribution=recurring_econ))
    payback = sustained_payback(initial_cash, [r['cash_flow'] for r in rows])
    economic_payback = sustained_payback(initial_econ, [r['economic_cash_flow'] for r in rows])
    required = max(0, -cash_min)
    return dict(scenario='hostile' if hostile else 'nominal', currency=p['currency'],
                monthly_discount_rate=discount, initial_cash_cost=initial_cash,
                initial_economic_cost=initial_econ, cash_npv_36m=cash_npv,
                economic_npv_36m=econ_npv, capital_required_cash=required,
                sustained_cash_payback_month=payback,
                sustained_economic_payback_month=economic_payback,
                capacity_exceeded_months=capacity_exceeded,
                conditional_model_gates_passed=(econ_npv > 0 and payback is not None and
                    payback <= 24 and economic_payback is not None and
                    economic_payback <= 24 and required <= p['capital_ceiling'] and
                    not capacity_exceeded and rows[-1]['economic_cash_flow'] > 0 and
                    rows[-1]['recurring_economic_contribution'] > 0), rows=rows)


def evaluate(p):
    return {'input_assumptions': p, 'nominal': scenario(p), 'hostile': scenario(p, True),
            'stage2_authorized': False,
            'limitations': [
                'Conditional expected cohorts; acquisition and retention are assumptions.',
                'No taxes, refunds, bad debt, collection lag, working capital or cost steps.',
                'Expected delivery/sales/total hours checked; task and arrival assumptions need validation.',
                'Cash labour is included once; economic rate replaces cash rate, not adds to it.',
                'No guarantee of profit or verification of buyer demand or agent performance.']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    with open(args.input) as f:
        result = evaluate(json.load(f))
    with open(args.output, 'w') as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write('\n')
    for name in ('nominal', 'hostile'):
        s = result[name]
        print(json.dumps({k: v for k, v in s.items() if k != 'rows'}))
