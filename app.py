import json
from pathlib import Path

import pandas as pd
import streamlit as st

from algorithm import levenshtein_naive, levenshtein_optimized
from benchmark import measure_performance
from search_engine import get_suggestions

st.set_page_config(page_title="SearchIQ", page_icon="🔎", layout="wide")

with (Path(__file__).parent / "dictionary.json").open(encoding="utf-8") as file:
    dictionaries = json.load(file)

st.markdown(
    """
    <style>
    .block-container { padding-top: 2rem; max-width: 1120px; }
    .searchiq-hero {
        background: linear-gradient(120deg, #292052, #6043a6 65%, #8266cc);
        color: #fff;
        border-radius: 20px;
        padding: 28px 32px;
        margin-bottom: 20px;
    }
    .searchiq-hero .eyebrow {
        font-size: 0.75rem; letter-spacing: 0.14em; font-weight: 700;
        color: #e2d7ff; margin-bottom: 6px;
    }
    .searchiq-hero h1 { color: #fff; margin: 0; font-size: 2.5rem; }
    .searchiq-hero p { color: #f0eaff; margin: 6px 0 0; }
    [data-testid="stMetric"] {
        border: 1px solid rgba(128, 128, 150, 0.25);
        border-radius: 12px; padding: 12px 16px;
    }
    </style>
    <div class="searchiq-hero">
        <div class="eyebrow">SEARCH CORRECTION ENGINE</div>
        <h1>🔎 SearchIQ</h1>
        <p>Find the right word with ranked spelling suggestions.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Search settings")
    category = st.selectbox("Dictionary category", list(dictionaries))
    max_distance = st.slider("Maximum edit distance", 1, 5, 2)
    top_n = st.selectbox("Number of suggestions", [3, 5, 10], index=1)
    st.divider()
    st.caption(f"{len(dictionaries[category])} words in this category")
    st.caption("Suggestions are ranked by edit distance, then word frequency.")

search_tab, performance_tab = st.tabs(["Search", "Performance"])

with search_tab:
    st.subheader("Correct a search")
    st.caption("Enter a word with a spelling mistake and choose Search.")
    with st.form("search_form"):
        query = st.text_input("Search term", placeholder="For example, amazom")
        submitted = st.form_submit_button("Search", type="primary")

    if submitted:
        st.session_state["active_query"] = query.strip()
        st.session_state.pop("selected_match", None)

    active_query = st.session_state.get("active_query", "")
    if submitted and not active_query:
        st.warning("Enter a search term to get suggestions.")
    elif active_query:
        suggestions = get_suggestions(
            active_query, dictionaries[category], max_distance, top_n
        )
        st.subheader("Suggested corrections")
        if not suggestions:
            st.info("No matches found. Try another category or a larger edit distance.")
        else:
            best = suggestions[0]
            st.success(f"Best match: {best['word']}")
            st.caption(f"{len(suggestions)} suggestions for “{active_query}”")
            for index, item in enumerate(suggestions, 1):
                with st.container(border=True):
                    name_col, detail_col = st.columns([2, 1])
                    with name_col:
                        st.markdown(f"**{index}. {item['word']}**")
                        st.caption(
                            f"Edit distance: {item['distance']}  ·  "
                            f"Frequency: {item['frequency']}"
                        )
                    with detail_col:
                        if st.button("Select", key=f"select_{index}_{item['word']}"):
                            st.session_state["selected_match"] = item["word"]
            selected = st.session_state.get("selected_match")
            if selected and any(item["word"] == selected for item in suggestions):
                st.info(f"Selected correction: {selected}")
    else:
        st.info("Try “amazom” in E-commerce or “pythn” in Technology.")

with performance_tab:
    st.subheader("Algorithm performance")
    st.caption("Compare a full DP matrix with the memory-efficient two-row version.")
    with st.form("benchmark_form"):
        left, right = st.columns(2)
        with left:
            first = st.text_input("First word", value="amazom")
        with right:
            second = st.text_input("Second word", value="amazon")
        compare = st.form_submit_button("Compare algorithms", type="primary")

    if compare:
        naive = measure_performance(levenshtein_naive, first, second)
        optimized = measure_performance(levenshtein_optimized, first, second)
        st.session_state["benchmark_results"] = (naive, optimized)

    if "benchmark_results" in st.session_state:
        naive, optimized = st.session_state["benchmark_results"]
        left, right = st.columns(2)
        for column, label, result in [
            (left, "Full matrix", naive),
            (right, "Two rows", optimized),
        ]:
            with column:
                st.markdown(f"**{label}**")
                st.metric("Execution time", f"{result['execution_time'] * 1000:.4f} ms")
                st.metric("Peak memory", f"{result['peak_memory_kb']:.4f} KB")
        chart = pd.DataFrame(
            {
                "Algorithm": ["Full matrix", "Two rows"],
                "Peak memory (KB)": [naive["peak_memory_kb"], optimized["peak_memory_kb"]],
            }
        ).set_index("Algorithm")
        st.bar_chart(chart)
        if naive["distance"] == optimized["distance"]:
            st.success(f"Both algorithms returned distance {naive['distance']}.")
        else:
            st.error("The algorithms returned different distances.")
        st.caption("Timing is measured once per algorithm and can vary between runs.")

st.divider()
st.caption("SearchIQ · Levenshtein distance and dynamic programming")
