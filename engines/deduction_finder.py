"""Deduction finder engine for identifying missed tax deductions."""


def find_missed_deductions(
    investments: dict, section_limits: dict
) -> list[dict]:
    """Identify sections where claimed amount is below the section limit.

    For each section in section_limits, checks if the user's claimed amount
    (from investments) is less than the limit. Missing keys in investments
    are treated as 0 claimed.

    Args:
        investments: Dict mapping section name to claimed amount.
        section_limits: Dict mapping section name to deduction limit.

    Returns:
        List of dicts with keys: section, claimed, limit, missed_amount.
        Only includes sections where claimed < limit.
    """
    missed = []
    for section, limit in section_limits.items():
        claimed = investments.get(section, 0)
        if claimed < limit:
            missed.append({
                "section": section,
                "claimed": claimed,
                "limit": limit,
                "missed_amount": limit - claimed,
            })
    return missed


def compute_total_deductions(
    investments: dict, hra_exemption: float
) -> float:
    """Sum all investment amounts plus HRA exemption for old regime taxable income.

    Args:
        investments: Dict mapping investment/section name to amount.
        hra_exemption: Computed HRA exemption amount.

    Returns:
        Total deductions as a float.
    """
    return sum(investments.values()) + hra_exemption
