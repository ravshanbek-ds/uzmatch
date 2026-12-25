# Changelog

## 0.4.0

- Prepare a reusable `Query` for repeated searches. The CLI now prepares the query once per stream.
- Search a top-level JSON Lines string with `--json-field KEY`. Spans refer to the decoded field.
- Show stdin, file and JSON Lines examples, positions and exit codes in `--help`.

## 0.3.0

- Match the new Uzbek Latin letters `ö`, `ğ`, `ş` and `ç` with `oʻ`, `gʻ`, `sh`, `ch` and their Cyrillic forms. Rebuild stored keys if your data includes any of these letters, including in names from other languages.
- Use `uzmatch olma --count` to print the number of matches across all lines. A miss prints `0` and exits with code 1.
- See the new examples for strict-first search, snippets in the original text and UTF-16 offsets for JavaScript. Both CLI guides now explain how to search for a query starting with a dash.
- Expand regression coverage for Cyrillic letters in both cases, whole-word boundaries, file input and the README examples.

## 0.2.1

- The CLI now names the file or `stdin` when it encounters invalid UTF-8. It no longer reports a misleading byte offset inside a read buffer. Missing files still produce the operating system's error message. Both errors exit with code 2.
- Thanks to [SahilVFX](https://github.com/SahilVFX) for the fix and regression tests in [#21](https://github.com/ravshanbek-ds/uzmatch/pull/21).

## 0.2.0

- Add `highlight_html()` for displaying matches in plain text on web pages.
- Add type information for editors, a SQLite example and a runnable notebook.
- Keep the same search key for combined and decomposed Cyrillic letters before `е`. Rebuild stored keys if your data includes decomposed `й` followed by `е`.
- Read UTF-8 input with an optional byte order mark from pipes as well as files.
- Add `uzmatch --version` and reduce memory used to track source positions.

## 0.1.0

- Introduce `search_key()`, `finditer()`, original text offsets and a JSON Lines command-line interface.
