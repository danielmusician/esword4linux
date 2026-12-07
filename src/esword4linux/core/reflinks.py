"""Reference links shared by the panes (commentary, lexicon).

`<ref>John 3:16</ref>` is rendered as an `<a href="ref:John 3:16">` by
`core.text`, with the name as it appears in the module (localised: "Juan 3:16",
"Génesis 1"). A pane that shows such a link turns it back into a `Reference`
here, so the three handlers cannot drift apart.

The conversion is deliberately strict: a link that is not a reference yields
``None`` and the click is ignored. Navigating to an arbitrary book/chapter
because a malformed link was "close enough" is worse than doing nothing.
"""

from __future__ import annotations

from urllib.parse import unquote

from .books import Reference, parse_reference

REF_SCHEME = "ref:"


def reference_for_url(href: object) -> Reference | None:
    """`Reference` for a `ref:` href (or a bare reference text), else None.

    Accepts a plain ``str`` only: Qt always hands the handler a ``QUrl``, whose
    ``toString()`` is a string, but a helper or a test may pass anything. A
    non-string, an empty link, a percent-encoded link (``ref:Juan%203%3A16``)
    and a malformed reference all resolve to ``None`` instead of raising.
    """
    if not isinstance(href, str):
        return None
    text = href.strip()
    if not text:
        return None
    if text[: len(REF_SCHEME)].lower() == REF_SCHEME:
        text = text[len(REF_SCHEME):]
    text = unquote(text).strip()
    if not text:
        return None
    ref = parse_reference(text)
    return _sane(ref) if ref is not None else None


def _sane(ref: Reference) -> Reference | None:
    """Reject ranges that would navigate to a non-existent verse/chapter."""
    if ref.chapter < 1:
        return None
    if ref.chapter_end is not None and ref.chapter_end < ref.chapter:
        return None
    if ref.verse is not None:
        if ref.verse < 1:
            return None
        if ref.verse_end is not None and ref.verse_end < ref.verse:
            return None
    return ref
