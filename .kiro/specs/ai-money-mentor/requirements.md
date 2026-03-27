# Requirements Document

## Introduction

AI Money Mentor is a free, AI-powered personal finance assistant targeting the Indian market. It addresses the gap where 95% of Indians lack a financial plan and professional advice costs ₹25,000+/year. The application provides two core features: a Tax Wizard that optimizes tax planning under Indian tax law (FY 2025-26), and a Money Health Score that evaluates financial wellness across six dimensions. Built with Streamlit, Python, and Google Gemini API (free tier), the entire solution operates at zero cost.

## Glossary

- **Tax_Wizard**: The module that computes tax liability under old and new Indian tax regimes, identifies missed deductions, and recommends tax-saving investments.
- **Health_Score_Calculator**: The module that evaluates a user's financial wellness across six dimensions and produces a score from 0 to 100.
- **Tax_Computation_Agent**: The rule-based engine that calculates tax under old and new regimes using hardcoded FY 2025-26 slabs.
- **Deduction_Finder_Agent**: The engine that identifies tax deductions the user has not yet claimed.
- **Health_Score_Agent**: The engine that scores the user across six financial dimensions based on questionnaire inputs.
- **Advisor_Agent**: The LLM-powered agent (Gemini API) that generates personalized, plain-English financial advice from computed results.
- **Old_Regime**: The Indian income tax regime with slabs at 0%, 5%, 20%, 30% and full deduction eligibility.
- **New_Regime**: The FY 2025-26 Indian income tax regime with slabs at 0%, 5%, 10%, 15%, 20%, 25%, 30% and limited deductions.
- **Radar_Chart**: A Plotly-rendered chart displaying the user's scores across six financial dimensions.
- **HRA_Exemption**: House Rent Allowance exemption calculated as the minimum of actual HRA received, rent paid minus 10% of basic salary, and 50%/40% of basic salary for metro/non-metro cities.
- **Financial_Dimension**: One of six scoring categories: Emergency Preparedness, Insurance Coverage, Investment Diversification, Debt Health, Tax Efficiency, Retirement Readiness.

## Requirements

### Requirement 1: Tax Wizard Input Collection

**User Story:** As a salaried Indian taxpayer, I want to input my salary structure and financial details, so that the system can compute my tax liability accurately.

#### Acceptance Criteria

1. WHEN the user navigates to the Tax Wizard page, THE Tax_Wizard SHALL display an input form requesting basic salary, HRA, special allowances, city type (metro or non-metro), rent paid per month, existing investments (PPF, ELSS, LIC, NPS, health insurance premiums), home loan interest, and education loan interest.
2. WHEN the user submits the Tax Wizard form with all required fields populated, THE Tax_Wizard SHALL accept the input and proceed to tax computation.
3. WHEN the user submits the Tax Wizard form with missing required fields, THE Tax_Wizard SHALL display specific validation messages indicating which fields are missing.
4. WHEN the user enters a negative value for any monetary field, THE Tax_Wizard SHALL reject the input and display a validation error for that field.

### Requirement 2: Tax Computation Under Both Regimes

**User Story:** As a salaried Indian taxpayer, I want to see my tax calculated under both old and new regimes, so that I can choose the regime that saves me the most money.

#### Acceptance Criteria

1. WHEN valid salary inputs are provided, THE Tax_Computation_Agent SHALL calculate tax under the Old_Regime using slabs: 0% up to ₹2.5 lakh, 5% from ₹2.5 lakh to ₹5 lakh, 20% from ₹5 lakh to ₹10 lakh, and 30% above ₹10 lakh.
2. WHEN valid salary inputs are provided, THE Tax_Computation_Agent SHALL calculate tax under the New_Regime using FY 2025-26 slabs: 0% up to ₹4 lakh, 5% from ₹4 lakh to ₹8 lakh, 10% from ₹8 lakh to ₹12 lakh, 15% from ₹12 lakh to ₹16 lakh, 20% from ₹16 lakh to ₹20 lakh, 25% from ₹20 lakh to ₹24 lakh, and 30% above ₹24 lakh.
3. WHEN computing tax under the Old_Regime, THE Tax_Computation_Agent SHALL apply a standard deduction of ₹50,000.
4. WHEN computing tax under the New_Regime, THE Tax_Computation_Agent SHALL apply a standard deduction of ₹75,000.
5. WHEN both regime taxes are computed, THE Tax_Wizard SHALL display a side-by-side comparison highlighting the regime with lower tax liability.

### Requirement 3: Deduction Identification and HRA Exemption

**User Story:** As a salaried Indian taxpayer, I want the system to identify all deductions I am eligible for, so that I can minimize my tax liability under the old regime.

#### Acceptance Criteria

1. WHEN the user has provided investment and expense details, THE Deduction_Finder_Agent SHALL identify all applicable deductions under Section 80C (limit ₹1.5 lakh), Section 80D (₹25,000 self, ₹25,000 or ₹50,000 parents), Section 80CCD(1B) (₹50,000 NPS), Section 80E (education loan interest), and Section 24(b) (₹2 lakh home loan interest).
2. WHEN the user's claimed deductions under any section are below the section limit, THE Deduction_Finder_Agent SHALL report the unclaimed amount as a missed deduction with the exact rupee value remaining.
3. WHEN the user provides rent paid, basic salary, HRA received, and city type, THE Tax_Computation_Agent SHALL compute HRA exemption as the minimum of: actual HRA received, rent paid minus 10% of basic salary, and 50% of basic salary for metro cities or 40% of basic salary for non-metro cities.
4. IF the computed HRA exemption is negative, THEN THE Tax_Computation_Agent SHALL set the HRA exemption to zero.

### Requirement 4: Tax-Saving Investment Recommendations

**User Story:** As a salaried Indian taxpayer, I want personalized tax-saving investment recommendations, so that I can make informed decisions to reduce my tax burden.

#### Acceptance Criteria

1. WHEN missed deductions are identified, THE Advisor_Agent SHALL recommend specific tax-saving investments to fill the gaps, ranked by the user's risk profile and liquidity needs.
2. WHEN generating recommendations, THE Advisor_Agent SHALL include the investment name, applicable tax section, maximum deductible amount, lock-in period, and expected return range for each recommendation.
3. WHEN all computations and recommendations are ready, THE Advisor_Agent SHALL generate a plain-English summary explaining the tax situation, the recommended regime, and the specific actions the user should take.

### Requirement 5: Money Health Score Questionnaire

**User Story:** As an Indian individual, I want to answer a short questionnaire about my finances, so that I can receive a comprehensive financial wellness assessment.

#### Acceptance Criteria

1. WHEN the user navigates to the Money Health Score page, THE Health_Score_Calculator SHALL display a questionnaire collecting: monthly income and expenses, emergency fund size, insurance coverage (health, term, vehicle), investment portfolio (FD, MF, stocks, PPF, NPS, real estate), outstanding loans (home, car, personal, credit card), tax-saving investments done this year, and age with retirement target.
2. WHEN the user submits the questionnaire with all required fields populated, THE Health_Score_Calculator SHALL accept the input and proceed to score calculation.
3. WHEN the user submits the questionnaire with missing required fields, THE Health_Score_Calculator SHALL display specific validation messages indicating which fields are missing.
4. THE Health_Score_Calculator SHALL complete the questionnaire flow within a target of 5 minutes for an average user.

### Requirement 6: Financial Health Score Calculation

**User Story:** As an Indian individual, I want a numerical score reflecting my financial health, so that I can understand where I stand and what to improve.

#### Acceptance Criteria

1. WHEN valid questionnaire inputs are provided, THE Health_Score_Agent SHALL compute an overall financial health score between 0 and 100.
2. WHEN computing the health score, THE Health_Score_Agent SHALL evaluate six Financial_Dimensions: Emergency Preparedness (whether the user has at least 6 months of expenses saved), Insurance Coverage (adequate term and health cover), Investment Diversification (portfolio spread across asset classes), Debt Health (EMIs below 40% of income, absence of high-interest debt), Tax Efficiency (deduction utilization), and Retirement Readiness (on track for target corpus).
3. WHEN individual dimension scores are computed, THE Health_Score_Agent SHALL produce each dimension score as a value between 0 and 100.
4. WHEN the overall score is computed, THE Health_Score_Agent SHALL derive it as a weighted combination of the six dimension scores.
5. THE Health_Score_Agent SHALL ensure the overall score is always between 0 and 100 inclusive.

### Requirement 7: Health Score Visualization and Insights

**User Story:** As an Indian individual, I want to see my financial health visualized and receive actionable advice, so that I can take concrete steps to improve my finances.

#### Acceptance Criteria

1. WHEN dimension scores are computed, THE Health_Score_Calculator SHALL display a Radar_Chart using Plotly showing the user's scores across all six Financial_Dimensions.
2. WHEN the health score is computed, THE Advisor_Agent SHALL generate the top 3 personalized action items specific to the user's financial situation.
3. WHEN generating action items, THE Advisor_Agent SHALL prioritize dimensions with the lowest scores.
4. WHEN the health score is computed, THE Health_Score_Calculator SHALL display a peer comparison showing how the user's score compares to others in the same age and income bracket.

### Requirement 8: AI-Powered Personalized Advice

**User Story:** As a user of AI Money Mentor, I want all advice delivered in simple, plain English, so that I can understand financial concepts without jargon.

#### Acceptance Criteria

1. WHEN generating any advice or explanation, THE Advisor_Agent SHALL use the Google Gemini API (free tier) to produce plain-English text.
2. WHEN the Gemini API call fails or times out, THE Advisor_Agent SHALL display a user-friendly error message and provide fallback advice based on rule-based logic.
3. WHEN sending data to the Gemini API, THE Advisor_Agent SHALL send only computed results and aggregated financial metrics, not raw personal financial details.

### Requirement 9: Application Structure and Navigation

**User Story:** As a user, I want a clean and intuitive interface to navigate between Tax Wizard and Money Health Score, so that I can use either feature independently.

#### Acceptance Criteria

1. THE Streamlit application SHALL provide a navigation mechanism allowing the user to switch between the Tax Wizard and Money Health Score features.
2. WHEN the application loads, THE Streamlit application SHALL display a landing page that briefly explains both features and guides the user to select one.
3. WHEN the user switches between features, THE Streamlit application SHALL preserve any previously entered data within the current session.
