"""Warm editorial HTML + inline SVG report for Canadian Rental Property & CRA Form T776."""

from __future__ import annotations

from pathlib import Path

from .engine import RentalSimulationResult


def render_rental_report_html(res: RentalSimulationResult, output_path: str | Path) -> str:
    """Render standalone warm HTML/SVG rental cash-flow & CCA recapture dashboard."""
    w, h = 760, 260
    pad_l, pad_r, pad_t, pad_b = 70, 30, 36, 40
    cfs = [r.after_tax_cashflow for r in res.rows_with_cca]
    lo = min(0.0, min(cfs)) * 1.15
    hi = max(1_000.0, max(cfs)) * 1.15
    span = max(1_000.0, hi - lo)
    plot_w = w - pad_l - pad_r
    plot_h = h - pad_t - pad_b
    n = len(res.rows_with_cca)
    step = plot_w / max(1, n)
    bar_w = min(44.0, step * 0.6)

    def _y(v: float) -> float:
        return pad_t + plot_h * (1.0 - (v - lo) / span)

    y0 = _y(0.0)
    bars = []
    for i, r in enumerate(res.rows_with_cca):
        cx = pad_l + (i + 0.5) * step
        yv = _y(r.after_tax_cashflow)
        top = min(y0, yv)
        bh = max(2.0, abs(y0 - yv))
        fill = "#15803d" if r.after_tax_cashflow >= 0 else "#c2410c"
        bars.append(
            f'<rect x="{cx - bar_w/2:.1f}" y="{top:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="3" fill="{fill}"/>'
            f'<text x="{cx:.1f}" y="{h - 14}" text-anchor="middle" font-size="11" fill="#7c5a44">Y{r.year}</text>'
        )

    rows = "\n".join(
        f"<tr><td>Year {r.year}</td><td>C${r.gross_rent:,.0f}</td><td>C${r.mortgage_interest:,.0f}</td>"
        f"<td>C${r.cca_claimed:,.0f}</td><td>C${r.after_tax_cashflow:+,.0f}</td><td>C${r.ending_mortgage:,.0f}</td></tr>"
        for r in res.rows_with_cca
    )
    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Canadian Rental Property &amp; CRA Form T776 Report</title>
<style>
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#fffaf4;color:#3d2b1f;max-width:860px;margin:32px auto;padding:0 20px}}
.card{{background:#fffdf9;border:1px solid #efd8c2;border-radius:14px;padding:22px;margin-bottom:20px}}
h1{{color:#7c2d12;margin:0 0 6px}} .sub{{color:#7c5a44;font-size:14px}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:16px 0}}
.kpi{{background:#fff5ea;border:1px solid #f3d5b5;border-radius:10px;padding:12px}}
.kpi b{{display:block;font-size:19px;color:#9a3412}} .kpi span{{font-size:12px;color:#7c5a44}}
table{{width:100%;border-collapse:collapse;font-size:13px}} th,td{{padding:8px;border-bottom:1px solid #f1dfd0;text-align:right}}
th:first-child,td:first-child{{text-align:left}} th{{color:#7c2d12;background:#fff5ea}}
</style></head><body>
<div class="card">
<h1>Canadian Rental Property Cash Flow &amp; Class 1 CCA Lab</h1>
<div class="sub">Purchase: C${res.spec.purchase_price:,.0f} · Rent: C${res.spec.monthly_rent:,.0f}/mo · Marginal Tax: {res.spec.marginal_tax_rate:.2%} · Horizon: {res.spec.holding_years}Y</div>
<div class="kpis">
  <div class="kpi"><span>Year-1 Cap Rate</span><b>{res.year1_cap_rate_pct:.2f}%</b></div>
  <div class="kpi"><span>Year-1 Cash-on-Cash</span><b>{res.year1_cash_on_cash_pct:+.2f}%</b></div>
  <div class="kpi"><span>10Y Net Wealth</span><b>C${res.no_cca_net_wealth:,.0f}</b></div>
  <div class="kpi"><span>CCA Recapture Tax</span><b>C${res.cca_recapture_tax_at_sale:,.0f}</b></div>
</div>
<svg viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="Annual After-Tax Rental Cash Flow">
  <rect x="0" y="0" width="{w}" height="{h}" rx="10" fill="#fffaf3" stroke="#f0d9c2"/>
  <text x="{pad_l}" y="22" font-size="12" font-weight="700" fill="#7c2d12">Annual After-Tax Rental Cash Flow (CAD)</text>
  <line x1="{pad_l}" y1="{y0:.1f}" x2="{w - pad_r}" y2="{y0:.1f}" stroke="#7c5a44" stroke-dasharray="4,4"/>
  {''.join(bars)}
</svg>
</div>
<div class="card">
<table><thead><tr><th>Year</th><th>Eff. Rent</th><th>Deductible Interest</th><th>Class 1 CCA</th><th>After-Tax CF</th><th>Mortgage Bal</th></tr></thead>
<tbody>{rows}</tbody></table>
</div></body></html>"""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    return html
