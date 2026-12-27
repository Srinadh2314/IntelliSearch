"""Look up a suggested English word using the Free Dictionary API."""

import json
from functools import lru_cache
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen


class DictionaryUnavailable(Exception):
    """The online dictionary could not be reached or returned invalid data."""


@lru_cache(maxsize=256)
def lookup_meanings(word):
    """Return (part of speech, definition) pairs, or an empty tuple if absent."""
    word = word.strip().lower()
    if not word.isascii() or not word.isalpha() or len(word) > 40:
        return ()

    url = "https://api.dictionaryapi.dev/api/v2/entries/en/" + quote(word, safe="")
    request = Request(url, headers={"User-Agent": "SearchIQ/1.0", "Accept": "application/json"})
    try:
        with urlopen(request, timeout=4) as response:
            entries = json.load(response)
    except HTTPError as error:
        if error.code == 404:
            return ()
        raise DictionaryUnavailable("The online dictionary is unavailable.") from error
    except (URLError, TimeoutError, OSError, ValueError) as error:
        raise DictionaryUnavailable("The online dictionary is unavailable.") from error

    if not isinstance(entries, list):
        raise DictionaryUnavailable("The online dictionary returned an unexpected response.")
    meanings = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        entry_meanings = entry.get("meanings")
        for meaning in entry_meanings if isinstance(entry_meanings, list) else []:
            if not isinstance(meaning, dict):
                continue
            part = meaning.get("partOfSpeech", "Word")
            definitions = meaning.get("definitions")
            for definition in definitions if isinstance(definitions, list) else []:
                if isinstance(definition, dict) and isinstance(definition.get("definition"), str):
                    meanings.append((str(part), definition["definition"]))
                    if len(meanings) == 3:
                        return tuple(meanings)
    return tuple(meanings)
