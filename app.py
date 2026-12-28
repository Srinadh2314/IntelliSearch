import html
import importlib.util
import json
from pathlib import Path

import pandas as pd
import streamlit as st

from algorithm import levenshtein_naive, levenshtein_optimized
from benchmark import measure_performance
from dictionary_api import DictionaryUnavailable, lookup_meanings
from english_dictionary import load_english_dictionary
from garden_art import garden_art
from search_engine import get_suggestions

st.set_page_config(page_title="SearchIQ", page_icon="🔎", layout="wide")

with (Path(__file__).parent / "dictionary.json").open(encoding="utf-8") as file:
    dictionaries = json.load(file)

english_category = "English (Wordfreq)"
has_wordfreq = importlib.util.find_spec("wordfreq") is not None
categories = ([english_category] if has_wordfreq else []) + list(dictionaries)
default_category = categories[0]


art = garden_art()
st.markdown(
    """
    <style>
    :root { --ink:#e5edda; --muted:#a0b29d; --mint:#b7dc9c; --line:#2b3c2c; }
    [data-testid="stAppViewContainer"] { background:radial-gradient(ellipse at 75% 0%,#19291b 0%,#0d1710 48%,#0b130d 100%); color:var(--ink); }
    [data-testid="stHeader"] { background:#0b1212; height:0; visibility:hidden; }
    .block-container { max-width:1000px; padding:1.35rem 2rem 3rem; }
    .si-header { display:flex; align-items:center; justify-content:space-between;
      border-bottom:1px solid var(--line); padding:0 0 15px; margin-bottom:4px; }
    .si-brand { display:flex; gap:11px; align-items:center; }
    .si-logo { font:700 23px ui-monospace,Consolas,monospace; color:var(--mint);
      letter-spacing:-.12em; border:1px solid #355144; border-radius:10px;
      padding:5px 10px 7px; background:#12241c; }
    .si-name { font-size:17px; font-weight:700; letter-spacing:-.035em; color:var(--ink); }
    .si-status, .si-mono { font:600 10px ui-monospace,Consolas,monospace;
      letter-spacing:.13em; text-transform:uppercase; color:var(--muted); }
    .si-status { display:flex; gap:7px; align-items:center; }
    .si-dot { width:8px; height:8px; background:var(--mint); border-radius:50%;
      box-shadow:0 0 12px #65e4ac88; }
    [data-testid="stTabs"] [role="tab"] { color:#a4b4ad; font-size:14px;
      font-weight:600; padding:8px 14px; }
    [data-testid="stTabs"] [role="tab"][aria-selected="true"] { color:var(--mint); }
    [data-testid="stTabs"] [data-baseweb="tab-highlight"] { background:var(--mint); }
    [data-testid="stTabs"] [data-baseweb="tab-border"] { background:var(--line); }
    .si-hero { position:relative; overflow:hidden; margin:3px 0 10px;
      padding:20px 26px 26px; min-height:275px; display:flex; flex-direction:column;
      justify-content:space-between; border:1px solid #354b32; border-radius:18px;
      background-color:#101d16; background-position:center,right center;
      background-size:cover,68% 100%; background-repeat:no-repeat; }
    .si-hero-top { display:flex; justify-content:space-between; gap:8px; }
    .si-hero-top { position:relative; z-index:1; }
    .si-hero-center { text-align:left; padding:22px 0 4px; max-width:49%; position:relative; z-index:1; }
    .si-hero h1 { font-family:Georgia,'Times New Roman',serif; color:#f2f3ed;
      font-weight:400; font-size:clamp(38px,5.6vw,62px); line-height:1.02;
      letter-spacing:-.055em; margin:9px 0 12px; }
    .si-hero h1 i { color:var(--mint); font-style:normal; }
    .si-hero p { margin:0; color:#c1d0c7; font-size:15px; line-height:1.5; }
    .si-section { margin:6px 0 0; }
    .si-section h2 { font:400 28px Georgia,'Times New Roman',serif; color:var(--ink);
      letter-spacing:-.035em; margin:0 0 3px; }
    .si-section p { margin:0; color:var(--muted); font-size:14px; }
    [data-testid="stForm"] { border:0; padding:0; }
    [data-testid="stTextInput"] input, [data-baseweb="select"] > div {
      background:#14201c !important; color:var(--ink) !important;
      border-color:#35463d !important; border-radius:10px !important; }
    [data-testid="stTextInput"] input { min-height:46px; }
    [data-testid="stFormSubmitButton"] button { min-height:46px; }
    [data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"] {
      background:var(--mint) !important; border:1px solid var(--mint) !important;
      color:#092217 !important; font-weight:700; border-radius:10px; }
    [data-testid="stBaseButton-secondary"], [data-testid="stBaseButton-secondaryFormSubmit"] {
      background:#14201c; border:1px solid #35463d; color:var(--ink); border-radius:10px; }
    .st-key-examples button { min-height:30px; padding:3px 10px; border-radius:999px;
      font-size:12px; }
    .si-result { border:1px solid #355846; border-left:3px solid var(--mint);
      background:linear-gradient(110deg,#152a20,#111d19); border-radius:14px;
      padding:18px 20px; overflow-wrap:anywhere; }
    .si-result .si-mono { color:var(--mint); }
    .si-result-word { font:400 clamp(30px,5vw,46px) Georgia,'Times New Roman',serif;
      color:#f1f5ee; letter-spacing:-.04em; line-height:1.2; margin:4px 0; }
    .si-meta { color:#aebfb5; font-size:13px; }
    .si-footer { border-top:1px solid var(--line); padding-top:14px; margin-top:12px;
      color:var(--muted); font:11px ui-monospace,Consolas,monospace; }
    [data-testid="stMetric"] { background:#14201c; padding:14px; border:1px solid var(--line);
      border-radius:12px; }
    @media(max-width:650px) {
      .block-container { padding:1rem 1rem 2rem; }
      .si-hero { padding:15px 15px 20px; min-height:240px; background-size:cover,100% 100%; }
      .si-hero::before { content:""; position:absolute; inset:0; pointer-events:none;
        background:linear-gradient(90deg,#101d16 0%,rgba(16,29,22,.94) 30%,transparent 85%); }
      .si-hero-center { padding:16px 0 2px; max-width:76%; }
      .si-hero-top .si-mono, .si-status { font-size:9px; letter-spacing:.06em; }
    }
    </style>
    <div class="si-header">
      <div class="si-brand"><span class="si-logo">☾</span><span class="si-name">SearchIQ</span></div>
      <div class="si-status"><span class="si-dot"></span> Spelling workspace</div>
    </div>
    """,
    unsafe_allow_html=True,
)


def load_example(query, category):
    st.session_state["query_input"] = query
    st.session_state["active_query"] = query
    st.session_state["dictionary_input"] = category
    st.session_state.pop("selected_match", None)


default_query = "speling" if has_wordfreq else "amazom"
st.session_state.setdefault("query_input", default_query)
st.session_state.setdefault("active_query", default_query)
st.session_state.setdefault("dictionary_input", default_category)
st.session_state.setdefault("distance_input", 2)
st.session_state.setdefault("limit_input", 5)

search_tab, performance_tab = st.tabs(["Search", "Performance"])

with search_tab:
    st.markdown(
        f'<div class="si-hero" style="background-image:linear-gradient(90deg,#101d16 0%,'
        f'rgba(16,29,22,.96) 23%,rgba(16,29,22,.5) 44%,rgba(16,29,22,.08) 75%),'
        f'url(data:image/svg+xml;base64,{art})">'
        '<div class="si-hero-top"><span class="si-mono">01 / Language tools</span>'
        '<span class="si-mono">Moonlit workspace</span></div>'
        '<div class="si-hero-center"><div class="si-mono">Spelling correction</div>'
        '<h1>Find the right word<i>.</i></h1>'
        '<p>Explore spelling suggestions in a calm, focused workspace.</p></div></div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="si-section"><h2>Check a word</h2>'
                '<p>Enter a word to explore its closest matches.</p></div>', unsafe_allow_html=True)
    with st.form("search_form"):
        word_col, submit_col = st.columns([5, 1.5], vertical_alignment="bottom")
        with word_col:
            query = st.text_input("Word to check", key="query_input", placeholder="e.g. speling")
        with submit_col:
            submitted = st.form_submit_button("Find matches", type="primary", use_container_width=True)
    if submitted:
        st.session_state["active_query"] = query.strip()
        st.session_state.pop("selected_match", None)

    settings_col, options_col = st.columns([3, 1])
    with settings_col:
        category = st.selectbox("Dictionary", categories, key="dictionary_input")
    with options_col:
        st.write("")
        with st.popover("Search options", use_container_width=True):
            distance = st.slider("Maximum edit distance", 1, 5, key="distance_input")
            limit = st.selectbox("Number of suggestions", [3, 5, 10], key="limit_input")

    with st.container(key="examples"):
        st.caption("Try an example")
        for column, (word, group) in zip(st.columns(3), [
            (default_query, default_category), ("pythn", "Technology"), ("instgram", "Social Media")
        ]):
            with column:
                st.button(word, key=f"example_{word}", on_click=load_example, args=(word, group))

    active = st.session_state["active_query"]
    if not active:
        st.info("Enter a word to see corrections.")
    else:
        words = (load_english_dictionary() if category == english_category else dictionaries[category])
        suggestions = get_suggestions(active, words, distance, limit)
        st.markdown('<div class="si-section"><h2>Correction results</h2></div>', unsafe_allow_html=True)
        st.caption(f"{len(suggestions)} matches · {category}")
        if not suggestions:
            st.info("No matches found. Try another dictionary or increase the edit distance.")
        else:
            best = suggestions[0]
            score_label = "Zipf score" if category == english_category else "Frequency"
            st.markdown(
                f'<div class="si-result"><div class="si-mono">Best match</div>'
                f'<div class="si-result-word">{html.escape(best["word"])}</div>'
                f'<div class="si-meta">From “{html.escape(active)}” · Edit distance {best["distance"]}'
                f' · {score_label} {best["frequency"]}</div></div>', unsafe_allow_html=True)
            if st.button("Use best correction", key="use_best"):
                st.session_state["selected_match"] = best["word"]
            if len(suggestions) > 1:
                with st.expander(f"Other suggestions ({len(suggestions) - 1})"):
                    for index, item in enumerate(suggestions[1:], 2):
                        name_col, action_col = st.columns([4, 1], vertical_alignment="center")
                        with name_col:
                            st.write(f"**{index}. {item['word']}**")
                            st.caption(f'Edit distance {item["distance"]} · {score_label} {item["frequency"]}')
                        with action_col:
                            if st.button("Use", key=f"use_{index}_{item['word']}"):
                                st.session_state["selected_match"] = item["word"]
            selected = st.session_state.get("selected_match")
            if selected and any(item["word"] == selected for item in suggestions):
                st.success(f"Selected correction: {selected}")

            meaning_word = selected if any(item["word"] == selected for item in suggestions) else best["word"]
            with st.container(border=True):
                st.markdown("**Word meaning**")
                st.caption("Look up the suggested word using the Free Dictionary API.")
                if st.button(f"Look up “{meaning_word}”", key="lookup_meaning"):
                    try:
                        meanings = lookup_meanings(meaning_word)
                        st.session_state["meaning_result"] = (meaning_word, meanings, False)
                    except DictionaryUnavailable:
                        st.session_state["meaning_result"] = (meaning_word, (), True)
                result = st.session_state.get("meaning_result")
                if result and result[0] == meaning_word:
                    if result[2]:
                        st.warning("The online dictionary is unavailable. You can still use the correction.")
                    elif not result[1]:
                        st.info("No definition found for this word.")
                    else:
                        for part, definition in result[1]:
                            st.text(f"{part} — {definition}")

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
        for column, label, result in zip(st.columns(2), ["Full matrix", "Two rows"], [naive, optimized]):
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

if not has_wordfreq:
    st.caption("To enable the larger English dictionary, install the project requirements with "
               "`python -m pip install -r requirements.txt` and restart the app.")

st.markdown('<div class="si-footer">SEARCHIQ / Levenshtein distance · Dynamic programming</div>',
            unsafe_allow_html=True)
