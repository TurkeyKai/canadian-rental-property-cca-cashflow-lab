"""Canadian Rental Property Cash Flow, CRA Form T776 & Class 1 CCA Recapture Lab."""

from .engine import (
    RentalPropertySpec,
    RentalSimulationResult,
    YearlyRentalRow,
    simulate_canadian_rental,
)
from .lm_studio import RentalTaxMemo, generate_rental_tax_memo
from .report import render_rental_report_html

__all__ = [
    "RentalPropertySpec",
    "YearlyRentalRow",
    "RentalSimulationResult",
    "simulate_canadian_rental",
    "RentalTaxMemo",
    "generate_rental_tax_memo",
    "render_rental_report_html",
]
