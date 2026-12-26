
import json
import streamlit as st
import pandas as pd

from search_engine import get_suggestions
from benchmark import measure_performance
from algorithm import levenshtein_naive, levenshtein_optimized


# Page configuration
st.set_page_config(
    page_title="SearchIQ | Intelligent Search",
    page_icon="🔎",
    layout="wide"
)

# Load dictionary
# Load multiple dictionaries
with open("dictionary.json", "r", encoding="utf-8") as file:
    dictionary_data = json.load(file)


# Custom styling
st.markdown("""
<style>
.main {
    background-color: #f7f5ff;
}
.title {
    text-align: center;
    color: #6c4ab6;
    font-size: 45px;
    font-weight: bold;
}
.subtitle {
    text-align: center;
    color: #777;
    font-size: 17px;
}
.result-card {
    background-color: white;
    padding: 15px;
    border-radius: 12px;
    border: 1px solid #e5ddff;
    margin-bottom: 10px;
}
</style>
""", unsafe_allow_html=True)


# Header
st.markdown(
    '<div class="title">🔎 SearchIQ</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Universal Intelligent Search Correction Engine</div>',
    unsafe_allow_html=True
)

st.write("")


# Sidebar
st.sidebar.title("⚙️ Search Settings")

dictionary_category = st.sidebar.selectbox(
    "Choose Dictionary",
    list(dictionary_data.keys())
)

dictionary = dictionary_data[dictionary_category]

max_distance = st.sidebar.slider(
    "Maximum Edit Distance",
    min_value=1,
    max_value=5,
    value=2
)

top_n = st.sidebar.selectbox(
    "Number of Suggestions",
    [3, 5, 10],
    index=1
)


# Search section
st.subheader("🔍 Intelligent Search")

query = st.text_input(
    "Enter your search term",
    placeholder="Example: amazom"
)

if st.button("Search", type="primary"):
    if not query.strip():
        st.warning("Please enter a search term.")
    else:
        suggestions = get_suggestions(
            query,
            dictionary,
            max_distance=max_distance,
            top_n=top_n
        )

        if suggestions:
            st.success(
                f"Found {len(suggestions)} correction suggestions!"
            )

            st.subheader("Suggested Corrections")

            for index, item in enumerate(suggestions, start=1):
                st.markdown(
                    f"""
                    <div class="result-card">
                        <h4>#{index} &nbsp; {item['word']}</h4>
                        Edit Distance: {item['distance']} |
                        Word Frequency: {item['frequency']}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            best_match = suggestions[0]["word"]
            st.info(f"Best match: **{best_match}**")

            st.subheader("Search Result")
            st.write(
                f"SearchIQ corrected your query to **{best_match}**."
            )

        else:
            st.error(
                "No matching words found. Try increasing edit distance."
            )


# Dashboard
st.divider()
st.header("📊 Algorithm Performance Dashboard")

benchmark_word1 = st.text_input(
    "Benchmark input",
    value="amazom"
)

benchmark_word2 = st.text_input(
    "Expected word",
    value="amazon"
)

if st.button("Run Performance Comparison"):
    naive = measure_performance(
        levenshtein_naive,
        benchmark_word1,
        benchmark_word2
    )

    optimized = measure_performance(
        levenshtein_optimized,
        benchmark_word1,
        benchmark_word2
    )

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Naive Execution Time",
            f"{naive['execution_time'] * 1000:.4f} ms"
        )
        st.metric(
            "Naive Peak Memory",
            f"{naive['peak_memory_kb']:.4f} KB"
        )

    with col2:
        st.metric(
            "Optimized Execution Time",
            f"{optimized['execution_time'] * 1000:.4f} ms"
        )
        st.metric(
            "Optimized Peak Memory",
            f"{optimized['peak_memory_kb']:.4f} KB"
        )

    st.write(
        f"Naive Edit Distance: {naive['distance']}"
    )
    st.write(
        f"Optimized Edit Distance: {optimized['distance']}"
    )

    if naive["distance"] == optimized["distance"]:
        st.success("Both algorithms produced the same result.")


# Footer
st.divider()
st.caption(
    "SearchIQ | Levenshtein Edit Distance using Dynamic Programming"
)