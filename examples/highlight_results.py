"""Highlight plain text for display in an HTML page.

Run with python -m examples.highlight_results from the repository root.
"""

from uzmatch import highlight_html


def main() -> None:
    # Pass plain text. The helper escapes input tags as literal text, so
    # existing HTML would be displayed as text and entities escaped again.
    text = "<b>Тошкент</b> & Toshkent"
    marked = highlight_html(text, "toshkent")
    assert marked == "&lt;b&gt;<mark>Тошкент</mark>&lt;/b&gt; &amp; <mark>Toshkent</mark>"
    print(marked)

    missed = highlight_html(text, "Buxoro")
    assert missed == "&lt;b&gt;Тошкент&lt;/b&gt; &amp; Toshkent"
    print(missed)


if __name__ == "__main__":
    main()
