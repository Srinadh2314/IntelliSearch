# IntelliSearch / SearchIQ

SearchIQ is a Streamlit spelling correction demo. It ranks dictionary suggestions using Levenshtein edit distance and word frequency. The app also demonstrates how length filtering and a two-row distance implementation reduce work and memory use.

## Setup

Install Python 3.11 or newer, then open a terminal in the project folder.

On Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

On macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed by Streamlit.

## Using the app

### Search

Type a word such as `speling` or `computr`. Suggestions update after a short pause, and **Find matches** is also available. Choose a dictionary in Search, then use **Search options** to adjust the maximum edit distance and number of suggestions.

English (Wordfreq) is the default when Wordfreq is installed. The English list uses up to 20,000 common words, filtered to ASCII letters and lengths from 2 to 24. The category dictionaries remain available.

Wordfreq supplies Zipf frequency scores for the English list. Results are ranked by edit distance first and score second. The curated categories retain their illustrative frequency values. Wordfreq is loaded locally after installation and the list is cached during the app session.

After ranking, use **Look up** in the Word meaning panel to fetch definitions for the best or selected correction from the [Free Dictionary API](https://dictionaryapi.dev/). This sends only the suggested word to the API. Corrections remain available when the API is offline or has no definition.

English frequency data comes from [Wordfreq by Robyn Speer](https://github.com/rspeer/wordfreq). Its data sources include OpenSubtitles and SUBTLEX. See the upstream project for data licenses and credits.

### Performance

- **Levenshtein algorithm performance** compares the normal full-matrix and optimized two-row implementations using execution time and peak memory.
- **Exhaustive vs filtered search** compares checking every dictionary word with skipping words whose length difference exceeds the allowed edit distance. Both methods use the same two-row distance calculation and ranking.

Choose a dictionary, maximum sample size, edit distance and queries, then select **Run search benchmark**. The app shows batch time, distance calculations, skipped words, speed ratio and whether the ranked results match. Batch time is the median of three runs and excludes dictionary loading. Timings can vary.

### How it works

The **Latest search** walkthrough follows the current Search input and dictionary settings. It shows sample filtering decisions, the edits to the best match, an expandable dynamic programming matrix and ranked suggestions. Optional practice examples are available in the walkthrough selector.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Files

- `app.py` — Streamlit interface
- `algorithm.py` — Levenshtein implementations
- `search_engine.py` — candidate filtering and ranking
- `english_dictionary.py` — cached English candidates from Wordfreq
- `dictionary_api.py` — online definitions for suggested words
- `benchmark.py` — distance and search benchmarking
- `walkthrough.py` — edit matrix and edit steps for the walkthrough
- `dictionary.json` — category words and illustrative frequencies
- `tests/` — unit tests
