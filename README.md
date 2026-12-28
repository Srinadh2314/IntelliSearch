# IntelliSearch / SearchIQ

SearchIQ is a Streamlit search correction demo. It ranks dictionary suggestions using Levenshtein edit distance and word frequency, and compares full-matrix and two-row implementations.

## Setup

Install Python 3, then open a terminal in the project folder.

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

Choose a dictionary in the search form. English (Wordfreq) is the default. Try `speling` or `computr`. The English list uses up to 20,000 common words, filtered to ASCII letters and lengths from 2 to 24. The existing category dictionaries remain available. Adjust the maximum edit distance and number of suggestions as needed.

Wordfreq supplies Zipf frequency scores for the English list. Results are ranked by edit distance first and score second. The curated categories retain their illustrative frequency values. Wordfreq is loaded locally after installation and the list is cached during the app session.

After ranking, use **Look up** in the Word meaning panel to fetch definitions for the best or selected correction from the [Free Dictionary API](https://dictionaryapi.dev/). This sends only the suggested word to the API. Corrections remain available when the API is offline or has no definition.

English frequency data comes from [Wordfreq by Robyn Speer](https://github.com/rspeer/wordfreq). Its data sources include OpenSubtitles and SUBTLEX. See the upstream project for data licenses and credits.

The Performance tab compares execution time and peak memory for the two distance implementations. Single-run timings can vary.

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
- `benchmark.py` — timing and memory measurement
- `dictionary.json` — category words and illustrative frequencies
- `tests/` — unit tests
