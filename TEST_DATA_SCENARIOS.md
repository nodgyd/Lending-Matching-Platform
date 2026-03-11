# Test Data – All Scenarios

Use these in **New Application** to test matching. After submitting, open the application and click **Run Lender Match**. Compare results to the expected outcome to catch bugs.

---

## Lender criteria (quick reference)

| Lender | FICO min | Revenue min | Years in biz | Loan range | Other |
|--------|----------|-------------|--------------|------------|--------|
| Stearns Bank | 650 (Tier1) / 600 (Tier2) | — | 2 | $10k–$25k (T2) / $25k–$500k (T1) | No bankruptcy/tax lien/judgment |
| Apex Commercial | 620 | $100k | 1 | $5k–$250k | PayNet ≥ 50 (or N/A) |
| Advantage+ | 680 | — | 3 | $10k–$75k | Industry ≠ trucking/transportation |
| Citizens Bank | 700 (Premier) / 660 (Standard) | $500k / $250k | 3 | $100k–$1M / $25k–$100k | No credit flags |
| Falcon | 640 | — | — | $10k–$500k, term 12–84 mo | State ≠ NV, SD |

---

## Scenario 1: Strong application (should match most or all)

**Purpose:** Baseline – strong profile, expect multiple matches including best tiers.

| Field | Value |
|-------|--------|
| **Borrower** | |
| Business Name | Acme Construction LLC |
| Industry | construction |
| State | CA |
| Years in Business | 5 |
| Annual Revenue ($) | 750000 |
| **Guarantor** | |
| FICO Score | 720 |
| Bankruptcy | No |
| Tax Lien | No |
| Judgment | No |
| **Business Credit** | |
| PayNet Score | 65 |
| Trade Lines Count | 12 |
| **Loan Request** | |
| Requested Amount ($) | 75000 |
| Term (months) | 36 |
| Equipment Type | construction |
| Equipment Age (years) | 2 |
| Equipment Value ($) | 90000 |

**Expected:** Eligible for Stearns (Tier 1), Apex, Advantage+, Citizens (Standard), Falcon. Rejection reasons: none for these.

---

## Scenario 2: Low FICO (should fail several lenders)

**Purpose:** FICO below some minimums; others still pass.

| Field | Value |
|-------|--------|
| Business Name | Low Score Co |
| Industry | manufacturing |
| State | TX |
| Years in Business | 4 |
| Annual Revenue ($) | 400000 |
| FICO Score | **610** |
| Bankruptcy | No |
| Tax Lien | No |
| Judgment | No |
| PayNet Score | 55 |
| Trade Lines Count | 8 |
| Requested Amount ($) | 50000 |
| Term (months) | 48 |
| Equipment Type | manufacturing |
| Equipment Age (years) | 3 |

**Expected:**
- **Stearns:** Fail – FICO 610 < 650 (Tier1) and may only get Tier2 (600); if Tier2, check loan amount vs 10k–25k (50k fails Tier2 max).
- **Apex:** Fail – FICO 610 < 620.
- **Advantage+:** Fail – FICO 610 < 680.
- **Citizens:** Fail – FICO 610 < 660.
- **Falcon:** Fail – FICO 610 < 640.

So **all 5 should be ineligible** with FICO-related rejection reasons.

---

## Scenario 3: Excluded industry (trucking – fail Advantage+ only)

**Purpose:** Only Advantage+ excludes trucking/transportation.

| Field | Value |
|-------|--------|
| Business Name | Big Rig Trucking Inc |
| Industry | **transportation** |
| State | OH |
| Years in Business | 5 |
| Annual Revenue ($) | 600000 |
| FICO Score | 700 |
| Bankruptcy | No |
| Tax Lien | No |
| Judgment | No |
| PayNet Score | 60 |
| Trade Lines Count | 15 |
| Requested Amount ($) | 50000 |
| Term (months) | 36 |
| Equipment Type | transportation |

**Expected:**
- **Advantage+:** Fail – industry excluded (trucking/transportation).
- Others can pass (check Stearns, Apex, Citizens, Falcon for eligibility).

---

## Scenario 4: Excluded state (NV – fail Falcon only)

**Purpose:** Falcon excludes NV and SD.

| Field | Value |
|-------|--------|
| Business Name | Nevada Builder LLC |
| Industry | construction |
| State | **NV** |
| Years in Business | 4 |
| Annual Revenue ($) | 500000 |
| FICO Score | 680 |
| Bankruptcy | No |
| Tax Lien | No |
| Judgment | No |
| PayNet Score | 58 |
| Trade Lines Count | 10 |
| Requested Amount ($) | 100000 |
| Term (months) | 48 |
| Equipment Type | construction |

**Expected:**
- **Falcon:** Fail – state NV excluded.
- Others can pass (subject to their FICO/revenue/amount/term rules).

---

## Scenario 5: Loan amount too high (fail Apex, Advantage+, Falcon)

**Purpose:** Request above at least one lender’s max.

| Field | Value |
|-------|--------|
| Business Name | Large Deal Corp |
| Industry | technology |
| State | CA |
| Years in Business | 6 |
| Annual Revenue ($) | 2000000 |
| FICO Score | 730 |
| Bankruptcy | No |
| Tax Lien | No |
| Judgment | No |
| PayNet Score | 70 |
| Trade Lines Count | 20 |
| Requested Amount ($) | **600000** |
| Term (months) | 60 |
| Equipment Type | technology |

**Expected:**
- **Apex:** Fail – 600k > 250k max.
- **Advantage+:** Fail – 600k > 75k max.
- **Falcon:** Fail – 600k > 500k max.
- **Stearns:** Pass (Tier1 up to 500k – 600k may fail; check: 600k > 500k so Stearns should fail).
- **Citizens:** Pass (Premier 100k–1M).

So expect failures for Apex, Advantage+, Falcon, and Stearns (amount). Only Citizens Premier should be eligible for 600k.

---

## Scenario 6: Loan amount too low (fail lenders with higher minimums)

**Purpose:** Request below some minimums.

| Field | Value |
|-------|--------|
| Business Name | Small Start Inc |
| Industry | retail |
| State | FL |
| Years in Business | 2 |
| Annual Revenue ($) | 150000 |
| FICO Score | 660 |
| Bankruptcy | No |
| Tax Lien | No |
| Judgment | No |
| PayNet Score | 52 |
| Trade Lines Count | 5 |
| Requested Amount ($) | **8000** |
| Term (months) | 24 |
| Equipment Type | office |

**Expected:**
- **Stearns Tier2:** 10k–25k → 8k fails (below 10k). Tier1: 25k+ → 8k fails.
- **Citizens:** Standard 25k–100k, Premier 100k+ → 8k fails both.
- **Apex:** 5k–250k → 8k OK.
- **Advantage+:** 10k–75k → 8k fails (below 10k).
- **Falcon:** 10k–500k → 8k fails (below 10k).

So only **Apex** should be eligible (and only if other criteria pass).

---

## Scenario 7: Time in business too short (fail Stearns, Advantage+, Citizens)

**Purpose:** 1 year in business fails 2- and 3-year requirements.

| Field | Value |
|-------|--------|
| Business Name | New Biz LLC |
| Industry | construction |
| State | TX |
| Years in Business | **1** |
| Annual Revenue ($) | 300000 |
| FICO Score | 690 |
| Bankruptcy | No |
| Tax Lien | No |
| Judgment | No |
| PayNet Score | 50 |
| Trade Lines Count | 6 |
| Requested Amount ($) | 50000 |
| Term (months) | 36 |
| Equipment Type | construction |

**Expected:**
- **Stearns:** Fail – 1 < 2 years.
- **Advantage+:** Fail – 1 < 3 years.
- **Citizens:** Fail – 1 < 3 years.
- **Apex:** Pass (1 year OK).
- **Falcon:** Pass (no min years).

---

## Scenario 8: Revenue too low (fail Apex, Citizens)

**Purpose:** Below revenue minimums.

| Field | Value |
|-------|--------|
| Business Name | Small Revenue Co |
| Industry | agriculture |
| State | IA |
| Years in Business | 4 |
| Annual Revenue ($) | **80000** |
| FICO Score | 680 |
| Bankruptcy | No |
| Tax Lien | No |
| Judgment | No |
| PayNet Score | 55 |
| Trade Lines Count | 8 |
| Requested Amount ($) | 30000 |
| Term (months) | 36 |
| Equipment Type | agriculture |

**Expected:**
- **Apex:** Fail – 80k < 100k revenue.
- **Citizens:** Fail – 80k < 250k (Standard) and 500k (Premier).
- Stearns, Advantage+, Falcon have no revenue min – check they pass other criteria.

---

## Scenario 9: Credit flags – bankruptcy (fail Stearns, Citizens)

**Purpose:** Bankruptcy disqualifies where not allowed.

| Field | Value |
|-------|--------|
| Business Name | Rebuild After BK Inc |
| Industry | manufacturing |
| State | IL |
| Years in Business | 4 |
| Annual Revenue ($) | 400000 |
| FICO Score | 665 |
| **Bankruptcy** | **Yes** |
| Tax Lien | No |
| Judgment | No |
| PayNet Score | 58 |
| Trade Lines Count | 10 |
| Requested Amount ($) | 60000 |
| Term (months) | 48 |
| Equipment Type | manufacturing |

**Expected:**
- **Stearns:** Fail – bankruptcy not allowed.
- **Citizens:** Fail – bankruptcy not allowed.
- **Apex, Advantage+, Falcon:** No credit-flag criteria in seed – may pass (verify in your build).

---

## Scenario 10: Low PayNet (fail Apex)

**Purpose:** Apex requires PayNet ≥ 50 (or N/A).

| Field | Value |
|-------|--------|
| Business Name | Thin File Business |
| Industry | technology |
| State | WA |
| Years in Business | 3 |
| Annual Revenue ($) | 200000 |
| FICO Score | 670 |
| Bankruptcy | No |
| Tax Lien | No |
| Judgment | No |
| PayNet Score | **40** |
| Trade Lines Count | 3 |
| Requested Amount ($) | 25000 |
| Term (months) | 36 |
| Equipment Type | technology |

**Expected:**
- **Apex:** Fail – PayNet 40 < 50.
- Others: no PayNet minimum or allow null – should pass if other criteria met.

---

## Scenario 11: No match (everything wrong)

**Purpose:** Should be ineligible for all lenders.

| Field | Value |
|-------|--------|
| Business Name | Worst Case Test |
| Industry | transportation |
| State | **SD** |
| Years in Business | **0** |
| Annual Revenue ($) | **50000** |
| FICO Score | **580** |
| **Bankruptcy** | **Yes** |
| Tax Lien | Yes |
| Judgment | Yes |
| PayNet Score | 30 |
| Trade Lines Count | 0 |
| Requested Amount ($) | 1000000 |
| Term (months) | 96 |
| Equipment Type | transportation |

**Expected:** All 5 lenders ineligible (low FICO, credit flags, excluded state/industry, revenue, amount, term, etc.).

---

## Scenario 12: Edge – exactly at limits (no bug: borderline pass)

**Purpose:** Values right at minimums/maximums to test boundaries.

| Field | Value |
|-------|--------|
| Business Name | Edge Case LLC |
| Industry | construction |
| State | CA |
| Years in Business | 3 |
| Annual Revenue ($) | 250000 |
| FICO Score | 640 |
| Bankruptcy | No |
| Tax Lien | No |
| Judgment | No |
| PayNet Score | 50 |
| Trade Lines Count | 8 |
| Requested Amount ($) | 10000 |
| Term (months) | 12 |
| Equipment Type | construction |

**Expected:**
- **Falcon:** FICO 640 (at min), loan 10k (at min), term 12 (at min) → should pass.
- **Stearns:** Tier2 FICO 600, 10k–25k, 2 yrs → 10k and 3 yrs and FICO 640 pass; Tier2 eligible.
- **Apex:** FICO 620, revenue 100k, 10k in range, 1 yr → 3 yrs and 250k revenue pass.
- **Advantage+:** FICO 680 → 640 fails.
- **Citizens:** Revenue 250k (Standard), FICO 660 → 640 fails for Standard.

Use this set to confirm fit scores and messages look correct and no lender is missing or wrongly eligible.

---

## How to use

1. Open **http://localhost:3000** (or 5173 if running frontend locally).
2. For each scenario, click **New Application** and fill the form with the values in the table (use the exact numbers and checkboxes).
3. Submit, then open the new application and click **Run Lender Match**.
4. Compare **Eligible / Not eligible** and **rejection reasons** to the “Expected” section for that scenario.
5. If any lender is eligible when it should fail (or the other way around), or if the rejection message is wrong or missing, note it as a bug.

You can also call the API directly (e.g. from **http://localhost:8000/docs**) with the same payloads to test without the UI.
