
def calculate_rd_maturity(monthly_deposit, annual_rate, tenure_months):
    """
    Estimate RD maturity using quarterly compounding.
    Assumes deposits are made at the beginning of each month.
    """

    monthly_deposit = float(monthly_deposit)
    annual_rate = float(annual_rate)
    tenure_months = int(tenure_months)

    if monthly_deposit <= 0 or annual_rate < 0 or tenure_months <= 0:
        raise ValueError("Enter valid RD details.")

    quarterly_rate = (annual_rate / 100) / 4
    total = 0.0

    for month in range(tenure_months):
        remaining_months = tenure_months - month

        quarters = remaining_months // 3
        fraction = (remaining_months % 3) / 3

        maturity = monthly_deposit * (
            (1 + quarterly_rate) ** quarters
        ) * (
            1 + quarterly_rate * fraction
        )

        total += maturity

    invested = monthly_deposit * tenure_months

    return {
        "invested_amount": round(invested, 2),
        "interest_earned": round(total - invested, 2),
        "maturity_amount": round(total, 2)
    }
