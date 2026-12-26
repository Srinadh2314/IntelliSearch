# IntelliSearch / SearchIQ

SearchIQ is a Streamlit search correction demo. It ranks dictionary suggestions using Levenshtein edit distance and word frequency, and compares full-matrix and two-row implementations.

## Setup

Install Python 3, then open a terminal in the project folder.

On Windows PowerShell

~~~powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
~~~

On macOS or Linux

~~~bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
~~~

Open the local URL printed by Streamlit.

## Using the app

Choose a dictionary in the sidebar. Try amazom in E-commerce or pythn in Technology. Adjust the maximum edit distance and number of suggestions as needed.

The Performance tab compares execution time and peak memory for the two distance implementations. Single-run timings can vary.

## Tests

~~~bash
python -m unittest discover -s tests -v
~~~

## Files

- app.py — Streamlit interface
- algorithm.py — Levenshtein implementations
- search_engine.py — candidate filtering and ranking
- benchmark.py — timing and memory measurement
- dictionary.json — category words and illustrative frequencies
- tests/ — unit tests
