import io
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from dictionary_api import DictionaryUnavailable, lookup_meanings


class DictionaryApiTests(unittest.TestCase):
    def tearDown(self):
        lookup_meanings.cache_clear()

    @patch("dictionary_api.urlopen")
    def test_success_and_cache(self, fetch):
        data = [{"meanings": [{"partOfSpeech": "noun", "definitions": [
            {"definition": "A kind of fruit."}
        ]}]}]
        fetch.return_value = io.BytesIO(json.dumps(data).encode())
        self.assertEqual(lookup_meanings("apple"), (("noun", "A kind of fruit."),))
        lookup_meanings("apple")
        fetch.assert_called_once()
        request = fetch.call_args.args[0]
        self.assertEqual(request.full_url, "https://api.dictionaryapi.dev/api/v2/entries/en/apple")
        self.assertEqual(fetch.call_args.kwargs["timeout"], 4)

    @patch("dictionary_api.urlopen")
    def test_missing_word(self, fetch):
        fetch.side_effect = HTTPError("url", 404, "Not found", {}, None)
        self.assertEqual(lookup_meanings("unknown"), ())

    @patch("dictionary_api.urlopen")
    def test_offline(self, fetch):
        fetch.side_effect = URLError("Offline")
        with self.assertRaises(DictionaryUnavailable):
            lookup_meanings("apple")

    @patch("dictionary_api.urlopen")
    def test_invalid_response(self, fetch):
        fetch.return_value = io.BytesIO(b"not json")
        with self.assertRaises(DictionaryUnavailable):
            lookup_meanings("apple")

    @patch("dictionary_api.urlopen")
    def test_invalid_word_does_not_request(self, fetch):
        self.assertEqual(lookup_meanings("../example"), ())
        fetch.assert_not_called()


if __name__ == "__main__":
    unittest.main()
