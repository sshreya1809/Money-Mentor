"""Property-based tests for the health score engine."""

from hypothesis import given, settings
from hypothesis import strategies as st

from engines.health_score import (
    compute_debt_score,
    compute_diversification_score,
    compute_emergency_score,
    compute_insurance_score,
    compute_overall_score,
    compute_retirement_score,
    compute_tax_efficiency_score,
)


# --- Strategies ---

positive_float = st.floats(min_value=0.0, max_value=1e8, allow_nan=False, allow_infinity=False)
small_positive_float = st.floats(min_value=0.01, max_value=1e8, allow_nan=False, allow_infinity=False)
age_strategy = st.integers(min_value=18, max_value=80)
retirement_age_strategy = st.integers(min_value=25, max_value=100)
portfolio_strategy = st.dictionaries(
    keys=st.sampled_from(["fd", "mf", "stocks", "ppf", "nps", "real_estate", "gold", "bonds"]),
    values=positive_float,
    min_size=0,
    max_size=8,
)


class TestHealthScoreBounds:
    """Property 5: Health score bounds invariant.

    **Validates: Requirements 6.1, 6.2, 6.3, 6.5**
    """

    @given(
        emergency_fund=positive_float,
        monthly_expenses=positive_float,
    )
    @settings(max_examples=100)
    def test_emergency_score_in_bounds(
        self, emergency_fund: float, monthly_expenses: float
    ) -> None:
        """Emergency score must be in [0, 100]."""
        score = compute_emergency_score(emergency_fund, monthly_expenses)
        assert 0.0 <= score <= 100.0, f"Emergency score {score} out of bounds"

    @given(
        health_cover=positive_float,
        term_cover=positive_float,
        annual_income=positive_float,
    )
    @settings(max_examples=100)
    def test_insurance_score_in_bounds(
        self, health_cover: float, term_cover: float, annual_income: float
    ) -> None:
        """Insurance score must be in [0, 100]."""
        score = compute_insurance_score(health_cover, term_cover, annual_income)
        assert 0.0 <= score <= 100.0, f"Insurance score {score} out of bounds"

    @given(portfolio=portfolio_strategy)
    @settings(max_examples=100)
    def test_diversification_score_in_bounds(self, portfolio: dict) -> None:
        """Diversification score must be in [0, 100]."""
        score = compute_diversification_score(portfolio)
        assert 0.0 <= score <= 100.0, f"Diversification score {score} out of bounds"

    @given(
        total_emi=positive_float,
        monthly_income=positive_float,
        has_high_interest_debt=st.booleans(),
    )
    @settings(max_examples=100)
    def test_debt_score_in_bounds(
        self, total_emi: float, monthly_income: float, has_high_interest_debt: bool
    ) -> None:
        """Debt score must be in [0, 100]."""
        score = compute_debt_score(total_emi, monthly_income, has_high_interest_debt)
        assert 0.0 <= score <= 100.0, f"Debt score {score} out of bounds"

    @given(
        deductions_claimed=positive_float,
        max_possible=positive_float,
    )
    @settings(max_examples=100)
    def test_tax_efficiency_score_in_bounds(
        self, deductions_claimed: float, max_possible: float
    ) -> None:
        """Tax efficiency score must be in [0, 100]."""
        score = compute_tax_efficiency_score(deductions_claimed, max_possible)
        assert 0.0 <= score <= 100.0, f"Tax efficiency score {score} out of bounds"

    @given(
        current_corpus=positive_float,
        target_corpus=positive_float,
        age=age_strategy,
        retirement_age=retirement_age_strategy,
        monthly_savings=positive_float,
    )
    @settings(max_examples=100)
    def test_retirement_score_in_bounds(
        self,
        current_corpus: float,
        target_corpus: float,
        age: int,
        retirement_age: int,
        monthly_savings: float,
    ) -> None:
        """Retirement score must be in [0, 100]."""
        score = compute_retirement_score(
            current_corpus, target_corpus, age, retirement_age, monthly_savings
        )
        assert 0.0 <= score <= 100.0, f"Retirement score {score} out of bounds"

    @given(
        emergency_fund=positive_float,
        monthly_expenses=small_positive_float,
        health_cover=positive_float,
        term_cover=positive_float,
        annual_income=small_positive_float,
        portfolio=portfolio_strategy,
        total_emi=positive_float,
        monthly_income=small_positive_float,
        has_high_interest_debt=st.booleans(),
        deductions_claimed=positive_float,
        max_possible=small_positive_float,
        current_corpus=positive_float,
        target_corpus=small_positive_float,
        age=st.integers(min_value=18, max_value=59),
        monthly_savings=positive_float,
    )
    @settings(max_examples=100)
    def test_overall_score_in_bounds(
        self,
        emergency_fund: float,
        monthly_expenses: float,
        health_cover: float,
        term_cover: float,
        annual_income: float,
        portfolio: dict,
        total_emi: float,
        monthly_income: float,
        has_high_interest_debt: bool,
        deductions_claimed: float,
        max_possible: float,
        current_corpus: float,
        target_corpus: float,
        age: int,
        monthly_savings: float,
    ) -> None:
        """Overall score computed from all 6 dimensions must be in [0, 100]."""
        dimension_scores = {
            "emergency_preparedness": compute_emergency_score(emergency_fund, monthly_expenses),
            "insurance_coverage": compute_insurance_score(health_cover, term_cover, annual_income),
            "investment_diversification": compute_diversification_score(portfolio),
            "debt_health": compute_debt_score(total_emi, monthly_income, has_high_interest_debt),
            "tax_efficiency": compute_tax_efficiency_score(deductions_claimed, max_possible),
            "retirement_readiness": compute_retirement_score(
                current_corpus, target_corpus, age, age + 1, monthly_savings
            ),
        }
        # Verify all 6 dimension scores are in bounds
        for dim, score in dimension_scores.items():
            assert 0.0 <= score <= 100.0, f"{dim} score {score} out of bounds"

        overall = compute_overall_score(dimension_scores)
        assert 0.0 <= overall <= 100.0, f"Overall score {overall} out of bounds"



# --- Strategies for Property 6 ---

DIMENSION_NAMES = [
    "emergency_preparedness",
    "insurance_coverage",
    "investment_diversification",
    "debt_health",
    "tax_efficiency",
    "retirement_readiness",
]

score_float = st.floats(min_value=0.0, max_value=100.0, allow_nan=False, allow_infinity=False)


@st.composite
def dimension_scores_and_weights(draw):
    """Generate random dimension scores (each in [0, 100]) and weights summing to 1.0."""
    scores = {dim: draw(score_float) for dim in DIMENSION_NAMES}
    # Generate 6 positive floats and normalise to sum to 1.0
    raw_weights = [draw(st.floats(min_value=0.01, max_value=10.0, allow_nan=False, allow_infinity=False)) for _ in DIMENSION_NAMES]
    total = sum(raw_weights)
    weights = {dim: w / total for dim, w in zip(DIMENSION_NAMES, raw_weights)}
    return scores, weights


class TestWeightedScoreComputation:
    """Property 6: Weighted score computation.

    **Validates: Requirements 6.4**
    """

    @given(data=dimension_scores_and_weights())
    @settings(max_examples=100)
    def test_overall_equals_weighted_sum(self, data: tuple) -> None:
        """For any dimension scores in [0, 100] and weights summing to 1.0,
        the overall score must equal the weighted sum within floating-point tolerance."""
        scores, weights = data

        expected = sum(scores[dim] * weights[dim] for dim in DIMENSION_NAMES)
        result = compute_overall_score(scores, weights)

        assert abs(result - expected) < 1e-6, (
            f"Weighted score mismatch: got {result}, expected {expected}"
        )
        # Also verify it's in bounds
        assert 0.0 <= result <= 100.0, f"Overall score {result} out of bounds"
