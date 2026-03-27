"""Tax Wizard UI page — input form, regime comparison, deductions, and AI advice."""

import streamlit as st
import pandas as pd

from models.schemas import TaxWizardInput
from engines.tax_computation import (
    compute_old_regime_tax,
    compute_new_regime_tax,
    compute_hra_exemption,
    compare_regimes,
)
from engines.deduction_finder import find_missed_deductions, compute_total_deductions
from agents.advisor import (
    generate_tax_advice,
    generate_investment_recommendations,
)
from config.tax_rules import (
    SECTION_80C_LIMIT,
    SECTION_80D_SELF_LIMIT,
    SECTION_80D_PARENTS_LIMIT,
    SECTION_80CCD_1B_LIMIT,
    SECTION_24B_LIMIT,
)


def render_tax_wizard() -> None:
    """Render the Tax Wizard page."""
    st.title("🧾 Tax Wizard — FY 2025-26")
    st.write("Enter your salary and investment details to compare tax regimes.")

    # --- Restore previous inputs from session state ---
    prev = st.session_state.get("tax_wizard_inputs", {})

    with st.form("tax_wizard_form"):
        st.subheader("Salary Structure")
        col1, col2, col3 = st.columns(3)
        with col1:
            basic_salary = st.number_input(
                "Basic Salary (annual ₹)", min_value=0.0, step=10000.0,
                value=prev.get("basic_salary", 0.0),
            )
        with col2:
            hra_received = st.number_input(
                "HRA Received (annual ₹)", min_value=0.0, step=5000.0,
                value=prev.get("hra_received", 0.0),
            )
        with col3:
            special_allowances = st.number_input(
                "Special Allowances (annual ₹)", min_value=0.0, step=5000.0,
                value=prev.get("special_allowances", 0.0),
            )

        st.subheader("Housing")
        hcol1, hcol2 = st.columns(2)
        with hcol1:
            is_metro = st.selectbox(
                "City Type",
                options=["Metro", "Non-Metro"],
                index=0 if prev.get("is_metro", True) else 1,
            )
        with hcol2:
            rent_paid_monthly = st.number_input(
                "Rent Paid (monthly ₹)", min_value=0.0, step=1000.0,
                value=prev.get("rent_paid_monthly", 0.0),
            )

        st.subheader("Investments & Deductions")
        icol1, icol2, icol3 = st.columns(3)
        with icol1:
            ppf = st.number_input(
                "PPF (₹)", min_value=0.0, step=5000.0,
                value=prev.get("ppf", 0.0),
            )
            nps = st.number_input(
                "NPS (₹)", min_value=0.0, step=5000.0,
                value=prev.get("nps", 0.0),
            )
        with icol2:
            elss = st.number_input(
                "ELSS (₹)", min_value=0.0, step=5000.0,
                value=prev.get("elss", 0.0),
            )
            health_insurance_self = st.number_input(
                "Health Insurance — Self (₹)", min_value=0.0, step=1000.0,
                value=prev.get("health_insurance_self", 0.0),
            )
        with icol3:
            lic = st.number_input(
                "LIC Premium (₹)", min_value=0.0, step=5000.0,
                value=prev.get("lic", 0.0),
            )
            health_insurance_parents = st.number_input(
                "Health Insurance — Parents (₹)", min_value=0.0, step=1000.0,
                value=prev.get("health_insurance_parents", 0.0),
            )

        st.subheader("Loans")
        lcol1, lcol2 = st.columns(2)
        with lcol1:
            home_loan_interest = st.number_input(
                "Home Loan Interest (annual ₹)", min_value=0.0, step=5000.0,
                value=prev.get("home_loan_interest", 0.0),
            )
        with lcol2:
            education_loan_interest = st.number_input(
                "Education Loan Interest (annual ₹)", min_value=0.0, step=1000.0,
                value=prev.get("education_loan_interest", 0.0),
            )

        submitted = st.form_submit_button("Calculate Taxes")

    if not submitted:
        # Show previous results if available
        if st.session_state.get("tax_wizard_results"):
            _display_results(st.session_state.tax_wizard_results)
        return

    # --- Build input model ---
    tax_input = TaxWizardInput(
        basic_salary=basic_salary,
        hra_received=hra_received,
        special_allowances=special_allowances,
        is_metro=(is_metro == "Metro"),
        rent_paid_monthly=rent_paid_monthly,
        ppf=ppf,
        elss=elss,
        lic=lic,
        nps=nps,
        health_insurance_self=health_insurance_self,
        health_insurance_parents=health_insurance_parents,
        home_loan_interest=home_loan_interest,
        education_loan_interest=education_loan_interest,
    )

    # Persist inputs in session state
    st.session_state.tax_wizard_inputs = {
        "basic_salary": basic_salary,
        "hra_received": hra_received,
        "special_allowances": special_allowances,
        "is_metro": (is_metro == "Metro"),
        "rent_paid_monthly": rent_paid_monthly,
        "ppf": ppf, "elss": elss, "lic": lic, "nps": nps,
        "health_insurance_self": health_insurance_self,
        "health_insurance_parents": health_insurance_parents,
        "home_loan_interest": home_loan_interest,
        "education_loan_interest": education_loan_interest,
    }

    # --- Validate ---
    errors = tax_input.validate()
    if errors:
        for err in errors:
            st.error(err)
        return

    # --- Compute ---
    gross_income = basic_salary + hra_received + special_allowances

    hra_exemption = compute_hra_exemption(
        basic_salary, hra_received, rent_paid_monthly * 12, tax_input.is_metro,
    )

    investments = {
        "80C": ppf + elss + lic,
        "80CCD_1B": nps,
        "80D_self": health_insurance_self,
        "80D_parents": health_insurance_parents,
        "24B": home_loan_interest,
        "80E": education_loan_interest,
    }
    section_limits = {
        "80C": SECTION_80C_LIMIT,
        "80CCD_1B": SECTION_80CCD_1B_LIMIT,
        "80D_self": SECTION_80D_SELF_LIMIT,
        "80D_parents": SECTION_80D_PARENTS_LIMIT,
        "24B": SECTION_24B_LIMIT,
    }

    total_deductions = compute_total_deductions(investments, hra_exemption)
    missed = find_missed_deductions(investments, section_limits)

    old_tax = compute_old_regime_tax(gross_income, total_deductions)
    new_tax = compute_new_regime_tax(gross_income)
    comparison = compare_regimes(old_tax, new_tax)

    # AI advice & recommendations
    tax_results_dict = {"total_deductions": total_deductions}
    advice = generate_tax_advice(tax_results_dict, missed, comparison)
    recommendations = generate_investment_recommendations(missed)

    results = {
        "comparison": comparison,
        "missed": missed,
        "recommendations": recommendations,
        "advice": advice,
        "hra_exemption": hra_exemption,
        "total_deductions": total_deductions,
    }
    st.session_state.tax_wizard_results = results
    _display_results(results)


def _display_results(results: dict) -> None:
    """Display computed tax results."""
    comparison = results["comparison"]
    missed = results["missed"]
    recommendations = results["recommendations"]
    advice = results["advice"]

    # --- Regime comparison table ---
    st.subheader("📊 Regime Comparison")
    comp_df = pd.DataFrame({
        "Regime": ["Old Regime", "New Regime"],
        "Tax Liability (₹)": [
            f"₹{comparison['old_tax']:,.0f}",
            f"₹{comparison['new_tax']:,.0f}",
        ],
    })
    recommended = comparison["recommended_regime"]
    st.table(comp_df)
    savings = comparison["savings"]
    st.success(
        f"✅ **{recommended.title()} Regime** is better for you — "
        f"you save ₹{savings:,.0f}!"
    )

    # --- Missed deductions ---
    if missed:
        st.subheader("🔍 Missed Deductions")
        for d in missed:
            st.warning(
                f"**Section {d['section']}**: ₹{d['missed_amount']:,.0f} unclaimed "
                f"(claimed ₹{d['claimed']:,.0f} of ₹{d['limit']:,.0f} limit)"
            )

    # --- Investment recommendations ---
    if recommendations:
        st.subheader("💡 Investment Recommendations")
        for rec in recommendations:
            with st.expander(f"{rec['name']} — Section {rec['section']}"):
                st.write(f"**Max Deductible:** ₹{rec['max_deductible']:,.0f}")
                st.write(f"**Lock-in Period:** {rec['lock_in_period']}")
                st.write(f"**Expected Returns:** {rec['expected_return_range']}")

    # --- AI summary ---
    st.subheader("🤖 AI Tax Advice")
    st.info(advice)
