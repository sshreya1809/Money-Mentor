# Design Document: AI Money Mentor

## Overview

AI Money Mentor is a Streamlit-based personal finance assistant for the Indian market. It consists of two independent features — Tax Wizard and Money Health Score — backed by rule-based computation engines and an LLM-powered advisor (Google Gemini API free tier). The application runs entirely in Python with zero infrastructure cost.

The system follows a layered architecture:
1. **Presentation Layer** — Streamlit pages for input collection and result display
2. **Engine Layer** — Pure Python modules for tax computation, deduction finding, and health score calculation
3. **AI Layer** — Gemini API integration for generating personalized advice with rule-based fallback

Key design decisions:
- Tax rules are hardcoded as Python constants for FY 2025-26 (no database needed)
- All computation engines are pure functions with no side effects, making them independently testable
- The Advisor Agent wraps Gemini API calls with fallback logic, keeping AI optional rather than critical
- Session state management via Streamlit's `st.session_state` for data persistence across page switches

## Architecture

```mermaid
graph TB
    subgraph Presentation["Presentation Layer (Streamlit)"]
        Landing[Landing Page]
        TaxPage[Tax Wizard Page]
        HealthPage[Health Score Page]
    end

    subgraph Engine["Engine Layer (Pure Python)"]
        TaxComp[Tax Computation Agent]
        DedFinder[Deduction Finder Agent]
        HealthCalc[Health Score Agent]
    end

    subgraph AI["AI Layer"]
        Advisor[Advisor Agent]
        Gemini[Google Gemini API]
        Fallback[Rule-Based Fallback]
    end

    Landing --> TaxPage
    Landing --> HealthPage
    TaxPage --> TaxComp
    TaxPage --> DedFinder
    TaxComp --> Advisor
    DedFinder --> Advisor
    HealthPage --> HealthCalc
    HealthCalc --> Advisor
    Advisor --> Gemini
    Advisor --> Fallback
```

### Data Flow — Tax Wizard

```mermaid
sequenceDiagram
    participant U as User
    participant TW as Tax Wizard Page
    participant TC as Tax Computation Agent
    participant DF as Deduction Finder Agent
    participant AA as Advisor Agent
    participant G as Gemini API

    U->>TW: Enter salary & financial details
    TW->>TW: Validate inputs
    TW->>TC: Pass validated inputs
    TC->>TC: Compute Old Regime tax
    TC->>TC: Compute New Regime tax
    TC->>TC: Compute HRA exemption
    TW->>DF: Pass investments & limits
    DF->>DF: Identify missed deductions
    TW->>AA: Send computed results + missed deductions
    AA->>G: Request personalized advice
    G-->>AA: Return advice text
    AA-->>TW: Return recommendations + summary
    TW->>U: Display comparison, deductions, recommendations
```

### Data Flow — Money Health Score

```mermaid
sequenceDiagram
    participant U as User
    participant HP as Health Score Page
    participant HS as Health Score Agent
    participant AA as Advisor Agent
    participant G as Gemini API

    U->>HP: Complete questionnaire
    HP->>HP: Validate inputs
    HP->>HS: Pass validated inputs
    HS->>HS: Compute 6 dimension scores
    HS->>HS: Compute overall score (weighted)
    HP->>AA: Send scores + user profile
    AA->>G: Request action items
    G-->>AA: Return top 3 actions
    AA-->>HP: Return action items
    HP->>U: Display score, radar chart, actions, peer comparison
```

## Components and Interfaces

### Project Structure

```
ai-money-mentor/
├── app.py                      # Streamlit entry point, navigation
├── pages/
│   ├── tax_wizard.py           # Tax Wizard UI page
│   └── health_score.py         # Money Health Score UI page
├── engines/
│   ├── __init__.py
│   ├── tax_computation.py      # Tax slab calculations, HRA exemption
│   ├── deduction_finder.py     # Missed deduction identification
│   └── health_score.py         # 6-dimension scoring engine
├── agents/
│   ├── __init__.py
│   └── advisor.py              # Gemini API integration + fallback
├── models/
│   ├── __init__.py
│   └── schemas.py              # Dataclasses for all input/output models
├── config/
│   ├── __init__.py
│   └── tax_rules.py            # FY 2025-26 tax constants
├── tests/
│   ├── __init__.py
│   ├── test_tax_computation.py
│   ├── test_deduction_finder.py
│   ├── test_health_score.py
│   └── test_advisor.py
├── requirements.txt
└── README.md
```

### Component Interfaces

#### `engines/tax_computation.py`

```python
def compute_old_regime_tax(gross_income: float, deductions: float, standard_deduction: float = 50_000) -> float:
    """Compute tax under old regime after applying deductions and standard deduction."""

def compute_new_regime_tax(gross_income: float, standard_deduction: float = 75_000) -> float:
    """Compute tax under new regime (FY 2025-26) after standard deduction."""

def compute_hra_exemption(basic_salary: float, hra_received: float, rent_paid_annual: float, is_metro: bool) -> float:
    """Compute HRA exemption as min(actual HRA, rent - 10% basic, 50%/40% basic). Returns 0 if negative."""

def compare_regimes(old_tax: float, new_tax: float) -> dict:
    """Return comparison dict with both amounts and the recommended regime."""
```

#### `engines/deduction_finder.py`

```python
def find_missed_deductions(investments: dict, section_limits: dict) -> list[dict]:
    """Identify sections where claimed amount < limit. Returns list of {section, claimed, limit, missed}."""

def compute_total_deductions(investments: dict, hra_exemption: float) -> float:
    """Sum all applicable deductions for old regime taxable income calculation."""
```

#### `engines/health_score.py`

```python
def compute_emergency_score(emergency_fund: float, monthly_expenses: float) -> float:
    """Score 0-100 based on months of expenses covered by emergency fund (target: 6 months)."""

def compute_insurance_score(health_cover: float, term_cover: float, annual_income: float) -> float:
    """Score 0-100 based on adequacy of health and term insurance."""

def compute_diversification_score(portfolio: dict) -> float:
    """Score 0-100 based on spread across asset classes."""

def compute_debt_score(total_emi: float, monthly_income: float, has_high_interest_debt: bool) -> float:
    """Score 0-100 based on EMI-to-income ratio and absence of high-interest debt."""

def compute_tax_efficiency_score(deductions_claimed: float, max_possible_deductions: float) -> float:
    """Score 0-100 based on percentage of available deductions utilized."""

def compute_retirement_score(current_corpus: float, target_corpus: float, age: int, retirement_age: int, monthly_savings: float) -> float:
    """Score 0-100 based on projected corpus vs target at retirement."""

def compute_overall_score(dimension_scores: dict[str, float], weights: dict[str, float] | None = None) -> float:
    """Weighted average of dimension scores, clamped to [0, 100]."""
```

#### `agents/advisor.py`

```python
def generate_tax_advice(tax_results: dict, missed_deductions: list[dict], regime_comparison: dict) -> str:
    """Call Gemini API to generate plain-English tax advice. Falls back to rule-based advice on failure."""

def generate_health_actions(dimension_scores: dict[str, float], overall_score: float, user_profile: dict) -> list[str]:
    """Call Gemini API to generate top 3 action items. Falls back to rule-based actions on failure."""

def generate_investment_recommendations(missed_deductions: list[dict]) -> list[dict]:
    """Generate ranked investment recommendations for unclaimed deductions."""
```

#### `models/schemas.py`

```python
@dataclass
class TaxWizardInput:
    basic_salary: float
    hra_received: float
    special_allowances: float
    is_metro: bool
    rent_paid_monthly: float
    ppf: float
    elss: float
    lic: float
    nps: float
    health_insurance_self: float
    health_insurance_parents: float
    home_loan_interest: float
    education_loan_interest: float

@dataclass
class TaxResult:
    old_regime_tax: float
    new_regime_tax: float
    recommended_regime: str
    total_deductions: float
    hra_exemption: float
    missed_deductions: list[dict]
    savings_potential: float

@dataclass
class HealthQuestionnaireInput:
    monthly_income: float
    monthly_expenses: float
    emergency_fund: float
    health_insurance: float
    term_insurance: float
    vehicle_insurance: float
    investments: dict  # {asset_class: amount}
    loans: dict  # {loan_type: emi_amount}
    tax_savings_this_year: float
    age: int
    retirement_target_age: int
    retirement_target_corpus: float

@dataclass
class HealthScoreResult:
    overall_score: float
    dimension_scores: dict[str, float]
    top_actions: list[str]
    peer_percentile: float
```

#### `config/tax_rules.py`

```python
# FY 2025-26 Tax Constants
OLD_REGIME_SLABS = [
    (250_000, 0.00),
    (500_000, 0.05),
    (1_000_000, 0.20),
    (float('inf'), 0.30),
]

NEW_REGIME_SLABS = [
    (400_000, 0.00),
    (800_000, 0.05),
    (1_200_000, 0.10),
    (1_600_000, 0.15),
    (2_000_000, 0.20),
    (2_400_000, 0.25),
    (float('inf'), 0.30),
]

OLD_REGIME_STANDARD_DEDUCTION = 50_000
NEW_REGIME_STANDARD_DEDUCTION = 75_000

SECTION_80C_LIMIT = 150_000
SECTION_80D_SELF_LIMIT = 25_000
SECTION_80D_PARENTS_LIMIT = 25_000  # 50_000 if senior citizen
SECTION_80CCD_1B_LIMIT = 50_000
SECTION_24B_LIMIT = 200_000

HEALTH_SCORE_WEIGHTS = {
    "emergency_preparedness": 0.20,
    "insurance_coverage": 0.15,
    "investment_diversification": 0.15,
    "debt_health": 0.20,
    "tax_efficiency": 0.10,
    "retirement_readiness": 0.20,
}
```

## Data Models

### Tax Wizard Data Flow

```mermaid
classDiagram
    class TaxWizardInput {
        +float basic_salary
        +float hra_received
        +float special_allowances
        +bool is_metro
        +float rent_paid_monthly
        +float ppf
        +float elss
        +float lic
        +float nps
        +float health_insurance_self
        +float health_insurance_parents
        +float home_loan_interest
        +float education_loan_interest
        +validate() bool
    }

    class TaxResult {
        +float old_regime_tax
        +float new_regime_tax
        +str recommended_regime
        +float total_deductions
        +float hra_exemption
        +list missed_deductions
        +float savings_potential
    }

    class MissedDeduction {
        +str section
        +float claimed
        +float limit
        +float missed_amount
        +str description
    }

    class InvestmentRecommendation {
        +str name
        +str section
        +float max_deductible
        +str lock_in_period
        +str expected_return_range
    }

    TaxWizardInput --> TaxResult : computed by engines
    TaxResult --> MissedDeduction : contains
    MissedDeduction --> InvestmentRecommendation : generates
```

### Health Score Data Flow

```mermaid
classDiagram
    class HealthQuestionnaireInput {
        +float monthly_income
        +float monthly_expenses
        +float emergency_fund
        +float health_insurance
        +float term_insurance
        +float vehicle_insurance
        +dict investments
        +dict loans
        +float tax_savings_this_year
        +int age
        +int retirement_target_age
        +float retirement_target_corpus
        +validate() bool
    }

    class HealthScoreResult {
        +float overall_score
        +dict dimension_scores
        +list top_actions
        +float peer_percentile
    }

    class DimensionScore {
        +str dimension_name
        +float score
        +str assessment
    }

    HealthQuestionnaireInput --> HealthScoreResult : computed by engine
    HealthScoreResult --> DimensionScore : contains 6
```

### Validation Rules

| Field | Rule |
|-------|------|
| All monetary fields | Must be >= 0 |
| basic_salary | Required, must be > 0 |
| monthly_income | Required, must be > 0 |
| age | Must be between 18 and 100 |
| retirement_target_age | Must be > age |
| is_metro | Boolean, required |
| investments dict | All values must be >= 0 |
| loans dict | All values must be >= 0 |

### Tax Slab Computation Logic

For a given income and slab list `[(threshold, rate), ...]`:

```python
def apply_slabs(taxable_income: float, slabs: list[tuple[float, float]]) -> float:
    tax = 0.0
    prev_threshold = 0
    for threshold, rate in slabs:
        if taxable_income <= prev_threshold:
            break
        taxable_in_slab = min(taxable_income, threshold) - prev_threshold
        tax += taxable_in_slab * rate
        prev_threshold = threshold
    return tax
```

### Peer Comparison Data

Since this is a zero-cost hackathon project, peer comparison uses hardcoded benchmark data organized by age bracket and income bracket:

```python
PEER_BENCHMARKS = {
    (25, 35, "low"): 45,    # age 25-35, low income: avg score 45
    (25, 35, "mid"): 55,
    (25, 35, "high"): 62,
    (35, 45, "low"): 50,
    (35, 45, "mid"): 58,
    (35, 45, "high"): 65,
    (45, 60, "low"): 52,
    (45, 60, "mid"): 60,
    (45, 60, "high"): 68,
}
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Tax slab computation correctness

*For any* non-negative income and any valid slab table (old or new regime), the computed tax shall equal the sum of (income within each slab bracket × that bracket's rate), computed incrementally from the lowest slab to the highest.

**Validates: Requirements 2.1, 2.2**

### Property 2: Input validation correctness

*For any* form input (Tax Wizard or Health Questionnaire), if any required field is missing, the validation function shall return errors listing exactly those missing fields; if any monetary field is negative, the validation function shall return an error for that field; and if all fields are valid, the validation function shall return no errors.

**Validates: Requirements 1.2, 1.3, 1.4, 5.2, 5.3**

### Property 3: Missed deduction identification

*For any* investment profile and set of section limits, every section where the claimed amount is less than the section limit shall appear in the missed deductions list with `missed_amount` equal to `limit - claimed`, and no section where `claimed >= limit` shall appear.

**Validates: Requirements 3.1, 3.2**

### Property 4: HRA exemption formula

*For any* combination of basic salary, HRA received, annual rent paid, and city type (metro/non-metro), the computed HRA exemption shall equal `max(0, min(hra_received, rent_paid - 0.10 * basic_salary, metro_factor * basic_salary))` where `metro_factor` is 0.50 for metro and 0.40 for non-metro.

**Validates: Requirements 3.3, 3.4**

### Property 5: Health score bounds invariant

*For any* valid questionnaire input, the Health Score Agent shall produce exactly 6 dimension scores, each in the range [0, 100], and an overall score also in the range [0, 100].

**Validates: Requirements 6.1, 6.2, 6.3, 6.5**

### Property 6: Weighted score computation

*For any* set of 6 dimension scores (each in [0, 100]) and a set of weights that sum to 1.0, the overall score shall equal the weighted sum of the dimension scores (within floating-point tolerance).

**Validates: Requirements 6.4**

### Property 7: Action items count and priority

*For any* health score result with 6 dimension scores, the advisor (or its fallback) shall return exactly 3 action items, and those items shall correspond to dimensions among the 3 lowest-scoring dimensions.

**Validates: Requirements 7.2, 7.3**

### Property 8: API fallback on failure

*For any* advisor call where the Gemini API is unavailable or returns an error, the Advisor Agent shall still return valid advice text (non-empty string) produced by the rule-based fallback.

**Validates: Requirements 8.2**

### Property 9: API payload privacy

*For any* call to the Gemini API, the constructed prompt shall contain only computed results and aggregated metrics, and shall not contain raw salary amounts, personal investment amounts, or other raw personal financial details from the input.

**Validates: Requirements 8.3**

### Property 10: Recommendation structure completeness

*For any* investment recommendation generated by the Advisor Agent, the recommendation object shall contain all required fields: investment name, applicable tax section, maximum deductible amount, lock-in period, and expected return range.

**Validates: Requirements 4.2**

## Error Handling

### Input Validation Errors

- All monetary fields validated as non-negative at the form level
- Required field checks before any computation proceeds
- Age and retirement age validated for logical consistency (retirement_age > age)
- Validation errors displayed inline next to the offending field in Streamlit

### Computation Errors

- HRA exemption clamped to 0 when formula yields negative
- Division by zero guarded in ratio calculations (e.g., EMI-to-income ratio when income is 0)
- Overall health score clamped to [0, 100] after weighted computation

### API Errors

- Gemini API calls wrapped in try/except with timeout
- On any API failure (network error, rate limit, invalid response), the system falls back to rule-based advice generation
- Fallback advice is pre-written templates populated with computed values
- User sees a subtle notice that AI-generated advice is unavailable, with rule-based advice shown instead

### Session State Errors

- Missing session state keys handled with default values
- Page switches preserve state via `st.session_state` dictionary

## Testing Strategy

### Testing Framework

- **Unit tests**: `pytest` for all engine and agent modules
- **Property-based tests**: `hypothesis` library for Python
- **Minimum iterations**: 100 per property test (configured via `@settings(max_examples=100)`)

### Unit Tests

Unit tests cover specific examples, edge cases, and integration points:

- Tax computation with known income values (e.g., ₹5 lakh, ₹10 lakh, ₹15 lakh)
- HRA exemption with zero rent, zero HRA, metro vs non-metro
- Health score with extreme inputs (all zeros, all maximums)
- Deduction finder with fully claimed sections, partially claimed, and zero claimed
- Advisor fallback when API mock raises exceptions
- Validation with boundary values (0, negative, very large numbers)

### Property-Based Tests

Each property from the Correctness Properties section is implemented as a single Hypothesis test:

- **Feature: ai-money-mentor, Property 1: Tax slab computation correctness** — Generate random incomes, verify against reference slab calculation
- **Feature: ai-money-mentor, Property 2: Input validation correctness** — Generate random form inputs with random missing/invalid fields, verify error reporting
- **Feature: ai-money-mentor, Property 3: Missed deduction identification** — Generate random investment profiles, verify missed deduction math
- **Feature: ai-money-mentor, Property 4: HRA exemption formula** — Generate random salary/rent/HRA/city combinations, verify formula
- **Feature: ai-money-mentor, Property 5: Health score bounds invariant** — Generate random questionnaire inputs, verify all scores in [0, 100]
- **Feature: ai-money-mentor, Property 6: Weighted score computation** — Generate random dimension scores and weights, verify weighted sum
- **Feature: ai-money-mentor, Property 7: Action items count and priority** — Generate random dimension scores, verify 3 items targeting lowest scores
- **Feature: ai-money-mentor, Property 8: API fallback on failure** — Generate random inputs with mocked API failures, verify fallback returns valid advice
- **Feature: ai-money-mentor, Property 9: API payload privacy** — Generate random inputs, inspect constructed prompts for absence of raw data
- **Feature: ai-money-mentor, Property 10: Recommendation structure completeness** — Generate random missed deductions, verify all fields present in recommendations

### Test Organization

```
tests/
├── test_tax_computation.py      # Unit + Property tests for tax engine
├── test_deduction_finder.py     # Unit + Property tests for deduction engine
├── test_health_score.py         # Unit + Property tests for health score engine
├── test_advisor.py              # Unit + Property tests for advisor agent
└── test_validation.py           # Unit + Property tests for input validation
```
