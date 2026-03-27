"""Property-based tests for the tax computation engine."""

from hypothesis import given, settings
from hypothesis import strategies as st

from config.tax_rules import OLD_REGIME_SLABS, NEW_REGIME_SLABS
from engines.tax_computation import (
    apply_slabs,
    compute_hra_exemption,
)


def reference_slab_tax(taxable_income: float, slabs: list[tuple[float, float]]) -> float:
    """Independent reference implementation of incremental slab computation."""
    tax = 0.0
    prev = 0.0
    for threshold, rate in slabs:
        if taxable_income <= prev:
            break
        bracket = min(taxable_income, threshold) - prev
        tax += bracket * rate
        prev = threshold
    return tax


class TestTaxSlabComputation:
    """Property 1: Tax slab computation correctness.

    **Validates: Requirements 2.1, 2.2**
    """

    @given(income=st.floats(min_value=0, max_value=1e8, allow_nan=False, allow_infinity=False))
    @settings(max_examples=100)
    def test_old_regime_slab_matches_reference(self, income: float) -> None:
        """For any non-negative income, apply_slabs with old regime slabs
        must match the independent reference slab calculation."""
        result = apply_slabs(income, OLD_REGIME_SLABS)
        expected = reference_slab_tax(income, OLD_REGIME_SLABS)
        assert abs(result - expected) < 1e-6, (
            f"Old regime mismatch for income={income}: got {result}, expected {expected}"
        )

    @given(income=st.floats(min_value=0, max_value=1e8, allow_nan=False, allow_infinity=False))
    @settings(max_examples=100)
    def test_new_regime_slab_matches_reference(self, income: float) -> None:
        """For any non-negative income, apply_slabs with new regime slabs
        must match the independent reference slab calculation."""
        result = apply_slabs(income, NEW_REGIME_SLABS)
        expected = reference_slab_tax(income, NEW_REGIME_SLABS)
        assert abs(result - expected) < 1e-6, (
            f"New regime mismatch for income={income}: got {result}, expected {expected}"
        )


class TestHRAExemption:
    """Property 4: HRA exemption formula.

    **Validates: Requirements 3.3, 3.4**
    """

    @given(
        basic_salary=st.floats(min_value=0.01, max_value=1e8, allow_nan=False, allow_infinity=False),
        hra_received=st.floats(min_value=0, max_value=1e8, allow_nan=False, allow_infinity=False),
        rent_paid_annual=st.floats(min_value=0, max_value=1e8, allow_nan=False, allow_infinity=False),
        is_metro=st.booleans(),
    )
    @settings(max_examples=100)
    def test_hra_exemption_matches_formula(
        self,
        basic_salary: float,
        hra_received: float,
        rent_paid_annual: float,
        is_metro: bool,
    ) -> None:
        """For any valid salary/rent/HRA/city combination, the computed HRA
        exemption must equal max(0, min(hra, rent - 0.10*basic, factor*basic))."""
        factor = 0.50 if is_metro else 0.40
        expected = max(
            0.0,
            min(hra_received, rent_paid_annual - 0.10 * basic_salary, factor * basic_salary),
        )
        result = compute_hra_exemption(basic_salary, hra_received, rent_paid_annual, is_metro)
        assert abs(result - expected) < 1e-6, (
            f"HRA mismatch: got {result}, expected {expected} "
            f"(basic={basic_salary}, hra={hra_received}, rent={rent_paid_annual}, metro={is_metro})"
        )
