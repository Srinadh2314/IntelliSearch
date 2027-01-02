# SearchIQ (IntelliSearch)

SearchIQ is a standalone, browser-based spelling correction and dictionary explorer dashboard. It runs entirely client-side using a Web Worker and Levenshtein edit distance with length filtering and early termination.

## Features

- **Smart search** — finds closest dictionary matches (up to edit distance 2 for words shorter than 5 characters, 3 otherwise) with character-level edit highlighting.
- **Dictionary explorer** — browse and prefix-filter the bundled American English word list (`data/english_words.txt`: 109,902 lines, 107,901 unique lowercased entries after deduplication) with pagination.
- **Favorites & search history** — saved locally in browser `localStorage`.
- **Search analytics & trends** — tracks total searches, correction rate, average local processing time, and trends across Today / Last 7 days / Last 30 days.
- **Algorithm performance** — compares recorded benchmark results for the query `"computr"` (naive vs. optimized: 1.532436 s / 89,140 words vs. 0.480685 s / 56,839 words; 3.19× faster, 36.2% fewer words checked).
- **Quick search palette & theme toggle** — press `Ctrl+K` (`Cmd+K` on macOS) to search or jump to sections, and switch between light and dark themes.

## Run Locally

Because the Web Worker loads `data/english_words.txt` via `fetch()`, serve the project over HTTP instead of opening `index.html` directly from disk:

```bash
python -m http.server 5500
```

Then open `http://127.0.0.1:5500/` in your browser.

It can also be hosted directly with GitHub Pages from the `main` branch root.

## Project Structure

- `index.html` — workspace layout and UI structure
- `css/style.css` — styling and light/dark themes
- `js/script.js` — UI interactions, analytics charts, command palette, and local storage state
- `js/search-worker.js` — Web Worker for dictionary loading, prefix browsing, and Levenshtein search
- `data/english_words.txt` — English dictionary word list
