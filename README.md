# Canadian Rental Property Cash Flow & CRA Class 1 CCA Lab

[![CI](https://github.com/TurkeyKai/canadian-rental-property-cca-cashflow-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/TurkeyKai/canadian-rental-property-cca-cashflow-lab/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-15803d.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)

> **CRA Form T776 Deductible Interest, Class 1 (4%) CCA Half-Year Rule, Recapture Tax Trap & Local LM Studio CPA Brief (English + 中文详解)**  
> Zero-dependency Canadian rental real estate cash-flow & tax simulator modeling **semi-annual mortgages**, **Cap Rate & Cash-on-Cash**, **CRA Form T776** (interest deductible, principal non-deductible), **Class 1 (4%) CCA depreciation** with Half-Year Rule, **100% CRA CCA recapture at sale**, warm SVG charts, and local **LM Studio** CPA memos.  
> 零第三方依赖加拿大出租房现金流与报税（CRA Form T776）模拟器：区分可抵税房贷利息与不可抵税本金，精准模拟 **Class 1（4%）房屋折旧（CCA）半年规则** 与 **售房 100% 折旧回补税（Recapture）陷阱**，并接入本地 LM Studio 加拿大税务顾问。

---

## Beginner-Friendly Step-by-Step Guide (EN + 中文详解)

1. **Step 1 — Separate Cash Flow from CRA Taxable Rental Income (区分现金流与 CRA 应税租金收入)**  
   Your monthly mortgage payment includes *both* interest and principal, but CRA Form T776 only lets you deduct the **interest** portion—meaning a cash-flow-negative condo can still owe income tax!
2. **Step 2 — Understand the Class 1 (4%) CCA Recapture Trap (`simulate_canadian_rental`) (理解 4% 房屋折旧回补陷阱)**  
   Claiming 4% CCA on the building defers tax today, but if the property appreciates, CRA recaptures **100% of all claimed CCA** as ordinary income in the year you sell.
3. **Step 3 — Run CLI, SVG Chart & Local LM Studio CPA Brief (生成报表与税务简报)**
   ```bash
   PYTHONPATH=src python3 -m ca_rental_cca --price 850000 --rent 3400 --lm-studio --report docs/sample_report.html
   PYTHONPATH=src python3 -m unittest discover -s tests -v
   ```
