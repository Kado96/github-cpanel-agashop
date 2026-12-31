from decimal import Decimal, ROUND_HALF_UP


PLAN_PRICES = {
    'MONTHLY': Decimal('15000'),
    '3MONTHS': Decimal('40000'),
    '6MONTHS': Decimal('75000'),
    'YEARLY': Decimal('140000'),
}

# Politique commerciale validée : montant fixe par durée.
AGENT_COMMISSIONS = {
    'MONTHLY': Decimal('5000'),
    '3MONTHS': Decimal('10000'),
    '6MONTHS': Decimal('20000'),
    'YEARLY': Decimal('40000'),
}


def get_agent_commission(plan):
    return AGENT_COMMISSIONS.get(plan, Decimal('0.00'))


def get_platform_revenue(plan):
    amount = PLAN_PRICES.get(plan, Decimal('0.00'))
    return amount - get_agent_commission(plan)


def money(value):
    return Decimal(value).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
