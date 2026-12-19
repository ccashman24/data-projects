"""Down payment and monthly cost model, shared by the notebook and my_plan.py."""

import math


def cash_needed(price, down_pct, closing_pct):
    """Down payment plus closing costs."""
    return price * (down_pct + closing_pct)


def months_to_target(price, monthly, start=0.0, down_pct=0.10, closing_pct=0.03,
                     growth=0.03, yield_=0.04, max_months=600):
    """Months until savings cover the cash needed, with the price moving too.

    growth and yield_ are effective annual rates. Returns math.inf if never reached.
    """
    g, y = (1 + growth) ** (1 / 12), (1 + yield_) ** (1 / 12)
    saved = start
    for m in range(max_months + 1):
        if saved >= cash_needed(price, down_pct, closing_pct):
            return m
        saved = saved * y + monthly
        price *= g
    return math.inf


def savings_after(months, monthly, start=0.0, yield_=0.04):
    y = (1 + yield_) ** (1 / 12)
    saved = start
    for _ in range(months):
        saved = saved * y + monthly
    return saved


def monthly_payment(loan, annual_rate, years=30):
    """Principal and interest on a fixed-rate mortgage."""
    r, n = annual_rate / 12, years * 12
    return loan / n if r == 0 else loan * r / (1 - (1 + r) ** -n)


def monthly_cost(price, down_pct, annual_rate, tax_ins_pct=0.0135, pmi_pct=0.005):
    """Payment plus rough taxes, insurance and PMI. Excludes HOA and upkeep."""
    loan = price * (1 - down_pct)
    pmi = loan * pmi_pct / 12 if down_pct < 0.20 else 0
    return monthly_payment(loan, annual_rate) + price * tax_ins_pct / 12 + pmi


def break_even_rent(price, annual_rate, years, down_pct=0.10, closing_pct=0.03, growth=0.02,
                    yield_=0.04, rent_growth=0.03, tax_ins_pct=0.0135, pmi_pct=0.005,
                    upkeep_pct=0.01, hoa=0.0, selling_pct=0.06):
    """Starting monthly rent at which renting and buying cost the same over `years`.

    Compares present values, discounting at the savings yield. Pay more rent than
    this and buying wins. PMI is kept for the whole period; tax breaks are ignored.
    """
    n, r = years * 12, annual_rate / 12
    loan = price * (1 - down_pct)
    pay = monthly_payment(loan, annual_rate)
    pmi = loan * pmi_pct / 12 if down_pct < 0.20 else 0
    y, g, rg = ((1 + a) ** (1 / 12) for a in (yield_, growth, rent_growth))
    running = price * (tax_ins_pct + upkeep_pct) / 12 + hoa
    cost = cash_needed(price, down_pct, closing_pct)
    rent_units = 0.0
    balance = loan
    for m in range(n):
        cost += (pay + pmi + running * g ** m) / y ** m
        rent_units += rg ** m / y ** m
        balance = balance * (1 + r) - pay
    cost -= (price * g ** n * (1 - selling_pct) - balance) / y ** n
    return cost / rent_units
