# AI Money Mentor 🇮🇳

A free, AI-powered personal finance assistant for the Indian market. Get tax optimization advice under both Old and New regimes (FY 2025-26) and a comprehensive financial wellness score — all at zero cost.

## Features

### 🧾 Tax Wizard
- Compute income tax under both Old and New regimes (FY 2025-26 slabs)
- Automatic HRA exemption calculation (metro / non-metro)
- Identify missed deductions across Sections 80C, 80D, 80CCD(1B), 80E, and 24(b)
- Personalized tax-saving investment recommendations
- AI-generated plain-English tax advice (powered by Google Gemini)

### 💰 Money Health Score
- Financial wellness score (0–100) across six dimensions:
  Emergency Preparedness, Insurance Coverage, Investment Diversification,
  Debt Health, Tax Efficiency, and Retirement Readiness
- Interactive radar chart visualization (Plotly)
- Top 3 personalized action items targeting your weakest areas
- Peer comparison by age and income bracket

## Setup

1. **Clone the repository**
   ```bash
   git clone <repo-url>
   cd ai-money-mentor
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set Gemini API key (optional)**
   ```bash
   export GEMINI_API_KEY="your-api-key-here"
   ```
   > The app works without an API key — it falls back to rule-based advice automatically.

4. **Run the application**
   ```bash
   streamlit run app.py
   ```

## Running Tests

```bash
pytest tests/ -v
```

Tests include both unit tests and property-based tests (via Hypothesis) covering tax computation, deduction finding, health scoring, and the advisor agent.

## Tech Stack

- **Frontend**: Streamlit
- **Charts**: Plotly
- **AI**: Google Gemini API (free tier) with rule-based fallback
- **Testing**: pytest + Hypothesis
- **Language**: Python 3.10+
