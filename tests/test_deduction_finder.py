"""Property-based tests for the deduction finder engine.

**Validates: Requirements 3.1, 3.2**

Property 3: Missed deduction identification
- Generate random investment profiles and section limits
- Verify missed_amount = limit - claimed for all under-claimed sections
- Verify no section where claimed >= limit appears in missed deductions
"""

from hypothesis import given, settings
from hypothesis import strategies as st

from engines.deduction_finder import find_missed_deductions


# --- Strategies ---

section_names = st.sampled_from([
    "80C", "80D_self", "80D_parents", "80CCD_1B", "24B", "80E",
])

# Investment profiles: dict of section -> amount (>= 0)
investment_strategy = st.dictionaries(
    keys=section_names,
    values=st.floats(min_value=0, max_value=1e7, allow_nan=False, allow_infinity=False),
    min_size=0,
    max_size=6,
)

# Section limits: dict of section -> limit (> 0)
section_limits_strategy = st.dictionaries(
    keys=section_names,
    values=st.floats(min_value=0.01, max_value=1e7, allow_nan=False, allow_infinity=False),
    min_size=1,
    max_size=6,
)


class TestMissedDeductionIdentification:
    """Property 3: Missed deduction identification.

    **Validates: Requirements 3.1, 3.2**
    """

    @given(
        investments=investment_strategy,
        section_limits=section_limits_strategy,
    )
    @settings(max_examples=100)
    def test_under_claimed_sections_appear_with_correct_missed_amount(
        self, investments: dict, section_limits: dict
    ) -> None:
        """Every section where claimed < limit must appear in missed deductions
        with missed_amount = limit - claimed."""
        result = find_missed_deductions(investments, section_limits)
        result_by_section = {r["section"]: r for r in result}

        for section, limit in section_limits.items():
            claimed = investments.get(section, 0)
            if claimed < limit:
                assert section in result_by_section, (
                    f"Section {section} (claimed={claimed}, limit={limit}) "
                    f"should appear in missed deductions but didn't"
                )
                entry = result_by_section[section]
                assert entry["claimed"] == claimed
                assert entry["limit"] == limit
                expected_missed = limit - claimed
                assert abs(entry["missed_amount"] - expected_missed) < 1e-6, (
                    f"Section {section}: missed_amount={entry['missed_amount']}, "
                    f"expected={expected_missed}"
                )

    @given(
        investments=investment_strategy,
        section_limits=section_limits_strategy,
    )
    @settings(max_examples=100)
    def test_fully_claimed_sections_do_not_appear(
        self, investments: dict, section_limits: dict
    ) -> None:
        """No section where claimed >= limit should appear in missed deductions."""
        result = find_missed_deductions(investments, section_limits)
        result_sections = {r["section"] for r in result}

        for section, limit in section_limits.items():
            claimed = investments.get(section, 0)
            if claimed >= limit:
                assert section not in result_sections, (
                    f"Section {section} (claimed={claimed}, limit={limit}) "
                    f"should NOT appear in missed deductions but did"
                )
