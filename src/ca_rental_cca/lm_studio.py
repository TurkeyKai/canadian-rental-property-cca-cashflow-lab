"""Zero-dependency local LM Studio Canadian Rental Property & Form T776 Tax Advisor."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass

from .engine import RentalSimulationResult


@dataclass(frozen=True)
class RentalTaxMemo:
    """Structured CRA Form T776 & CCA Recapture memo from local LM Studio or offline fallback."""

    source: str
    model: str
    memo: str


def _offline_fallback(res: RentalSimulationResult) -> str:
    cca_verdict = (
        "SKIP CCA (Avoid 100% Recapture Spike in a High-Income Sale Year)"
        if res.cca_net_advantage <= 500.0
        else "DEFER TAX VIA CCA (Reinvest Annual Tax Deferrals Carefully)"
    )
    return (
        f"Canadian Rental Property & CRA Form T776 Tax Memo (Deterministic Offline Fallback) — {cca_verdict}\n"
        f"- Year-1 Operating Metrics: Cap Rate={res.year1_cap_rate_pct:.2f}%, Pre-Tax Cash-on-Cash={res.year1_cash_on_cash_pct:+.2f}% "
        f"on C${res.initial_cash_invested:,.0f} initial cash.\n"
        f"- Class 1 (4%) CCA Analysis: Total CCA Claimed=C${res.total_cca_claimed:,.0f}, triggering C${res.cca_recapture_tax_at_sale:,.0f} "
        f"in 100%-included CRA recapture tax at sale (plus C${res.capital_gains_tax_at_sale:,.0f} capital gains tax).\n"
        f"- {res.spec.holding_years}Y Net Wealth: No-CCA=C${res.no_cca_net_wealth:,.0f} vs With-CCA=C${res.with_cca_net_wealth:,.0f} "
        f"(Net CCA delta=C${res.cca_net_advantage:+,.0f}).\n"
        f"- CRA Reminder: Only mortgage interest (never principal) is deductible on Form T776, and CCA cannot create a rental loss."
    )


def generate_rental_tax_memo(
    res: RentalSimulationResult,
    base_url: str = "http://localhost:1234/v1",
    model: str = "local-model",
    timeout: float = 15.0,
) -> RentalTaxMemo:
    """Query local LM Studio for a Canadian rental property & CCA recapture advisory memo."""
    url = base_url.rstrip("/") + "/chat/completions"
    prompt = (
        "You are a Canadian Real Estate CPA advising on CRA Form T776 rental tax & Class 1 (4%) CCA recapture. "
        "Provide 4 concise bullets:\n"
        f"Cap Rate={res.year1_cap_rate_pct:.2f}%, Cash-on-Cash={res.year1_cash_on_cash_pct:+.2f}%\n"
        f"Total CCA Claimed=C${res.total_cca_claimed:,.0f}, Recapture Tax at Sale=C${res.cca_recapture_tax_at_sale:,.0f}\n"
        f"Net Wealth (No CCA)=C${res.no_cca_net_wealth:,.0f} vs (With CCA)=C${res.with_cca_net_wealth:,.0f}"
    )
    payload = json.dumps(
        {
            "model": model,
            "messages": [
                {"role": "system", "content": "You are a Canadian CPA specializing in CRA Form T776 rental properties."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.2,
            "max_tokens": 350,
        }
    ).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        content = data["choices"][0]["message"]["content"].strip()
        return RentalTaxMemo(source="lm_studio", model=data.get("model", model), memo=content)
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError, OSError):
        return RentalTaxMemo(source="offline_fallback", model="deterministic-ca-cpa", memo=_offline_fallback(res))
