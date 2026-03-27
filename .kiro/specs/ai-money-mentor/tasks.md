# Implementation Plan: AI Money Mentor

## Overview

Incremental implementation of the AI Money Mentor Streamlit application. We build the pure computation engines first (testable without UI), then the AI advisor layer, then the Streamlit pages, and finally wire everything together. Python with pytest and Hypothesis for testing.

## Tasks

- [x] 1. Set up project structure and dependencies
  - [x] 1.1 Create directory structure (`engines/`, `agents/`, `models/`, `config/`, `pages/`, `tests/`) with `__init__.py` files
  - [x] 1.2 Create `requirements.txt` with dependencies: `streamlit`, `plotly`, `google-generativeai`, `pytest`, `hypothesis`
  - [x] 1.3 Create `config/tax_rules.py` with all FY 2025-26 tax constants (slabs, deduction limits, health score weights, peer benchmarks)
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 3.1, 6.4_

- [x] 2. Implement data models and validation
  - [x] 2.1 Create `models/schemas.py` with `TaxWizardInput`, `TaxResult`, `MissedDeduction`, `InvestmentRecommendation`, `HealthQuestionnaireInput`, `HealthScoreResult` dataclasses, each with a `validate()` method that returns a list of error messages
    - _Requirements: 1.2, 1.3, 1.4, 5.2, 5.3_
  - [x] 2.2 Write property test for input validation (Property 2)
    - **Property 2: Input validation correctness**
    - Generate random form inputs with random missing/invalid fields, verify error reporting matches exactly
    - **Validates: Requirements 1.2, 1.3, 1.4, 5.2, 5.3**

- [x] 3. Implement tax computation engine
  - [x] 3.1 Implement `engines/tax_computation.py` with `apply_slabs()`, `compute_old_regime_tax()`, `compute_new_regime_tax()`, `compute_hra_exemption()`, and `compare_regimes()`
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 3.3, 3.4_
  - [x] 3.2 Write property test for tax slab computation (Property 1)
    - **Property 1: Tax slab computation correctness**
    - Generate random non-negative incomes, verify computed tax matches incremental slab sum for both old and new regime
    - **Validates: Requirements 2.1, 2.2**
  - [x] 3.3 Write property test for HRA exemption (Property 4)
    - **Property 4: HRA exemption formula**
    - Generate random salary/rent/HRA/city combinations, verify result equals `max(0, min(hra, rent - 0.10*basic, factor*basic))`
    - **Validates: Requirements 3.3, 3.4**

- [x] 4. Implement deduction finder engine
  - [x] 4.1 Implement `engines/deduction_finder.py` with `find_missed_deductions()` and `compute_total_deductions()`
    - _Requirements: 3.1, 3.2_
  - [x] 4.2 Write property test for missed deduction identification (Property 3)
    - **Property 3: Missed deduction identification**
    - Generate random investment profiles and section limits, verify missed_amount = limit - claimed for all under-claimed sections
    - **Validates: Requirements 3.1, 3.2**

- [x] 5. Checkpoint - Core tax engines
  - Ensure all tests pass, ask the user if questions arise.

- [x] 6. Implement health score engine
  - [x] 6.1 Implement `engines/health_score.py` with all six dimension scoring functions (`compute_emergency_score`, `compute_insurance_score`, `compute_diversification_score`, `compute_debt_score`, `compute_tax_efficiency_score`, `compute_retirement_score`) and `compute_overall_score()`
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5_
  - [x] 6.2 Write property test for health score bounds (Property 5)
    - **Property 5: Health score bounds invariant**
    - Generate random questionnaire inputs, verify all 6 dimension scores and overall score are in [0, 100]
    - **Validates: Requirements 6.1, 6.2, 6.3, 6.5**
  - [x] 6.3 Write property test for weighted score computation (Property 6)
    - **Property 6: Weighted score computation**
    - Generate random dimension scores and weights summing to 1.0, verify overall score equals weighted sum
    - **Validates: Requirements 6.4**

- [x] 7. Implement advisor agent
  - [x] 7.1 Implement `agents/advisor.py` with `generate_tax_advice()`, `generate_health_actions()`, `generate_investment_recommendations()`, Gemini API integration, and rule-based fallback logic
    - _Requirements: 4.1, 4.2, 4.3, 7.2, 7.3, 8.1, 8.2, 8.3_
  - [x] 7.2 Write property test for action items count and priority (Property 7)
    - **Property 7: Action items count and priority**
    - Generate random dimension scores, verify fallback returns exactly 3 items targeting the lowest-scoring dimensions
    - **Validates: Requirements 7.2, 7.3**
  - [x] 7.3 Write property test for API fallback (Property 8)
    - **Property 8: API fallback on failure**
    - Generate random inputs with mocked API failures, verify fallback returns non-empty advice
    - **Validates: Requirements 8.2**
  - [x] 7.4 Write property test for API payload privacy (Property 9)
    - **Property 9: API payload privacy**
    - Generate random inputs, inspect constructed prompt for absence of raw personal financial data
    - **Validates: Requirements 8.3**
  - [x] 7.5 Write property test for recommendation structure (Property 10)
    - **Property 10: Recommendation structure completeness**
    - Generate random missed deductions, verify each recommendation has name, section, max_deductible, lock_in_period, expected_return_range
    - **Validates: Requirements 4.2**

- [x] 8. Checkpoint - All engines and agents
  - Ensure all tests pass, ask the user if questions arise.

- [x] 9. Implement Streamlit pages
  - [x] 9.1 Create `app.py` with landing page, navigation sidebar, and session state initialization
    - _Requirements: 9.1, 9.2, 9.3_
  - [x] 9.2 Create `pages/tax_wizard.py` with input form, validation display, regime comparison table, missed deductions list, investment recommendations, and AI summary
    - _Requirements: 1.1, 2.5, 3.1, 3.2, 4.1, 4.2, 4.3_
  - [x] 9.3 Create `pages/health_score.py` with questionnaire form, validation display, overall score, Plotly radar chart, top 3 action items, and peer comparison
    - _Requirements: 5.1, 7.1, 7.2, 7.4_

- [x] 10. Wire everything together and create README
  - [x] 10.1 Wire Tax Wizard page to tax computation engine, deduction finder, and advisor agent
    - _Requirements: 1.2, 2.1, 2.2, 3.1, 4.1_
  - [x] 10.2 Wire Health Score page to health score engine and advisor agent
    - _Requirements: 5.2, 6.1, 7.2_
  - [x] 10.3 Create `README.md` with setup instructions (clone → pip install → add API key → streamlit run)

- [x] 11. Final checkpoint - Full application
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation
- Property tests validate universal correctness properties using Hypothesis
- Unit tests validate specific examples and edge cases
- All computation engines are pure functions, testable independently of Streamlit
