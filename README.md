# Thread Insights

A Streamlit dashboard that turns the [Women's E-Commerce Clothing Reviews](https://www.kaggle.com/datasets/nicapotato/womens-ecommerce-clothing-reviews)
dataset (23,486 reviews) into answers: what customers complain about, which products need attention first, and
whether a difference between two groups is real or just noise.

Live app: https://thread-insights-dashboard.streamlit.app/

## Run it

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The first visit tags every review and trains a small model (a few seconds). Both results are cached afterwards.
The app needs Python 3.11 or newer.

## Pages

| Page | What it answers |
|---|---|
| Overview | Headline numbers, the most frequent and the most damaging complaints, and where to look first |
| Products | Every product ranked by evidence of extra low ratings; click a row for its profile |
| Complaints and sizing | Complaints by product class, whether items run small or large, wording that sets low ratings apart, example reviews |
| Compare | Two departments, classes or products side by side, with a verdict on whether the gap is real |
| Customers | How reviews, recommendation and ratings vary by reviewer age, with 95% ranges |
| Reviews | Search the review text, filter by stars, recommendation or complaint, export to CSV |
| Review analyzer | Paste a review to see whether it reads like a recommendation, and which phrases drive that |
| How it works | Data notes, definitions, methods and limits |

Filters in the sidebar (department, class, division, reviewer age) apply to every page and are written to the URL,
so a filtered view can be shared as a link.

## How it works

- **Complaints** are found with short, hand-checked word patterns (for example “runs small”, “see-through”), ignoring
  matches that are negated (“not too long”). They are a guide and usually undercount.
- **Extra low ratings** are the 1–2 star reviews a product or class has beyond what its benchmark rate predicts.
  Rows are marked *Clearly above* only when the 95% Wilson interval sits wholly above the benchmark.
- **Comparisons** use Newcombe's interval for a difference of two proportions.
- **Wording** compares phrases with a log-odds ratio and an informative prior (Monroe, Colaresi and Quinn, 2008).
- **Review analyzer** is TF-IDF with logistic regression, trained to predict the “recommended” box. On reviews it
  never saw it catches 86% of the not-recommend ones (ROC AUC 0.95). It learned from this retailer's reviews only.
- The data has no dates, sales, returns or prices, so there are no trends over time or commercial figures.

## Project layout

```
app.py              entry point: page config, navigation, sidebar filters
views/              one file per page
utils/data.py       loading and cleaning
utils/signals.py    complaint patterns
utils/metrics.py    every statistic shown on a page
utils/model.py      recommendation classifier
utils/filters.py    sidebar filters and URL sync
utils/charts.py     Plotly charts with one shared look
utils/ui.py         shared page pieces (header, KPI row, review cards, tables)
static/             fonts and logo (served through Streamlit static serving)
tests/              unit tests and a test that opens every page
```

## Tests

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```

## Deploying on Streamlit Community Cloud

Push to the connected branch. Community Cloud picks up the change and reinstalls from `requirements.txt` when that
file changes. Keep `app.py` as the entry point so the app URL stays the same. Static serving is switched on in
`.streamlit/config.toml`, which the fonts and logo need.
