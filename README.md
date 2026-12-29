# code-highlighter
Provides highlighting for code blocks

It colours code when Lanyon builds the site, so pages need no JavaScript. To
use it, add it to your site's `_config.yml`:

```yaml
plugins:
  - https://github.com/lanyonssg/markdown-mistune.git
  - https://github.com/lanyonssg/code-highlighter.git
```

Then name the language of a code block in Markdown:

````markdown
```python
print("Hello")
```
````

## Colours

The plugin marks the parts of the code, and CSS colours them. If your theme has
no colours for code, copy [`highlight.css`](highlight.css) into your site's
`assets/` and link to it from the page's `<head>`:

```html
<link rel="stylesheet" href="/assets/highlight.css">
```

The class names are the ones Pygments uses, inside a `<pre class="highlight">`.
Stylesheets made for Pygments work, and so do those for Jekyll's highlighter,
Rouge, if they use the `.highlight` class.

A theme with these colours can bring the plugin along, by listing it under
`plugins:` in a `_config.yml` of its own.

## What it highlights

Any code block labelled with its language, as the HTML standard suggests:

```html
<pre><code class="language-python">print("Hello")</code></pre>
```

Most Markdown engines write this, so the plugin works with any of them, and with
HTML written by hand, in pages, layouts and includes. `lang-python` works too,
as does putting the class on the `<pre>`.

These are left as they are:

- Code blocks without a language, or with `text`, `plain` or `none`.
- Languages it doesn't know, with a warning during the build.
- Code blocks that already have HTML tags in them.
- Inline code.

[Pygments](https://pygments.org/languages/) does the highlighting and lists the
languages. Use one of the short names, such as `js`, `bash` or `yaml`.

## Using a different highlighter

Remove this plugin from `_config.yml` and add another one. Nothing else has to
change, because the Markdown plugin only labels the code. A JavaScript
highlighter such as highlight.js can use the same labels.

## Development

```
python3 -m unittest discover tests
```

Pygments is copied into `vendor/`. See [`vendor/README.md`](vendor/README.md)
to update it.
