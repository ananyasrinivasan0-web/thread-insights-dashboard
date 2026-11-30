# Thread Insights — Retail Customer Intelligence

A six-view Streamlit analytics workspace built from the uploaded Women's E-Commerce Clothing Reviews dataset.

## Run
```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Workspace
- Overview — editorial landing page, current portfolio signals, department landscape and reviewer mix.
- Portfolio pulse — rating distribution, recommendation behaviour and department-level quality indicators.
- Customer segments — age cohorts, rating composition and advocacy comparisons.
- Category intelligence — department benchmarks, class-level opportunity map and watchlist.
- Review intelligence — VADER text sentiment, repeated phrases and review search.
- Strategic signals — dynamically generated investigation priorities and department matrix.

## Data and interpretation
- Uses the supplied 23,486-row CSV. The exported index column is dropped.
- Blank taxonomy and age values are retained as `Not stated` so default filters do not silently discard records.
- The dataset has no review date, transaction, return, inventory or revenue fields. The dashboard does not claim to measure time trends, sales or revenue.
- Review counts are feedback volume, not sales.
- Rating sentiment and text sentiment are separate measures.
- VADER is lexicon-based and may miss domain-specific language, sarcasm and context.
- Class-level watchlist uses a minimum of 20 rated reviews as a display guardrail, not a statistical significance test.

## Visual design
The interface uses the supplied palette: `#142030`, `#1E3442`, `#E9D8C8`, `#732553`, `#FF5C8D`, `#85A3B2`. The UI includes a custom editorial header, branded sidebar navigation, insight cards, enhanced Plotly charts, hover states and subtle page entrance animation.
