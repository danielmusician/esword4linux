"""Reference links shared by the panes, and one parser for all of them.

Citations are rendered with the name the module uses ("Juan 3:16",
"Génesis 1"), sometimes as a list ("Ex. 4:14, 27-30"). A click can carry a
`ref:` URL, and the resource tree or a search result can send the same text as
a plain string. Both must end up as the same `Reference`, otherwise one click
opens a verse and another does nothing.

The conversion is deliberately strict: a link that is not a reference yields
``None`` and the click is ignored. Navigating to an arbitrary book/chapter
because a malformed link was "close enough" is worse than doing nothing.
"""

from __future__ import annotations

import re
from urllib.parse import unquote

from .books import Reference, parse_reference

REF_SCHEME = "ref:"
_LOOSE = re.compile(r"([1-3]?\s*[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+)\s+(\d+)(?::(\d+))?")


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


def parse_any_reference(text: str | None) -> Reference | None:
    """`Reference` for a link href or plain text, or None.

    Accepts a `ref:` URL, a bare reference ("Juan 3:16"), and the loosely
    written forms that arrive from module text, then falls back to the first
    reference-looking fragment. Navigation from the resource tree, the search
    results and the reference menus all go through here.
    """
    ref = reference_for_url(text)
    if ref is not None or not text:
        return ref
    match = _LOOSE.search(text)
    if not match:
        return None
    rest = f":{match.group(3)}" if match.group(3) else ""
    return reference_for_url(f"{match.group(1)} {match.group(2)}{rest}")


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
