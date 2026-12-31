"""Pure-Python Canadian Rental Property (CRA Form T776) Cash Flow, Class 1 4% CCA & Recapture Engine."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RentalPropertySpec:
    """Canadian residential investment property parameters."""

    purchase_price: float = 850_000.0
    building_share_pct: float = 0.70          # Only building (Class 1, 4% CCA) depreciates, NOT land
    down_payment_pct: float = 0.20            # 20% minimum down payment for Canadian rental properties
    mortgage_rate: float = 0.0489             # Canadian semi-annual nominal mortgage rate
    amort_years: int = 30
    monthly_rent: float = 3_400.0
    vacancy_rate: float = 0.04
    annual_opex: float = 11_400.0             # Property tax, insurance, condo/maintenance
    rent_growth: float = 0.025
    appreciation: float = 0.035
    marginal_tax_rate: float = 0.4341         # Ontario combined marginal bracket
    holding_years: int = 10
    selling_cost_pct: float = 0.05


@dataclass(frozen=True)
class YearlyRentalRow:
    """Annual CRA Form T776 cash flow & tax schedule for one year."""

    year: int
    gross_rent: float
    opex: float
    mortgage_interest: float
    mortgage_principal: float
    noi: float
    pre_tax_cashflow: float
    cca_claimed: float
    taxable_rental_income: float
    tax_impact: float
    after_tax_cashflow: float
    ending_ucc: float
    ending_mortgage: float


@dataclass(frozen=True)
class RentalSimulationResult:
    """Comparison of Claiming Class 1 CCA vs Skipping CCA over the full holding period."""

    spec: RentalPropertySpec
    initial_cash_invested: float
    year1_cap_rate_pct: float
    year1_cash_on_cash_pct: float
    no_cca_net_wealth: float
    with_cca_net_wealth: float
    total_cca_claimed: float
    cca_recapture_tax_at_sale: float
    capital_gains_tax_at_sale: float
    cca_net_advantage: float
    rows_with_cca: list[YearlyRentalRow]


def _canadian_monthly_rate(nom: float) -> float:
    return (1.0 + nom / 2.0) ** (1.0 / 6.0) - 1.0


def _run_path(spec: RentalPropertySpec, claim_cca: bool) -> tuple[list[YearlyRentalRow], float, float, float, float]:
    loan = spec.purchase_price * (1.0 - spec.down_payment_pct)
    r_m = _canadian_monthly_rate(spec.mortgage_rate)
    n_m = spec.amort_years * 12
    pmt = loan * (r_m * (1.0 + r_m) ** n_m) / (((1.0 + r_m) ** n_m) - 1.0) if r_m > 1e-12 else loan / n_m

    building_cost = spec.purchase_price * spec.building_share_pct
    ucc = building_cost
    bal = loan
    rows: list[YearlyRentalRow] = []
    tot_cf = 0.0
    tot_cca = 0.0

    for y in range(1, spec.holding_years + 1):
        rent = spec.monthly_rent * 12.0 * ((1.0 + spec.rent_growth) ** (y - 1)) * (1.0 - spec.vacancy_rate)
        opex = spec.annual_opex * ((1.0 + 0.02) ** (y - 1))
        yr_int = 0.0
        yr_prin = 0.0
        for _ in range(12):
            mi = bal * r_m
            mp = min(bal, pmt - mi)
            yr_int += mi
            yr_prin += mp
            bal = max(0.0, bal - mp)

        noi = rent - opex
        pre_tax_cf = noi - (yr_int + yr_prin)
        net_before_cca = rent - opex - yr_int

        # CRA rule: CCA cannot create or increase a rental loss; Year 1 uses 50% Half-Year Rule
        if claim_cca and net_before_cca > 0.0:
            max_rate = 0.02 if y == 1 else 0.04
            cca = min(net_before_cca, ucc * max_rate)
        else:
            cca = 0.0
        ucc -= cca
        tot_cca += cca

        taxable = net_before_cca - cca
        tax_imp = taxable * spec.marginal_tax_rate  # negative means tax refund offsetting employment income
        after_tax_cf = pre_tax_cf - tax_imp
        tot_cf += after_tax_cf

        rows.append(
            YearlyRentalRow(
                year=y,
                gross_rent=round(rent, 2),
                opex=round(opex, 2),
                mortgage_interest=round(yr_int, 2),
                mortgage_principal=round(yr_prin, 2),
                noi=round(noi, 2),
                pre_tax_cashflow=round(pre_tax_cf, 2),
                cca_claimed=round(cca, 2),
                taxable_rental_income=round(taxable, 2),
                tax_impact=round(tax_imp, 2),
                after_tax_cashflow=round(after_tax_cf, 2),
                ending_ucc=round(ucc, 2),
                ending_mortgage=round(bal, 2),
            )
        )

    # Exit sale at end of holding period
    sale_price = spec.purchase_price * ((1.0 + spec.appreciation) ** spec.holding_years)
    net_sale_proceeds = sale_price * (1.0 - spec.selling_cost_pct)
    cap_gain = max(0.0, net_sale_proceeds - spec.purchase_price)
    # CRA 50% capital gains inclusion rate
    cap_gain_tax = 0.50 * cap_gain * spec.marginal_tax_rate
    # CRA CCA Recapture: if building sells above UCC, ALL claimed CCA is recaptured at 100% marginal rate!
    building_sale = net_sale_proceeds * spec.building_share_pct
    recapture = max(0.0, min(building_cost, building_sale) - ucc)
    recapture_tax = recapture * spec.marginal_tax_rate

    terminal_net = (net_sale_proceeds - bal) - cap_gain_tax - recapture_tax
    total_wealth = terminal_net + tot_cf
    return rows, round(total_wealth, 2), round(tot_cca, 2), round(recapture_tax, 2), round(cap_gain_tax, 2)


def simulate_canadian_rental(spec: RentalPropertySpec) -> RentalSimulationResult:
    """Compare Claiming vs Skipping CRA Class 1 (4%) CCA on a Canadian investment property."""
    if spec.purchase_price <= 0 or not (0.05 <= spec.down_payment_pct <= 1.0) or spec.holding_years < 1:
        raise ValueError("Invalid rental property parameters.")
    rows_no, wealth_no, _, _, cap_tax = _run_path(spec, claim_cca=False)
    rows_cca, wealth_cca, tot_cca, recap_tax, _ = _run_path(spec, claim_cca=True)
    init_cash = spec.purchase_price * (spec.down_payment_pct + 0.02)  # Down payment + closing/LTT
    cap_rate = (rows_no[0].noi / spec.purchase_price) * 100.0
    coc = (rows_no[0].pre_tax_cashflow / init_cash) * 100.0
    return RentalSimulationResult(
        spec=spec,
        initial_cash_invested=round(init_cash, 2),
        year1_cap_rate_pct=round(cap_rate, 2),
        year1_cash_on_cash_pct=round(coc, 2),
        no_cca_net_wealth=wealth_no,
        with_cca_net_wealth=wealth_cca,
        total_cca_claimed=tot_cca,
        cca_recapture_tax_at_sale=recap_tax,
        capital_gains_tax_at_sale=cap_tax,
        cca_net_advantage=round(wealth_cca - wealth_no, 2),
        rows_with_cca=rows_cca,
    )
