import html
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
    .block-container { max-width: 1040px; padding-top: 2rem; padding-bottom: 2rem; }
    header[data-testid="stHeader"] { display: none; }
    [data-testid="stToolbar"] { visibility: hidden; }
    [data-testid="stVerticalBlockBorderWrapper"] > div {
        border-radius: 18px;
    }
    .iq-hero {
        position: relative; overflow: hidden; display: flex; align-items: center;
        justify-content: space-between; min-height: 196px; box-sizing: border-box;
        border-radius: 24px; padding: 28px 34px; color: #fff;
        background: linear-gradient(115deg, #171a39 0%, #342765 53%, #6544ad 100%);
        box-shadow: 0 12px 30px rgba(48, 35, 100, .15);
    }
    .iq-hero::before {
        content: ""; position: absolute; width: 300px; height: 300px;
        right: -100px; top: -125px; border: 1px solid rgba(255,255,255,.14);
        border-radius: 50%; box-shadow: 0 0 0 28px rgba(255,255,255,.035),
          0 0 0 56px rgba(255,255,255,.025);
    }
    .iq-copy { position: relative; z-index: 1; }
    .iq-kicker {
        display: inline-block; padding: 5px 10px; border-radius: 999px;
        border: 1px solid rgba(222,210,255,.38); color: #e4d9ff;
        font-size: 11px; letter-spacing: .12em; font-weight: 700;
    }
    .iq-hero h1 { color: #fff; font-size: clamp(36px, 5vw, 58px);
        line-height: 1.08; letter-spacing: -.055em; margin: 9px 0 4px; }
    .iq-hero p { color: #e3dcf8; font-size: 16px; margin: 0; line-height: 1.5; }
    .iq-art { position: relative; width: 188px; height: 120px; flex: 0 0 188px; }
    .iq-art-card { position: absolute; box-sizing: border-box; width: 152px;
        padding: 10px 13px; border-radius: 12px; border: 1px solid rgba(255,255,255,.28);
        background: rgba(255,255,255,.13); box-shadow: 0 8px 18px rgba(19,12,54,.18);
        transform: rotate(-5deg); }
    .iq-art-card:first-child { top: 8px; left: 0; }
    .iq-art-card:last-child { top: 62px; left: 28px; transform: rotate(4deg);
        background: #d9c9ff; color: #30205f; }
    .iq-art-card small { display: block; font-size: 9px; letter-spacing: .12em;
        font-weight: 700; opacity: .85; }
    .iq-art-card b { display: block; font-size: 19px; line-height: 1.25; }
    .iq-best { background: #f1edff; border: 1px solid #d9cef9;
        border-left: 4px solid #6948c5; padding: 18px 20px; border-radius: 14px; }
    .iq-best small { color: #5735ae; font-size: 11px; font-weight: 750;
        letter-spacing: .12em; }
    .iq-best strong { display: block; color: #262044; font-size: 30px;
        line-height: 1.25; letter-spacing: -.035em; overflow-wrap: anywhere; }
    .iq-best span { color: #554b70; font-size: 13px; }
    [data-testid="stForm"] { border: 1px solid #e0dcec; border-radius: 18px;
        padding: 18px; background: #fff; }
    [data-testid="stMetric"] { background: #fff; border: 1px solid #e0dcec;
        border-radius: 14px; padding: 12px 16px; }
    [data-testid="stTabs"] [role="tab"] { font-weight: 650; }
    @media (max-width: 650px) {
        .block-container { padding: 1rem 1rem 2rem; }
        .iq-hero { min-height: 150px; padding: 19px 20px; border-radius: 18px; }
        .iq-hero p { font-size: 14px; }
        .iq-art { transform: scale(.72); transform-origin: center;
            flex-basis: 160px; width: 160px; }
    }
    @media (max-width: 500px) { .iq-art { display: none; } }
    </style>
    <div class="iq-hero">
      <div class="iq-copy">
        <div class="iq-kicker">SEARCH CORRECTION</div>
        <h1>SearchIQ</h1>
        <p>Explore spelling corrections across curated dictionaries.</p>
      </div>
      <div class="iq-art" aria-hidden="true">
        <div class="iq-art-card"><small>QUERY</small><b>amazom</b></div>
        <div class="iq-art-card"><small>CORRECTION</small><b>amazon</b></div>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

def load_example(query, category):
    st.session_state["query_input"] = query
    st.session_state["category_input"] = category
    st.session_state["active_query"] = query
    st.session_state["active_category"] = category
    st.session_state["active_distance"] = st.session_state.get("distance_input", 2)
    st.session_state["active_limit"] = st.session_state.get("limit_input", 5)
    st.session_state.pop("selected_match", None)


st.session_state.setdefault("query_input", "amazom")
st.session_state.setdefault("category_input", "E-commerce")
st.session_state.setdefault("active_query", "amazom")
st.session_state.setdefault("active_category", "E-commerce")
st.session_state.setdefault("active_distance", 2)
st.session_state.setdefault("active_limit", 5)

search_tab, performance_tab = st.tabs(["Search workspace", "Performance"])

with search_tab:
    st.subheader("Find a correction")
    st.caption("Choose a dictionary and enter a word to see ranked suggestions.")
    with st.form("search_form"):
        word_col, category_col = st.columns([2, 1])
        with word_col:
            query = st.text_input("Search word", key="query_input", placeholder="e.g. amazom")
        with category_col:
            category = st.selectbox("Dictionary", list(dictionaries), key="category_input")
        with st.expander("Search options"):
            distance = st.slider("Maximum edit distance", 1, 5, 2, key="distance_input")
            limit = st.selectbox("Number of suggestions", [3, 5, 10], index=1, key="limit_input")
        submitted = st.form_submit_button("Find corrections", type="primary", use_container_width=True)

    if submitted:
        st.session_state["active_query"] = query.strip()
        st.session_state["active_category"] = category
        st.session_state["active_distance"] = distance
        st.session_state["active_limit"] = limit
        st.session_state.pop("selected_match", None)

    st.caption("Try an example")
    examples = [("amazom", "E-commerce"), ("pythn", "Technology"), ("instgram", "Social Media")]
    for column, (word, group) in zip(st.columns(3), examples):
        with column:
            st.button(word, key=f"example_{word}", on_click=load_example,
                      args=(word, group), use_container_width=True)

    active = st.session_state["active_query"]
    active_category = st.session_state["active_category"]
    if not active:
        st.info("Enter a search word to see corrections.")
    else:
        suggestions = get_suggestions(
            active, dictionaries[active_category],
            st.session_state["active_distance"], st.session_state["active_limit"],
        )
        st.subheader("Correction results")
        st.caption(f"{len(suggestions)} matches · {active_category}")
        if not suggestions:
            st.info("No matches found. Try another dictionary or increase the edit distance.")
        else:
            best = suggestions[0]
            word = html.escape(best["word"])
            st.markdown(
                f'<div class="iq-best"><small>BEST MATCH</small>'
                f'<strong>{word}</strong><span>Edit distance {best["distance"]} '
                f'· Frequency {best["frequency"]}</span></div>',
                unsafe_allow_html=True,
            )
            if st.button("Use best correction", key="use_best"):
                st.session_state["selected_match"] = best["word"]
            if len(suggestions) > 1:
                with st.expander(f"Other suggestions ({len(suggestions) - 1})"):
                    for index, item in enumerate(suggestions[1:], 2):
                        name_col, action_col = st.columns([3, 1])
                        with name_col:
                            st.write(f"**{index}. {item['word']}**")
                            st.caption(f'Edit distance {item["distance"]} · Frequency {item["frequency"]}')
                        with action_col:
                            if st.button("Use", key=f"use_{index}_{item['word']}"):
                                st.session_state["selected_match"] = item["word"]
            selected = st.session_state.get("selected_match")
            if selected and any(item["word"] == selected for item in suggestions):
                st.success(f"Selected correction: {selected}")

with performance_tab:
    st.subheader("Algorithm performance")
    st.caption("Compare the full-matrix and memory-efficient two-row implementations.")
    with st.form("benchmark_form"):
        left, right = st.columns(2)
        with left:
            first = st.text_input("First word", value="amazom")
        with right:
            second = st.text_input("Second word", value="amazon")
        compare = st.form_submit_button("Compare algorithms", type="primary", use_container_width=True)
    if compare:
        st.session_state["benchmark_results"] = (
            measure_performance(levenshtein_naive, first, second),
            measure_performance(levenshtein_optimized, first, second),
        )
    if "benchmark_results" in st.session_state:
        naive, optimized = st.session_state["benchmark_results"]
        for column, label, result in [
            (st.columns(2)[0], "Full matrix", naive),
            (st.columns(2)[1], "Two rows", optimized),
        ]:
            with column:
                st.markdown(f"**{label}**")
                st.metric("Execution time", f"{result['execution_time'] * 1000:.4f} ms")
                st.metric("Peak memory", f"{result['peak_memory_kb']:.4f} KB")
        chart = pd.DataFrame({
            "Algorithm": ["Full matrix", "Two rows"],
            "Peak memory (KB)": [naive["peak_memory_kb"], optimized["peak_memory_kb"]],
        }).set_index("Algorithm")
        st.bar_chart(chart)
        if naive["distance"] == optimized["distance"]:
            st.success(f"Both algorithms returned distance {naive['distance']}.")
        else:
            st.error("The algorithms returned different distances.")
        st.caption("Single-run timing can vary between runs.")

st.caption("SearchIQ · Levenshtein distance and dynamic programming")
