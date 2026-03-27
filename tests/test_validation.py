"""Property-based tests for input validation correctness.

**Validates: Requirements 1.2, 1.3, 1.4, 5.2, 5.3**

Property 2: Input validation correctness
- Generate random form inputs with random missing/invalid fields
- Verify error reporting matches exactly: missing required fields produce errors,
  negative monetary fields produce errors, valid inputs produce no errors.
"""

from hypothesis import given, settings, assume
from hypothesis import strategies as st

from models.schemas import TaxWizardInput, HealthQuestionnaireInput


# --- Strategies ---

# Non-negative floats for valid monetary values
non_negative_float = st.floats(min_value=0.0, max_value=1e9, allow_nan=False, allow_infinity=False)

# Positive floats for fields that must be > 0
positive_float = st.floats(min_value=0.01, max_value=1e9, allow_nan=False, allow_infinity=False)

# Arbitrary floats that may be negative (for invalid inputs)
any_monetary_float = st.floats(min_value=-1e9, max_value=1e9, allow_nan=False, allow_infinity=False)


def valid_tax_wizard_strategy():
    """Strategy that generates fully valid TaxWizardInput instances."""
    return st.builds(
        TaxWizardInput,
        basic_salary=positive_float,
        hra_received=non_negative_float,
        special_allowances=non_negative_float,
        is_metro=st.booleans(),
        rent_paid_monthly=non_negative_float,
        ppf=non_negative_float,
        elss=non_negative_float,
        lic=non_negative_float,
        nps=non_negative_float,
        health_insurance_self=non_negative_float,
        health_insurance_parents=non_negative_float,
        home_loan_interest=non_negative_float,
        education_loan_interest=non_negative_float,
    )


def valid_health_questionnaire_strategy():
    """Strategy that generates fully valid HealthQuestionnaireInput instances."""
    age = st.integers(min_value=18, max_value=99)
    return age.flatmap(lambda a: st.builds(
        HealthQuestionnaireInput,
        monthly_income=positive_float,
        monthly_expenses=non_negative_float,
        emergency_fund=non_negative_float,
        health_insurance=non_negative_float,
        term_insurance=non_negative_float,
        vehicle_insurance=non_negative_float,
        investments=st.dictionaries(
            keys=st.sampled_from(["FD", "MF", "stocks", "PPF", "NPS", "real_estate"]),
            values=non_negative_float,
            max_size=4,
        ),
        loans=st.dictionaries(
            keys=st.sampled_from(["home", "car", "personal", "credit_card"]),
            values=non_negative_float,
            max_size=3,
        ),
        tax_savings_this_year=non_negative_float,
        age=st.just(a),
        retirement_target_age=st.integers(min_value=a + 1, max_value=100),
        retirement_target_corpus=non_negative_float,
    ))


# --- Property Tests ---


@given(data=valid_tax_wizard_strategy())
@settings(max_examples=100)
def test_valid_tax_wizard_input_produces_no_errors(data: TaxWizardInput):
    """Valid TaxWizardInput should produce zero validation errors.

    **Validates: Requirements 1.2, 1.3, 1.4**
    """
    errors = data.validate()
    assert errors == [], f"Expected no errors for valid input, got: {errors}"


@given(data=valid_health_questionnaire_strategy())
@settings(max_examples=100)
def test_valid_health_questionnaire_produces_no_errors(data: HealthQuestionnaireInput):
    """Valid HealthQuestionnaireInput should produce zero validation errors.

    **Validates: Requirements 5.2, 5.3**
    """
    errors = data.validate()
    assert errors == [], f"Expected no errors for valid input, got: {errors}"


@given(
    basic_salary=st.floats(min_value=-1e9, max_value=0.0, allow_nan=False, allow_infinity=False),
    hra_received=non_negative_float,
    special_allowances=non_negative_float,
    rent_paid_monthly=non_negative_float,
    ppf=non_negative_float,
    elss=non_negative_float,
    lic=non_negative_float,
    nps=non_negative_float,
    health_insurance_self=non_negative_float,
    health_insurance_parents=non_negative_float,
    home_loan_interest=non_negative_float,
    education_loan_interest=non_negative_float,
)
@settings(max_examples=100)
def test_non_positive_basic_salary_produces_error(
    basic_salary, hra_received, special_allowances, rent_paid_monthly,
    ppf, elss, lic, nps, health_insurance_self, health_insurance_parents,
    home_loan_interest, education_loan_interest,
):
    """basic_salary <= 0 must always produce a validation error.

    **Validates: Requirements 1.3, 1.4**
    """
    inp = TaxWizardInput(
        basic_salary=basic_salary,
        hra_received=hra_received,
        special_allowances=special_allowances,
        is_metro=True,
        rent_paid_monthly=rent_paid_monthly,
        ppf=ppf, elss=elss, lic=lic, nps=nps,
        health_insurance_self=health_insurance_self,
        health_insurance_parents=health_insurance_parents,
        home_loan_interest=home_loan_interest,
        education_loan_interest=education_loan_interest,
    )
    errors = inp.validate()
    assert any("basic_salary" in e for e in errors), \
        f"Expected basic_salary error for value {basic_salary}, got: {errors}"


@given(
    basic_salary=positive_float,
    is_metro=st.booleans(),
    field_to_negate=st.sampled_from([
        "hra_received", "special_allowances", "rent_paid_monthly",
        "ppf", "elss", "lic", "nps",
        "health_insurance_self", "health_insurance_parents",
        "home_loan_interest", "education_loan_interest",
    ]),
    negative_value=st.floats(min_value=-1e9, max_value=-0.01, allow_nan=False, allow_infinity=False),
)
@settings(max_examples=100)
def test_negative_monetary_field_produces_error_tax_wizard(
    basic_salary, is_metro, field_to_negate, negative_value,
):
    """Any negative monetary field in TaxWizardInput must produce a validation error for that field.

    **Validates: Requirements 1.4**
    """
    kwargs = {
        "basic_salary": basic_salary,
        "hra_received": 0.0,
        "special_allowances": 0.0,
        "is_metro": is_metro,
        "rent_paid_monthly": 0.0,
        "ppf": 0.0, "elss": 0.0, "lic": 0.0, "nps": 0.0,
        "health_insurance_self": 0.0,
        "health_insurance_parents": 0.0,
        "home_loan_interest": 0.0,
        "education_loan_interest": 0.0,
    }
    kwargs[field_to_negate] = negative_value
    inp = TaxWizardInput(**kwargs)
    errors = inp.validate()
    assert any(field_to_negate in e for e in errors), \
        f"Expected error for {field_to_negate}={negative_value}, got: {errors}"


@given(
    monthly_income=st.floats(min_value=-1e9, max_value=0.0, allow_nan=False, allow_infinity=False),
)
@settings(max_examples=100)
def test_non_positive_monthly_income_produces_error(monthly_income):
    """monthly_income <= 0 must always produce a validation error.

    **Validates: Requirements 5.3**
    """
    inp = HealthQuestionnaireInput(
        monthly_income=monthly_income,
        monthly_expenses=0.0,
        emergency_fund=0.0,
        health_insurance=0.0,
        term_insurance=0.0,
        vehicle_insurance=0.0,
        age=30,
        retirement_target_age=60,
    )
    errors = inp.validate()
    assert any("monthly_income" in e for e in errors), \
        f"Expected monthly_income error for value {monthly_income}, got: {errors}"


@given(
    age=st.one_of(
        st.integers(min_value=-100, max_value=17),
        st.integers(min_value=101, max_value=200),
    ),
)
@settings(max_examples=100)
def test_invalid_age_produces_error(age):
    """age outside [18, 100] must produce a validation error.

    **Validates: Requirements 5.3**
    """
    inp = HealthQuestionnaireInput(
        monthly_income=50000.0,
        monthly_expenses=0.0,
        emergency_fund=0.0,
        health_insurance=0.0,
        term_insurance=0.0,
        vehicle_insurance=0.0,
        age=age,
        retirement_target_age=age + 10 if age < 100 else age + 1,
    )
    errors = inp.validate()
    assert any("age" in e for e in errors), \
        f"Expected age error for value {age}, got: {errors}"


@given(
    age=st.integers(min_value=18, max_value=100),
    offset=st.integers(min_value=-50, max_value=0),
)
@settings(max_examples=100)
def test_retirement_age_not_greater_than_age_produces_error(age, offset):
    """retirement_target_age <= age must produce a validation error.

    **Validates: Requirements 5.3**
    """
    retirement_target_age = age + offset
    inp = HealthQuestionnaireInput(
        monthly_income=50000.0,
        monthly_expenses=0.0,
        emergency_fund=0.0,
        health_insurance=0.0,
        term_insurance=0.0,
        vehicle_insurance=0.0,
        age=age,
        retirement_target_age=retirement_target_age,
    )
    errors = inp.validate()
    assert any("retirement_target_age" in e for e in errors), \
        f"Expected retirement_target_age error for age={age}, target={retirement_target_age}, got: {errors}"


@given(
    field_to_negate=st.sampled_from([
        "monthly_expenses", "emergency_fund",
        "health_insurance", "term_insurance", "vehicle_insurance",
        "tax_savings_this_year", "retirement_target_corpus",
    ]),
    negative_value=st.floats(min_value=-1e9, max_value=-0.01, allow_nan=False, allow_infinity=False),
)
@settings(max_examples=100)
def test_negative_monetary_field_produces_error_health(field_to_negate, negative_value):
    """Any negative monetary field in HealthQuestionnaireInput must produce a validation error.

    **Validates: Requirements 5.3**
    """
    kwargs = {
        "monthly_income": 50000.0,
        "monthly_expenses": 0.0,
        "emergency_fund": 0.0,
        "health_insurance": 0.0,
        "term_insurance": 0.0,
        "vehicle_insurance": 0.0,
        "age": 30,
        "retirement_target_age": 60,
    }
    kwargs[field_to_negate] = negative_value
    inp = HealthQuestionnaireInput(**kwargs)
    errors = inp.validate()
    assert any(field_to_negate in e for e in errors), \
        f"Expected error for {field_to_negate}={negative_value}, got: {errors}"


@given(
    key=st.sampled_from(["FD", "MF", "stocks", "PPF"]),
    negative_value=st.floats(min_value=-1e9, max_value=-0.01, allow_nan=False, allow_infinity=False),
)
@settings(max_examples=100)
def test_negative_investment_value_produces_error(key, negative_value):
    """Negative values in the investments dict must produce a validation error.

    **Validates: Requirements 5.3**
    """
    inp = HealthQuestionnaireInput(
        monthly_income=50000.0,
        monthly_expenses=0.0,
        emergency_fund=0.0,
        health_insurance=0.0,
        term_insurance=0.0,
        vehicle_insurance=0.0,
        investments={key: negative_value},
        age=30,
        retirement_target_age=60,
    )
    errors = inp.validate()
    assert any(f"investments[{key}]" in e for e in errors), \
        f"Expected investments error for {key}={negative_value}, got: {errors}"


@given(
    key=st.sampled_from(["home", "car", "personal", "credit_card"]),
    negative_value=st.floats(min_value=-1e9, max_value=-0.01, allow_nan=False, allow_infinity=False),
)
@settings(max_examples=100)
def test_negative_loan_value_produces_error(key, negative_value):
    """Negative values in the loans dict must produce a validation error.

    **Validates: Requirements 5.3**
    """
    inp = HealthQuestionnaireInput(
        monthly_income=50000.0,
        monthly_expenses=0.0,
        emergency_fund=0.0,
        health_insurance=0.0,
        term_insurance=0.0,
        vehicle_insurance=0.0,
        loans={key: negative_value},
        age=30,
        retirement_target_age=60,
    )
    errors = inp.validate()
    assert any(f"loans[{key}]" in e for e in errors), \
        f"Expected loans error for {key}={negative_value}, got: {errors}"
