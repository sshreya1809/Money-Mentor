"""Data models for AI Money Mentor inputs and outputs."""

from dataclasses import dataclass, field


@dataclass
class TaxWizardInput:
    """Input model for the Tax Wizard feature."""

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

    def validate(self) -> list[str]:
        """Return a list of validation error messages. Empty list means valid."""
        errors: list[str] = []

        if not isinstance(self.is_metro, bool):
            errors.append("is_metro must be a boolean")

        if self.basic_salary <= 0:
            errors.append("basic_salary must be greater than 0")

        monetary_fields = [
            "hra_received", "special_allowances", "rent_paid_monthly",
            "ppf", "elss", "lic", "nps",
            "health_insurance_self", "health_insurance_parents",
            "home_loan_interest", "education_loan_interest",
        ]
        for fname in monetary_fields:
            val = getattr(self, fname)
            if val < 0:
                errors.append(f"{fname} must be >= 0")

        return errors


@dataclass
class MissedDeduction:
    """A tax deduction the user has not fully claimed."""

    section: str
    claimed: float
    limit: float
    missed_amount: float
    description: str

    def validate(self) -> list[str]:
        """Return a list of validation error messages."""
        errors: list[str] = []
        if self.claimed < 0:
            errors.append("claimed must be >= 0")
        if self.limit < 0:
            errors.append("limit must be >= 0")
        if self.missed_amount < 0:
            errors.append("missed_amount must be >= 0")
        return errors


@dataclass
class InvestmentRecommendation:
    """A recommended tax-saving investment."""

    name: str
    section: str
    max_deductible: float
    lock_in_period: str
    expected_return_range: str

    def validate(self) -> list[str]:
        """Return a list of validation error messages."""
        errors: list[str] = []
        if self.max_deductible < 0:
            errors.append("max_deductible must be >= 0")
        return errors


@dataclass
class TaxResult:
    """Output model for tax computation results."""

    old_regime_tax: float
    new_regime_tax: float
    recommended_regime: str
    total_deductions: float
    hra_exemption: float
    missed_deductions: list[MissedDeduction] = field(default_factory=list)
    savings_potential: float = 0.0

    def validate(self) -> list[str]:
        """Return a list of validation error messages."""
        errors: list[str] = []
        if self.old_regime_tax < 0:
            errors.append("old_regime_tax must be >= 0")
        if self.new_regime_tax < 0:
            errors.append("new_regime_tax must be >= 0")
        if self.total_deductions < 0:
            errors.append("total_deductions must be >= 0")
        if self.hra_exemption < 0:
            errors.append("hra_exemption must be >= 0")
        if self.savings_potential < 0:
            errors.append("savings_potential must be >= 0")
        return errors


@dataclass
class HealthQuestionnaireInput:
    """Input model for the Money Health Score questionnaire."""

    monthly_income: float
    monthly_expenses: float
    emergency_fund: float
    health_insurance: float
    term_insurance: float
    vehicle_insurance: float
    investments: dict[str, float] = field(default_factory=dict)
    loans: dict[str, float] = field(default_factory=dict)
    tax_savings_this_year: float = 0.0
    age: int = 30
    retirement_target_age: int = 60
    retirement_target_corpus: float = 0.0

    def validate(self) -> list[str]:
        """Return a list of validation error messages."""
        errors: list[str] = []

        if self.monthly_income <= 0:
            errors.append("monthly_income must be greater than 0")

        monetary_fields = [
            "monthly_expenses", "emergency_fund",
            "health_insurance", "term_insurance", "vehicle_insurance",
            "tax_savings_this_year", "retirement_target_corpus",
        ]
        for fname in monetary_fields:
            val = getattr(self, fname)
            if val < 0:
                errors.append(f"{fname} must be >= 0")

        if not (18 <= self.age <= 100):
            errors.append("age must be between 18 and 100")

        if self.retirement_target_age <= self.age:
            errors.append("retirement_target_age must be greater than age")

        for key, val in self.investments.items():
            if val < 0:
                errors.append(f"investments[{key}] must be >= 0")

        for key, val in self.loans.items():
            if val < 0:
                errors.append(f"loans[{key}] must be >= 0")

        return errors


@dataclass
class HealthScoreResult:
    """Output model for health score computation."""

    overall_score: float
    dimension_scores: dict[str, float] = field(default_factory=dict)
    top_actions: list[str] = field(default_factory=list)
    peer_percentile: float = 0.0

    def validate(self) -> list[str]:
        """Return a list of validation error messages."""
        errors: list[str] = []
        if self.overall_score < 0:
            errors.append("overall_score must be >= 0")
        if self.peer_percentile < 0:
            errors.append("peer_percentile must be >= 0")
        return errors
