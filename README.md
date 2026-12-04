# FinPilot AI – Financial Analysis & Automation Ecosystem

**FinPilot AI** is an early-stage project to explore practical AI-powered financial analysis, workflow automation and business intelligence.

## Project 01: Financial Statement Analysis Engine

This first prototype accepts a standardised CSV containing current-period and prior-period financial statement figures. It calculates selected profitability, liquidity and solvency ratios, compares periods, displays a chart, generates rule-based observations and allows the user to download a summary.

### Current capabilities

- Revenue growth
- Gross profit, EBITDA and net profit margins
- Current ratio and quick ratio
- Debt-equity ratio
- Total liabilities to assets
- Return on equity
- Working capital
- Period comparison chart
- Rule-based observations
- Downloadable Markdown summary

### Important limitations

- This is a prototype, not an audit, assurance, credit-rating or investment tool.
- It expects the supplied standardised CSV format. It does not yet extract data from arbitrary PDFs or Excel statements.
- Calculations depend on the accuracy, classification and consistency of user-entered figures.
- Ratios need context: industry, accounting policies, seasonality, related-party balances, asset quality and cash-flow timing can materially affect interpretation.
- Use synthetic or anonymised information during development. Do not upload confidential client data to an unapproved environment.
- The current prototype has no login, database, encryption layer, audit trail or multi-user access controls. Do not deploy it for live client use.

## Technology

- Python
- Streamlit
- Pandas
- Plotly

## Run locally

1. Install Python 3.10 or newer.
2. Download and extract this repository.
3. Open the extracted folder in Visual Studio Code.
4. Open the VS Code terminal.
5. Create a virtual environment:

   ```bash
   python -m venv .venv
   ```

6. Activate it:

   **Windows PowerShell**
   ```powershell
   .venv\Scripts\Activate.ps1
   ```

   **Windows Command Prompt**
   ```bat
   .venv\Scripts\activate.bat
   ```

7. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

8. Start the application:

   ```bash
   streamlit run app.py
   ```

9. The app should open in your browser. If it does not, open the local URL printed in the terminal (usually `http://localhost:8501`).

## Input file format

Use `data/financial_input_template.csv`.

Required columns:

- `metric`
- `current_period`
- `prior_period`

Each metric must appear once. Enter numeric values in the same currency and unit for both periods. Use `0` where a metric is not applicable, and understand that ratios with zero denominators will display as N/A.

## Roadmap

- [x] Prototype financial ratio engine
- [x] Period comparison and visualisation
- [x] Rule-based observations
- [ ] Excel input and validation
- [ ] PDF financial statement extraction with review controls
- [ ] Cash-flow analysis and working-capital cycle
- [ ] AI-assisted narrative with source traceability and human approval
- [ ] Reconciliation and exception-detection agent
- [ ] MIS reporting agent
- [ ] Role-based access, secure storage and audit logs
- [ ] Cross-department workflow orchestration

## Responsible development principles

- Human review for consequential outputs.
- Clear distinction between source figures, calculated results and AI-generated commentary.
- Explainable formulas and traceable inputs.
- Data minimisation and confidentiality by design.
- No unsupported claims about accuracy or guaranteed outcomes.

## Licence

No licence has been selected yet. Add a licence only after deciding how you want others to use, modify and distribute this project.
