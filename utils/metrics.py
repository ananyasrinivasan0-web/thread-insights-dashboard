"""Every number shown in the dashboard is calculated here."""
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer

from utils.signals import LABELS, SIGNALS

Z95 = 1.96

CLEARLY_ABOVE = "Clearly above"
POSSIBLY_ABOVE = "Possibly above"
NOT_ABOVE = "At or below"


def wilson_interval(successes, n, z: float = Z95):
    """95% Wilson score interval for a proportion. Works on scalars or arrays."""
    successes = np.asarray(successes, dtype=float)
    n = np.asarray(n, dtype=float)
    safe_n = np.where(n > 0, n, 1)
    p = successes / safe_n
    denom = 1 + z**2 / safe_n
    centre = (p + z**2 / (2 * safe_n)) / denom
    half = z * np.sqrt(p * (1 - p) / safe_n + z**2 / (4 * safe_n**2)) / denom
    low = np.where(n > 0, np.clip(centre - half, 0, 1), np.nan)
    high = np.where(n > 0, np.clip(centre + half, 0, 1), np.nan)
    return low, high


def headline_stats(df: pd.DataFrame) -> dict:
    n = len(df)
    with_text = int(df["has_text"].sum())
    return {
        "reviews": n,
        "rating": df["rating"].mean() if n else np.nan,
        "recommend": df["recommended"].mean() if n else np.nan,
        "low": df["low"].mean() if n else np.nan,
        "problem": df["has_problem"].sum() / with_text if with_text else np.nan,
        "products": df["product_id"].nunique(),
    }


def signal_table(df: pd.DataFrame) -> pd.DataFrame:
    """How often each complaint appears, and how those reviewers rated."""
    with_text = int(df["has_text"].sum())
    rows = []
    for key in SIGNALS:
        hit = df[df[f"sig_{key}"]]
        n = len(hit)
        rows.append({
            "key": key,
            "complaint": LABELS[key],
            "reviews": n,
            "share": n / with_text if with_text else np.nan,
            "low_share": hit["low"].mean() if n else np.nan,
            "recommend": hit["recommended"].mean() if n else np.nan,
        })
    return pd.DataFrame(rows).sort_values("reviews", ascending=False, ignore_index=True)


def top_complaint(df: pd.DataFrame, by: str) -> pd.Series:
    """Most frequent complaint among 1–3 star reviews, for each group."""
    unhappy = df[df["rating"] <= 3]
    if unhappy.empty:
        return pd.Series(dtype=object)
    counts = unhappy.groupby(by, observed=True)[[f"sig_{k}" for k in SIGNALS]].sum()
    names = counts.idxmax(axis=1).str.removeprefix("sig_").map(LABELS)
    # A single mention is not a pattern.
    return names.where(counts.max(axis=1) >= 2, "—")


def rank_for_attention(table: pd.DataFrame) -> pd.DataFrame:
    """Clear evidence first, then the largest number of extra low ratings."""
    order = table["status"].map({CLEARLY_ABOVE: 0, POSSIBLY_ABOVE: 1, NOT_ABOVE: 2})
    return (table.assign(_order=order)
            .sort_values(["_order", "excess", "reviews"], ascending=[True, False, False], ignore_index=True)
            .drop(columns="_order"))


def group_table(df: pd.DataFrame, by: str, benchmark: str | None = None, min_reviews: int = 1) -> pd.DataFrame:
    """Summarise reviews per group and flag groups with more 1–2 star reviews than expected.

    benchmark: column whose low-star share each group is compared with (for
    example compare a product with its class). With no benchmark, groups are
    compared with the whole selection.
    """
    columns = [by, "reviews", "rating", "recommend", "low_count", "low_share", "ci_low", "ci_high",
               "benchmark", "excess", "status", "complaint"]
    if df.empty:
        return pd.DataFrame(columns=columns)
    table = df.groupby(by, observed=True).agg(
        reviews=("rating", "size"),
        rating=("rating", "mean"),
        recommend=("recommended", "mean"),
        low_count=("low", "sum"),
    ).reset_index()
    table["low_share"] = table["low_count"] / table["reviews"]
    table["ci_low"], table["ci_high"] = wilson_interval(table["low_count"], table["reviews"])

    if benchmark:
        reference = df.groupby(benchmark, observed=True)["low"].mean()
        owner = df.drop_duplicates(by).set_index(by)[benchmark]
        table[benchmark] = table[by].map(owner)
        table["benchmark"] = table[benchmark].map(reference).astype(float)
        columns.insert(1, benchmark)
    else:
        table["benchmark"] = df["low"].mean()

    table["excess"] = table["low_count"] - table["reviews"] * table["benchmark"]
    table["status"] = np.select(
        [table["ci_low"] > table["benchmark"], table["excess"] > 1e-9],
        [CLEARLY_ABOVE, POSSIBLY_ABOVE],
        default=NOT_ABOVE,
    )
    table["complaint"] = table[by].map(top_complaint(df, by)).fillna("—")
    table = table[table["reviews"] >= min_reviews]
    return rank_for_attention(table)[columns]


def signal_by_group(df: pd.DataFrame, by: str, min_reviews: int = 100):
    """Share of each group's written reviews that mention each complaint."""
    written = df[df["has_text"]]
    sizes = written.groupby(by, observed=True).size()
    keep = sizes[sizes >= min_reviews]
    if keep.empty:
        return pd.DataFrame(), keep
    shares = written.groupby(by, observed=True)[[f"sig_{k}" for k in SIGNALS]].mean().loc[keep.index]
    shares.columns = [LABELS[c.removeprefix("sig_")] for c in shares.columns]
    return shares, keep


def sizing_table(df: pd.DataFrame, by: str = "product_class", min_reviews: int = 100) -> pd.DataFrame:
    written = df[df["has_text"]]
    table = written.groupby(by, observed=True).agg(
        reviews=("rating", "size"),
        small=("sig_runs_small", "mean"),
        large=("sig_runs_large", "mean"),
        true=("true_to_size", "mean"),
    ).reset_index()
    table = table[table["reviews"] >= min_reviews]
    table["lean"] = table["large"] - table["small"]
    return table.sort_values("lean", ignore_index=True)


def sizing_verdict(df: pd.DataFrame) -> str:
    """One plain sentence on whether sizing leans small or large."""
    written = df[df["has_text"]]
    small = int(written["sig_runs_small"].sum())
    large = int(written["sig_runs_large"].sum())
    total = small + large
    if total < 10:
        return f"Too few sizing complaints to judge ({total} mention{'s' if total != 1 else ''})."
    low, high = wilson_interval(large, total)
    if low > 0.5:
        return f"Leans large: {large:,} reviews say it runs large or loose, against {small:,} saying small or tight."
    if high < 0.5:
        return f"Leans small: {small:,} reviews say it runs small or tight, against {large:,} saying large or loose."
    return f"No clear lean: {small:,} reviews say small or tight and {large:,} say large or loose."


_FILLER = set(
    "a an the and or but if of to in on for with at by from as is are was were be been being am it its this "
    "that these those i me my we our you your he him his she her they them their so than then there here "
    "have has had do does did will would can could should just also really im ive id one when what which who "
    "how all some any more most other into over up out about because".split()
)


def distinctive_terms(df: pd.DataFrame, top: int = 12, min_count: int = 20):
    """Words and two-word phrases that separate 1–2 star from 4–5 star reviews.

    Uses the log-odds ratio with an informative prior (Monroe et al., 2008),
    counting each phrase at most once per review. Negations such as "not" are
    kept, because "not flattering" and "flattering" mean opposite things.
    """
    written = df[df["has_text"] & (df["rating"] != 3)]
    low = written["low"].to_numpy()
    empty = pd.DataFrame(columns=["phrase", "low_reviews", "high_reviews", "score"])
    if low.sum() < 30 or (~low).sum() < 30:
        return empty, empty
    docs = (written["title"] + ". " + written["text"]).str.lower().str.replace("’", "'", regex=False)
    vectoriser = CountVectorizer(ngram_range=(1, 2), binary=True, min_df=min_count,
                                 token_pattern=r"(?u)\b[a-z][a-z']+\b")
    try:
        matrix = vectoriser.fit_transform(docs.to_numpy(dtype=object))
    except ValueError:  # nothing appears often enough
        return empty, empty
    terms = vectoriser.get_feature_names_out()
    # Drop phrases that start or end with a filler word ("of the", "dress and").
    keep = np.array([t.split()[0] not in _FILLER and t.split()[-1] not in _FILLER for t in terms])
    a = np.asarray(matrix[low].sum(axis=0)).ravel().astype(float)
    b = np.asarray(matrix[~low].sum(axis=0)).ravel().astype(float)
    total = a + b
    prior = total * (500 / total.sum())
    n_a, n_b = a.sum(), b.sum()
    delta = (np.log((a + prior) / (n_a + 500 - a - prior))
             - np.log((b + prior) / (n_b + 500 - b - prior)))
    z = delta / np.sqrt(1 / (a + prior) + 1 / (b + prior))
    table = pd.DataFrame({"phrase": terms, "low_reviews": a.astype(int), "high_reviews": b.astype(int), "score": z})[keep]
    return (table[table["score"] > 0].nlargest(top, "score").reset_index(drop=True),
            table[table["score"] < 0].nsmallest(top, "score").reset_index(drop=True))


def rate_difference(success_a: int, n_a: int, success_b: int, n_b: int):
    """Difference between two proportions (A minus B) with a 95% interval (Newcombe's method)."""
    if not n_a or not n_b:
        return np.nan, np.nan, np.nan
    p_a, p_b = success_a / n_a, success_b / n_b
    low_a, high_a = wilson_interval(success_a, n_a)
    low_b, high_b = wilson_interval(success_b, n_b)
    diff = p_a - p_b
    lower = diff - np.sqrt((p_a - low_a) ** 2 + (high_b - p_b) ** 2)
    upper = diff + np.sqrt((high_a - p_a) ** 2 + (p_b - low_b) ** 2)
    return float(diff), float(lower), float(upper)


def mean_interval(values: pd.Series):
    n = len(values)
    if n < 2:
        return values.mean() if n else np.nan, np.nan
    return values.mean(), Z95 * values.std() / np.sqrt(n)


def age_table(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for band in df["age_band"].cat.categories:
        group = df[df["age_band"] == band]
        n = len(group)
        if not n:
            continue
        rating, rating_err = mean_interval(group["rating"])
        rec = int(group["recommended"].sum())
        low, high = wilson_interval(rec, n)
        rows.append({"age_band": band, "reviews": n, "rating": rating, "rating_err": rating_err,
                     "recommend": rec / n, "rec_low": float(low), "rec_high": float(high)})
    return pd.DataFrame(rows)
