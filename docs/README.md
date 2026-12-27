# UzMatch browser demo

Run these commands from the repository root on the `gh-pages` branch.

## Compare browser and Python search

With Python 3.10+ and Node.js 18+ on your PATH, run:

```sh
python check_demo.py
```

No packages or web server are required. The script runs the original
`docs/match.js` in Node and compares its `[start, end]` pairs with the local
`uzmatch.finditer` results. Cases cover emoji, apostrophes, Cyrillic expansions,
whole words and invalid queries. JavaScript `null` corresponds to Python
`ValueError`, distinct from an empty list of matches.

On success it prints `All 8 search cases passed.` A mismatch prints the case
name and both results, then exits with status 1.

## Preview the demo

```sh
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Open <http://127.0.0.1:8000/> in a browser.
