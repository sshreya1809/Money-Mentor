"""Advisor agent — Gemini API integration with rule-based fallback.

Generates personalized financial advice using Google Gemini API (free tier).
When the API is unavailable, falls back to deterministic rule-based logic.

Privacy: prompts sent to Gemini contain ONLY computed results and aggregated
metrics — never raw salary, personal investment amounts, or other PII.
"""

from __future__ import annotations

import os
from typing import Any

# Investment product database for recommendation generation
_INVESTMENT_PRODUCTS: dict[str, list[dict[str, Any]]] = {
    "80C": [
        {
            "name": "Public Provident Fund (PPF)",
            "section": "80C",
            "max_deductible": 150_000,
            "lock_in_period": "15 years",
            "expected_return_range": "7.0%-7.5%",
        },
        {
            "name": "Equity Linked Savings Scheme (ELSS)",
            "section": "80C",
            "max_deductible": 150_000,
            "lock_in_period": "3 years",
            "expected_return_range": "10%-15%",
        },
        {
            "name": "Life Insurance (LIC)",
            "section": "80C",
            "max_deductible": 150_000,
            "lock_in_period": "5 years",
            "expected_return_range": "5%-6%",
        },
    ],
    "80CCD_1B": [
        {
            "name": "National Pension System (NPS) - Tier I",
            "section": "80CCD(1B)",
            "max_deductible": 50_000,
            "lock_in_period": "Until retirement (60)",
            "expected_return_range": "8%-10%",
        },
    ],
    "80D_self": [
        {
            "name": "Health Insurance (Self & Family)",
            "section": "80D",
            "max_deductible": 25_000,
            "lock_in_period": "1 year (annual premium)",
            "expected_return_range": "N/A (risk cover)",
        },
    ],
    "80D_parents": [
        {
            "name": "Health Insurance (Parents)",
            "section": "80D",
            "max_deductible": 25_000,
            "lock_in_period": "1 year (annual premium)",
            "expected_return_range": "N/A (risk cover)",
        },
    ],
    "24B": [
        {
            "name": "Home Loan Interest Deduction",
            "section": "24(b)",
            "max_deductible": 200_000,
            "lock_in_period": "Loan tenure",
            "expected_return_range": "N/A (interest saving)",
        },
    ],
    "80E": [
        {
            "name": "Education Loan Interest Deduction",
            "section": "80E",
            "max_deductible": 0,  # No upper limit
            "lock_in_period": "Loan tenure (max 8 years)",
            "expected_return_range": "N/A (interest saving)",
        },
    ],
}

# Dimension display names for readable output
_DIMENSION_LABELS: dict[str, str] = {
    "emergency_preparedness": "Emergency Preparedness",
    "insurance_coverage": "Insurance Coverage",
    "investment_diversification": "Investment Diversification",
    "debt_health": "Debt Health",
    "tax_efficiency": "Tax Efficiency",
    "retirement_readiness": "Retirement Readiness",
}


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _get_secret(key: str) -> str:
    """Get a secret from env vars or Streamlit secrets (for Cloud deployment)."""
    val = os.environ.get(key, "")
    if val:
        return val
    try:
        import streamlit as st
        return st.secrets.get(key, "")
    except Exception:
        return ""


def _call_llm(prompt: str) -> str | None:
    """Call LLM API with the given prompt.

    Supports SambaNova (SAMBANOVA_API_KEY) and Google Gemini (GEMINI_API_KEY).
    SambaNova is tried first. Returns generated text on success, or None on failure.
    """
    # Try SambaNova first (OpenAI-compatible API)
    sambanova_key = _get_secret("SAMBANOVA_API_KEY")
    if sambanova_key:
        try:
            from openai import OpenAI

            client = OpenAI(
                api_key=sambanova_key,
                base_url="https://api.sambanova.ai/v1",
            )
            response = client.chat.completions.create(
                model="Meta-Llama-3.3-70B-Instruct",
                messages=[
                    {"role": "system", "content": "You are a friendly Indian financial advisor. Be concise and actionable."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.7,
                max_tokens=1024,
            )
            if response.choices and response.choices[0].message.content:
                return response.choices[0].message.content.strip()
        except Exception:
            pass  # Fall through to Gemini or fallback

    # Try Gemini as secondary option
    gemini_key = _get_secret("GEMINI_API_KEY")
    if gemini_key:
        try:
            import google.generativeai as genai  # type: ignore[import-untyped]

            genai.configure(api_key=gemini_key)
            model = genai.GenerativeModel("gemini-2.0-flash")
            response = model.generate_content(prompt, request_options={"timeout": 15})
            if response and response.text:
                return response.text.strip()
        except Exception:
            pass

    return None


def _build_tax_prompt(
    tax_results: dict,
    missed_deductions: list[dict],
    regime_comparison: dict,
) -> str:
    """Build a Gemini prompt using ONLY computed/aggregated data.

    The prompt must NOT contain raw salary, raw investment amounts, or
    other personal financial details — only computed results.
    """
    recommended = regime_comparison.get("recommended_regime", "unknown")
    savings = regime_comparison.get("savings", 0)
    old_tax = regime_comparison.get("old_tax", 0)
    new_tax = regime_comparison.get("new_tax", 0)

    missed_summary = ""
    for d in missed_deductions:
        section = d.get("section", "")
        missed_amt = d.get("missed_amount", 0)
        missed_summary += f"  - Section {section}: ₹{missed_amt:,.0f} unclaimed\n"

    if not missed_summary:
        missed_summary = "  - No missed deductions identified.\n"

    total_deductions = tax_results.get("total_deductions", 0)

    return (
        "You are a friendly Indian tax advisor. Based on the following computed "
        "tax analysis results, provide plain-English advice in 3-4 short paragraphs. "
        "Do NOT ask for more information.\n\n"
        f"Computed Results:\n"
        f"- Old regime tax liability: ₹{old_tax:,.0f}\n"
        f"- New regime tax liability: ₹{new_tax:,.0f}\n"
        f"- Recommended regime: {recommended}\n"
        f"- Potential savings by switching: ₹{savings:,.0f}\n"
        f"- Total deductions claimed: ₹{total_deductions:,.0f}\n\n"
        f"Missed Deduction Opportunities:\n{missed_summary}\n"
        "Provide actionable advice on which regime to choose and how to "
        "utilise the missed deductions."
    )


def _build_health_prompt(
    dimension_scores: dict[str, float],
    overall_score: float,
    user_profile: dict,
) -> str:
    """Build a Gemini prompt using ONLY aggregated scores.

    The prompt must NOT contain raw income, savings amounts, or other
    personal financial details — only dimension scores and overall score.
    """
    score_lines = ""
    for dim, score in dimension_scores.items():
        label = _DIMENSION_LABELS.get(dim, dim)
        score_lines += f"  - {label}: {score:.0f}/100\n"

    age = user_profile.get("age", "unknown")

    return (
        "You are a friendly Indian financial wellness advisor. Based on the "
        "following financial health scores, provide exactly 3 actionable items "
        "the user should prioritise. Each item should be 1-2 sentences. "
        "Do NOT ask for more information.\n\n"
        f"Overall Financial Health Score: {overall_score:.0f}/100\n"
        f"Age group: {age}\n\n"
        f"Dimension Scores:\n{score_lines}\n"
        "Focus your 3 action items on the weakest dimensions."
    )


# ---------------------------------------------------------------------------
# Rule-based fallback helpers
# ---------------------------------------------------------------------------


def _fallback_tax_advice(
    tax_results: dict,
    missed_deductions: list[dict],
    regime_comparison: dict,
) -> str:
    """Generate rule-based tax advice when Gemini API is unavailable."""
    recommended = regime_comparison.get("recommended_regime", "new")
    savings = regime_comparison.get("savings", 0)
    old_tax = regime_comparison.get("old_tax", 0)
    new_tax = regime_comparison.get("new_tax", 0)

    parts: list[str] = []

    # Regime recommendation
    if recommended == "old":
        parts.append(
            f"Based on your tax profile, the Old Regime is more beneficial for you. "
            f"Your tax under the old regime is ₹{old_tax:,.0f} compared to "
            f"₹{new_tax:,.0f} under the new regime, saving you ₹{savings:,.0f}."
        )
    else:
        parts.append(
            f"Based on your tax profile, the New Regime is more beneficial for you. "
            f"Your tax under the new regime is ₹{new_tax:,.0f} compared to "
            f"₹{old_tax:,.0f} under the old regime, saving you ₹{savings:,.0f}."
        )

    # Missed deductions
    if missed_deductions:
        total_missed = sum(d.get("missed_amount", 0) for d in missed_deductions)
        sections = ", ".join(d.get("section", "") for d in missed_deductions)
        parts.append(
            f"You have ₹{total_missed:,.0f} in unclaimed deductions across "
            f"sections: {sections}. Consider investing in tax-saving instruments "
            f"to utilise these deductions fully."
        )
    else:
        parts.append(
            "Great job! You have fully utilised all available tax deductions."
        )

    return " ".join(parts)


def _fallback_health_actions(
    dimension_scores: dict[str, float],
    overall_score: float,
    user_profile: dict,
) -> list[str]:
    """Generate rule-based action items targeting the 3 lowest-scoring dimensions."""
    # Sort dimensions by score ascending → weakest first
    sorted_dims = sorted(dimension_scores.items(), key=lambda x: x[1])

    # Take the 3 lowest-scoring dimensions
    bottom_3 = sorted_dims[:3]

    action_templates: dict[str, str] = {
        "emergency_preparedness": (
            "Build your emergency fund to cover at least 6 months of expenses. "
            "Start a recurring deposit or liquid fund SIP to grow it steadily."
        ),
        "insurance_coverage": (
            "Review your insurance coverage. Ensure you have adequate health "
            "insurance and a term life cover of at least 5x your annual income."
        ),
        "investment_diversification": (
            "Diversify your investment portfolio across multiple asset classes "
            "such as equity mutual funds, PPF, NPS, and fixed deposits."
        ),
        "debt_health": (
            "Focus on reducing high-interest debt first (credit cards, personal "
            "loans). Aim to keep total EMIs below 40% of your monthly income."
        ),
        "tax_efficiency": (
            "Maximise your tax-saving investments under Section 80C, 80D, and "
            "80CCD(1B) to reduce your tax liability."
        ),
        "retirement_readiness": (
            "Increase your retirement savings. Consider starting or increasing "
            "your NPS and PPF contributions to build a larger retirement corpus."
        ),
    }

    actions: list[str] = []
    for dim, _score in bottom_3:
        template = action_templates.get(
            dim,
            f"Improve your {_DIMENSION_LABELS.get(dim, dim)} score by taking "
            f"targeted financial actions in this area.",
        )
        actions.append(template)

    return actions


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def generate_tax_advice(
    tax_results: dict,
    missed_deductions: list[dict],
    regime_comparison: dict,
) -> str:
    """Generate plain-English tax advice.

    Calls Gemini API first; falls back to rule-based advice on failure.

    Args:
        tax_results: Dict with total_deductions and other computed values.
        missed_deductions: List of dicts with section, claimed, limit, missed_amount.
        regime_comparison: Dict from compare_regimes() with old_tax, new_tax,
            recommended_regime, savings.

    Returns:
        Non-empty advice string.
    """
    prompt = _build_tax_prompt(tax_results, missed_deductions, regime_comparison)
    result = _call_llm(prompt)
    if result:
        return result
    return _fallback_tax_advice(tax_results, missed_deductions, regime_comparison)


def generate_health_actions(
    dimension_scores: dict[str, float],
    overall_score: float,
    user_profile: dict,
) -> list[str]:
    """Generate top 3 action items for financial health improvement.

    Calls Gemini API first; falls back to rule-based actions on failure.

    Args:
        dimension_scores: Dict mapping dimension name to score (0-100).
        overall_score: Overall health score (0-100).
        user_profile: Dict with user metadata (e.g. age).

    Returns:
        List of exactly 3 action item strings.
    """
    prompt = _build_health_prompt(dimension_scores, overall_score, user_profile)
    result = _call_llm(prompt)
    if result:
        # Parse API response into individual action items
        lines = [line.strip() for line in result.split("\n") if line.strip()]
        # Filter to lines that look like action items (numbered or bulleted)
        actions = []
        for line in lines:
            cleaned = line.lstrip("0123456789.-•*) ").strip()
            if cleaned:
                actions.append(cleaned)
        # Return exactly 3
        if len(actions) >= 3:
            return actions[:3]
        # If API returned fewer than 3, supplement with fallback
        fallback = _fallback_health_actions(dimension_scores, overall_score, user_profile)
        while len(actions) < 3 and fallback:
            actions.append(fallback.pop(0))
        return actions[:3]

    return _fallback_health_actions(dimension_scores, overall_score, user_profile)


def generate_investment_recommendations(
    missed_deductions: list[dict],
) -> list[dict]:
    """Generate ranked investment recommendations for unclaimed deductions.

    This is purely rule-based — maps missed deduction sections to known
    investment products with their characteristics.

    Args:
        missed_deductions: List of dicts with section, claimed, limit,
            missed_amount keys.

    Returns:
        List of recommendation dicts, each with: name, section,
        max_deductible, lock_in_period, expected_return_range.
    """
    recommendations: list[dict] = []
    seen_names: set[str] = set()

    for deduction in missed_deductions:
        section = deduction.get("section", "")
        products = _INVESTMENT_PRODUCTS.get(section, [])
        for product in products:
            if product["name"] not in seen_names:
                recommendations.append({
                    "name": product["name"],
                    "section": product["section"],
                    "max_deductible": product["max_deductible"],
                    "lock_in_period": product["lock_in_period"],
                    "expected_return_range": product["expected_return_range"],
                })
                seen_names.add(product["name"])

    return recommendations
