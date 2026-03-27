"""Money Health Score UI page — questionnaire, radar chart, actions, peer comparison."""

import streamlit as st
import plotly.graph_objects as go

from models.schemas import HealthQuestionnaireInput
from engines.health_score import (
    compute_emergency_score,
    compute_insurance_score,
    compute_diversification_score,
    compute_debt_score,
    compute_tax_efficiency_score,
    compute_retirement_score,
    compute_overall_score,
)
from agents.advisor import generate_health_actions
from config.tax_rules import (
    SECTION_80C_LIMIT,
    SECTION_80D_SELF_LIMIT,
    SECTION_80D_PARENTS_LIMIT,
    SECTION_80CCD_1B_LIMIT,
    SECTION_24B_LIMIT,
    PEER_BENCHMARKS,
)

# Sum of all major deduction limits for tax efficiency scoring
_MAX_DEDUCTIONS = (
    SECTION_80C_LIMIT + SECTION_80D_SELF_LIMIT + SECTION_80D_PARENTS_LIMIT
    + SECTION_80CCD_1B_LIMIT + SECTION_24B_LIMIT
)

_DIMENSION_LABELS = {
    "emergency_preparedness": "Emergency Preparedness",
    "insurance_coverage": "Insurance Coverage",
    "investment_diversification": "Investment Diversification",
    "debt_health": "Debt Health",
    "tax_efficiency": "Tax Efficiency",
    "retirement_readiness": "Retirement Readiness",
}


def _get_peer_score(age: int, monthly_income: float) -> float:
    """Look up peer benchmark score by age bracket and income bracket."""
    annual_income = monthly_income * 12
    if annual_income < 500_000:
        bracket = "low"
    elif annual_income < 1_500_000:
        bracket = "mid"
    else:
        bracket = "high"

    for (age_lo, age_hi, inc_bracket), score in PEER_BENCHMARKS.items():
        if age_lo <= age < age_hi and inc_bracket == bracket:
            return float(score)
    return 55.0  # default if no bracket matches


def _build_radar_chart(dimension_scores: dict[str, float]) -> go.Figure:
    """Build a Plotly radar chart for the 6 dimension scores."""
    labels = [_DIMENSION_LABELS.get(k, k) for k in dimension_scores]
    values = list(dimension_scores.values())
    # Close the polygon
    labels_closed = labels + [labels[0]]
    values_closed = values + [values[0]]

    fig = go.Figure(
        data=go.Scatterpolar(
            r=values_closed,
            theta=labels_closed,
            fill="toself",
            name="Your Score",
        )
    )
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=False,
        margin=dict(l=60, r=60, t=40, b=40),
    )
    return fig


def render_health_score() -> None:
    """Render the Money Health Score page."""
    st.title("💰 Money Health Score")
    st.write("Answer a short questionnaire to get your financial wellness score.")

    prev = st.session_state.get("health_inputs", {})

    with st.form("health_form"):
        st.subheader("Income & Expenses")
        icol1, icol2, icol3 = st.columns(3)
        with icol1:
            monthly_income = st.number_input(
                "Monthly Income (₹)", min_value=0.0, step=5000.0,
                value=prev.get("monthly_income", 0.0),
            )
        with icol2:
            monthly_expenses = st.number_input(
                "Monthly Expenses (₹)", min_value=0.0, step=5000.0,
                value=prev.get("monthly_expenses", 0.0),
            )
        with icol3:
            emergency_fund = st.number_input(
                "Emergency Fund (₹)", min_value=0.0, step=10000.0,
                value=prev.get("emergency_fund", 0.0),
            )

        st.subheader("Insurance Coverage")
        ins1, ins2, ins3 = st.columns(3)
        with ins1:
            health_insurance = st.number_input(
                "Health Insurance Cover (₹)", min_value=0.0, step=100000.0,
                value=prev.get("health_insurance", 0.0),
            )
        with ins2:
            term_insurance = st.number_input(
                "Term Insurance Cover (₹)", min_value=0.0, step=100000.0,
                value=prev.get("term_insurance", 0.0),
            )
        with ins3:
            vehicle_insurance = st.number_input(
                "Vehicle Insurance (₹)", min_value=0.0, step=5000.0,
                value=prev.get("vehicle_insurance", 0.0),
            )

        st.subheader("Investments")
        inv1, inv2, inv3 = st.columns(3)
        with inv1:
            fd = st.number_input("Fixed Deposits (₹)", min_value=0.0, step=10000.0,
                                 value=prev.get("fd", 0.0))
            ppf = st.number_input("PPF (₹)", min_value=0.0, step=10000.0,
                                  value=prev.get("ppf", 0.0))
        with inv2:
            mf = st.number_input("Mutual Funds (₹)", min_value=0.0, step=10000.0,
                                 value=prev.get("mf", 0.0))
            nps = st.number_input("NPS (₹)", min_value=0.0, step=10000.0,
                                  value=prev.get("nps", 0.0))
        with inv3:
            stocks = st.number_input("Stocks (₹)", min_value=0.0, step=10000.0,
                                     value=prev.get("stocks", 0.0))
            real_estate = st.number_input("Real Estate (₹)", min_value=0.0, step=100000.0,
                                          value=prev.get("real_estate", 0.0))

        st.subheader("Loans (Monthly EMI)")
        lo1, lo2, lo3, lo4 = st.columns(4)
        with lo1:
            home_loan = st.number_input("Home Loan EMI (₹)", min_value=0.0, step=1000.0,
                                        value=prev.get("home_loan", 0.0))
        with lo2:
            car_loan = st.number_input("Car Loan EMI (₹)", min_value=0.0, step=1000.0,
                                       value=prev.get("car_loan", 0.0))
        with lo3:
            personal_loan = st.number_input("Personal Loan EMI (₹)", min_value=0.0, step=1000.0,
                                            value=prev.get("personal_loan", 0.0))
        with lo4:
            credit_card = st.number_input("Credit Card EMI (₹)", min_value=0.0, step=1000.0,
                                          value=prev.get("credit_card", 0.0))

        st.subheader("Tax & Retirement")
        tr1, tr2, tr3, tr4 = st.columns(4)
        with tr1:
            tax_savings = st.number_input(
                "Tax Savings This Year (₹)", min_value=0.0, step=10000.0,
                value=prev.get("tax_savings", 0.0),
            )
        with tr2:
            age = st.number_input("Age", min_value=18, max_value=100, step=1,
                                  value=prev.get("age", 30))
        with tr3:
            retirement_age = st.number_input(
                "Target Retirement Age", min_value=19, max_value=100, step=1,
                value=prev.get("retirement_age", 60),
            )
        with tr4:
            retirement_corpus = st.number_input(
                "Target Retirement Corpus (₹)", min_value=0.0, step=500000.0,
                value=prev.get("retirement_corpus", 0.0),
            )

        submitted = st.form_submit_button("Calculate Health Score")

    if not submitted:
        if st.session_state.get("health_results"):
            _display_results(st.session_state.health_results)
        return

    # Persist inputs
    st.session_state.health_inputs = {
        "monthly_income": monthly_income, "monthly_expenses": monthly_expenses,
        "emergency_fund": emergency_fund, "health_insurance": health_insurance,
        "term_insurance": term_insurance, "vehicle_insurance": vehicle_insurance,
        "fd": fd, "mf": mf, "stocks": stocks, "ppf": ppf, "nps": nps,
        "real_estate": real_estate, "home_loan": home_loan, "car_loan": car_loan,
        "personal_loan": personal_loan, "credit_card": credit_card,
        "tax_savings": tax_savings, "age": age, "retirement_age": retirement_age,
        "retirement_corpus": retirement_corpus,
    }

    investments = {"FD": fd, "MF": mf, "Stocks": stocks, "PPF": ppf, "NPS": nps, "Real Estate": real_estate}
    loans = {"home_loan": home_loan, "car_loan": car_loan, "personal_loan": personal_loan, "credit_card": credit_card}

    health_input = HealthQuestionnaireInput(
        monthly_income=monthly_income,
        monthly_expenses=monthly_expenses,
        emergency_fund=emergency_fund,
        health_insurance=health_insurance,
        term_insurance=term_insurance,
        vehicle_insurance=vehicle_insurance,
        investments=investments,
        loans=loans,
        tax_savings_this_year=tax_savings,
        age=age,
        retirement_target_age=retirement_age,
        retirement_target_corpus=retirement_corpus,
    )

    errors = health_input.validate()
    if errors:
        for err in errors:
            st.error(err)
        return

    # --- Compute dimension scores ---
    total_emi = sum(loans.values())
    has_high_interest = (personal_loan > 0) or (credit_card > 0)
    current_corpus = ppf + nps + mf + stocks + fd
    monthly_savings = max(0.0, monthly_income - monthly_expenses)

    dimension_scores = {
        "emergency_preparedness": compute_emergency_score(emergency_fund, monthly_expenses),
        "insurance_coverage": compute_insurance_score(health_insurance, term_insurance, monthly_income * 12),
        "investment_diversification": compute_diversification_score(investments),
        "debt_health": compute_debt_score(total_emi, monthly_income, has_high_interest),
        "tax_efficiency": compute_tax_efficiency_score(tax_savings, _MAX_DEDUCTIONS),
        "retirement_readiness": compute_retirement_score(
            current_corpus, retirement_corpus, age, retirement_age, monthly_savings,
        ),
    }

    overall = compute_overall_score(dimension_scores)
    actions = generate_health_actions(dimension_scores, overall, {"age": age})
    peer_score = _get_peer_score(age, monthly_income)

    results = {
        "overall": overall,
        "dimension_scores": dimension_scores,
        "actions": actions,
        "peer_score": peer_score,
    }
    st.session_state.health_results = results
    _display_results(results)


def _display_results(results: dict) -> None:
    """Display health score results."""
    overall = results["overall"]
    dimension_scores = results["dimension_scores"]
    actions = results["actions"]
    peer_score = results["peer_score"]

    # --- Overall score ---
    st.subheader("Your Financial Health Score")
    score_col, chart_col = st.columns([1, 2])
    with score_col:
        color = "#28a745" if overall >= 70 else "#ffc107" if overall >= 40 else "#dc3545"
        st.markdown(
            f"<h1 style='text-align:center; color:{color}; font-size:5rem;'>"
            f"{overall:.0f}</h1>"
            f"<p style='text-align:center;'>out of 100</p>",
            unsafe_allow_html=True,
        )

    # --- Radar chart ---
    with chart_col:
        fig = _build_radar_chart(dimension_scores)
        st.plotly_chart(fig, width="stretch")

    # --- Top 3 action items ---
    st.subheader("🎯 Top 3 Action Items")
    for i, action in enumerate(actions[:3], 1):
        st.info(f"**{i}.** {action}")

    # --- Peer comparison ---
    st.subheader("👥 Peer Comparison")
    diff = overall - peer_score
    if diff >= 0:
        st.success(
            f"Your score ({overall:.0f}) is **{diff:.0f} points above** "
            f"the average ({peer_score:.0f}) for your age and income group."
        )
    else:
        st.warning(
            f"Your score ({overall:.0f}) is **{abs(diff):.0f} points below** "
            f"the average ({peer_score:.0f}) for your age and income group."
        )
