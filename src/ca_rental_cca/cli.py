"""CLI entrypoint for Canadian Rental Property & CRA Form T776 CCA Lab."""

from __future__ import annotations

import argparse
from typing import Sequence

from .engine import RentalPropertySpec, simulate_canadian_rental
from .lm_studio import generate_rental_tax_memo
from .report import render_rental_report_html


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ca-rental-cca", description="Canadian Rental Property Cash Flow & CCA Recapture Lab.")
    parser.add_argument("--price", type=float, default=850_000.0)
    parser.add_argument("--rent", type=float, default=3_400.0)
    parser.add_argument("--years", type=int, default=10)
    parser.add_argument("--report", default=None)
    parser.add_argument("--lm-studio", action="store_true")
    parser.add_argument("--lm-studio-url", default="http://localhost:1234/v1")
    parser.add_argument("--model", default="local-model")
    args = parser.parse_args(argv)

    res = simulate_canadian_rental(RentalPropertySpec(purchase_price=args.price, monthly_rent=args.rent, holding_years=args.years))
    print(
        f"CA Rental T776: CapRate={res.year1_cap_rate_pct:.2f}%, CoC={res.year1_cash_on_cash_pct:+.2f}%, "
        f"NoCCAWealth=C${res.no_cca_net_wealth:,.0f}, CCARecapture=C${res.cca_recapture_tax_at_sale:,.0f}"
    )
    if args.lm_studio:
        memo = generate_rental_tax_memo(res, base_url=args.lm_studio_url, model=args.model)
        print(f"\n[{memo.source} | {memo.model}]\n{memo.memo}")
    if args.report:
        render_rental_report_html(res, args.report)
    return 0
