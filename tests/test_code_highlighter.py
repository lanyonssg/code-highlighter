import contextlib
import importlib
import io
import re
import sys
import unittest
from html import unescape
from pathlib import Path
from types import ModuleType

# Load the plugin the way Lanyon does, as a module in a package.
package = ModuleType("plugin_under_test")
package.__path__ = [str(Path(__file__).resolve().parent.parent)]
sys.modules[package.__name__] = package
plugin = importlib.import_module("plugin_under_test.code_highlighter")
lexers = importlib.import_module("plugin_under_test.vendor.pygments.lexers")

PYTHON = '<pre><code class="language-python">x = 1\n</code></pre>'


def render(html, url="/index.html"):
    """Returns (rendered HTML, what was printed)."""
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        result = plugin.after_render({}, {"url": url, "path": "index.md"}, html, Path("index.md"))
    return html if result is None else result, output.getvalue()


def text_of(html):
    return unescape(re.sub(r"<[^>]*>", "", html))


class HighlightTest(unittest.TestCase):
    def setUp(self):
        plugin.before_build({})

    def assert_unchanged(self, html, **kwargs):
        self.assertEqual(render(html, **kwargs), (html, ""))

    def assert_highlighted(self, html):
        result, output = render(html)
        self.assertEqual(output, "")
        self.assertIn('<span class="mi">1</span>', result)
        self.assertEqual(text_of(result), text_of(html))
        return result

    def test_code_block(self):
        result = self.assert_highlighted(PYTHON)
        self.assertTrue(result.startswith('<pre class="highlight"><code class="language-python"><span class="n">x</span>'))
        self.assertTrue(result.endswith("</code></pre>"))

    def test_other_labels(self):
        self.assert_highlighted("<pre><code class='lang-python'>x = 1</code></pre>")
        self.assert_highlighted("<PRE><CODE CLASS=language-Python>x = 1</CODE></PRE>")
        self.assert_highlighted('<pre class="language-python"><code>x = 1</code></pre>')
        self.assert_highlighted('<pre>\n<code id="a" class="big language-python">x = 1</code>\n</pre>')

    def test_class_is_added_to_pre(self):
        result = self.assert_highlighted('<pre id="a" class="wide" title="b > c"><code class="language-python">1</code></pre>')
        self.assertIn('<pre id="a" class="wide highlight" title="b > c">', result)
        result = self.assert_highlighted('<pre data-x="a class=b"><code class="language-python">1</code></pre>')
        self.assertIn('<pre data-x="a class=b" class="highlight">', result)

    def test_text_is_kept_exactly(self):
        code = '\n\n  if a &lt; b &amp;&amp; c &gt; "d":\n\n\té = &amp;lt;\n\n'
        for language in ("python", "html", "json", "c++", "console", "diff", "php", "liquid"):
            html = f'<pre><code class="language-{language}">{code}</code></pre>'
            result, output = render(html)
            self.assertEqual((text_of(result), output), (text_of(html), ""), language)

    def test_code_cannot_become_markup(self):
        result, _ = render('<pre><code class="language-html">&lt;script&gt;x&lt;/script&gt;</code></pre>')
        self.assertNotIn("<script", result)

    def test_unlabelled_code_is_left_alone(self):
        self.assert_unchanged("<pre><code>x = 1</code></pre>")
        self.assert_unchanged("<pre>x = 1</pre>")
        self.assert_unchanged('<code class="language-python">x = 1</code>')
        self.assert_unchanged('<pre><code class="language-text">x = 1</code></pre>')

    def test_unknown_language_warns_once(self):
        html = '<pre><code class="language-nope">x</code></pre>'
        result, output = render(html * 2)
        self.assertEqual(result, html * 2)
        self.assertEqual(output.count("unknown language 'nope' in index.md"), 1)

    def test_code_with_tags_is_left_alone(self):
        self.assert_unchanged('<pre><code class="language-python"><mark>x</mark> = 1</code></pre>')
        once, _ = render(PYTHON)
        self.assert_unchanged(once)

    def test_text_that_is_not_a_code_block(self):
        self.assert_unchanged(f"<!-- {PYTHON} -->")
        self.assert_unchanged(f"<script>x = `{PYTHON}`</script>")
        self.assert_unchanged(f"<textarea>{PYTHON}</textarea>")

    def test_only_html_pages(self):
        self.assert_unchanged(PYTHON, url="/feed.xml")
        self.assert_unchanged(PYTHON, url="/app.js")
        for url in ("/", "/docs/", "/about", "/a.htm"):
            self.assertIn("highlight", render(PYTHON, url=url)[0], url)

    def test_every_language_loads(self):
        # The copy in vendor/ has its imports rewritten.
        for name, aliases, _, _ in lexers.get_all_lexers(plugins=False):
            if aliases:
                plugin.highlight("a = 1\n", lexers.get_lexer_by_name(aliases[0]))
        self.assertFalse([m for m in sys.modules if m.split(".")[0] == "pygments"])


if __name__ == "__main__":
    unittest.main()
