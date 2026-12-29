"""Lanyon plugin: colour code blocks when the site is built.

Finds code blocks labelled with a language in the finished HTML of each page,
    <pre><code class="language-python">
and wraps the parts of the code in <span class="k"> and so on. The colours are
up to the theme's CSS. See README.md.
"""
import re
from html import escape, unescape
from pathlib import PurePosixPath

from .vendor.pygments.lexers import get_lexer_by_name
from .vendor.pygments.token import STANDARD_TYPES
from .vendor.pygments.util import ClassNotFound

HTML_SUFFIXES = {".html", ".htm", ".xhtml", ".php"}

# Languages that mean "leave this as it is".
PLAIN = {"text", "txt", "plain", "plaintext", "none", "nohighlight"}

_ATTRS = r"""(?:"[^"]*"|'[^']*'|[^"'<>])*"""

# The first alternatives match text that only looks like it contains code
# blocks. Code that has tags in it is left alone: it is already highlighted, or
# has markup that would be lost.
_TOKEN = re.compile(
    rf"""
      <!--.*?-->
    | <\?.*?(?:\?>|\Z)
    | <(?P<raw>script|style|textarea|title)\b.*?</(?P=raw)\s*>
    | <pre(?P<pre>(?:\s{_ATTRS})?)>(?P<before>\s*)
      <code(?P<code>(?:\s{_ATTRS})?)>(?P<text>[^<]*)</code\s*>(?P<after>\s*)</pre\s*>
    """,
    re.IGNORECASE | re.DOTALL | re.VERBOSE,
)

_ATTR = re.compile(r"""([^\s"'=]+)(?:\s*=\s*("[^"]*"|'[^']*'|[^\s"']+))?""")

_warned = set()  # languages already warned about in this build


def before_build(site):
    _warned.clear()


def after_render(site, page, rendered, path):
    if not _is_html(page):
        return None
    return _TOKEN.sub(lambda match: _highlight_block(match, page), rendered)


def _is_html(page):
    """Whether the page is written as HTML, whatever its source file is."""
    url = str(page.get("url", ""))
    return PurePosixPath(url).suffix.lower() in HTML_SUFFIXES or "." not in url.rsplit("/", 1)[-1]


def _highlight_block(match, page):
    if match["text"] is None:
        return match[0]
    language = _language(match["code"]) or _language(match["pre"])
    if not language or language.lower() in PLAIN:
        return match[0]
    try:
        # Keep the code exactly as it was written, blank lines included.
        lexer = get_lexer_by_name(language, stripnl=False, ensurenl=False)
    except ClassNotFound:
        if language not in _warned:
            _warned.add(language)
            print(f"WARNING: code-highlighter: unknown language {language!r} in {page.get('path')}, "
                  "leaving its code blocks as they are")
        return match[0]
    code = highlight(unescape(match["text"]), lexer)
    return (f'<pre{_add_class(match["pre"], "highlight")}>{match["before"]}'
            f'<code{match["code"]}>{code}</code>{match["after"]}</pre>')


def highlight(code, lexer):
    """Return code as HTML, with a <span> around each part that has a class."""
    parts = []  # [class, text], joining neighbours of the same class
    for token_type, text in lexer.get_tokens(code):
        name = _class_name(token_type)
        if parts and parts[-1][0] == name:
            parts[-1][1] += text
        else:
            parts.append([name, text])
    return "".join(
        f'<span class="{name}">{escape(text, quote=False)}</span>' if name else escape(text, quote=False)
        for name, text in parts
    )


def _class_name(token_type):
    # A lexer can have its own token types, which count as the type above them.
    while token_type not in STANDARD_TYPES:
        token_type = token_type.parent
    return STANDARD_TYPES[token_type]


def _class_attr(attrs):
    """Match the class attribute, or None."""
    return next((m for m in _ATTR.finditer(attrs) if m[1].lower() == "class"), None)


def _classes(attrs):
    match = _class_attr(attrs)
    return unescape((match[2] or "").strip("\"'")).split() if match else []


def _language(attrs):
    for name in _classes(attrs):
        for prefix in ("language-", "lang-"):
            if name.lower().startswith(prefix):
                return name[len(prefix):]
    return None


def _add_class(attrs, name):
    classes = _classes(attrs)
    if name in classes:
        return attrs
    value = f'class="{escape(" ".join([*classes, name]))}"'
    match = _class_attr(attrs)
    if match:
        return attrs[:match.start()] + value + attrs[match.end():]
    return f"{attrs} {value}"
