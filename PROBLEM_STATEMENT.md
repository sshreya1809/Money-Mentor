# AI Money Mentor — ET AI Hackathon 2026

## Problem Statement (Problem 9)

95% of Indians don't have a financial plan. Financial advisors charge ₹25,000+ per year and serve only HNIs. Build an AI-powered personal finance mentor that turns confused savers into confident investors and makes financial planning as accessible as checking WhatsApp.

---

## Executive Summary

**AI Money Mentor** is a free, AI-powered personal finance assistant with two core features:

1. **Tax Wizard** — Input your salary structure, and the AI instantly identifies every deduction you're missing, compares old vs new tax regime with your exact numbers, and recommends tax-saving investments ranked by your risk profile.

2. **Money Health Score** — A 5-minute onboarding flow that produces a comprehensive financial wellness score (0–100) across 6 dimensions: emergency preparedness, insurance coverage, investment diversification, debt health, tax efficiency, and retirement readiness.

### Why This Matters

- 14 crore+ demat accounts in India, most users have zero financial guidance
- Professional financial advice starts at ₹25,000/year — out of reach for most
- Tax-saving season alone sees Indians leave ₹50,000+ on the table due to missed deductions
- This tool delivers 80% of a financial advisor's value at zero cost

### Impact Model

| Metric | Estimate |
|--------|----------|
| Target users | 14 crore demat holders + salaried taxpayers |
| Avg tax savings identified per user | ₹15,000–₹50,000/year |
| Advisor fee displaced per user | ₹25,000/year |
| If ET captures 1% of demat holders | 14 lakh users |
| Annual value delivered | ₹2,100–₹7,000 crore in tax savings |

---

## Architecture Overview

```
┌─────────────────────────────────────────────┐
│              Streamlit Frontend              │
│  ┌───────────────┐  ┌────────────────────┐  │
│  │  Tax Wizard   │  │ Money Health Score │  │
│  │  Input Form   │  │  Questionnaire     │  │
│  └──────┬────────┘  └────────┬───────────┘  │
└─────────┼────────────────────┼──────────────┘
          │                    │
          ▼                    ▼
┌─────────────────────────────────────────────┐
│            AI Engine (Python)                │
│  ┌───────────────┐  ┌────────────────────┐  │
│  │  Tax Engine   │  │  Health Score      │  │
│  │  (Rule-based) │  │  Calculator        │  │
│  └──────┬────────┘  └────────┬───────────┘  │
│         │                    │              │
│         ▼                    ▼              │
│  ┌──────────────────────────────────────┐   │
│  │   Gemini API (Free Tier)            │   │
│  │   - Personalized recommendations    │   │
│  │   - Plain-English explanations      │   │
│  │   - Investment suggestions          │   │
│  └──────────────────────────────────────┘   │
└─────────────────────────────────────────────┘
```

### Agent Roles

| Agent | Role |
|-------|------|
| Tax Computation Agent | Calculates tax under old & new regime using hardcoded FY 2025-26 slabs |
| Deduction Finder Agent | Identifies missed deductions (80C, 80D, 80E, HRA, NPS, etc.) |
| Health Score Agent | Scores user across 6 financial dimensions from questionnaire inputs |
| Advisor Agent (LLM) | Takes computed results and generates personalized, plain-English advice |

---

## Tech Stack

| Layer | Tool | Cost |
|-------|------|------|
| Frontend | Streamlit | Free |
| LLM | Google Gemini API (free tier — 1M tokens/day) | Free |
| Tax Logic | Python (hardcoded Indian tax rules FY 2025-26) | Free |
| Charts | Plotly (radar chart for health score) | Free |
| Hosting | Streamlit Community Cloud | Free |
| Repo | GitHub (public) | Free |

**Total cost: ₹0**

---

## Feature Breakdown

### Feature 1: Tax Wizard

**User Input:**
- Basic salary, HRA, special allowances
- City (metro / non-metro)
- Rent paid per month
- Existing investments (PPF, ELSS, LIC, NPS, health insurance)
- Home loan interest (if any)
- Education loan interest (if any)

**Output:**
1. Tax under Old Regime (with all deductions applied)
2. Tax under New Regime (FY 2025-26 slabs)
3. Side-by-side comparison with clear winner highlighted
4. List of missed deductions with exact ₹ amounts you can still claim
5. Recommended tax-saving investments (ranked by risk & liquidity)
6. Plain-English summary from AI explaining what to do

**Core Tax Rules (Hardcoded):**
- Old regime slabs: 0%, 5%, 20%, 30%
- New regime slabs (FY 2025-26): 0%, 5%, 10%, 15%, 20%, 25%, 30%
- Standard deduction: ₹75,000 (new) / ₹50,000 (old)
- Section 80C limit: ₹1.5 lakh
- Section 80D: ₹25,000 (self) + ₹25,000/₹50,000 (parents)
- Section 80CCD(1B): ₹50,000 (NPS)
- HRA exemption: min(actual HRA, rent − 10% basic, 50%/40% basic)
- Section 24(b): ₹2 lakh (home loan interest)

### Feature 2: Money Health Score

**Questionnaire (5 minutes):**
1. Monthly income & expenses
2. Emergency fund size
3. Insurance coverage (health, term, vehicle)
4. Investment portfolio (FD, MF, stocks, PPF, NPS, real estate)
5. Outstanding loans (home, car, personal, credit card)
6. Tax-saving investments done this year
7. Age and retirement target

**Output:**
1. Overall score: 0–100
2. Radar chart across 6 dimensions:
   - Emergency Preparedness (do you have 6 months expenses saved?)
   - Insurance Coverage (adequate term + health cover?)
   - Investment Diversification (not all eggs in one basket?)
   - Debt Health (EMIs < 40% of income? no high-interest debt?)
   - Tax Efficiency (maximizing deductions?)
   - Retirement Readiness (on track for target corpus?)
3. Top 3 action items (AI-generated, specific to your situation)
4. Comparison to peers in your age/income bracket

---

## Submission Checklist

- [ ] Public GitHub repo with clean commit history
- [ ] README with setup instructions (clone → pip install → add API key → streamlit run)
- [ ] ARCHITECTURE.md with agent diagram and data flow
- [ ] 3-minute pitch video showing full workflow
- [ ] Impact model with assumptions stated