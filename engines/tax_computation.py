"""Tax computation engine for FY 2025-26 Indian tax regimes."""

from config.tax_rules import (
    OLD_REGIME_SLABS,
    NEW_REGIME_SLABS,
    OLD_REGIME_STANDARD_DEDUCTION,
    NEW_REGIME_STANDARD_DEDUCTION,
)


def apply_slabs(taxable_income: float, slabs: list[tuple[float, float]]) -> float:
    """Compute tax by applying income slab brackets incrementally.

    For each slab (upper_threshold, rate), tax the portion of income
    falling within that bracket at the given rate.

    Args:
        taxable_income: Non-negative taxable income after deductions.
        slabs: List of (upper_threshold, rate) tuples, ordered ascending.

    Returns:
        Total tax amount.
    """
    tax = 0.0
    prev_threshold = 0.0
    for threshold, rate in slabs:
        if taxable_income <= prev_threshold:
            break
        taxable_in_slab = min(taxable_income, threshold) - prev_threshold
        tax += taxable_in_slab * rate
        prev_threshold = threshold
    return tax


def compute_old_regime_tax(
    gross_income: float,
    deductions: float,
    standard_deduction: float = OLD_REGIME_STANDARD_DEDUCTION,
) -> float:
    """Compute tax under the old regime.

    Taxable income = gross_income - standard_deduction - deductions,
    then apply old regime slabs.

    Args:
        gross_income: Total gross income.
        deductions: Sum of all eligible deductions (80C, 80D, HRA, etc.).
        standard_deduction: Standard deduction amount (default ₹50,000).

    Returns:
        Tax liability under old regime (non-negative).
    """
    taxable_income = max(0.0, gross_income - standard_deduction - deductions)
    return apply_slabs(taxable_income, OLD_REGIME_SLABS)


def compute_new_regime_tax(
    gross_income: float,
    standard_deduction: float = NEW_REGIME_STANDARD_DEDUCTION,
) -> float:
    """Compute tax under the new regime (FY 2025-26).

    Taxable income = gross_income - standard_deduction,
    then apply new regime slabs.

    Args:
        gross_income: Total gross income.
        standard_deduction: Standard deduction amount (default ₹75,000).

    Returns:
        Tax liability under new regime (non-negative).
    """
    taxable_income = max(0.0, gross_income - standard_deduction)
    return apply_slabs(taxable_income, NEW_REGIME_SLABS)


def compute_hra_exemption(
    basic_salary: float,
    hra_received: float,
    rent_paid_annual: float,
    is_metro: bool,
) -> float:
    """Compute HRA exemption.

    Exemption = max(0, min(hra_received,
                           rent_paid_annual - 0.10 * basic_salary,
                           factor * basic_salary))
    where factor is 0.50 for metro, 0.40 for non-metro.

    Args:
        basic_salary: Annual basic salary.
        hra_received: Actual HRA received annually.
        rent_paid_annual: Total rent paid in the year.
        is_metro: True if the city is a metro city.

    Returns:
        HRA exemption amount (>= 0).
    """
    factor = 0.50 if is_metro else 0.40
    exemption = min(
        hra_received,
        rent_paid_annual - 0.10 * basic_salary,
        factor * basic_salary,
    )
    return max(0.0, exemption)


def compare_regimes(old_tax: float, new_tax: float) -> dict:
    """Compare old and new regime tax liabilities.

    Args:
        old_tax: Tax under old regime.
        new_tax: Tax under new regime.

    Returns:
        Dict with old_tax, new_tax, recommended_regime, and savings.
    """
    if old_tax <= new_tax:
        recommended = "old"
        savings = new_tax - old_tax
    else:
        recommended = "new"
        savings = old_tax - new_tax

    return {
        "old_tax": old_tax,
        "new_tax": new_tax,
        "recommended_regime": recommended,
        "savings": savings,
    }
