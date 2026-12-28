import html
import importlib.util
import json
from pathlib import Path

import pandas as pd
import streamlit as st

from algorithm import levenshtein_naive, levenshtein_optimized
from benchmark import benchmark_search, limit_dictionary, measure_performance
from dictionary_api import DictionaryUnavailable, lookup_meanings
from dictionary_sources import AUTO_CATEGORY, ENGLISH_CATEGORY, load_automatic_dictionary
from english_dictionary import load_english_dictionary
from garden_art import garden_art
from search_engine import get_suggestions
from walkthrough import edit_walkthrough

st.set_page_config(page_title="SearchIQ", page_icon="🔎", layout="wide")

with (Path(__file__).parent / "dictionary.json").open(encoding="utf-8") as file:
    dictionaries = json.load(file)

english_category = ENGLISH_CATEGORY
has_wordfreq = importlib.util.find_spec("wordfreq") is not None
search_categories = ([english_category] if has_wordfreq else []) + list(dictionaries)
categories = [AUTO_CATEGORY, *search_categories]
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
    st.session_state["dictionary_mode"] = category
    st.session_state.pop("selected_match", None)


def clear_selected_match():
    st.session_state.pop("selected_match", None)


default_query = "speling" if has_wordfreq else "amazom"
st.session_state.setdefault("query_input", default_query)
st.session_state.setdefault("active_query", default_query)
st.session_state.setdefault("dictionary_mode", default_category)
st.session_state.setdefault("distance_input", 2)
st.session_state.setdefault("limit_input", 5)

search_tab, performance_tab, learning_tab = st.tabs(["Search", "Performance", "How it works"])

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
    word_col, submit_col = st.columns([5, 1.5], vertical_alignment="bottom")
    with word_col:
        query = st.text_input(
            "Word to check", key="query_input", placeholder="e.g. speling",
            live="700ms", on_change=clear_selected_match,
        )
    with submit_col:
        submitted = st.button("Find matches", type="primary", width="stretch")
    st.session_state["active_query"] = query.strip()
    if submitted:
        st.session_state.pop("selected_match", None)

    settings_col, options_col = st.columns([3, 1])
    with settings_col:
        category = st.selectbox("Dictionary", categories, key="dictionary_mode")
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
        if category == AUTO_CATEGORY:
            words, word_sources = load_automatic_dictionary(has_wordfreq)
        else:
            words = load_english_dictionary() if category == english_category else dictionaries[category]
            word_sources = None
        suggestions = get_suggestions(active, words, distance, limit)
        st.markdown('<div class="si-section"><h2>Correction results</h2></div>', unsafe_allow_html=True)
        st.caption(f"{len(suggestions)} matches · {category}")
        if not suggestions:
            st.info("No matches found. Try another dictionary or increase the edit distance.")
        else:
            best = suggestions[0]
            score_label = "Zipf score" if category in (english_category, AUTO_CATEGORY) else "Frequency"
            st.markdown(
                f'<div class="si-result"><div class="si-mono">Best match</div>'
                f'<div class="si-result-word">{html.escape(best["word"])}</div>'
                f'<div class="si-meta">From “{html.escape(active)}” · Edit distance {best["distance"]}'
                f' · {score_label} {best["frequency"]}</div></div>', unsafe_allow_html=True)
            if word_sources:
                st.caption("Found in: " + ", ".join(word_sources.get(best["word"], [])))
            else:
                st.caption(f"Search dictionary: {category}")
            if st.button("Use best correction", key="use_best"):
                st.session_state["selected_match"] = best["word"]
            if len(suggestions) > 1:
                with st.expander(f"Other suggestions ({len(suggestions) - 1})"):
                    for index, item in enumerate(suggestions[1:], 2):
                        name_col, action_col = st.columns([4, 1], vertical_alignment="center")
                        with name_col:
                            st.write(f"**{index}. {item['word']}**")
                            st.caption(f'Edit distance {item["distance"]} · {score_label} {item["frequency"]}')
                            if word_sources:
                                st.caption("Found in: " + ", ".join(word_sources.get(item["word"], [])))
                        with action_col:
                            if st.button("Use", key=f"use_{index}_{item['word']}"):
                                st.session_state["selected_match"] = item["word"]
            selected = st.session_state.get("selected_match")
            if selected and any(item["word"] == selected for item in suggestions):
                st.success(f"Selected correction: {selected}")

            meaning_word = selected if any(item["word"] == selected for item in suggestions) else best["word"]
            with st.container(border=True):
                st.markdown("**Word meaning**")
                st.caption(f"Definition source: Free Dictionary API · English · {meaning_word}")
                st.caption("The suggested word is sent to the online dictionary automatically.")
                retry = st.button("Retry meaning lookup", key="retry_meaning") if (
                    st.session_state.get("meaning_result", (None,))[0] == meaning_word
                    and st.session_state["meaning_result"][2]
                ) else False
                previous = st.session_state.get("meaning_result")
                if retry or not previous or previous[0] != meaning_word:
                    try:
                        with st.spinner("Looking up meaning…"):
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
    st.subheader("Levenshtein algorithm performance")
    st.caption("Compare the normal full-matrix implementation with the memory-optimized two-row implementation.")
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
        labels = ["Normal implementation (full matrix)", "Optimized implementation (two rows)"]
        for column, label, result in zip(st.columns(2), labels, [naive, optimized]):
            with column:
                st.markdown(f"**{label}**")
                st.metric("Execution time", f"{result['execution_time'] * 1000:.4f} ms")
                st.metric("Peak memory", f"{result['peak_memory_kb']:.4f} KB")
        chart = pd.DataFrame({
            "Algorithm": labels,
            "Peak memory (KB)": [naive["peak_memory_kb"], optimized["peak_memory_kb"]],
        }).set_index("Algorithm")
        st.bar_chart(chart, alt="Peak memory for normal and optimized Levenshtein implementations")
        if naive["distance"] == optimized["distance"]:
            st.success(f"Both algorithms returned distance {naive['distance']}.")
        else:
            st.error("The algorithms returned different distances.")
        st.caption("Single-run timing can vary between runs.")

    st.divider()
    st.subheader("Exhaustive vs filtered search")
    st.caption(
        "Exhaustive search checks every word. Filtered search skips words whose length "
        "difference already exceeds the maximum edit distance. Both use the same "
        "two-row Levenshtein algorithm and ranking."
    )
    with st.form("search_benchmark_form"):
        bench_category = st.selectbox("Benchmark dictionary", search_categories, key="bench_category")
        size_col, distance_col = st.columns(2)
        with size_col:
            bench_size = st.selectbox("Maximum dictionary entries", [1000, 5000, 10000, 20000], key="bench_size")
        with distance_col:
            bench_distance = st.slider("Maximum edit distance", 1, 5, 2, key="bench_distance")
        query_list = st.text_input(
            "Queries (comma separated)", value="amazom, pythom, googel, computor, developar",
            key="bench_queries",
        )
        run_search_bench = st.form_submit_button("Run search benchmark", type="primary", width="stretch")

    if run_search_bench:
        queries = [q.strip() for q in query_list.split(",") if q.strip()]
        if not 1 <= len(queries) <= 10 or any(len(q) > 40 for q in queries):
            st.warning("Enter 1–10 queries, each at most 40 characters long.")
        else:
            source = load_english_dictionary() if bench_category == english_category else dictionaries[bench_category]
            sample = limit_dictionary(source, bench_size)
            with st.spinner("Comparing both search methods…"):
                results = benchmark_search(sample, queries, bench_distance)
            st.session_state["search_benchmark_results"] = {
                "results": results, "size": len(sample), "queries": queries,
                "category": bench_category, "distance": bench_distance,
            }

    if "search_benchmark_results" in st.session_state:
        run = st.session_state["search_benchmark_results"]
        results = run["results"]
        exhaustive, filtered = results["exhaustive"], results["filtered"]
        st.caption(
            f"Last run · {run['category']} · {run['size']:,} entries · "
            f"{len(run['queries'])} queries · max distance {run['distance']}"
        )
        for col, title, result in zip(
            st.columns(2), ["Exhaustive search", "Filtered search"], [exhaustive, filtered]
        ):
            with col:
                st.markdown(f"**{title}**")
                st.metric("Time per query batch", f"{result['seconds'] * 1000:.2f} ms")
                st.metric("Distance calculations", f"{result['checked']:,}")
                st.caption(f"Words skipped: {result['skipped']:,}")
        if filtered["seconds"] > 0:
            st.metric("Measured speed ratio", f"{exhaustive['seconds'] / filtered['seconds']:.2f}×")
        if results["identical"]:
            st.success("Both methods returned identical ranked suggestions for every query.")
        else:
            st.error("The methods returned different suggestions. Check the search implementation.")
        st.caption("Time is the median of 3 runs of the full query batch. Dictionary loading is excluded.")

with learning_tab:
    st.subheader("How SearchIQ finds a word")
    st.caption("Follow a spelling correction from input to ranked suggestions.")
    examples = {
        "amazom → amazon": ("amazom", "amazon", {"amazon": 900, "amaze": 300, "amazing": 500, "flipkart": 100}),
        "pythn → python": ("pythn", "python", {"python": 900, "pythons": 400, "myth": 200, "javascript": 700}),
        "speling → spelling": ("speling", "spelling", {"spelling": 800, "selling": 500, "speaking": 400, "dictionary": 100}),
    }
    example = st.selectbox(
        "Walkthrough source", ["Latest search", *examples], key="walkthrough_example"
    )
    if example == "Latest search":
        source = st.session_state["active_query"].lower().strip()
        threshold = st.session_state["distance_input"]
        if not source:
            st.info("Enter a word in Search to see its walkthrough here.")
            st.stop()
        ranked = suggestions
        sample_words = {item["word"]: item["frequency"] for item in ranked}
        for word, frequency in words.items():
            if abs(len(source) - len(word)) > threshold:
                sample_words[word] = frequency
                break
        frequency_label = "Dictionary frequency"
    else:
        source, _, sample_words = examples[example]
        threshold = 2
        ranked = get_suggestions(source, sample_words, threshold)
        frequency_label = "Sample frequency"
    target = ranked[0]["word"] if ranked else None
    with st.container(border=True):
        st.markdown("**01 · Input**")
        st.text(source)
        st.caption(f"Maximum allowed edits: {threshold}")
    with st.container(border=True):
        st.markdown("**02 · Length filtering**")
        st.write("Skip words whose length differs by more than the allowed number of edits.")
        rows = []
        for word in sample_words:
            difference = abs(len(source) - len(word))
            skipped = difference > threshold
            rows.append({
                "Candidate": word, "Length difference": difference,
                "Decision": "Skipped" if skipped else "Compare",
                "Edit distance": "—" if skipped else str(levenshtein_optimized(source, word)),
            })
        st.dataframe(pd.DataFrame(rows), hide_index=True, alt="Length filtering decisions for the sample words")
    with st.container(border=True):
        st.markdown("**03 · Edit distance**")
        if target is None:
            st.info("No matching word was found within the selected edit distance.")
            st.stop()
        if len(source) > 60 or len(target) > 60:
            st.info("The matrix is shown for words up to 60 characters.")
            st.stop()
        matrix, edits = edit_walkthrough(source, target)
        st.text(f"{source} → {target}")
        st.caption(f"Edit distance: {matrix[-1][-1]}")
        if edits:
            for edit in edits:
                st.write(f"• {edit}")
        else:
            st.write("The words already match.")
        st.caption("Levenshtein distance counts insertions, deletions and substitutions.")
        with st.expander("See the full dynamic programming matrix"):
            table = pd.DataFrame(
                matrix,
                index=["∅", *(f"{i}:{char}" for i, char in enumerate(source, 1))],
                columns=["∅", *(f"{i}:{char}" for i, char in enumerate(target, 1))],
            )
            st.dataframe(table, alt="Minimum edits between prefixes of the input and target words")
            st.caption("Rows are input prefixes and columns are target prefixes. The bottom-right cell is the distance. SearchIQ uses two rows to save memory during search.")
    with st.container(border=True):
        st.markdown("**04 · Ranking and suggestions**")
        st.write("Sort by lowest edit distance, then highest frequency when distances tie.")
        st.dataframe(
            pd.DataFrame(ranked).rename(columns={"word": "Word", "distance": "Edit distance", "frequency": frequency_label}),
            hide_index=True, alt="Ranked suggestions for the worked example",
        )
        st.success("The first ranked word is the best match.")
    if example == "Latest search":
        st.caption("Using your current search, dictionary and distance setting. The table shows a selection of candidates.")
    else:
        st.caption("Practice examples use a small sample dictionary with illustrative frequencies.")

if not has_wordfreq:
    st.caption("To enable the larger English dictionary, install the project requirements with "
               "`python -m pip install -r requirements.txt` and restart the app.")

st.markdown('<div class="si-footer">SEARCHIQ / Levenshtein distance · Dynamic programming</div>',
            unsafe_allow_html=True)
