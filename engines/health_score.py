"""Health score computation engine — six financial dimensions + overall score."""

from __future__ import annotations

from config.tax_rules import HEALTH_SCORE_WEIGHTS


def _clamp(value: float) -> float:
    """Clamp a score to [0, 100]."""
    return max(0.0, min(100.0, value))


def compute_emergency_score(emergency_fund: float, monthly_expenses: float) -> float:
    """Score 0-100 based on months of expenses covered (target: 6 months).

    If monthly_expenses is 0, the user has no expenses to cover → perfect score.

    Args:
        emergency_fund: Total emergency fund amount.
        monthly_expenses: Monthly living expenses.

    Returns:
        Score clamped to [0, 100].
    """
    if monthly_expenses == 0:
        return 100.0
    months_covered = emergency_fund / monthly_expenses
    # Linear scale: 6 months = 100
    return _clamp((months_covered / 6.0) * 100.0)


def compute_insurance_score(
    health_cover: float, term_cover: float, annual_income: float
) -> float:
    """Score 0-100 based on adequacy of health and term insurance.

    Term cover target: 5× annual income (50% weight).
    Health cover target: adequate if > 0 (50% weight), scaled by ratio to
    annual income (target: 0.5× annual income as a reasonable benchmark).

    Args:
        health_cover: Health insurance cover amount.
        term_cover: Term insurance cover amount.
        annual_income: Annual income for adequacy benchmarking.

    Returns:
        Score clamped to [0, 100].
    """
    if annual_income == 0:
        # No income to benchmark against; score based on having any cover
        health_part = 100.0 if health_cover > 0 else 0.0
        term_part = 100.0 if term_cover > 0 else 0.0
        return _clamp((health_part + term_part) / 2.0)

    # Term cover: target 5x annual income
    term_ratio = term_cover / (5.0 * annual_income)
    term_score = min(term_ratio * 100.0, 100.0)

    # Health cover: target 0.5x annual income as reasonable benchmark
    health_target = 0.5 * annual_income
    health_ratio = health_cover / health_target if health_target > 0 else (100.0 if health_cover > 0 else 0.0)
    health_score = min(health_ratio * 100.0, 100.0)

    return _clamp((term_score + health_score) / 2.0)


def compute_diversification_score(portfolio: dict) -> float:
    """Score 0-100 based on spread across asset classes.

    More asset classes with non-zero allocations → higher score.
    A well-diversified portfolio has 5+ asset classes.

    Args:
        portfolio: Dict mapping asset class names to amounts.

    Returns:
        Score clamped to [0, 100].
    """
    if not portfolio:
        return 0.0
    non_zero_classes = sum(1 for v in portfolio.values() if v > 0)
    total_classes = len(portfolio)
    if total_classes == 0:
        return 0.0
    # Score based on number of non-zero asset classes (target: 5)
    count_score = min(non_zero_classes / 5.0, 1.0) * 100.0
    return _clamp(count_score)


def compute_debt_score(
    total_emi: float, monthly_income: float, has_high_interest_debt: bool
) -> float:
    """Score 0-100 based on EMI-to-income ratio and absence of high-interest debt.

    Target: EMI below 40% of income. High-interest debt penalises the score.

    Args:
        total_emi: Total monthly EMI payments.
        monthly_income: Monthly income.
        has_high_interest_debt: Whether the user carries high-interest debt.

    Returns:
        Score clamped to [0, 100].
    """
    if monthly_income == 0:
        # No income but has EMI → worst score; no EMI → perfect
        return 0.0 if total_emi > 0 else 100.0

    emi_ratio = total_emi / monthly_income
    # Below 40% → full marks on ratio component; above → linear decline to 0 at 100%
    if emi_ratio <= 0.40:
        ratio_score = 100.0
    elif emi_ratio >= 1.0:
        ratio_score = 0.0
    else:
        # Linear from 100 at 0.40 to 0 at 1.0
        ratio_score = (1.0 - emi_ratio) / (1.0 - 0.40) * 100.0

    # High-interest debt penalty: 30 points
    penalty = 30.0 if has_high_interest_debt else 0.0
    return _clamp(ratio_score - penalty)


def compute_tax_efficiency_score(
    deductions_claimed: float, max_possible_deductions: float
) -> float:
    """Score 0-100 based on percentage of available deductions utilized.

    If max_possible_deductions is 0, return 100 (nothing to claim).

    Args:
        deductions_claimed: Total deductions actually claimed.
        max_possible_deductions: Maximum deductions available.

    Returns:
        Score clamped to [0, 100].
    """
    if max_possible_deductions == 0:
        return 100.0
    utilization = deductions_claimed / max_possible_deductions
    return _clamp(utilization * 100.0)


def compute_retirement_score(
    current_corpus: float,
    target_corpus: float,
    age: int,
    retirement_age: int,
    monthly_savings: float,
) -> float:
    """Score 0-100 based on projected corpus vs target at retirement.

    Projects current corpus + future monthly savings (assuming ~8% annual
    return) to retirement age, then compares against target.

    Args:
        current_corpus: Current retirement savings.
        target_corpus: Desired corpus at retirement.
        age: Current age.
        retirement_age: Target retirement age.
        monthly_savings: Monthly retirement savings.

    Returns:
        Score clamped to [0, 100].
    """
    if target_corpus <= 0:
        return 100.0

    years_left = max(0, retirement_age - age)
    if years_left == 0:
        # Already at retirement age — score on what they have
        return _clamp((current_corpus / target_corpus) * 100.0)

    # Project corpus with ~8% annual return
    annual_rate = 0.08
    monthly_rate = annual_rate / 12.0
    months = years_left * 12

    # Future value of current corpus
    fv_corpus = current_corpus * ((1 + monthly_rate) ** months)

    # Future value of monthly savings (annuity)
    if monthly_rate > 0:
        fv_savings = monthly_savings * (((1 + monthly_rate) ** months - 1) / monthly_rate)
    else:
        fv_savings = monthly_savings * months

    projected = fv_corpus + fv_savings
    return _clamp((projected / target_corpus) * 100.0)


def compute_overall_score(
    dimension_scores: dict[str, float],
    weights: dict[str, float] | None = None,
) -> float:
    """Weighted average of dimension scores, clamped to [0, 100].

    Args:
        dimension_scores: Dict mapping dimension name to score (0-100).
        weights: Optional dict mapping dimension name to weight.
            Defaults to HEALTH_SCORE_WEIGHTS from config.

    Returns:
        Overall score clamped to [0, 100].
    """
    if weights is None:
        weights = HEALTH_SCORE_WEIGHTS

    total_weight = 0.0
    weighted_sum = 0.0
    for dim, score in dimension_scores.items():
        w = weights.get(dim, 0.0)
        weighted_sum += score * w
        total_weight += w

    if total_weight == 0:
        return 0.0

    overall = weighted_sum / total_weight
    return _clamp(overall)
