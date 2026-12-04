import streamlit as st

from utils import charts, ui
from utils.model import load_model
from utils.signals import COMPILED, LABELS, find_signals, normalise

EXAMPLES = {
    "Happy": "Love this dress! The fabric is soft, it fits true to size and I got so many compliments.",
    "Unhappy": "I wanted to love this top but it runs huge, the fabric looks cheap and it is going back.",
    "Mixed": "Beautiful colour and print, but the material is very thin and I had to size down.",
}


def use_example(text: str) -> None:
    st.session_state["analyzer_text"] = text


all_reviews, _, _ = ui.context()

ui.page_header("Review analyzer", "Paste a new review to see whether it reads like a recommendation, and why.")

with st.container(horizontal=True, vertical_alignment="center", gap="small"):
    st.markdown("Try an example:", width="content")
    for name, example in EXAMPLES.items():
        st.button(name, on_click=use_example, args=(example,), key=f"example_{name}")
text = st.text_area("Review text", key="analyzer_text", height=130, max_chars=2000,
                    placeholder="Type or paste a clothing review in English.")
st.button("Analyze review", type="primary", icon=":material/psychology:")

model = load_model()

if text.strip():
    if model.known_terms(text) < 3:
        st.info("There are too few familiar words to judge this. Write a full sentence about the item, in English.")
    else:
        score = model.score(text)
        if score >= 0.65:
            verdict = "Reads like a **recommendation**."
        elif score <= 0.35:
            verdict = "Reads like a reviewer who **would not recommend** it."
        else:
            verdict = "**Mixed.** The wording points both ways."
        found = find_signals(normalise(text))

        left, right = st.columns([1, 1.5], gap="large")
        with left:
            with st.container(key="headline"):
                st.markdown(verdict)
            st.metric("Recommendation score", f"{score * 100:.0f} / 100", border=True,
                      help="Above 50 leans towards recommending. It is a model score, not a measured probability.")
            st.markdown("**Complaints detected**")
            if found:
                with st.container(horizontal=True, gap="small"):
                    for key in LABELS:
                        if key in found:
                            st.badge(LABELS[key], color="primary", width="content")
            else:
                st.caption("None of the tracked complaints.")
        with right:
            st.markdown("**Phrases that moved the score**")
            influences = model.influences(text)
            if influences.empty:
                st.caption("No single phrase stands out.")
            else:
                ordered = influences  # already ordered by size of effect
                charts.show(charts.hbar(
                    ordered["phrase"], ordered["influence"].abs(),
                    colour=[charts.BLUE if v > 0 else charts.PINK for v in ordered["influence"]],
                    text=["raises" if v > 0 else "lowers" for v in ordered["influence"]],
                    hover=[f"“{p}” {'raises' if v > 0 else 'lowers'} the score"
                           for p, v in zip(ordered["phrase"], ordered["influence"])],
                ), "analyzer_influence")
                st.caption("Blue pushes towards “recommend”, pink away from it. Longer bars matter more.")

        matches = model.similar(text)
        if matches:
            st.subheader("Similar real reviews")
            patterns = [p for key in found for p in COMPILED[key]]
            ui.review_cards(all_reviews.loc[[row for row, _ in matches]], patterns)

with st.expander("How accurate is this?"):
    m = model.metrics
    one, two, three = st.columns(3)
    one.metric("Not-recommend reviews caught", f"{m['caught']:.0%}")
    two.metric("Correct when it says “not recommend”", f"{m['precision']:.0%}")
    three.metric("Overall accuracy", f"{m['accuracy']:.0%}")
    st.markdown(
        f"Measured on {m['test_reviews']:,} reviews the model did not train on (ROC AUC {m['auc']:.2f}). "
        f"For scale, always guessing the commoner answer would be right {m['baseline_accuracy']:.0%} of the time. "
        "It learned from this retailer's clothing reviews only. Sarcasm, other languages and other kinds of "
        "product will confuse it."
    )
