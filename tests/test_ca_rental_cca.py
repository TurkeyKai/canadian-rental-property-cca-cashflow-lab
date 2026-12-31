"""Unit tests for Canadian Rental Property & CRA Form T776 CCA Lab."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from ca_rental_cca import (
    RentalPropertySpec,
    generate_rental_tax_memo,
    render_rental_report_html,
    simulate_canadian_rental,
)
from ca_rental_cca.cli import main as cli_main


class TestCARentalCCA(unittest.TestCase):
    def test_cca_never_creates_a_rental_loss(self) -> None:
        res = simulate_canadian_rental(RentalPropertySpec(monthly_rent=4_500.0))
        for r in res.rows_with_cca:
            if r.cca_claimed > 0:
                self.assertGreaterEqual(r.taxable_rental_income, -0.01)

    def test_year1_half_year_rule_caps_cca_at_2_percent_of_building(self) -> None:
        spec = RentalPropertySpec(purchase_price=500_000.0, building_share_pct=0.70, down_payment_pct=0.90, monthly_rent=5_000.0)
        res = simulate_canadian_rental(spec)
        # Building = 350,000 -> Year 1 max CCA = 2% = 7,000
        self.assertAlmostEqual(res.rows_with_cca[0].cca_claimed, 7_000.0, places=2)

    def test_recapture_tax_equals_claimed_cca_times_marginal_rate_when_appreciated(self) -> None:
        spec = RentalPropertySpec(purchase_price=600_000.0, down_payment_pct=0.80, monthly_rent=4_500.0, appreciation=0.04)
        res = simulate_canadian_rental(spec)
        self.assertGreater(res.total_cca_claimed, 0.0)
        self.assertAlmostEqual(res.cca_recapture_tax_at_sale, res.total_cca_claimed * spec.marginal_tax_rate, delta=2.0)

    def test_higher_rent_improves_cap_rate_and_wealth(self) -> None:
        r1 = simulate_canadian_rental(RentalPropertySpec(monthly_rent=3_000.0))
        r2 = simulate_canadian_rental(RentalPropertySpec(monthly_rent=4_000.0))
        self.assertGreater(r2.year1_cap_rate_pct, r1.year1_cap_rate_pct)
        self.assertGreater(r2.no_cca_net_wealth, r1.no_cca_net_wealth)

    def test_mortgage_balance_decreases_every_year(self) -> None:
        res = simulate_canadian_rental(RentalPropertySpec())
        bals = [r.ending_mortgage for r in res.rows_with_cca]
        self.assertEqual(bals, sorted(bals, reverse=True))

    def test_invalid_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            simulate_canadian_rental(RentalPropertySpec(purchase_price=-100.0))

    def test_lm_studio_live_mock_and_offline_fallback(self) -> None:
        res = simulate_canadian_rental(RentalPropertySpec())
        fake = MagicMock()
        fake.__enter__.return_value = fake
        fake.read.return_value = json.dumps(
            {"model": "qwen2.5-14b", "choices": [{"message": {"content": "Skip Class 1 CCA to avoid recapture."}}]}
        ).encode("utf-8")
        with patch("urllib.request.urlopen", return_value=fake):
            live = generate_rental_tax_memo(res)
        self.assertEqual(live.source, "lm_studio")
        self.assertIn("recapture", live.memo)
        with patch("urllib.request.urlopen", side_effect=OSError("offline")):
            off = generate_rental_tax_memo(res, base_url="http://127.0.0.1:9/v1")
        self.assertEqual(off.source, "offline_fallback")
        self.assertIn("Form T776", off.memo)

    def test_report_and_cli_with_lm_studio(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "rental.html"
            with patch("urllib.request.urlopen", side_effect=OSError("offline")):
                rc = cli_main(["--lm-studio", "--report", str(out)])
            self.assertEqual(rc, 0)
            html = out.read_text(encoding="utf-8")
            self.assertIn("<svg", html)
            self.assertIn("CCA", html)


if __name__ == "__main__":
    unittest.main()
