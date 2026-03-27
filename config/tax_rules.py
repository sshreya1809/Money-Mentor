"""FY 2025-26 Tax Constants and Financial Configuration."""

# --- Tax Slabs ---

# Old regime: (upper_threshold, rate)
OLD_REGIME_SLABS = [
    (250_000, 0.00),
    (500_000, 0.05),
    (1_000_000, 0.20),
    (float("inf"), 0.30),
]

# New regime FY 2025-26: (upper_threshold, rate)
NEW_REGIME_SLABS = [
    (400_000, 0.00),
    (800_000, 0.05),
    (1_200_000, 0.10),
    (1_600_000, 0.15),
    (2_000_000, 0.20),
    (2_400_000, 0.25),
    (float("inf"), 0.30),
]

# --- Standard Deductions ---

OLD_REGIME_STANDARD_DEDUCTION = 50_000
NEW_REGIME_STANDARD_DEDUCTION = 75_000

# --- Section Limits ---

SECTION_80C_LIMIT = 150_000
SECTION_80D_SELF_LIMIT = 25_000
SECTION_80D_PARENTS_LIMIT = 25_000  # 50_000 if senior citizen
SECTION_80CCD_1B_LIMIT = 50_000
SECTION_24B_LIMIT = 200_000

# --- Health Score Weights ---

HEALTH_SCORE_WEIGHTS = {
    "emergency_preparedness": 0.20,
    "insurance_coverage": 0.15,
    "investment_diversification": 0.15,
    "debt_health": 0.20,
    "tax_efficiency": 0.10,
    "retirement_readiness": 0.20,
}

# --- Peer Benchmarks ---
# Key: (age_lower, age_upper, income_bracket) -> average health score

PEER_BENCHMARKS = {
    (25, 35, "low"): 45,
    (25, 35, "mid"): 55,
    (25, 35, "high"): 62,
    (35, 45, "low"): 50,
    (35, 45, "mid"): 58,
    (35, 45, "high"): 65,
    (45, 60, "low"): 52,
    (45, 60, "mid"): 60,
    (45, 60, "high"): 68,
}
