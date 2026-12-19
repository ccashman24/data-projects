"""Private check of your own numbers. Run: uv run python my_plan.py"""

import tomllib
from datetime import date
from pathlib import Path

from model import break_even_rent, cash_needed, monthly_cost, savings_after

here = Path(__file__).parent
local = here / "my_numbers.local.toml"
path = local if local.exists() else here / "my_numbers.example.toml"
n = tomllib.loads(path.read_text())
if path != local:
    print("Using EXAMPLE numbers. Copy them to my_numbers.local.toml to use your own.\n")

y, m = map(int, n["target_month"].split("-"))
months = max(0, (y - date.today().year) * 12 + m - date.today().month)
saved = savings_after(months, n["monthly_savings"], n["saved_so_far"], n["savings_yield"])


PMI = n.get("pmi_pct", 0.005)
HOA = n.get("hoa_monthly", 0)


def cost(price, down=n["down_pct"]):
    return monthly_cost(price, down, n["mortgage_rate"], pmi_pct=PMI) + HOA


def highest(ok):
    """Largest price, to the nearest $1,000, that passes the check."""
    return max((p for p in range(0, 3_000_001, 1000) if ok(p)), default=0)


by_cash = highest(lambda p: cash_needed(p, n["down_pct"], n["closing_pct"]) <= saved)
by_cost = highest(lambda p: cost(p) <= n["max_monthly_cost"])
limit = min(by_cash, by_cost)
print(f"Months until {n['target_month']}: {months}")
print(f"Savings by then:             ${saved:,.0f}")
print(f"Highest price, by cash:      ${by_cash:,.0f}")
print(f"Highest price, by monthly:   ${by_cost:,.0f}")
print(f"Limit: ${limit:,.0f}, set by {'cash' if by_cash <= by_cost else 'monthly cost'}")
print(f"Same home at today's prices: ${limit / (1 + n['price_growth']) ** (months / 12):,.0f}")

if "gross_income" in n:
    import duckdb

    gross = n["gross_income"] / 12
    print(f"\nHighest price by share of gross income ({n['mortgage_rate']:.2%} rate, ${HOA}/month HOA)")
    for name, share in {"Comfortable, 28%": 0.28, "Stretch, 33%": 0.33}.items():
        prices = ", ".join(f"{d:.0%} down ${highest(lambda p: cost(p, d) <= gross * share):,}" for d in (0.05, 0.10, 0.20))
        print(f"  {name} (${gross * share:,.0f}/month): {prices}")
    room = gross * 0.36 - n.get("monthly_debts", 0)
    prices = ", ".join(f"{d:.0%} down ${highest(lambda p: cost(p, d) <= room):,}" for d in (0.05, 0.10, 0.20))
    print(f"  Upper limit, 36% minus debts (${room:,.0f}/month): {prices}")

    area = duckdb.sql((here / "sql/area_prices.sql").read_text().replace("data/raw", str(here / "data/raw"))).fetchall()
    print(f"\n{'Typical 3-bedroom home':24}{'Price':>10}{'Cash':>10}{'Monthly':>10}{'% of pay':>10}")
    for county, price, _, _ in area:
        c = cost(price)
        print(f"{county:24}{price:>10,.0f}{cash_needed(price, n['down_pct'], n['closing_pct']):>10,.0f}{c:>10,.0f}{c / gross:>10.0%}")

    print(f"\n{'Lower-priced single-family':28}{'Price':>10}{'Monthly':>10}{'% of pay':>10}")
    for county, _, _, price in sorted(area, key=lambda a: a[3]):
        print(f"{county:28}{price:>10,.0f}{cost(price):>10,.0f}{cost(price) / gross:>10.0%}")

    print("\nRent at which buying a typical 3-bedroom home breaks even")
    for county, price, _, _ in area:
        if county in ("Frederick, MD", "Loudoun, VA", "Frederick, VA", "Prince William, VA"):
            rents = []
            for years in (5, 10):
                rent = break_even_rent(price, n["mortgage_rate"], years, n["down_pct"], n["closing_pct"],
                                       n["price_growth"], n["savings_yield"], pmi_pct=PMI, hoa=HOA)
                rents.append(f"{years} years ${rent:,.0f}")
            print(f"  {county}: {', '.join(rents)}")
